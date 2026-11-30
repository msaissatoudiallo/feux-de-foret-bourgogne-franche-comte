"""Profil qualité d'Admin Express COG de l'IGN (ticket #119).

Lit les fichiers bruts déposés par src/charger_admin_express.py dans
data/raw/admin_express/, sans les modifier, et mesure leur qualité selon les
six dimensions de la spec (partie 7) : complétude (cellule, ligne, période),
exactitude, cohérence, validité, unicité et actualité.

- Deux éditions : la plus récente (communes_AAAA_DD.geojson), pour dim_commune
  (D023), et 2017, pour la table de passage des communes fusionnées
  (passage_commune, D023) ; plus les contours des départements.
- Territoires : France métropolitaine (D022), Bourgogne-Franche-Comté et Côte-d'Or.
- Les fichiers sont lus un département à la fois : on ne garde que les
  attributs et les mesures, jamais toutes les cartes en mémoire (près de 1 Go).
- Le résultat est écrit en tableaux Markdown, repris tel quel dans
  docs/qualite/profil-admin-express.md : chaque chiffre du profil vient de ce script.

Utilisation (environnement activé, depuis la racine du dépôt) :
    python src/qualite/profil_admin_express.py                  # affiche le profil
    python src/qualite/profil_admin_express.py --sortie profil.md
"""

import argparse
import re
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

DOSSIER = Path(__file__).resolve().parent.parent.parent / "data" / "raw" / "admin_express"

DEPARTEMENTS_BFC = ["21", "25", "39", "58", "70", "71", "89", "90"]
COTE_D_OR = "21"
EDITION_FUSIONS = 2017  # première édition d'Admin Express COG (script de chargement)

# Les noms des colonnes changent selon l'édition (fiche Admin Express, script de chargement).
COLONNES = {
    "ancienne": {"commune": "insee_com", "departement": "insee_dep", "nom": "nom_com"},
    "recente": {"commune": "code_insee", "departement": "code_insee_du_departement", "nom": "nom_officiel"},
}

# Lambert 93 : système de coordonnées officiel de la métropole, en mètres. Les
# contours arrivent en degrés (EPSG:4326) : on les projette pour mesurer une surface.
LAMBERT_93 = 2154

# Code INSEE d'une commune : 2 caractères de département (chiffres, ou 2A/2B
# pour la Corse) puis 3 chiffres.
FORMAT_CODE_INSEE = r"(\d{2}|2A|2B)\d{3}"


def style(edition: int) -> str:
    """'ancienne' (2017 à 2020) ou 'recente' (2021 et après), comme le script de chargement."""
    return "ancienne" if edition <= 2020 else "recente"


def nombre_annonce(fichier: Path) -> int | None:
    """Nombre de communes annoncé par l'IGN (numberMatched), lu à la fin du fichier.

    Le service WFS écrit ce nombre après la liste des communes : lire les
    derniers octets évite de relire tout le GeoJSON une deuxième fois.
    """
    with fichier.open("rb") as flux:
        flux.seek(max(0, fichier.stat().st_size - 2000))
        fin = flux.read().decode("utf-8", errors="ignore")
    trouve = re.search(r'"numberMatched"\s*:\s*(\d+)', fin)
    return int(trouve.group(1)) if trouve else None


def editions_presentes() -> list[int]:
    """Éditions trouvées dans les noms des fichiers de communes."""
    return sorted({int(f.name.split("_")[1]) for f in DOSSIER.glob("communes_*_*.geojson")})


