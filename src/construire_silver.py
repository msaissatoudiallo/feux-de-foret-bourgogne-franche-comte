"""Couche silver : remplit l'entrepôt depuis les fichiers bruts (ticket #174).

Reconstruit entièrement entrepot.duckdb (hors de Git, racine du dépôt) depuis
data/raw/ à chaque exécution : le fichier est supprimé en début de script,
puis recréé depuis src/schema_silver.sql. Les tables sont donc toujours sans
doublons, et un chargement interrompu ne laisse jamais une base à moitié remplie.

Règles de nettoyage : docs/qualite/profil-*.md (une mesure par règle,
équipe Qualité). Les écarts trouvés en chargeant (codes refusés, valeurs
vides…) sont affichés à l'écran.

Utilisation (environnement activé, depuis la racine du dépôt, après avoir
lancé tous les scripts de src/charger_*.py) :
    python src/construire_silver.py
"""

import csv
import datetime as dt
import gzip
import io
import re
import struct
import sys
import tempfile
import zipfile
from pathlib import Path

import duckdb
import geopandas as gpd
import pandas as pd
import py7zr

# Lecture des NetCDF en mémoire : sous Windows, netCDF4 n'ouvre pas un chemin qui contient
# un accent (correction de Jane, commit 4b30b7d) ; on réutilise sa fonction pour ne pas la dupliquer.
from charger_copernicus import ouvrir_netcdf

RACINE = Path(__file__).resolve().parent.parent
ENTREPOT = RACINE / "entrepot.duckdb"
SCHEMA = Path(__file__).resolve().parent / "schema_silver.sql"
RAW = RACINE / "data" / "raw"

LAMBERT_93 = 2154  # système de coordonnées officiel de la métropole, en mètres
COTE_D_OR = "21"
EDITION_RECENTE = 2026
EDITION_FUSIONS = 2017  # première édition d'Admin Express COG (D023)
PREMIERE_ANNEE = 1996   # D025 (#158) : 30 étés 1996-2025, IFM demandé depuis 1996
DERNIERE_ANNEE = 2026
DERNIERE_ANNEE_ANCIEN_FORMULAIRE = 2022  # fiche BDIFF : nouveau formulaire depuis 2023
PRECISIONS_AUTORISEES = {"Estimées", "Mesurées"}

# Les 8 libellés TFV_G11 retenus comme « forêt » par les fiches H1 et G10 (exclut Lande,
# Formation herbacée et Peupleraie ; profil BD Forêt #120, décision D027).
TFV_FORET = [
    "Forêt fermée feuillus", "Forêt fermée mixte", "Forêt fermée conifères", "Forêt fermée sans couvert arboré",
    "Forêt ouverte feuillus", "Forêt ouverte mixte", "Forêt ouverte conifères", "Forêt ouverte sans couvert arboré",
]

COLONNES_COMMUNE = {
    EDITION_RECENTE: {"commune": "code_insee", "departement": "code_insee_du_departement", "nom": "nom_officiel"},
    EDITION_FUSIONS: {"commune": "insee_com", "departement": "insee_dep", "nom": "nom_com"},
}


