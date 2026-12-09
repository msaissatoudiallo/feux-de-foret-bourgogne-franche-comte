"""Vérifie la couche gold contre les chiffres déjà publiés dans les 8 fiches indicateur
(ticket #269, relevé par Melvyn en relecture de la PR #292).

Chaque chiffre ci-dessous a d'abord été obtenu par un calcul d'exploration sur la couche
silver, cité dans sa fiche (`kpi/indicateurs/`). Ce script le recalcule depuis les tables
gold (`entrepot.duckdb`, lecture seule) et affiche un écart s'il ne retrouve pas la même
valeur, à la deuxième décimale près.

Utilisation (environnement activé, depuis la racine du dépôt, après
python src/construire_silver.py puis python src/construire_gold.py) :
    python src/verifier_gold.py
"""

from pathlib import Path

import duckdb

RACINE = Path(__file__).resolve().parent.parent
ENTREPOT = RACINE / "entrepot.duckdb"

con = duckdb.connect(str(ENTREPOT), read_only=True)
ecarts = 0


def verifier(libelle: str, obtenu: float, attendu: float, tolerance: float = 0.05) -> None:
    global ecarts
    ok = abs(obtenu - attendu) <= tolerance
    if not ok:
        ecarts += 1
    print(f"{'OK ' if ok else 'ECART'} {libelle} : obtenu {obtenu}, attendu {attendu} (fiche)")


# Indicateur 1 (H4) : 35 feux sur 118 hors juin-septembre, Côte-d'Or 2015-2025.
total, hors_saison = con.execute(
    "SELECT count(*), sum((NOT est_ete)::INT) FROM gold_feu "
    "WHERE code_departement = '21' AND annee BETWEEN 2015 AND 2025"
).fetchone()
verifier("Indicateur 1 : feux Côte-d'Or 2015-2025", total, 118, 0)
verifier("Indicateur 1 : feux hors juin-septembre", hors_saison, 35, 0)

# Fiche G3 (H7) : part des feux du week-end ou d'un jour férié.
for emprise, attendu in (("'21'", 31), (None, 159)):
    where = f"code_departement = {emprise}" if emprise else \
        "code_departement IN (SELECT code_departement FROM dim_departement WHERE est_bfc)"
    n = con.execute(
        f"SELECT sum(est_weekend_ferie::INT) FROM gold_feu WHERE {where} AND annee BETWEEN 2015 AND 2025"
    ).fetchone()[0]
    territoire = "Côte-d'Or" if emprise else "région"
    verifier(f"Fiche G3 (H7) : feux du week-end ou fériés, {territoire}", n, attendu, 0)

# Indicateur 7 (H8) : 157 communes à fort enjeu, 55 feux.
fort, feux_fort = con.execute(
    """
    WITH c AS (
        SELECT code_insee, nb_feux_2015_2025,
               part_foret > median(part_foret) OVER () AND population > median(population) OVER () AS fort_enjeu
        FROM gold_commune WHERE code_departement = '21'
    )
    SELECT count(*), sum(nb_feux_2015_2025) FROM c WHERE fort_enjeu
    """
).fetchone()
verifier("Indicateur 7 : communes à fort enjeu", fort, 157, 0)
verifier("Indicateur 7 : feux dans ces communes", feux_fort, 55, 0)

# Indicateur 5 (H1) : taux de référence de la Côte-d'Or, 3,49 feux pour 100 km² de forêt.
feux, foret = con.execute(
    "SELECT sum(nb_feux_2015_2025), sum(surface_foret_km2) FROM gold_commune WHERE code_departement = '21'"
).fetchone()
verifier("Indicateur 5 : taux de référence (/100 km²)", round(feux / foret * 100, 2), 3.49)

