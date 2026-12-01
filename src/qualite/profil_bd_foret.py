"""Profil qualité de la BD Forêt V2 (ticket #120).

Lit l'archive brute de la Côte-d'Or déposée par src/charger_bd_foret.py dans
data/raw/bd_foret/, sans la modifier (elle est décompressée dans un dossier
temporaire), et mesure sa qualité selon les six dimensions de la spec
(partie 7) : complétude (cellule, ligne, couverture du territoire),
exactitude, cohérence, validité, unicité et actualité.

- Exactitude : les surfaces calculées sont comparées à la synthèse publiée
  par l'IGN dans l'archive (BDF_2_Synthese_21.pdf, recopiée dans SYNTHESE_IGN).
- Couverture : si le contour des départements d'Admin Express est présent
  (data/raw/admin_express/departements_AAAA.geojson, script
  src/charger_admin_express.py), les zones sont comparées au contour de la
  Côte-d'Or. Sinon, cette partie est sautée.
- Le résultat est écrit en tableaux Markdown, repris tels quels dans
  docs/qualite/profil-bd-foret.md.

Utilisation (environnement activé, depuis la racine du dépôt) :
    python src/qualite/profil_bd_foret.py                  # affiche le profil
    python src/qualite/profil_bd_foret.py --sortie profil.md
"""

import argparse
import io
import re
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

import geopandas as gpd
import pandas as pd
import py7zr
import shapely

RACINE = Path(__file__).resolve().parents[2]
DOSSIER = RACINE / "data" / "raw" / "bd_foret"
ADMIN_EXPRESS = RACINE / "data" / "raw" / "admin_express"
DEPARTEMENT = "21"
CARTE = "FORMATION_VEGETALE"
LAMBERT_93 = "EPSG:2154"
SURFACE_MINIMALE_HA = 0.5  # « plage cartographiée supérieure ou égale à 50 ares » (synthèse de l'IGN)

# Synthèse de l'IGN pour la Côte-d'Or (BDF_2_Synthese_21.pdf, page 2), en hectares.
# Le libellé de l'IGN est donné entre parenthèses quand il diffère de TFV.
SYNTHESE_IGN = {
    "FF0": ("Jeune peuplement ou coupe rase ou incident", 6195),
    "FF1-00": ("Feuillus purs en îlots", 5451),
    "FF1G01-01": ("Chênes décidus purs", 63111),
    "FF1-09-09": ("Hêtre pur", 21830),
    "FF1-14-14": ("Robinier pur", 1046),
    "FF1-49-49": ("Autre feuillu pur", 1028),
    "FF1-00-00": ("Mélange de feuillus", 184488),
    "FP": ("Peupleraie", 2685),
    "FF2-00": ("Conifères purs en îlots", 196),
    "FF2-52-52": ("Pin sylvestre pur", 4729),
    "FF2G53-53": ("Pin laricio ou pin noir pur", 5315),
    "FF2-80-80": ("Mélange de pins purs", 1591),
    "FF2G61-61": ("Sapin ou épicéa", 2941),
    "FF2-63-63": ("Mélèze pur", 487),
    "FF2-64-64": ("Douglas pur", 6803),
    "FF2-91-91": ("Autre conifère pur", 131),
    "FF2-90-90": ("Mélange d'autres conifères", 1337),
    "FF2-00-00": ("Mélange de conifères", 1265),
    "FF31": ("Mélange de feuillus prépondérants et conifères", 17736),
    "FF32": ("Mélange de conifères prépondérants et feuillus", 13113),
    "FO0": ("Forêt ouverte avec coupe rase ou incident", 9),
    "FO1": ("Forêt ouverte de feuillus purs", 2706),
    "FO2": ("Forêt ouverte de conifères purs", 141),
    "FO3": ("Forêt ouverte à mélange de feuillus et conifères", 906),
    "LA4": ("Lande ligneuse", 1079),
    "LA6": ("Formation herbacée", 404),
}
SYNTHESE_IGN_SURFACE_CARTOGRAPHIEE = 346721
SYNTHESE_IGN_SURFACE_DEPARTEMENT = 878755