def lire_edition(edition: int) -> tuple[pd.DataFrame, dict[str, gpd.GeoDataFrame], list[dict]]:
    """Lit toutes les communes d'une édition, un département à la fois.

    Renvoie les attributs (sans les contours), la surface calculée en hectares,
    la validité des contours, et, pour 2017, un point de chaque commune (pour
    retrouver sa commune de l'édition récente). Renvoie aussi le contrôle de
    lecture de chaque fichier.
    """
    noms = COLONNES[style(edition)]
    morceaux, points, controles = [], {}, []
    for fichier in sorted(DOSSIER.glob(f"communes_{edition}_*.geojson")):
        departement = fichier.stem.split("_")[2]
        carte = gpd.read_file(fichier)
        controles.append({"fichier": fichier.name, "annonce": nombre_annonce(fichier), "lu": len(carte),
                          "crs": str(carte.crs)})
        attributs = pd.DataFrame(carte.drop(columns="geometry"))
        # Les colonnes gardent leur type d'origine ; les codes sont relus en texte
        # pour ne pas perdre un zéro de tête (ex. 01001).
        for colonne in (noms["commune"], noms["departement"]):
            attributs[colonne] = attributs[colonne].astype("string")
        attributs["fichier_departement"] = departement
        attributs["contour_vide"] = carte.geometry.is_empty | carte.geometry.isna()
        attributs["contour_invalide"] = ~carte.geometry.is_valid
        attributs["surface_calculee_ha"] = carte.to_crs(LAMBERT_93).area / 10_000
        morceaux.append(attributs)
        if edition == EDITION_FUSIONS:
            # representative_point() tombe toujours dans le contour, contrairement au centre.
            points[departement] = gpd.GeoDataFrame(
                {"code": attributs[noms["commune"]].to_numpy()},
                geometry=carte.geometry.representative_point(), crs=carte.crs)
    if not morceaux:
        sys.exit(f"Aucun fichier communes_{edition}_*.geojson dans {DOSSIER} : lancer d'abord python src/charger_admin_express.py")
    return pd.concat(morceaux, ignore_index=True), points, controles


def part(nombre: int, total: int) -> str:
    """Écrit « nombre (pourcentage) », à la française (même fonction que le profil de la BDIFF)."""
    if total == 0:
        return "0"
    return f"{nombre} ({100 * nombre / total:.1f} %)".replace(".", ",")


def tableau_markdown(lignes: list[list], entetes: list[str]) -> str:
    """Construit un tableau Markdown (même fonction que le profil de la BDIFF)."""
    texte = "| " + " | ".join(entetes) + " |\n|" + "---|" * len(entetes) + "\n"
    for ligne in lignes:
        texte += "| " + " | ".join(str(valeur) for valeur in ligne) + " |\n"
    return texte


def nombre(valeur: float, decimales: int = 3) -> str:
    """Écrit un nombre avec une virgule décimale."""
    return f"{valeur:.{decimales}f}".replace(".", ",")


def territoires(communes: pd.DataFrame, edition: int) -> dict[str, pd.DataFrame]:
    """Les communes de la métropole, de la région et de la Côte-d'Or."""
    dep = communes[COLONNES[style(edition)]["departement"]]
    return {
        "France métropolitaine": communes,
        "Bourgogne-Franche-Comté": communes[dep.isin(DEPARTEMENTS_BFC)],
        "Côte-d'Or": communes[dep == COTE_D_OR],
    }


COLONNES_DE_TRAVAIL = {"fichier_departement", "contour_vide", "contour_invalide", "surface_calculee_ha"}


def volume(editions: dict, controles: list[dict], departements: gpd.GeoDataFrame) -> str:
    """Communes par édition et par territoire, contrôle de lecture et système de coordonnées."""
    lignes = []
    for edition, communes in editions.items():
        ligne = [edition, communes["fichier_departement"].nunique()]
        ligne += [len(t) for t in territoires(communes, edition).values()]
        lignes.append(ligne)
    texte = tableau_markdown(lignes, ["Édition", "Fichiers (départements)", "Communes : métropole", "région", "Côte-d'Or"])
    ecarts = [c["fichier"] for c in controles if c["annonce"] != c["lu"]]
    texte += ("\nContrôle de lecture : écart pour " + ", ".join(ecarts) + ".\n") if ecarts else (
        f"\nContrôle de lecture : pour les {len(controles)} fichiers de communes, le nombre de communes lues est égal au nombre annoncé par l'IGN.\n")
    systemes = sorted({c["crs"] for c in controles} | {str(departements.crs)})
    texte += f"\nSystème de coordonnées de tous les fichiers : {', '.join(systemes)}.\n"
    texte += f"\nContours des départements : {len(departements)} départements.\n"
    for edition, communes in editions.items():
        colonnes = [c for c in communes.columns if c not in COLONNES_DE_TRAVAIL]
        texte += f"\nColonnes de l'édition {edition} ({len(colonnes)}) : " + ", ".join(f"`{c}`" for c in colonnes) + ".\n"
    return texte