# Indicateur 2 (G11) : 13,2 jours d'été à IFM ≥ 21,3 (plutôt jaune) en moyenne, 1996-2025.
moyenne = con.execute(
    """
    SELECT avg(jours) FROM (
        SELECT year(date) AS annee, count(*) FILTER (WHERE ifm_moyen >= 21.3) AS jours
        FROM gold_departement_jour
        WHERE code_departement = '21' AND month(date) BETWEEN 6 AND 9 AND year(date) BETWEEN 1996 AND 2025
        GROUP BY 1
    )
    """
).fetchone()[0]
verifier("Indicateur 2 : jours d'été à IFM >= 21,3 (plutôt jaune), par été (moyenne)", round(moyenne, 1), 13.2)

# Indicateur 3 (H2) : taux de jours de feu par classe d'indice, Côte-d'Or, 2015-2025.
# Bornes exclusives à droite (comme le seuil >= 21,3 de l'indicateur 6) pour qu'un jour
# ne compte que dans une seule classe.
faible, modere, eleve = con.execute(
    """
    SELECT
        100.0 * sum((ifm_moyen < 11.2)::INT) FILTER (WHERE est_jour_de_feu) / sum((ifm_moyen < 11.2)::INT),
        100.0 * sum((ifm_moyen >= 11.2 AND ifm_moyen < 21.3)::INT) FILTER (WHERE est_jour_de_feu)
            / sum((ifm_moyen >= 11.2 AND ifm_moyen < 21.3)::INT),
        100.0 * sum((ifm_moyen >= 21.3 AND ifm_moyen < 38)::INT) FILTER (WHERE est_jour_de_feu)
            / sum((ifm_moyen >= 21.3 AND ifm_moyen < 38)::INT)
    FROM gold_departement_jour
    WHERE code_departement = '21' AND date BETWEEN '2015-01-01' AND '2025-12-31'
    """
).fetchone()
verifier("Indicateur 3 : taux de jours de feu, IFM < 11,2 (%)", round(faible, 1), 0.8)
verifier("Indicateur 3 : taux de jours de feu, IFM de 11,2 à 21,3 (%)", round(modere, 1), 5.2)
verifier("Indicateur 3 : taux de jours de feu, IFM de 21,3 à 38 (%)", round(eleve, 1), 15.1)

# Indicateur 6 (H3) : seuil 21,3, 2015-2025 : 42,8 % des jours de feu de la région couverts,
# 25,9 jours de dispositif par an en Côte-d'Or.
couverture = con.execute(
    """
    WITH region AS (
        SELECT g.* FROM gold_departement_jour g JOIN dim_departement d USING (code_departement)
        WHERE d.est_bfc AND date BETWEEN '2015-01-01' AND '2025-12-31'
    )
    SELECT 100.0 * sum((ifm_moyen >= 21.3)::INT) FILTER (WHERE est_jour_de_feu) / sum(est_jour_de_feu::INT)
    FROM region
    """
).fetchone()[0]
verifier("Indicateur 6 : couverture des jours de feu, seuil 21,3 (%)", round(couverture, 1), 42.8)
dispositif = con.execute(
    "SELECT count(*) FILTER (WHERE ifm_moyen >= 21.3) / 11.0 FROM gold_departement_jour "
    "WHERE code_departement = '21' AND date BETWEEN '2015-01-01' AND '2025-12-31'"
).fetchone()[0]
verifier("Indicateur 6 : jours de dispositif par an, seuil 21,3", round(dispositif, 1), 25.9)

# Indicateur 4 (H5) : 2,6 feux par an par indice bas (IFM < 11,2) en Côte-d'Or, 2015-2025.
n = con.execute(
    "SELECT count(*) FROM gold_feu WHERE code_departement = '21' AND annee BETWEEN 2015 AND 2025 "
    "AND ifm_jour < 11.2"
).fetchone()[0]
verifier("Indicateur 4 : feux par indice bas, par an", round(n / 11, 1), 2.6)

if ecarts == 0:
    print("\nTout est retrouvé à l'identique.")
else:
    print(f"\n{ecarts} écart(s) à corriger.")
