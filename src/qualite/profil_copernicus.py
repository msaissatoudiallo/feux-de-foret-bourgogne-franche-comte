"""Profil qualité de l'IFM de Copernicus EWDS (ticket #118).

Lit les fichiers bruts de data/raw/copernicus/ (téléchargés par
src/charger_copernicus.py) sans les modifier, et affiche les mesures du profil
qualité selon les 6 dimensions du cours : complétude (cellule, ligne, période),
exactitude, cohérence, validité, unicité, actualité.

Deux autres sources servent au contrôle :
- les contours des départements d'Admin Express
  (data/raw/admin_express/departements_*.geojson), pour rattacher chaque maille
  au département qui contient son centre (règle de dim_maille) ;
- la Météo des forêts (data/raw/meteo_des_forets/), pour contrôler l'IFM avec
  le niveau officiel sur 2024-2026 (D008).

Le résultat est commenté dans docs/qualite/profil-copernicus.md.

Utilisation (environnement activé, depuis la racine du dépôt) :
    python src/qualite/profil_copernicus.py
    python src/qualite/profil_copernicus.py --sortie profil.txt
"""

import argparse
import contextlib
import gzip
import io
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "src"))
from charger_copernicus import ZONES, ouvrir_netcdf  # noqa: E402

DOSSIER = RACINE / "data" / "raw" / "copernicus"
DOSSIER_ADMIN = RACINE / "data" / "raw" / "admin_express"
DOSSIER_MDF = RACINE / "data" / "raw" / "meteo_des_forets"
COTE_D_OR = "21"
SEUILS = (11.2, 21.3, 30.0)  # seuils d'IFM cités dans le journal des décisions (D008, D021)


def titre(texte: str) -> None:
    """Affiche un titre de partie, au format Markdown."""
    print(f"\n### {texte}\n")


def lire(zone: str, annee: int):
    """Renvoie (dates, latitudes, longitudes, valeurs[jour, lat, lon]) d'un fichier."""
    fichier = DOSSIER / f"ifm_{zone}_{annee}.nc"
    if not fichier.exists():
        raise SystemExit(f"{fichier} absent : lancer d'abord python src/charger_copernicus.py")
    with ouvrir_netcdf(fichier) as donnees:
        ifm = donnees["fwinx"]
        return (pd.DatetimeIndex(ifm["valid_time"].values), ifm["latitude"].values.copy(),
                ifm["longitude"].values.copy(), ifm.values.copy())


def annees(zone: str) -> range:
    """Années téléchargées pour une zone (les mêmes que dans le script de chargement)."""
    return range(ZONES[zone]["debut"], ZONES[zone]["fin"] + 1)