def completude_cellule(editions: dict) -> str:
    """Part de cellules vides par colonne et par édition, en France métropolitaine."""
    texte = ""
    for edition, communes in editions.items():
        lignes = []
        for colonne in [c for c in communes.columns if c not in COLONNES_DE_TRAVAIL]:
            valeurs = communes[colonne]
            vides = valeurs.isna() | (valeurs.astype("string").str.strip() == "")
            lignes.append([f"`{colonne}`", part(int(vides.sum()), len(communes))])
        texte += tableau_markdown(lignes, [f"Colonne (édition {edition}, métropole)", "Cellules vides"]) + "\n"
    return texte


def completude_ligne(editions: dict) -> str:
    """Communes inutilisables : sans code INSEE, sans contour, ou (édition récente) sans population."""
    lignes = []
    for edition, communes in editions.items():
        noms = COLONNES[style(edition)]
        sans_code = communes[noms["commune"]].isna() | (communes[noms["commune"]].str.strip() == "")
        ligne = [edition, part(int(sans_code.sum()), len(communes)), part(int(communes["contour_vide"].sum()), len(communes))]
        if "population" in communes:
            ligne.append(part(int(communes["population"].isna().sum()), len(communes)))
        else:
            ligne.append("colonne absente de l'édition")
        lignes.append(ligne)
    return tableau_markdown(lignes, ["Édition (métropole)", "Sans code INSEE", "Sans contour", "Sans population"])


def completude_periode(editions: dict, recente: int) -> str:
    """Éditions disponibles, départements présents dans chacune, et année de la population."""
    attendus = set(editions[recente]["fichier_departement"])
    lignes = [[e, len(set(c["fichier_departement"])), ", ".join(sorted(attendus - set(c["fichier_departement"]))) or "aucun"]
              for e, c in editions.items()]
    texte = tableau_markdown(lignes, ["Édition", "Départements", "Départements manquants"])
    if "date_du_recensement" in editions[recente]:
        lignes = []
        for nom, t in territoires(editions[recente], recente).items():
            dates = pd.to_datetime(t["date_du_recensement"].astype("string").str[:10], errors="coerce").dt.year
            lignes.append([nom] + [", ".join(f"{int(a)} : {n}" for a, n in dates.value_counts().sort_index().items())])
        texte += "\n" + tableau_markdown(lignes, [f"Année de recensement de la population (édition {recente})", "Communes"])
    return texte


def exactitude(editions: dict, recente: int) -> str:
    """Superficie cadastrale comparée à la surface du contour, et populations extrêmes."""
    communes = editions[recente]
    texte = ""
    if "superficie_cadastrale" in communes:
        rapport = pd.to_numeric(communes["superficie_cadastrale"], errors="coerce") / communes["surface_calculee_ha"]
        lignes = [[nom, nombre(r.median()), nombre(r.quantile(0.01)), nombre(r.quantile(0.99)),
                   part(int(((r < 0.9) | (r > 1.1)).sum()), int(r.notna().sum()))]
                  for nom, r in [(n, rapport.loc[t.index]) for n, t in territoires(communes, recente).items()]]
        texte += tableau_markdown(lignes, [
            "Superficie cadastrale / surface du contour en hectares", "Médiane", "1 % le plus bas",
            "1 % le plus haut", "Écart de plus de 10 %",
        ])
    if "population" in communes:
        population = pd.to_numeric(communes["population"], errors="coerce")
        nom = COLONNES["recente"]["nom"]
        lignes = []
        for libelle, index in [("plus peuplée", population.idxmax()), ("moins peuplée", population.idxmin())]:
            lignes.append([libelle, communes.loc[index, nom], communes.loc[index, "code_insee"], int(population[index])])
        texte += "\n" + tableau_markdown(lignes, [f"Commune (édition {recente}, métropole)", "Nom", "Code INSEE", "Population"])
        sans_habitant = communes[population == 0]
        texte += f"\nCommunes à 0 habitant ({len(sans_habitant)}) : " + ", ".join(
            f"{n} ({c})" for n, c in zip(sans_habitant[nom], sans_habitant["code_insee"])) + ".\n"
    return texte