def executer_schema(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(SCHEMA.read_text(encoding="utf-8"))


def inserer(con: duckdb.DuckDBPyConnection, table: str, df: pd.DataFrame) -> None:
    """Insère un DataFrame (sans colonne géométrie) dans une table du schéma, par nom de colonne."""
    con.register("a_inserer", df)
    con.execute(f"INSERT INTO {table} BY NAME SELECT * FROM a_inserer")
    con.unregister("a_inserer")


# -----------------------------------------------------------------------------
# dim_date
# -----------------------------------------------------------------------------

def paques(annee: int) -> dt.date:
    """Date de Pâques (algorithme de Meeus/Jones/Butcher, calendrier grégorien)."""
    a = annee % 19
    b, c = divmod(annee, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mois, jour = divmod(h + l - 7 * m + 114, 31)
    return dt.date(annee, mois, jour + 1)


def jours_feries(annee: int) -> dict[dt.date, str]:
    """Les 11 jours fériés de France métropolitaine, calculés par règle (H7)."""
    p = paques(annee)
    return {
        dt.date(annee, 1, 1): "Jour de l'an",
        p + dt.timedelta(1): "Lundi de Pâques",
        dt.date(annee, 5, 1): "Fête du travail",
        dt.date(annee, 5, 8): "Victoire 1945",
        p + dt.timedelta(39): "Ascension",
        p + dt.timedelta(50): "Lundi de Pentecôte",
        dt.date(annee, 7, 14): "Fête nationale",
        dt.date(annee, 8, 15): "Assomption",
        dt.date(annee, 11, 1): "Toussaint",
        dt.date(annee, 11, 11): "Armistice",
        dt.date(annee, 12, 25): "Noël",
    }


def construire_dim_date(con: duckdb.DuckDBPyConnection) -> None:
    jours = pd.date_range(f"{PREMIERE_ANNEE}-01-01", f"{DERNIERE_ANNEE}-12-31", freq="D")
    feries = {annee: jours_feries(annee) for annee in range(PREMIERE_ANNEE, DERNIERE_ANNEE + 1)}
    df = pd.DataFrame({"date": jours.date})
    df["annee"] = jours.year
    df["mois"] = jours.month
    df["jour_semaine"] = jours.day_of_week + 1  # 1 = lundi
    df["est_weekend"] = jours.day_of_week >= 5
    df["nom_ferie"] = [feries[d.year].get(d) for d in df["date"]]
    df["est_ferie"] = df["nom_ferie"].notna()
    df["est_ete"] = jours.month.isin([6, 7, 8, 9])
    inserer(con, "dim_date", df)
    print(f"dim_date : {len(df)} jours, {int(df['est_ferie'].sum())} jours fériés ({PREMIERE_ANNEE}-{DERNIERE_ANNEE})")


# -----------------------------------------------------------------------------
# dim_departement, dim_commune, passage_commune (Admin Express, profil #119)
# -----------------------------------------------------------------------------

def lire_departements() -> gpd.GeoDataFrame:
    fichier = RAW / "admin_express" / f"departements_{EDITION_RECENTE}.geojson"
    if not fichier.exists():
        sys.exit(f"{fichier} absent : lancer d'abord python src/charger_admin_express.py")
    gdf = gpd.read_file(fichier)
    return gdf.rename(columns={
        "code_insee": "code_departement", "nom_officiel": "nom", "code_insee_de_la_region": "code_region",
    })[["code_departement", "nom", "code_region", "geometry"]]


def lire_communes(edition: int) -> gpd.GeoDataFrame:
    noms = COLONNES_COMMUNE[edition]
    fichiers = sorted((RAW / "admin_express").glob(f"communes_{edition}_*.geojson"))
    if not fichiers:
        sys.exit(f"Aucun fichier communes_{edition}_*.geojson : lancer d'abord python src/charger_admin_express.py")
    morceaux = [gpd.read_file(f) for f in fichiers]
    gdf = pd.concat(morceaux, ignore_index=True)
    renommage = {noms["commune"]: "code_insee", noms["departement"]: "code_departement", noms["nom"]: "nom"}
    gdf = gdf.rename(columns=renommage)
    for colonne in ("code_insee", "code_departement"):
        gdf[colonne] = gdf[colonne].astype("string")
    if "codes_siren_des_epci" in gdf.columns:  # édition récente seulement (pas 2017, table de passage)
        gdf = gdf.rename(columns={"codes_siren_des_epci": "code_epci"})
        gdf["code_epci"] = gdf["code_epci"].astype("string")
    return gdf


def lire_bd_foret() -> gpd.GeoDataFrame:
    """Extrait la carte FORMATION_VEGETALE de l'archive .7z (Côte-d'Or) dans un dossier temporaire."""
    fichiers = list((RAW / "bd_foret").glob("BDFORET_2-0__SHP_LAMB93_*.7z"))
    if not fichiers:
        sys.exit(f"Aucune archive BD Forêt V2 : lancer d'abord python src/charger_bd_foret.py")
    with tempfile.TemporaryDirectory() as dossier, py7zr.SevenZipFile(fichiers[0]) as archive:
        shp = next(n for n in archive.getnames() if n.endswith("FORMATION_VEGETALE.shp"))
        archive.extract(path=dossier, targets=[n for n in archive.getnames() if "FORMATION_VEGETALE." in n])
        return gpd.read_file(Path(dossier) / shp)


def construire_dim_departement(con: duckdb.DuckDBPyConnection, departements: gpd.GeoDataFrame) -> None:
    df = pd.DataFrame(departements.drop(columns="geometry"))
    df["est_bfc"] = df["code_region"] == "27"
    inserer(con, "dim_departement", df[["code_departement", "nom", "code_region", "est_bfc"]])
    print(f"dim_departement : {len(df)} départements")


def construire_dim_commune_et_passage(
    con: duckdb.DuckDBPyConnection, departements: gpd.GeoDataFrame, recentes: gpd.GeoDataFrame,
) -> None:
    # Surface en Lambert 93 (les fichiers sont en degrés, EPSG:4326 ; règle #4 du profil Admin Express).
    projetees = recentes.to_crs(LAMBERT_93)
    surface_km2 = projetees.area / 1_000_000

    foret = lire_bd_foret().to_crs(LAMBERT_93)
    foret["geometry"] = foret.geometry.make_valid()  # quelques zones ont un contour invalide (mesuré : 0,06 %)
    # Définition de la forêt des fiches H1 et G10 : forêts fermées et ouvertes, sans les landes
    # ni les formations herbacées. Les peupleraies en sont aussi écartées (D027, profil BD Forêt #120).
    foret = foret[foret["TFV_G11"].isin(TFV_FORET)]
    # Surface de forêt par commune : intersection des zones de forêt et des contours des communes
    # de Côte-d'Or (D006). Dissoudre la forêt d'abord évite de compter deux fois les zones qui se touchent.
    communes_21 = projetees[projetees["code_departement"] == COTE_D_OR][["code_insee", "geometry"]]
    intersection = gpd.overlay(communes_21, foret.dissolve()[["geometry"]], how="intersection")
    surface_foret = intersection.assign(aire=intersection.area / 1_000_000).groupby("code_insee")["aire"].sum()

    df = pd.DataFrame(recentes.drop(columns="geometry"))
    df["surface_km2"] = surface_km2.to_numpy()
    df["surface_foret_km2"] = df["code_insee"].map(surface_foret)  # NaN hors de Côte-d'Or (D023)
    df["population"] = pd.to_numeric(df["population"], errors="coerce").astype("Int64")
    df["part_foret"] = (df["surface_foret_km2"] / df["surface_km2"]).clip(upper=1.0)
    inserer(con, "dim_commune", df[[
        "code_insee", "nom", "code_departement", "code_epci", "population", "surface_km2", "surface_foret_km2", "part_foret",
    ]])
    print(f"dim_commune : {len(df)} communes, {df['surface_foret_km2'].notna().sum()} avec surface de forêt (Côte-d'Or)")

    # passage_commune : chaque code de 2017 disparu en 2026 est rattaché à la commune
    # récente qui contient son point (même méthode que le profil Admin Express, #119).
    anciennes = lire_communes(EDITION_FUSIONS)
    disparus = anciennes[~anciennes["code_insee"].isin(df["code_insee"])].copy()
    disparus["geometry"] = disparus.geometry.representative_point()
    jointure = gpd.sjoin(disparus[["code_insee", "geometry"]], recentes[["code_insee", "geometry"]],
                          predicate="within", how="left", lsuffix="ancien", rsuffix="actuel")
    manques = jointure[jointure["code_insee_actuel"].isna()]
    if not manques.empty:
        # Point tombé juste hors du contour (bord commun) : on cherche le plus proche.
        proches = gpd.sjoin_nearest(disparus.loc[manques.index, ["code_insee", "geometry"]],
                                     recentes[["code_insee", "geometry"]], how="left", distance_col="distance")
        jointure.loc[manques.index, "code_insee_actuel"] = proches["code_insee_right"].to_numpy()
    passage = jointure.dropna(subset=["code_insee_actuel"]).drop_duplicates("code_insee_ancien")
    inserer(con, "passage_commune", passage[["code_insee_ancien", "code_insee_actuel"]].rename(
        columns={"code_insee_ancien": "code_insee_ancien", "code_insee_actuel": "code_insee_actuel"}))
    print(f"passage_commune : {len(disparus)} codes disparus entre 2017 et {EDITION_RECENTE}, "
          f"{len(passage)} rattachés")


# -----------------------------------------------------------------------------
# dim_maille (Copernicus EWDS)
# -----------------------------------------------------------------------------

def identifiant_maille(latitude: pd.Series, longitude: pd.Series) -> pd.Series:
    """id_maille = « latitude_longitude » du centre, toujours avec 2 décimales (47.25_5.00).

    Règle 3 du profil Copernicus et exemple du schéma ('47.25_5.00') : un format
    fixe, pour que la même maille ait le même identifiant partout (silver et gold).
    str() écrivait « 5.0 » au lieu de « 5.00 » pour 1 850 mailles (tests silver, #175).
    Une seule fonction pour dim_maille et fait_ifm_jour : les deux ne peuvent plus diverger.
    « + 0.0 » transforme -0.0 en 0.0, sinon la longitude 0 s'écrirait « -0.00 ».
    """
    lat = (latitude.round(2) + 0.0).map("{:.2f}".format)
    lon = (longitude.round(2) + 0.0).map("{:.2f}".format)
    return lat + "_" + lon


def dim_maille_depuis(fichier: Path, departements: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    import xarray as xr
    with ouvrir_netcdf(fichier) as donnees:
        lat = donnees["latitude"].values
        lon = donnees["longitude"].values
    grille = pd.MultiIndex.from_product([lat, lon], names=["latitude", "longitude"]).to_frame(index=False)
    grille["id_maille"] = identifiant_maille(grille["latitude"], grille["longitude"])
    points = gpd.GeoDataFrame(grille, geometry=gpd.points_from_xy(grille["longitude"], grille["latitude"]), crs=4326)
    # Une maille compte pour le département de son centre, vide en mer ou hors de France (docs/schema-entrepot.md).
    jointure = gpd.sjoin(points, departements[["code_departement", "geometry"]], predicate="within", how="left")
    return jointure.drop(columns="index_right")


def construire_dim_maille(con: duckdb.DuckDBPyConnection, departements: gpd.GeoDataFrame) -> list[Path]:
    fichiers = sorted((RAW / "copernicus").glob("ifm_*.nc"))
    if not fichiers:
        sys.exit("Aucun fichier Copernicus : lancer d'abord python src/charger_copernicus.py")
    # Le fichier « france » a la plus grande emprise : il suffit à couvrir toutes les mailles
    # (la zone « region » est incluse dans la zone « france », même grille de 0,25°).
    reference = next((f for f in fichiers if f.name.startswith("ifm_france_")), fichiers[-1])
    mailles = dim_maille_depuis(reference, departements)
    mailles = mailles.drop_duplicates("id_maille")
    inserer(con, "dim_maille", pd.DataFrame(mailles.drop(columns="geometry"))[
        ["id_maille", "latitude", "longitude", "code_departement"]])
    print(f"dim_maille : {len(mailles)} mailles (grille de {reference.name}), "
          f"{mailles['code_departement'].notna().sum()} rattachées à un département")
    return fichiers


# -----------------------------------------------------------------------------
# dim_station (Données climatologiques)
# -----------------------------------------------------------------------------

def construire_dim_station(con: duckdb.DuckDBPyConnection, communes: gpd.GeoDataFrame) -> None:
    fichiers = sorted((RAW / "climatologie").glob("Q_*_RR-T-Vent.csv.gz"))
    if not fichiers:
        sys.exit("Aucun fichier climatologie : lancer d'abord python src/charger_climatologie.py")
    morceaux = []
    for fichier in fichiers:
        with gzip.open(fichier, "rt", encoding="utf-8") as flux:
            morceaux.append(pd.read_csv(flux, sep=";", usecols=["NUM_POSTE", "NOM_USUEL", "LAT", "LON", "ALTI"]))
    stations = pd.concat(morceaux, ignore_index=True).drop_duplicates("NUM_POSTE")
    stations["code_departement"] = stations["NUM_POSTE"].astype(str).str[:2]

    points = gpd.GeoDataFrame(stations, geometry=gpd.points_from_xy(stations["LON"], stations["LAT"]), crs=4326)
    jointure = gpd.sjoin(points, communes[["code_insee", "geometry"]], predicate="within", how="left")
    jointure = jointure.drop_duplicates("NUM_POSTE")  # une station à cheval sur deux contours (bord) : on garde un

    df = pd.DataFrame({
        "num_poste": jointure["NUM_POSTE"].astype(str), "nom": jointure["NOM_USUEL"],
        "latitude": jointure["LAT"], "longitude": jointure["LON"],
        "altitude_m": pd.to_numeric(jointure["ALTI"], errors="coerce").astype("Int64"),
        "code_departement": jointure["code_departement"], "code_insee": jointure["code_insee"],
    })
    inserer(con, "dim_station", df)
    print(f"dim_station : {len(df)} stations, {df['code_insee'].notna().sum()} rattachées à une commune")


# -----------------------------------------------------------------------------
# fait_feu (BDIFF, profil #42)
# -----------------------------------------------------------------------------

COLONNES_OBLIGATOIRES = [
    "Année", "Numéro", "Département", "Code INSEE",
    "Date de première alerte", "Surface parcourue (m2)",
]


def lire_bdiff() -> pd.DataFrame:
    fichiers = sorted((RAW / "bdiff").glob("bdiff_*.zip"))
    if not fichiers:
        sys.exit("Aucun export BDIFF : lancer d'abord python src/charger_bdiff.py")
    morceaux = []
    for fichier in fichiers:
        with zipfile.ZipFile(fichier) as archive:
            texte = archive.read("Incendies.csv").decode("utf-8-sig")
        lignes = texte.splitlines()
        debut = next(i for i, ligne in enumerate(lignes) if ligne.startswith("Année;"))
        morceaux.append(pd.read_csv(
            io.StringIO("\n".join(lignes[debut:])), sep=";", dtype=str,
            keep_default_na=False, quoting=csv.QUOTE_MINIMAL,
        ))
    return pd.concat(morceaux, ignore_index=True)


def construire_fait_feu(con: duckdb.DuckDBPyConnection) -> None:
    feux = lire_bdiff()
    feux = feux[(feux[COLONNES_OBLIGATOIRES] != "").all(axis=1)]  # 0 ligne concernée (profil #42)

    metropole = feux["Département"].str.len() == 2  # écarte l'outre-mer, codes à 3 caractères (D022)
    outre_mer = (~metropole).sum()
    feux = feux[metropole].copy()

    communes_valides = set(con.execute("SELECT code_insee FROM dim_commune").df()["code_insee"])
    passage = dict(con.execute("SELECT code_insee_ancien, code_insee_actuel FROM passage_commune").fetchall())
    code_brut = feux["Code INSEE"]
    code_actuel = code_brut.where(code_brut.isin(communes_valides), code_brut.map(passage))
    # Communes fusionnées avant 2017, hors de portée d'Admin Express COG (#168, D026) :
    # le code_insee reste vide pour ces feux, qui comptent quand même pour leur département.
    introuvable = code_actuel.isna() | ~code_actuel.isin(communes_valides)
    code_actuel = code_actuel.where(~introuvable)

    # Double saisie possible (profil #42, D028) : un groupe à la même commune et à la même minute
    # dont toutes les colonnes sont identiques sauf le numéro. Même règle que le profil qualité.
    colonnes_hors_numero = [c for c in feux.columns if c != "Numéro"]
    tailles = feux.groupby(["Code INSEE", "Date de première alerte"]).size()
    groupes_a_verifier = tailles[tailles > 1].index
    groupes = feux.groupby(["Code INSEE", "Date de première alerte"])
    doublons_possibles = {
        cle for cle in groupes_a_verifier if groupes.get_group(cle)[colonnes_hors_numero].drop_duplicates().shape[0] == 1
    }
    doublon_possible = pd.Series(
        list(zip(feux["Code INSEE"], feux["Date de première alerte"])), index=feux.index,
    ).isin(doublons_possibles)

    df = pd.DataFrame({
        "id_feu": feux["Année"] + "-" + feux["Numéro"],
        "annee": feux["Année"].astype(int),
        "numero": feux["Numéro"].astype(int),
        "date_alerte": pd.to_datetime(feux["Date de première alerte"], format="%Y-%m-%d %H:%M:%S").dt.date,
        "heure_alerte": pd.to_datetime(feux["Date de première alerte"], format="%Y-%m-%d %H:%M:%S").dt.time,
        "code_insee_bdiff": code_brut,
        "code_insee": code_actuel,
        "code_departement": feux["Département"],
        "surface_parcourue_m2": pd.to_numeric(feux["Surface parcourue (m2)"]).round().astype("int64"),
        "surface_foret_m2": pd.to_numeric(feux["Surface forêt (m2)"], errors="coerce"),
        "precision_surfaces": feux["Précision des surfaces"].replace("", None),
        "nature": feux["Nature"].replace("", None),
        "ancien_formulaire": feux["Année"].astype(int) <= DERNIERE_ANNEE_ANCIEN_FORMULAIRE,
        "doublon_possible": doublon_possible,
    })
    doublons = df.duplicated("id_feu").sum()  # 0 attendu : couple année + numéro (profil #42)
    df = df.drop_duplicates("id_feu")

    inserer(con, "fait_feu", df)
    sans_commune = df["code_insee"].isna().sum()
    print(f"fait_feu : {len(df)} feux chargés, {outre_mer} d'outre-mer écartés (D022), "
          f"{sans_commune} sans code_insee (commune fusionnée avant 2017, #168, D026), {doublons} doublons, "
          f"{len(doublons_possibles)} groupes de double saisie possible ({int(df['doublon_possible'].sum())} feux, D028)")


# -----------------------------------------------------------------------------
# fait_mdf_jour (Météo des forêts, profil #43)
# -----------------------------------------------------------------------------

def lire_mdf_annee(annee: int) -> pd.DataFrame:
    fichier = RAW / "meteo_des_forets" / f"mdf_{annee}.csv.gz"
    texte = gzip.decompress(fichier.read_bytes()).decode("utf-8-sig")
    entete = texte.splitlines()[0]
    separateur = ";" if entete.count(";") > entete.count(",") else ","  # change selon l'année
    return pd.read_csv(io.StringIO(texte), sep=separateur, dtype=str, keep_default_na=False)


def construire_fait_mdf_jour(con: duckdb.DuckDBPyConnection) -> None:
    fichiers = sorted((RAW / "meteo_des_forets").glob("mdf_*.csv.gz"))
    if not fichiers:
        sys.exit("Aucun fichier Météo des forêts : lancer d'abord python src/charger_meteo_des_forets.py")
    annees = [int(re.search(r"\d{4}", f.name).group()) for f in fichiers]
    morceaux = [lire_mdf_annee(a) for a in annees]
    mdf = pd.concat(morceaux, ignore_index=True)

    # date du bulletin, convertie de UTC en heure française (règle #4 du profil) ; num_dep à 2 caractères (règle #3).
    date_bulletin_utc = pd.to_datetime(mdf["date"], utc=True)
    date_bulletin = date_bulletin_utc.dt.tz_convert("Europe/Paris").dt.date
    df = pd.DataFrame({
        "code_departement": mdf["num_dep"].str.zfill(2),
        "date": pd.to_datetime(date_bulletin) + pd.Timedelta(days=1),  # jour visé = date du bulletin + 1 (D008)
        "date_bulletin": date_bulletin,
        "niveau": mdf["niveau_j1"].astype(int),  # niveau_j2 n'est pas gardé (règle #5)
    })
    df["date"] = df["date"].dt.date
    doublons = df.duplicated(["code_departement", "date"]).sum()  # 0 attendu (profil #43)
    inserer(con, "fait_mdf_jour", df.drop_duplicates(["code_departement", "date"]))
    print(f"fait_mdf_jour : {len(df)} lignes ({min(annees)}-{max(annees)}), {doublons} doublons")


# -----------------------------------------------------------------------------
# fait_meteo_jour (Données climatologiques, profil #121)
# -----------------------------------------------------------------------------

COLONNES_METEO = {
    "RR-T-Vent": ["NUM_POSTE", "AAAAMMJJ", "RR", "QRR", "TN", "QTN", "TX", "QTX", "FFM", "QFFM"],
    "autres-parametres": ["NUM_POSTE", "AAAAMMJJ", "UN", "QUN"],
}


def lire_climatologie(groupe: str) -> pd.DataFrame:
    fichiers = sorted((RAW / "climatologie").glob(f"Q_*_{groupe}.csv.gz"))
    if not fichiers:
        sys.exit("Aucun fichier climatologie : lancer d'abord python src/charger_climatologie.py")
    morceaux = []
    for fichier in fichiers:
        with gzip.open(fichier, "rt", encoding="utf-8") as flux:
            morceaux.append(pd.read_csv(flux, sep=";", usecols=COLONNES_METEO[groupe], dtype=str,
                                         keep_default_na=False))
    # Périodes ancienne et récente : pas de recouvrement de dates (profil #121), on les ajoute à la suite.
    return pd.concat(morceaux, ignore_index=True).drop_duplicates(["NUM_POSTE", "AAAAMMJJ"])


def vider_si_sans_code(valeur: pd.Series, code: pd.Series) -> pd.Series:
    """Une valeur vide avec un code qualité rempli devient une valeur et un code NULL (règle #7)."""
    return code.where(valeur.str.len() > 0, None)


def construire_fait_meteo_jour(con: duckdb.DuckDBPyConnection) -> None:
    rr_t_vent = lire_climatologie("RR-T-Vent")
    autres = lire_climatologie("autres-parametres")
    mesures = rr_t_vent.merge(autres, on=["NUM_POSTE", "AAAAMMJJ"], how="outer")
    # Règle 9 du profil Climatologie : pas de ligne pour un jour sans mesure. La jointure « outer »
    # créait 199 lignes vides : des jours présents seulement dans « autres paramètres », avec des
    # mesures non gardées (neige, orage…) mais aucune des 5 retenues (tests silver, #175).
    # Les fichiers sont lus en texte (keep_default_na=False) : une case vide vaut "" ; le côté absent
    # de la jointure vaut NaN. Les deux comptent comme « sans mesure ».
    sans_mesure = mesures[["RR", "TX", "TN", "FFM", "UN"]].replace("", None).isna().all(axis=1)
    mesures = mesures[~sans_mesure]

    # con.execute(...).df() renvoie des datetime64 (Timestamp), pas des date : on convertit pour comparer.
    dates_valides = set(con.execute("SELECT date FROM dim_date").df()["date"].dt.date)
    date = pd.to_datetime(mesures["AAAAMMJJ"], format="%Y%m%d").dt.date
    dans_dim_date = date.isin(dates_valides)  # dim_date va de 1996 à 2026 : exclut les mesures d'avant 1996 (règle #6)

    def nombre(colonne: str) -> pd.Series:
        return pd.to_numeric(mesures[colonne].replace("", None))

    df = pd.DataFrame({
        "num_poste": mesures["NUM_POSTE"], "date": date,
        "rr_mm": nombre("RR"), "tx_c": nombre("TX"), "tn_c": nombre("TN"),
        "ffm_ms": nombre("FFM"), "un_pct": nombre("UN"),
        "q_rr": vider_si_sans_code(mesures["RR"], mesures["QRR"]).astype("Int64"),
        "q_tx": vider_si_sans_code(mesures["TX"], mesures["QTX"]).astype("Int64"),
        "q_tn": vider_si_sans_code(mesures["TN"], mesures["QTN"]).astype("Int64"),
        "q_ffm": vider_si_sans_code(mesures["FFM"], mesures["QFFM"]).astype("Int64"),
        "q_un": vider_si_sans_code(mesures["UN"], mesures["QUN"]).astype("Int64"),
    })[dans_dim_date.to_numpy()]
    doublons = df.duplicated(["num_poste", "date"]).sum()  # 0 attendu (profil #121)
    inserer(con, "fait_meteo_jour", df.drop_duplicates(["num_poste", "date"]))
    print(f"fait_meteo_jour : {len(df)} lignes station x jour, {doublons} doublons")


# -----------------------------------------------------------------------------
# fait_ifm_jour (Copernicus EWDS)
# -----------------------------------------------------------------------------

def lire_ifm(fichier: Path) -> pd.DataFrame:
    import xarray as xr
    with ouvrir_netcdf(fichier) as donnees:
        df = donnees["fwinx"].to_dataframe().reset_index()
    temps = "valid_time" if "valid_time" in df else "time"
    df["id_maille"] = identifiant_maille(df["latitude"], df["longitude"])
    df["date"] = pd.to_datetime(df[temps]).dt.date
    df = df.dropna(subset=["fwinx"])  # mailles en mer : l'IFM n'y est pas calculé (pas de forêt)
    return df[["id_maille", "date", "fwinx"]].rename(columns={"fwinx": "ifm"})


def construire_fait_ifm_jour(con: duckdb.DuckDBPyConnection, fichiers: list[Path]) -> None:
    regions = [f for f in fichiers if f.name.startswith("ifm_region_")]
    frances = [f for f in fichiers if f.name.startswith("ifm_france_")]
    if not regions and not frances:
        sys.exit("Aucun fichier Copernicus : lancer d'abord python src/charger_copernicus.py")

    morceaux = [lire_ifm(f) for f in regions]
    region_total = pd.concat(morceaux, ignore_index=True) if morceaux else pd.DataFrame(columns=["id_maille"])
    mailles_region = set(region_total["id_maille"].unique())

    # Les zones « region » et « france » se recouvrent sur 2015-2025 (docs/schema-entrepot.md) :
    # on garde la région pour ses mailles, et la France seulement pour les mailles hors de la région,
    # afin de ne jamais empiler deux valeurs pour la même maille et le même jour.
    morceaux_france = []
    for f in frances:
        df = lire_ifm(f)
        morceaux_france.append(df[~df["id_maille"].isin(mailles_region)])
    df = pd.concat([region_total, *morceaux_france], ignore_index=True) if morceaux_france else region_total

    doublons = df.duplicated(["id_maille", "date"]).sum()
    df = df.drop_duplicates(["id_maille", "date"])
    mailles_connues = set(con.execute("SELECT id_maille FROM dim_maille").df()["id_maille"])
    hors_grille = (~df["id_maille"].isin(mailles_connues)).sum()
    df = df[df["id_maille"].isin(mailles_connues)]
    inserer(con, "fait_ifm_jour", df)
    print(f"fait_ifm_jour : {len(df)} lignes (maille x jour), {len(regions)} fichiers région, "
          f"{len(frances)} fichiers France, {doublons} doublons retirés, {hors_grille} mailles hors de dim_maille")


def main() -> None:
    ENTREPOT.unlink(missing_ok=True)
    con = duckdb.connect(str(ENTREPOT))
    executer_schema(con)

    construire_dim_date(con)
    departements = lire_departements()
    construire_dim_departement(con, departements)
    communes = lire_communes(EDITION_RECENTE)
    construire_dim_commune_et_passage(con, departements, communes)
    construire_dim_station(con, communes)
    fichiers_ifm = construire_dim_maille(con, departements)

    construire_fait_feu(con)
    construire_fait_mdf_jour(con)
    construire_fait_meteo_jour(con)
    construire_fait_ifm_jour(con, fichiers_ifm)

    con.close()
    print(f"Terminé : {ENTREPOT}")


if __name__ == "__main__":
    main()