def fichiers_un_par_un() -> dict:
    """Complétude, validité, unicité et cohérence de la grille, fichier par fichier."""
    titre("Fichiers : complétude, validité, unicité")
    print("| Fichier | Jours | Premier jour | Dernier jour | Jours manquants | Doublons de date | Heures (UTC) "
          "| Mailles | Mailles toujours vides | Mailles vides certains jours | IFM < 0 | IFM min | IFM max | Même grille |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    resume = {}
    for zone in ZONES:
        grille_ref, toutes_dates = None, []
        for annee in annees(zone):
            dates, lat, lon, x = lire(zone, annee)
            vide = np.isnan(x)
            toujours = vide.all(axis=0)
            parfois = vide.any(axis=0) & ~toujours
            attendus = pd.date_range(f"{annee}-01-01", dates.max())
            grille = (tuple(lat), tuple(lon))
            grille_ref = grille_ref or grille
            heures = ", ".join(sorted({f"{h:02d}:00" for h in dates.hour}))
            print(f"| ifm_{zone}_{annee}.nc | {len(dates)} | {dates.min():%d/%m} | {dates.max():%d/%m} "
                  f"| {len(attendus.difference(dates))} | {dates.duplicated().sum()} | {heures} "
                  f"| {x.shape[1] * x.shape[2]} | {toujours.sum()} | {parfois.sum()} | {(x < 0).sum()} "
                  f"| {np.nanmin(x):.2g} | {np.nanmax(x):.1f} | {'oui' if grille == grille_ref else 'NON'} |")
            toutes_dates.extend(dates)
        toutes = pd.DatetimeIndex(toutes_dates)
        trous = pd.date_range(toutes.min(), toutes.max()).difference(toutes)
        lat, lon = np.array(grille_ref[0]), np.array(grille_ref[1])
        resume[zone] = (toutes.min(), toutes.max(), len(toutes), len(trous))
        print(f"\nZone {zone} : du {toutes.min():%d/%m/%Y} au {toutes.max():%d/%m/%Y}, {len(toutes)} jours, "
              f"{len(trous)} jour(s) manquant(s), {toutes.duplicated().sum()} doublon(s) ; "
              f"grille de {len(lat)} latitudes ({lat.max()} à {lat.min()}) × {len(lon)} longitudes "
              f"({lon.min()} à {lon.max()}), pas de {abs(lat[0] - lat[1])}°.")
    return resume


def distribution_region() -> None:
    """Validité : répartition des valeurs de la zone région, toutes années."""
    titre("Validité : répartition des valeurs (zone région, 1996-2026)")
    x = np.concatenate([lire("region", a)[3].ravel() for a in annees("region")])
    quantiles = np.percentile(x, [1, 25, 50, 75, 90, 99])
    print(f"{len(x)} valeurs ; minimum {x.min():.2g} ; maximum {x.max():.1f}")
    print("centiles 1, 25, 50, 75, 90, 99 : " + " ; ".join(f"{q:.2f}" for q in quantiles))
    print(f"valeurs < 0,01 : {(x < 0.01).mean():.1%} ; valeurs < 0,1 : {(x < 0.1).mean():.1%}")


def recouvrement() -> None:
    """Cohérence : les deux zones donnent-elles les mêmes valeurs sur les mailles communes ?"""
    titre("Cohérence : zone région et zone France sur 2015-2025 (mailles communes)")
    print("| Année | Valeurs comparées | Valeurs différentes | Écart maximal |")
    print("|---|---|---|---|")
    for annee in range(2015, 2026):
        dates_r, lat_r, lon_r, r = lire("region", annee)
        dates_f, lat_f, lon_f, f = lire("france", annee)
        i = [int(np.where(np.isclose(lat_f, v))[0][0]) for v in lat_r]
        j = [int(np.where(np.isclose(lon_f, v))[0][0]) for v in lon_r]
        f = f[:, i][:, :, j]
        assert (dates_r == dates_f).all()
        ecart = np.abs(r - f)
        print(f"| {annee} | {r.size} | {(ecart > 0).sum()} ({(ecart > 0).mean():.0%}) | {np.nanmax(ecart):.4f} |")


def mailles(zone: str, annee: int, departements: gpd.GeoDataFrame) -> pd.DataFrame:
    """Une ligne par maille : centre, toujours vide ou non, département qui contient le centre."""
    _, lat, lon, x = lire(zone, annee)
    la, lo = np.meshgrid(lat, lon, indexing="ij")
    points = gpd.GeoDataFrame({"latitude": la.ravel(), "longitude": lo.ravel(),
                               "vide": np.isnan(x).all(axis=0).ravel()},
                              geometry=gpd.points_from_xy(lo.ravel(), la.ravel()), crs=4326)
    rattache = gpd.sjoin(points, departements[["code_insee", "geometry"]], how="left", predicate="within")
    return pd.DataFrame(rattache.drop(columns=["geometry", "index_right"]))


def rattachement(departements: gpd.GeoDataFrame) -> pd.DataFrame:
    """Mailles rattachées aux départements par leur centre (règle de dim_maille)."""
    titre("Rattachement des mailles aux départements (centre de la maille)")
    france = mailles("france", 2024, departements)
    dans = france["code_insee"].notna()
    print(f"Zone France : {len(france)} mailles ; centre dans un département : {dans.sum()} "
          f"(dont toujours vides : {(dans & france['vide']).sum()}) ; "
          f"centre hors de France et jamais vide : {(~dans & ~france['vide']).sum()} ; "
          f"toujours vides (mer) : {france['vide'].sum()}")
    par_dep = france[dans].groupby("code_insee").size()
    sans = departements[~departements["code_insee"].isin(par_dep.index)]
    print(f"Départements sans aucune maille : {len(sans)} : "
          + ", ".join(f"{c} {n}" for c, n in zip(sans["code_insee"], sans["nom_officiel"])))
    print(f"Mailles par département : minimum {par_dep.min()}, médiane {par_dep.median():.0f}, maximum {par_dep.max()}")
    print("Départements avec moins de 5 mailles : "
          + ", ".join(f"{c} ({n})" for c, n in par_dep[par_dep < 5].sort_values().items()))
    print(f"Côte-d'Or : {par_dep.get(COTE_D_OR, 0)} mailles")

    region = mailles("region", 2024, departements)
    bfc = departements.loc[departements["code_insee_de_la_region"] == "27", "code_insee"]
    print(f"Zone région : {len(region)} mailles ; centre dans un département de Bourgogne-Franche-Comté : "
          f"{region['code_insee'].isin(bfc).sum()} ; dans un autre département : "
          f"{(region['code_insee'].notna() & ~region['code_insee'].isin(bfc)).sum()} ; "
          f"hors de France : {region['code_insee'].isna().sum()}")
    print(f"Mailles de Bourgogne-Franche-Comté dans la zone France : {france['code_insee'].isin(bfc).sum()}, "
          f"toutes aussi dans la zone région : "
          f"{france[france['code_insee'].isin(bfc)].merge(region, on=['latitude', 'longitude']).shape[0]}")
    return france


def lire_mdf() -> pd.DataFrame:
    """Météo des forêts : un département pour le jour visé, avec niveau_j1 (règles du profil #43)."""
    lignes = []
    for fichier in sorted(DOSSIER_MDF.glob("mdf_*.csv.gz")):
        texte = gzip.decompress(fichier.read_bytes()).decode("utf-8-sig")
        entete = texte.splitlines()[0]
        separateur = ";" if entete.count(";") > entete.count(",") else ","
        brut = pd.read_csv(io.StringIO(texte), sep=separateur, dtype=str)
        bulletin = pd.to_datetime(brut["date"], utc=True).dt.tz_convert("Europe/Paris").dt.tz_localize(None)
        lignes.append(pd.DataFrame({"code": brut["num_dep"].str.zfill(2),
                                    "jour": bulletin.dt.normalize() + pd.Timedelta(days=1),
                                    "niveau": brut["niveau_j1"].astype(int)}))
    return pd.concat(lignes, ignore_index=True)


def ifm_departement(zone: str, annee: int, centres: pd.DataFrame) -> pd.DataFrame:
    """IFM moyen et maximal des mailles de chaque département, chaque jour."""
    dates, lat, lon, x = lire(zone, annee)
    la, lo = np.meshgrid(lat, lon, indexing="ij")
    cle = pd.DataFrame({"latitude": la.ravel(), "longitude": lo.ravel()}).merge(
        centres[["latitude", "longitude", "code_insee"]], how="left")["code_insee"].to_numpy()
    garder = pd.notna(cle)
    valeurs = x.reshape(len(dates), -1)[:, garder]
    long = pd.DataFrame({"jour": np.repeat(dates, garder.sum()),
                         "code": np.tile(cle[garder], len(dates)),
                         "ifm": valeurs.ravel()})
    return long.groupby(["code", "jour"])["ifm"].agg(moyen="mean", maximal="max").reset_index()


def exactitude(centres: pd.DataFrame) -> None:
    """Exactitude : contrôle de l'IFM avec le niveau officiel de la Météo des forêts."""
    mdf = lire_mdf()
    ifm = pd.concat([ifm_departement("france", 2024, centres), ifm_departement("france", 2025, centres),
                     ifm_departement("region", 2026, centres)])
    paires = mdf.merge(ifm, on=["code", "jour"])
    sans_ifm = mdf.merge(ifm, on=["code", "jour"], how="left", indicator=True)
    sans_ifm = sans_ifm[sans_ifm["_merge"] == "left_only"]

    titre("Exactitude : IFM du département selon le niveau de la Météo des forêts")
    a_comparer = paires[paires["jour"].dt.year < 2026]
    print(f"2024-2025, France : {len(a_comparer)} couples (département, jour) comparés ; "
          f"lignes de la Météo des forêts 2024-2025 sans IFM : "
          f"{(sans_ifm['jour'].dt.year < 2026).sum()} (départements : "
          f"{', '.join(sorted(sans_ifm.loc[sans_ifm['jour'].dt.year < 2026, 'code'].unique()))})\n")
    print("| Niveau | Couples | IFM moyen du département : moyenne | médiane | min | max | IFM maximal : médiane |")
    print("|---|---|---|---|---|---|---|")
    for niveau, groupe in a_comparer.groupby("niveau"):
        print(f"| {niveau} | {len(groupe)} | {groupe['moyen'].mean():.1f} | {groupe['moyen'].median():.1f} "
              f"| {groupe['moyen'].min():.1f} | {groupe['moyen'].max():.1f} | {groupe['maximal'].median():.1f} |")
    for colonne in ("moyen", "maximal"):
        rho = a_comparer[["niveau", colonne]].corr("spearman").iloc[0, 1]
        print(f"\ncorrélation de rang (Spearman) entre le niveau et l'IFM {colonne} : {rho:.2f}")

    titre("Exactitude : part de chaque niveau au-dessus des seuils d'IFM (2024-2025, IFM moyen)")
    print("| Seuil | Niveau 1 | Niveau 2 | Niveau 3 | Niveau 4 |")
    print("|---|---|---|---|---|")
    for seuil in SEUILS:
        parts = a_comparer.groupby("niveau")["moyen"].apply(lambda v: (v >= seuil).mean())
        print(f"| IFM ≥ {seuil} | " + " | ".join(f"{p:.0%}" for p in parts) + " |")

    titre("Exactitude : la date de l'IFM est-elle bien le jour visé ? (décalage d'un jour)")
    for decalage in (-1, 0, 1):
        decale = ifm.assign(jour=ifm["jour"] + pd.Timedelta(days=decalage))
        test = mdf.merge(decale, on=["code", "jour"])
        test = test[test["jour"].dt.year < 2026]
        print(f"IFM du jour {decalage:+d} : corrélation de rang {test[['niveau', 'moyen']].corr('spearman').iloc[0, 1]:.3f}")

    titre("Exactitude : Côte-d'Or, par année et par niveau")
    cote = paires[paires["code"] == COTE_D_OR]
    print("| Année | Niveau | Jours | IFM moyen : moyenne | min | max |")
    print("|---|---|---|---|---|---|")
    for (annee, niveau), groupe in cote.groupby([cote["jour"].dt.year, "niveau"]):
        print(f"| {annee} | {niveau} | {len(groupe)} | {groupe['moyen'].mean():.1f} "
              f"| {groupe['moyen'].min():.1f} | {groupe['moyen'].max():.1f} |")
    jour = cote[cote["jour"] == "2025-07-30"]
    print(f"\n30/07/2025 (exemple de la fiche de la source) : niveau {jour['niveau'].iloc[0]}, "
          f"IFM moyen {jour['moyen'].iloc[0]:.1f}, IFM maximal {jour['maximal'].iloc[0]:.1f}")
    mdf_bfc_2026 = mdf[(mdf["jour"].dt.year == 2026) & mdf["code"].isin(ifm.loc[ifm["jour"].dt.year == 2026, "code"])]
    print(f"2026 : Météo des forêts jusqu'au {mdf['jour'].max():%d/%m/%Y}, IFM jusqu'au "
          f"{ifm['jour'].max():%d/%m/%Y} ; jours de la Météo des forêts 2026 sans IFM (départements de la zone "
          f"région) : {(mdf_bfc_2026['jour'] > ifm['jour'].max()).sum()} lignes")


def actualite(resume: dict) -> None:
    """Actualité : dernier jour de chaque zone, origine et sens de la date, taille des fichiers."""
    titre("Actualité")
    for zone, (debut, fin, jours, trous) in resume.items():
        print(f"zone {zone} : dernier jour {fin:%d/%m/%Y}")
    with ouvrir_netcdf(DOSSIER / "ifm_region_2026.nc") as donnees:
        print(f"origine du fichier (attribut history) : {donnees.attrs['history'][:60]}…")
        print(f"sens de la date (attribut long_name de valid_time) : {donnees['valid_time'].attrs['long_name']}")
    print(f"taille des fichiers : {sum(f.stat().st_size for f in DOSSIER.glob('*.nc')) / 1e6:.1f} Mo")


def volume(centres: pd.DataFrame, departements: gpd.GeoDataFrame) -> None:
    """Nombre de lignes de fait_ifm_jour selon les mailles gardées."""
    titre("Volume prévisible de fait_ifm_jour")
    region = mailles("region", 2024, departements)
    jours_region = sum(len(lire("region", a)[0]) for a in annees("region"))
    jours_france = sum(len(lire("france", a)[0]) for a in annees("france"))
    francaises = centres["code_insee"].notna().sum()
    region_fr = region["code_insee"].notna().sum()
    print(f"mailles de la zone région ({len(region)}) × {jours_region} jours = {len(region) * jours_region} lignes")
    print(f"mailles dont le centre est en France : zone France {francaises}, dont zone région {region_fr}")
    print(f"si on ne garde que les mailles françaises : {region_fr} × {jours_region} (région, 1996-2026) "
          f"+ {francaises - region_fr} × {jours_france} (reste de la France, 2015-2025) = "
          f"{region_fr * jours_region + (francaises - region_fr) * jours_france} lignes")
    gardees = (~centres["vide"]).sum()
    print(f"si on garde toutes les mailles jamais vides : {len(region)} × {jours_region} (région) "
          f"+ {gardees - len(region)} × {jours_france} (reste de la zone France) = "
          f"{len(region) * jours_region + (gardees - len(region)) * jours_france} lignes")


def main() -> None:
    """Lance toutes les mesures, les affiche et, avec --sortie, les écrit dans un fichier."""
    parser = argparse.ArgumentParser(description="Profil qualité de l'IFM de Copernicus EWDS.")
    parser.add_argument("--sortie", help="écrit aussi le résultat dans ce fichier")
    args = parser.parse_args()

    contours = sorted(DOSSIER_ADMIN.glob("departements_*.geojson"))
    if not contours:
        raise SystemExit("Contours des départements absents : lancer d'abord python src/charger_admin_express.py")
    departements = gpd.read_file(contours[-1]).to_crs(4326)

    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        print(f"# Profil Copernicus EWDS (IFM) : mesures\n\nContours : {contours[-1].name}")
        resume = fichiers_un_par_un()
        distribution_region()
        recouvrement()
        centres = rattachement(departements)
        exactitude(centres)
        volume(centres, departements)
        actualite(resume)
    print(tampon.getvalue())
    if args.sortie:
        Path(args.sortie).write_text(tampon.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