def passage(editions: dict, recente: int, points: dict, departements: gpd.GeoDataFrame) -> dict:
    """Compare 2017 et l'édition récente : codes disparus, apparus, et commune récente de chaque code disparu.

    Un code disparu est rattaché à la commune récente qui contient son point
    (representative_point) : c'est ce que fera la table passage_commune (D023).
    On cherche d'abord dans le même département ; un point qui n'y trouve pas
    de commune est cherché dans le département dont le contour le contient
    (fusion entre deux départements).
    """
    ancien = set(editions[EDITION_FUSIONS][COLONNES["ancienne"]["commune"]])
    nouveau_communes = editions[recente]
    nouveau = set(nouveau_communes[COLONNES["recente"]["commune"]])
    disparus, apparus = sorted(ancien - nouveau), sorted(nouveau - ancien)
    rattaches = {}
    for departement, pts in points.items():
        pts = pts[pts["code"].isin(disparus)]
        fichier = DOSSIER / f"communes_{recente}_{departement}.geojson"
        if pts.empty or not fichier.exists():
            continue
        contours = gpd.read_file(fichier)[[COLONNES["recente"]["commune"], "geometry"]]
        jointure = gpd.sjoin(pts, contours, predicate="within", how="left")
        for code, groupe in jointure.groupby("code"):
            rattaches[code] = groupe[COLONNES["recente"]["commune"]].dropna().unique().tolist()
    # Deuxième recherche, pour les points restés sans commune : le contour des
    # départements dit dans quel département chercher.
    autre_departement = {}
    restants = [c for c in disparus if not rattaches.get(c)]
    tous_points = pd.concat(points.values(), ignore_index=True) if points else None
    for code in restants:
        point = tous_points[tous_points["code"] == code]
        dans = gpd.sjoin(point, departements[["code_insee", "geometry"]], predicate="within", how="inner")
        for departement in dans["code_insee"].astype("string").unique():
            fichier = DOSSIER / f"communes_{recente}_{departement}.geojson"
            contours = gpd.read_file(fichier)[[COLONNES["recente"]["commune"], "geometry"]]
            trouve = gpd.sjoin(point, contours, predicate="within", how="inner")
            if not trouve.empty:
                rattaches[code] = trouve[COLONNES["recente"]["commune"]].unique().tolist()
                autre_departement[code] = departement
    return {"disparus": disparus, "apparus": apparus, "rattaches": rattaches, "autre_departement": autre_departement}


def coherence(editions: dict, recente: int, departements: gpd.GeoDataFrame, fusions: dict) -> str:
    """Code INSEE et département, communes et départements, et passage entre 2017 et l'édition récente."""
    lignes = []
    for edition, communes in editions.items():
        noms = COLONNES[style(edition)]
        code, dep = communes[noms["commune"]], communes[noms["departement"]]
        lignes.append([f"Édition {edition} : code INSEE qui ne commence pas par son département",
                       int((~pd.Series([c.startswith(d) for c, d in zip(code, dep)], dtype=bool)).sum())])
        lignes.append([f"Édition {edition} : commune rangée dans le fichier d'un autre département",
                       int((dep != communes["fichier_departement"]).sum())])
    codes_departements = set(departements["code_insee"].astype("string"))
    lignes.append([f"Départements des communes {recente} absents des contours des départements",
                   len(set(editions[recente][COLONNES['recente']['departement']]) - codes_departements)])
    disparus, rattaches, ailleurs = fusions["disparus"], fusions["rattaches"], fusions["autre_departement"]
    un_seul = sum(1 for c in disparus if len(rattaches.get(c, [])) == 1 and c not in ailleurs)
    aucun = [c for c in disparus if not rattaches.get(c)]
    lignes.append([f"Codes de 2017 disparus en {recente}", len(disparus)])
    lignes.append([f"dont rattachés à une seule commune de {recente} du même département (point dans le contour)", un_seul])
    lignes.append([f"dont rattachés à une commune d'un autre département", len(ailleurs)])
    lignes.append(["dont sans commune trouvée", len(aucun)])
    lignes.append([f"Codes apparus en {recente} (absents de 2017)", len(fusions["apparus"])])
    texte = tableau_markdown(lignes, ["Contrôle (métropole)", "Résultat"])
    if ailleurs:
        texte += "\nCodes disparus rattachés à un autre département : " + ", ".join(
            f"{c} → {', '.join(rattaches[c])}" for c in sorted(ailleurs)) + ".\n"
    if aucun:
        texte += "\nCodes disparus sans commune trouvée : " + ", ".join(aucun) + ".\n"
    texte += "\nCodes apparus : " + ", ".join(fusions["apparus"]) + ".\n"
    # Détail de la Côte-d'Or : chaque code disparu et la commune récente qui le contient.
    co = [c for c in disparus if c.startswith(COTE_D_OR)]
    detail = ", ".join(f"{c} → {', '.join(rattaches.get(c, [])) or 'aucune commune'}" for c in co)
    texte += f"\nCodes disparus en Côte-d'Or ({len(co)}) : {detail or 'aucun'}.\n"
    return texte


