"""Situations de référence des objectifs O1 à O4 du dossier KPI (kpi/objectifs.md).

Calcule, sur la couche silver (entrepot.duckdb, lecture seule), la valeur de départ de
chaque objectif et le bruit d'une année à l'autre auquel l'écart visé est comparé.
Seuls des agrégats sont affichés (aucune ligne de la BDIFF).

Utilisation (environnement activé, depuis la racine du dépôt) :
    python kpi/calculs/situations_reference.py
"""
from itertools import combinations
from pathlib import Path
from statistics import median

import duckdb

RACINE = Path(__file__).resolve().parents[2]
con = duckdb.connect(str(RACINE / "entrepot.duckdb"), read_only=True)

SEUIL = 21.3  # IFM 21,3 (plutôt jaune), D031

# IFM de chaque département et de chaque jour : moyenne des mailles dont le centre est dans le département.
con.sql("""
    CREATE TEMP TABLE ifm_dep AS
    SELECT m.code_departement, i.date, avg(i.ifm) AS ifm
    FROM fait_ifm_jour i JOIN dim_maille m USING (id_maille)
    WHERE m.code_departement IS NOT NULL
    GROUP BY ALL
""")

# Jours de feu de la région, 2015-2025 (un département et un jour comptent une fois).
con.sql("""
    CREATE TEMP TABLE jours_feu AS
    SELECT DISTINCT f.code_departement, f.date_alerte AS date, year(f.date_alerte) AS annee
    FROM fait_feu f JOIN dim_departement d USING (code_departement)
    WHERE d.est_bfc AND f.annee BETWEEN 2015 AND 2025
""")

print("O1 - Déclencher le dispositif au bon seuil (IFM 21,3, plutôt jaune)")
for debut, fin in ((2015, 2025), (2015, 2022), (2023, 2025)):
    couv, n = con.sql(f"""
        SELECT 100 * avg((i.ifm >= {SEUIL})::INT), count(*)
        FROM jours_feu j JOIN ifm_dep i USING (code_departement, date)
        WHERE j.annee BETWEEN {debut} AND {fin}
    """).fetchall()[0]
    jours = con.sql(f"""
        SELECT count(*) / ({fin} - {debut} + 1) FROM ifm_dep
        WHERE code_departement = '21' AND ifm >= {SEUIL} AND year(date) BETWEEN {debut} AND {fin}
    """).fetchall()[0][0]
    print(f"  {debut}-{fin} : {couv:.1f} % des {n} jours de feu de la région couverts ; {jours:.1f} jours de dispositif par an en Côte-d'Or")
par_an = con.sql(f"""
    SELECT j.annee, 100 * avg((i.ifm >= {SEUIL})::INT) AS couv, count(*) AS n
    FROM jours_feu j JOIN ifm_dep i USING (code_departement, date)
    GROUP BY 1 HAVING count(*) >= 20 ORDER BY 1
""").fetchall()
couv = [c for _, c, _ in par_an]
print("  bruit (années d'au moins 20 jours de feu) :", ", ".join(f"{a} {c:.0f} %" for a, c, _ in par_an))
print(f"  de {min(couv):.0f} % à {max(couv):.0f} % ; plus forte variation entre deux années : {max(abs(b - a) for a, b in zip(couv, couv[1:])):.0f} points")

print("\nO2 - Prévoir au budget le bon nombre de jours (étés de juin à septembre, 1996-2025)")
etes = con.sql(f"""
    SELECT year(date) AS annee, count(*) FILTER (WHERE ifm >= {SEUIL}) AS jours
    FROM ifm_dep WHERE code_departement = '21' AND month(date) BETWEEN 6 AND 9
          AND year(date) BETWEEN 1996 AND 2025
    GROUP BY 1 ORDER BY 1
""").fetchall()
annees, jours = [a for a, _ in etes], [j for _, j in etes]
pente = median((jours[j] - jours[i]) / (annees[j] - annees[i]) for i, j in combinations(range(len(etes)), 2))
origine = median(y - pente * a for a, y in etes)
ecarts = [y - (origine + pente * a) for a, y in etes]
print(f"  {sum(jours) / len(jours):.1f} jours par été en moyenne ; pente de Sen {pente:+.2f} jour par été ; tendance pour 2027 : {origine + pente * 2027:.1f} jours")
print(f"  écart médian à la tendance : {median(abs(e) for e in ecarts):.1f} jours ; plus fort écart : {max(ecarts):+.1f} jours")

print("\nO3 - Surveiller les communes à fort enjeu")
o3 = con.sql("""
    WITH c AS (
        SELECT code_insee,
               part_foret > median(part_foret) OVER () AND population > median(population) OVER () AS fort_enjeu
        FROM dim_commune WHERE code_departement = '21'),
    f AS (SELECT code_insee, count(*) AS feux FROM fait_feu
          WHERE code_departement = '21' AND annee BETWEEN 2015 AND 2025 GROUP BY 1)
    SELECT c.fort_enjeu, count(*) AS communes, coalesce(sum(f.feux), 0) AS feux
    FROM c LEFT JOIN f USING (code_insee) GROUP BY 1 ORDER BY 1 DESC
""").fetchall()
for fort, communes, feux in o3:
    nom = "communes à fort enjeu" if fort else "autres communes"
    print(f"  {nom} : {communes} communes, {feux} feux sur 2015-2025, soit {feux / 11:.1f} par an")

print("\nO4 - Prévenir les feux de printemps (mars-avril)")
printemps = con.sql("""
    SELECT f.annee, count(*) FILTER (WHERE f.code_departement = '21') AS cote_d_or, count(*) AS region
    FROM fait_feu f JOIN dim_departement d USING (code_departement)
    WHERE d.est_bfc AND f.annee BETWEEN 2015 AND 2025 AND month(f.date_alerte) IN (3, 4)
    GROUP BY 1 ORDER BY 1
""").fetchall()
co, reg = sum(c for _, c, _ in printemps), sum(r for _, _, r in printemps)
print(f"  Côte-d'Or : {co} feux de mars-avril sur 2015-2025, soit {co / 11:.1f} par an ; part dans la région : {100 * co / reg:.1f} % ({co} sur {reg})")
print("  part de la Côte-d'Or par année :", ", ".join(f"{a} {100 * c / r:.0f} %" for a, c, r in printemps if r > 0))