# Caractères anormaux repérés dans les libellés.
CARACTERES = {"\x92": "U+0092 (apostrophe mal codée)", "\xa0": "espace insécable", "�": "caractère illisible"}


def nombre(x: float, decimales: int = 0) -> str:
    """Nombre à la française : espace pour les milliers, virgule décimale."""
    texte = f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")
    return texte


def pourcent(part: float, total: float) -> str:
    """Part en pourcentage, à la française, avec un chiffre après la virgule."""
    return f"{nombre(100 * part / total, 1)} %" if total else "-"


def tableau(entetes: list[str], lignes: list[list]) -> None:
    """Affiche un tableau Markdown, suivi d'une ligne vide."""
    print("| " + " | ".join(entetes) + " |")
    print("|" + "---|" * len(entetes))
    for ligne in lignes:
        print("| " + " | ".join(str(v) for v in ligne) + " |")
    print()


def lire_carte() -> tuple[gpd.GeoDataFrame, str, str]:
    """Décompresse l'archive dans un dossier temporaire et lit la carte, sans rien modifier."""
    archives = sorted(DOSSIER.glob(f"BDFORET_2-0__SHP_LAMB93_D{DEPARTEMENT.zfill(3)}_*.7z"))
    if not archives:
        raise SystemExit(f"Aucune archive dans {DOSSIER} : lancer d'abord python src/charger_bd_foret.py")
    archive = archives[-1]
    with tempfile.TemporaryDirectory() as dossier:
        with py7zr.SevenZipFile(archive) as z:
            z.extractall(dossier)
        shp = next(Path(dossier).rglob(f"{CARTE}.shp"))
        encodage = shp.with_suffix(".cpg").read_text().strip()
        carte = gpd.read_file(shp)  # encodage lu dans le fichier .cpg
        metadonnees = next(Path(dossier).rglob("IGNF_*.xml")).read_text(encoding="utf-8")
    print(f"Archive : `{archive.name}` ; encodage annoncé par le fichier `.cpg` : `{encodage}`.\n")
    return carte, metadonnees, archive.name


def contour_departement() -> gpd.GeoSeries | None:
    """Contour de la Côte-d'Or d'Admin Express, en Lambert 93 ; None si le fichier n'est pas téléchargé."""
    fichiers = sorted(ADMIN_EXPRESS.glob("departements_*.geojson"))
    if not fichiers:
        return None
    departements = gpd.read_file(fichiers[-1]).to_crs(LAMBERT_93)
    colonne = "code_insee" if "code_insee" in departements.columns else "insee_dep"
    contour = departements.loc[departements[colonne] == DEPARTEMENT, "geometry"]
    print(f"Contour de la Côte-d'Or : `{fichiers[-1].name}` (Admin Express), projeté en Lambert 93.\n")
    return contour


