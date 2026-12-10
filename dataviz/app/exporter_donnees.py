"""Exporte les données de l'application SDIS 21 en petits fichiers (dossier donnees/).

Pourquoi : l'application ne lit plus l'entrepôt DuckDB. Elle reste utilisable quand
l'entrepôt est en cours de reconstruction (il est alors verrouillé), et elle peut être mise
en ligne sans lui (entrepot.duckdb n'est jamais commité). Les fichiers sont des agrégats :
environ 1 Mo en tout, contre 373 Mo pour l'entrepôt.

Les chiffres sont calculés par les fonctions de la maquette (maquette_sdis21.py), sans
réécriture : l'application affiche exactement les mêmes valeurs qu'avant.

À relancer après chaque reconstruction de l'entrepôt, depuis dataviz/app :
    ..\\..\\.venv\\Scripts\\python exporter_donnees.py
"""

import csv
from pathlib import Path

import duckdb
import geopandas as gpd

import maquette_sdis21 as m
from visuel_1_carte import CONTOURS, calculer, lire_communes

DOSSIER = Path(__file__).resolve().parent / "donnees"


def ecrire(nom: str, colonnes: list[str], lignes) -> None:
    """Écrit un CSV (séparateur virgule, UTF-8) et affiche son poids."""
    chemin = DOSSIER / nom
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(colonnes)
        w.writerows(lignes)
    print(f"{nom:24} {chemin.stat().st_size / 1000:7.1f} Ko")


def calculer_tout() -> dict:
    """Mêmes calculs que l'ancienne lecture de l'application (commun.donnees), une fois."""
    con = duckdb.connect(str(m.ENTREPOT), read_only=True)
    jours = m.lire_jours(con)
    resultat = {
        "classes": m.calculer_indice(jours),
        "seuils": m.calculer_seuils(jours),
        "budget": m.calculer_budget(jours),
        "printemps": m.calculer_printemps(con, jours),
        "annees": m.calculer_annees_communes(con),
        "secteurs": m.calculer_secteurs(con),
    }
    con.close()
    resultat["communes"] = calculer(lire_communes())
    return resultat


def exporter_contours(secteurs: dict[str, str]) -> None:
    """Contours des communes de Côte-d'Or et du département, allégés pour la carte.
    Simplifiés à environ 50 m (invisible à l'échelle du département) et coordonnées
    arrondies à 5 décimales (environ 1 m) : 11 Mo au départ, beaucoup moins à l'arrivée.
    Le contour du département est calculé ici une fois, au lieu de l'être à chaque carte.
    secteurs : commune -> SIREN de son secteur (recommandation 3) ; le contour de chaque
    secteur est la fusion de ses communes, avec son nom court pour l'étiquette de la carte."""
    g = gpd.read_file(CONTOURS)[["code_insee", "nom_officiel", "geometry"]]
    g["siren"] = g["code_insee"].map(secteurs)
    contours_secteurs = g.dropna(subset=["siren"]).dissolve(by="siren").reset_index()
    contours_secteurs["court"] = contours_secteurs["siren"].map(lambda s: m.SECTEURS[s][1])
    contours_secteurs["geometry"] = contours_secteurs.geometry.simplify(0.0005)
    contours_secteurs = contours_secteurs[["siren", "court", "geometry"]]
    g = g.drop(columns="siren")
    # Le département est fusionné à partir des contours d'origine, puis simplifié : fusionner
    # les communes déjà simplifiées laisse de minuscules trous entre elles (fichier 6 fois plus lourd).
    departement = gpd.GeoDataFrame(geometry=[g.geometry.union_all().simplify(0.0005)], crs=g.crs)
    g["geometry"] = g.geometry.simplify(0.0005)
    for nom, couche in [("communes_21.geojson", g), ("departement_21.geojson", departement),
                        ("secteurs_21.geojson", contours_secteurs)]:
        chemin = DOSSIER / nom
        couche.to_file(chemin, driver="GeoJSON", COORDINATE_PRECISION=5)
        print(f"{nom:24} {chemin.stat().st_size / 1000:7.1f} Ko")


def main() -> None:
    DOSSIER.mkdir(exist_ok=True)
    d = calculer_tout()

    # Onglet 1 : part des jours avec un feu, par classe d'indice (la couleur reste dans le code).
    ecrire("classes.csv", ["libelle", "jours", "feux", "taux"],
           [[c["libelle"], c["jours"], c["feux"], c["taux"]] for c in d["classes"]])

    # Onglet 2 : gain et coût pour chaque niveau de déclenchement du curseur.
    cles = list(d["seuils"][0])
    ecrire("seuils.csv", cles, [[s[k] for k in cles] for s in d["seuils"]])

    # Onglet 3 : jours d'été au jaune ou plus, par année (1996-2025).
    ecrire("budget_etes.csv", ["annee", "jours"], sorted(d["budget"]["histoire"].items()))

    # Onglet 5 : feux par mois et par classe d'indice du jour du départ.
    ecrire("printemps_mois.csv", ["classe", "mois", "feux"],
           [[k, mois + 1, n] for k, ligne in enumerate(d["printemps"]["par_classe"]) for mois, n in enumerate(ligne)])

    # Onglet 4 : feux et communes touchées par année (totaux du département).
    ecrire("feux_par_annee.csv", ["annee", "feux", "communes"],
           [[a, v["feux"], v["communes"]] for a, v in d["annees"]["par_annee"].items()])

    # Survol de la carte et communes à fort enjeu : population et part de forêt (données publiques).
    # « touchee » : au moins un feu entre 2015 et 2025, toutes années réunies. Aucune année par
    # commune (D005, relecture d'Aissatou sur la PR #308 : commune + année = lieu et date d'un
    # feu précis) et aucun nombre de feux par commune.
    r, touchees = d["communes"], d["annees"]["par_commune"]
    ecrire("communes_infos.csv", ["code_insee", "population", "part_foret", "fort_enjeu", "touchee"],
           [[code, pop, foret, int(code in r["fort"]), int(code in touchees)]
            for code, (pop, foret) in sorted(r["infos"].items())])

    # Onglet 4, recommandation 3 (D037) : feux par secteur et par année (pas par commune, D005).
    ecrire("secteurs_annees.csv", ["siren", "annee", "feux"], sorted(d["secteurs"]["feux"]))

    # Chiffres isolés (budget, printemps, communes) : une ligne par chiffre.
    b, p, a = d["budget"], d["printemps"], d["annees"]
    chiffres = {f"budget.{k}": b[k] for k in ["ete_2026", "pente", "origine", "tendance", "reserve", "budget", "moyenne"]}
    chiffres |= {f"printemps.{k}": p[k] for k in ["total", "vert", "part_vert", "vert_printemps", "mars_vert", "mars", "region_ma"]}
    chiffres |= {f"causes.{k}": v for k, v in p["causes"].items()}
    chiffres |= {f"annees.{k}": a[k] for k in ["n_touchees", "n_plusieurs"]}
    chiffres |= {f"communes.{k}": r[k] for k in ["n_communes", "n_fort", "part_communes", "feux_total", "feux_fort", "part_feux"]}
    ecrire("chiffres.csv", ["cle", "valeur"], chiffres.items())

    exporter_contours(d["secteurs"]["communes"])


if __name__ == "__main__":
    main()