def validite(editions: dict, recente: int) -> str:
    """Formats des codes et des valeurs, et validité des contours."""
    lignes = []
    for edition, communes in editions.items():
        code = communes[COLONNES[style(edition)]["commune"]].fillna("")
        lignes.append([f"Édition {edition} : code INSEE hors du format (2 caractères de département + 3 chiffres)",
                       int((~code.str.fullmatch(FORMAT_CODE_INSEE)).sum())])
        lignes.append([f"Édition {edition} : contour invalide (géométrie qui se recoupe)", int(communes["contour_invalide"].sum())])
    if "population" in editions[recente]:
        population = pd.to_numeric(editions[recente]["population"], errors="coerce")
        lignes.append([f"Édition {recente} : population négative ou non entière",
                       int(((population < 0) | (population % 1 != 0)).sum())])
    return tableau_markdown(lignes, ["Contrôle (métropole)", "Communes concernées"])


def unicite(editions: dict) -> str:
    """Codes INSEE et identifiants en double dans chaque édition."""
    lignes = []
    for edition, communes in editions.items():
        noms = COLONNES[style(edition)]
        identifiant = "cleabs" if "cleabs" in communes else "id"
        lignes.append([f"Édition {edition} : code INSEE en double", int(communes[noms["commune"]].duplicated().sum())])
        lignes.append([f"Édition {edition} : identifiant IGN (`{identifiant}`) en double", int(communes[identifiant].duplicated().sum())])
    return tableau_markdown(lignes, ["Contrôle (métropole)", "Doublons"])


def actualite(editions: dict, recente: int) -> str:
    """Édition utilisée et date de téléchargement des fichiers."""
    dates = sorted({pd.Timestamp(f.stat().st_mtime, unit="s").strftime("%Y-%m-%d") for f in DOSSIER.glob("*.geojson")})
    return (f"Éditions présentes : {', '.join(map(str, editions))}. Édition la plus récente : {recente} "
            f"(la plus récente du service WFS de l'IGN au téléchargement). Fichiers téléchargés le {', '.join(dates)}.\n")


def main() -> None:
    """Calcule le profil et l'écrit à l'écran ou dans un fichier Markdown."""
    parser = argparse.ArgumentParser(description="Profil qualité d'Admin Express (ticket #119).")
    parser.add_argument("--sortie", type=Path, help="fichier Markdown où écrire le profil (défaut : écran)")
    args = parser.parse_args()

    presentes = editions_presentes()
    recente = max(presentes)
    editions, controles, points = {}, [], {}
    for edition in sorted(presentes, reverse=True):
        communes, pts, controle = lire_edition(edition)
        editions[edition] = communes
        controles += controle
        points.update(pts)
    departements = gpd.read_file(next(DOSSIER.glob(f"departements_{recente}.geojson")))
    fusions = passage(editions, recente, points, departements)

    # Chaque section est une fonction sans argument (lambda) : les fichiers ne
    # sont lus qu'une fois, puis chaque section reçoit ce dont elle a besoin.
    sections = [
        ("Volume", lambda: volume(editions, controles, departements)),
        ("Complétude : cellule", lambda: completude_cellule(editions)),
        ("Complétude : ligne", lambda: completude_ligne(editions)),
        ("Complétude : période", lambda: completude_periode(editions, recente)),
        ("Exactitude", lambda: exactitude(editions, recente)),
        ("Cohérence", lambda: coherence(editions, recente, departements, fusions)),
        ("Validité", lambda: validite(editions, recente)),
        ("Unicité", lambda: unicite(editions)),
        ("Actualité", lambda: actualite(editions, recente)),
    ]
    texte = "".join(f"### {titre}\n\n{fonction()}\n" for titre, fonction in sections)

    if args.sortie:
        args.sortie.write_text(texte, encoding="utf-8")
        print(f"Profil écrit dans {args.sortie}")
    else:
        # La console Windows n'affiche pas l'UTF-8 par défaut : on le force.
        sys.stdout.reconfigure(encoding="utf-8")
        print(texte)


if __name__ == "__main__":
    main()