def profiler() -> None:
    """Mesure les six dimensions de qualité et affiche le résultat en Markdown."""
    carte, metadonnees, _ = lire_carte()
    surface = carte.geometry.area / 10_000  # hectares (Lambert 93 : mètres)
    attributs = [c for c in carte.columns if c != "geometry"]

    print("### Volume\n")
    tableau(["Mesure", "Valeur"], [
        ["Zones (lignes)", nombre(len(carte))],
        ["Colonnes", ", ".join(f"`{c}`" for c in attributs) + " et le contour"],
        ["Système de coordonnées", f"{carte.crs.to_string()}"],
        ["Type des contours", ", ".join(f"{k} : {nombre(v)}" for k, v in carte.geom_type.value_counts().items())],
        ["Surface totale", f"{nombre(surface.sum())} ha"],
    ])

    print("### Complétude : cellule\n")
    lignes = []
    for c in attributs:
        vides = int(carte[c].isna().sum() + (carte[c].astype(str).str.strip() == "").sum())
        lignes.append([f"`{c}`", nombre(vides)])
    lignes.append(["contour", nombre(int(carte.geometry.isna().sum() + carte.geometry.is_empty.sum()))])
    tableau(["Colonne", "Cellules vides"], lignes)

    nr = carte["ESSENCE"] == "NR"
    nc = carte["ESSENCE"] == "NC"
    sans_arbre = carte["CODE_TFV"].isin(["FF0", "FO0"])
    lande = carte["CODE_TFV"].str.startswith("LA")
    tableau(["Valeur de `ESSENCE`", "Zones", "Surface", "Types de forêt (`CODE_TFV`) de ces zones"], [
        ["`NR`", nombre(nr.sum()), f"{nombre(surface[nr].sum())} ha",
         ", ".join(sorted(carte.loc[nr, "CODE_TFV"].unique()))],
        ["`NC`", nombre(nc.sum()), f"{nombre(surface[nc].sum())} ha",
         ", ".join(sorted(carte.loc[nc, "CODE_TFV"].unique()))],
    ])
    print(f"Zones sans arbre (`FF0`, `FO0`) : {nombre(sans_arbre.sum())} ; "
          f"zones de lande ou d'herbe (`LA4`, `LA6`) : {nombre(lande.sum())}.\n")

    print("### Complétude : couverture du territoire\n")
    contour = contour_departement()
    dedans = None
    if contour is None:
        print("Contour des départements absent : partie sautée (lancer src/charger_admin_express.py).\n")
    else:
        dep = contour.union_all()
        interieur = dep.buffer(-1)  # le département moins une bande de 1 m le long de sa limite
        shapely.prepare(dep)
        shapely.prepare(interieur)
        # Calcul rapide : seules les zones qui ne sont pas entièrement dans le département sont découpées.
        entiere = carte.geometry.within(dep)
        dedans = surface.copy()
        dedans[~entiere] = carte.geometry[~entiere].intersection(dep).area / 10_000
        hors = surface - dedans
        touche_bord = ~carte.geometry.within(interieur)
        surface_dep = dep.area / 10_000
        tableau(["Mesure", "Valeur"], [
            ["Surface de la Côte-d'Or (contour Admin Express)", f"{nombre(surface_dep)} ha"],
            ["Surface de la Côte-d'Or (synthèse de l'IGN)", f"{nombre(SYNTHESE_IGN_SURFACE_DEPARTEMENT)} ha"],
            ["Surface des zones dans le contour", f"{nombre(dedans.sum())} ha ({pourcent(dedans.sum(), surface.sum())})"],
            ["Surface des zones hors du contour", f"{nombre(hors.sum())} ha"],
            ["Zones entièrement hors du contour", nombre(int((dedans < 0.0001).sum()))],
            ["Zones qui touchent la limite du département (à moins de 1 m)", nombre(int(touche_bord.sum()))],
        ])

    print("### Exactitude : surfaces comparées à la synthèse de l'IGN\n")
    par_code = surface.groupby(carte["CODE_TFV"]).sum()
    lignes = []
    proches = 0  # types dont la surface est à moins de 1 ha de la synthèse
    for code, (libelle, attendu) in SYNTHESE_IGN.items():
        mesure = par_code.get(code, 0.0)
        proches += abs(mesure - attendu) < 1
        lignes.append([f"`{code}`", libelle, nombre(attendu), nombre(mesure), nombre(mesure - attendu),
                       pourcent(mesure - attendu, attendu)])
    absents = sorted(set(par_code.index) - set(SYNTHESE_IGN))
    total = surface.sum()
    lignes.append(["**Total**", "Surface cartographiée", nombre(SYNTHESE_IGN_SURFACE_CARTOGRAPHIEE), nombre(total),
                   nombre(total - SYNTHESE_IGN_SURFACE_CARTOGRAPHIEE),
                   pourcent(total - SYNTHESE_IGN_SURFACE_CARTOGRAPHIEE, SYNTHESE_IGN_SURFACE_CARTOGRAPHIEE)])
    tableau(["Code", "Type (libellé de l'IGN)", "Synthèse IGN (ha)", "Calculé (ha)", "Écart (ha)", "Écart"], lignes)
    print(f"Types dont la surface est égale à la synthèse à moins de 1 ha près : {proches} sur {len(SYNTHESE_IGN)}.\n")
    print(f"Codes du fichier absents de la synthèse : {', '.join(absents) if absents else 'aucun'}.\n")

    print("### Cohérence\n")
    lignes = []
    for c in ["TFV", "TFV_G11", "ESSENCE"]:
        plusieurs = (carte.groupby("CODE_TFV")[c].nunique() > 1).sum()
        lignes.append([f"`CODE_TFV` avec plusieurs valeurs de `{c}`", nombre(plusieurs)])
    lignes.append(["Zones `NR` qui ne sont pas des zones sans arbre (`FF0`, `FO0`)", nombre(int((nr & ~sans_arbre).sum()))])
    lignes.append(["Zones sans arbre qui ne sont pas `NR`", nombre(int((sans_arbre & ~nr).sum()))])
    lignes.append(["Zones `NC` qui ne sont pas des landes ou de l'herbe (`LA4`, `LA6`)", nombre(int((nc & ~lande).sum()))])
    lignes.append(["Landes ou herbe qui ne sont pas `NC`", nombre(int((lande & ~nc).sum()))])
    paires = gpd.sjoin(carte[["ID", "geometry"]], carte[["ID", "geometry"]], predicate="intersects")
    paires = paires[paires["ID_left"] < paires["ID_right"]]
    autres = carte.set_index("ID").geometry
    commun = pd.Series(shapely.area(shapely.intersection(
        paires.geometry.values, autres.loc[paires["ID_right"]].values)))
    chevauchent = commun > 1  # plus de 1 m² en commun (les zones voisines ne partagent qu'un bord)
    lignes.append(["Paires de zones qui se chevauchent (plus de 1 m² en commun)", nombre(int(chevauchent.sum()))])
    lignes.append(["Surface en double à cause des chevauchements", f"{nombre(commun[chevauchent].sum() / 10_000, 2)} ha"])
    tableau(["Contrôle", "Résultat"], lignes)

    print("Correspondance des types (une ligne par `TFV_G11`) :\n")
    groupes = carte.assign(surface=surface).groupby("TFV_G11").agg(
        zones=("ID", "size"), surface=("surface", "sum"), codes=("CODE_TFV", lambda s: ", ".join(sorted(s.unique()))))
    groupes = groupes.sort_values("surface", ascending=False)
    tableau(["`TFV_G11`", "Codes `CODE_TFV`", "Zones", "Surface (ha)"],
            [[f"`{g}`", r.codes, nombre(r.zones), nombre(r.surface)] for g, r in groupes.iterrows()])

    print("### Validité\n")
    invalides = ~carte.geometry.is_valid
    reparees = carte.geometry[invalides].make_valid()
    petites = surface < SURFACE_MINIMALE_HA
    format_id = carte["ID"].str.fullmatch(r"FORESTIE\d{16}")
    lignes = [
        ["Système de coordonnées différent de Lambert 93 (EPSG:2154)", "non" if carte.crs == LAMBERT_93 else "oui"],
        ["Contours invalides (qui se recoupent)", nombre(int(invalides.sum()))],
        ["Surface de ces contours avant / après réparation (`make_valid`)",
         f"{nombre(surface[invalides].sum(), 1)} ha / {nombre(reparees.area.sum() / 10_000, 1)} ha"],
        [f"Zones de moins de {nombre(SURFACE_MINIMALE_HA, 1)} ha (seuil de l'IGN)",
         f"{nombre(int(petites.sum()))} ({nombre(surface[petites].sum(), 1)} ha)"],
        ["Plus petite zone", f"{nombre(surface.min(), 2)} ha"],
        ["Identifiant `ID` hors du format `FORESTIE` + 16 chiffres", nombre(int((~format_id).sum()))],
    ]
    if contour is not None:
        lignes.append([f"dont zones de moins de {nombre(SURFACE_MINIMALE_HA, 1)} ha qui touchent la limite du département",
                       nombre(int((petites & touche_bord).sum()))])
    tableau(["Contrôle", "Résultat"], lignes)

    lignes = []
    for c in ["TFV", "TFV_G11", "ESSENCE", "CODE_TFV"]:
        for caractere, nom in CARACTERES.items():
            touche = carte[c].str.contains(caractere, regex=False)
            if touche.any():
                exemples = sorted(carte.loc[touche, c].unique())
                lignes.append([f"`{c}`", nom, nombre(int(touche.sum())),
                               " ; ".join(repr(e).strip("'\"") for e in exemples)])
        espaces = carte[c] != carte[c].str.strip()
        if espaces.any():
            lignes.append([f"`{c}`", "espace en début ou en fin", nombre(int(espaces.sum())), ""])
    tableau(["Colonne", "Caractère anormal", "Zones", "Libellés concernés"],
            lignes or [["-", "aucun", "0", ""]])

    print("### Unicité\n")
    tableau(["Contrôle", "Doublons"], [
        ["`ID` en double", nombre(int(carte["ID"].duplicated().sum()))],
        ["Contour identique en double", nombre(int(carte.geometry.to_wkb().duplicated().sum()))],
    ])

    print("### Actualité\n")
    photos = re.findall(r"PVA_(\d{4})", metadonnees)
    # Chaque date est lue avec le libellé que l'IGN lui donne dans les métadonnées.
    periode = re.search(r"<gco:CharacterString>([^<]*)</gco:CharacterString>\s*</gmd:description>\s*"
                        r"<gmd:temporalElement>.*?<gml:beginPosition>([^<]+)</gml:beginPosition>\s*"
                        r"<gml:endPosition>([^<]+)", metadonnees, re.S)
    edition = re.search(r"<gmd:editionDate>\s*<gco:Date>([^<]+)", metadonnees)
    traitement = re.search(r"<gmd:title>\s*<gco:CharacterString>([^<]*traitement du ([^<]+))</gco:CharacterString>",
                           metadonnees)

    def valeur(trouve: re.Match | None, groupe: int = 1) -> str:
        return trouve.group(groupe) if trouve else "-"

    tableau(["Information des métadonnées de l'IGN", "Libellé dans les métadonnées", "Valeur"], [
        ["Année des prises de vues aériennes", "`PVA_…` (généalogie)", ", ".join(sorted(set(photos))) or "-"],
        ["Début et fin de la cartographie du département", valeur(periode),
         f"{valeur(periode, 2)} → {valeur(periode, 3)}"],
        ["Date de l'édition (diffusion)", "`editionDate`", valeur(edition)],
        ["Date du traitement de la livraison téléchargée", valeur(traitement), valeur(traitement, 2)],
    ])

    print("### Définition de la forêt pour les indicateurs (H1, G10)\n")
    g11 = carte["TFV_G11"]
    fermee_ouverte = g11.str.startswith("Forêt fermée") | g11.str.startswith("Forêt ouverte")
    peupleraie = g11 == "Peupleraie"
    exclus = ~fermee_ouverte & ~peupleraie

    def dans_le_contour(masque: pd.Series) -> str:
        return nombre(dedans[masque].sum()) if dedans is not None else "-"

    def part(masque: pd.Series) -> str:
        return pourcent(dedans[masque].sum(), surface_dep) if dedans is not None else "-"

    tableau(["Définition", "Libellés `TFV_G11` gardés", "Surface, tout le fichier (ha)",
             "Surface dans le contour de la Côte-d'Or (ha)", "Part de la Côte-d'Or"], [
        ["Forêts fermées et ouvertes (fiches H1 et G10)",
         ", ".join(f"`{x}`" for x in sorted(g11[fermee_ouverte].unique())),
         nombre(surface[fermee_ouverte].sum()), dans_le_contour(fermee_ouverte), part(fermee_ouverte)],
        ["Idem + peupleraies", "les mêmes + `Peupleraie`", nombre(surface[fermee_ouverte | peupleraie].sum()),
         dans_le_contour(fermee_ouverte | peupleraie), part(fermee_ouverte | peupleraie)],
        ["Exclus dans les deux cas", ", ".join(f"`{x}`" for x in sorted(g11[exclus].unique())),
         nombre(surface[exclus].sum()), dans_le_contour(exclus), ""],
    ])


def main() -> None:
    """Lance le profil ; avec --sortie, l'écrit dans un fichier au lieu de l'afficher."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sortie", type=Path, help="fichier Markdown où écrire le profil")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.sortie:
        tampon = io.StringIO()
        with redirect_stdout(tampon):
            profiler()
        args.sortie.write_text(tampon.getvalue(), encoding="utf-8")
        print(f"Profil écrit dans {args.sortie}")
    else:
        profiler()


if __name__ == "__main__":
    main()
