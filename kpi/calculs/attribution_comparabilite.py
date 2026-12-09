"""Test de comparabilité du plan d'attribution de l'objectif O1 (kpi/attribution.md, #262).

Compare la Côte-d'Or au reste de la Bourgogne-Franche-Comté sur 2015-2025, pour un seuil
d'IFM donné (21,3 par défaut) :
  - couverture : part des départements-jours de feu où l'IFM du département atteint le seuil
    (même calcul que l'indicateur 6) ;
  - taux de feu les jours de dispositif : part des jours où l'IFM atteint le seuil qui ont eu
    au moins un feu (même calcul que l'indicateur 3, pour la classe au-dessus du seuil) ;
  - jours de dispositif par an (Côte-d'Or) et par département et par an (reste de la région).

Puis il découpe l'historique en fenêtres de 3 saisons (la durée d'O1) et mesure de combien
l'écart entre la Côte-d'Or et le reste de la région s'éloigne de son niveau de 2015-2025 :
c'est le bruit dont se sert la règle de lecture du plan.

Le script lit seulement la couche silver (entrepot.duckdb), sans rien modifier.

Utilisation, depuis la racine du dépôt, environnement activé :
    python kpi/calculs/attribution_comparabilite.py
    python kpi/calculs/attribution_comparabilite.py --seuil 30
"""

import argparse
import math
import statistics
from pathlib import Path

import duckdb

ANNEES = range(2015, 2026)        # règle commune des périodes (D021)
DUREE_FENETRE = 3                 # 3 saisons, comme l'objectif O1 (2027-2029)
MIN_JOURS_FEU_FENETRE = 10        # en dessous, l'écart d'une fenêtre dépend de quelques jours
MIN_JOURS_FEU_ANNEE = 5           # pour la corrélation des couvertures annuelles


def charger(entrepot: Path, seuil: float) -> dict:
    """Renvoie, par année et par groupe : jours de feu, jours de feu couverts, jours au-dessus du seuil, départements."""
    con = duckdb.connect(str(entrepot), read_only=True)
    # Un IFM par département et par jour : moyenne des mailles dont le centre est dans le département
    con.sql(f"""
        CREATE TEMP TABLE ifm_dep AS
        SELECT m.code_departement AS dep, f.date, AVG(f.ifm) AS ifm
        FROM fait_ifm_jour f
        JOIN dim_maille m USING (id_maille)
        JOIN dim_departement d ON d.code_departement = m.code_departement
        WHERE d.est_bfc AND year(f.date) BETWEEN {min(ANNEES)} AND {max(ANNEES)}
        GROUP BY 1, 2
    """)
    # Un jour de feu : au moins un feu dans le département ce jour-là (un jour à 3 feux compte pour 1)
    con.sql(f"""
        CREATE TEMP TABLE feu_dep AS
        SELECT DISTINCT f.code_departement AS dep, f.date_alerte AS date
        FROM fait_feu f
        JOIN dim_departement d USING (code_departement)
        WHERE d.est_bfc AND f.annee BETWEEN {min(ANNEES)} AND {max(ANNEES)}
    """)
    manquants = con.sql("""
        SELECT COUNT(*) FROM feu_dep LEFT JOIN ifm_dep USING (dep, date) WHERE ifm_dep.ifm IS NULL
    """).fetchall()[0][0]
    if manquants:
        print(f"Attention : {manquants} jours de feu sans IFM, non comptés.")
    lignes = con.sql(f"""
        SELECT year(i.date) AS annee,
               CASE WHEN i.dep = '21' THEN 'cote_dor' ELSE 'reste' END AS groupe,
               COUNT(*) FILTER (WHERE f.dep IS NOT NULL)                    AS jours_feu,
               COUNT(*) FILTER (WHERE f.dep IS NOT NULL AND i.ifm >= {seuil}) AS jours_feu_couverts,
               COUNT(*) FILTER (WHERE i.ifm >= {seuil})                     AS jours_seuil,
               COUNT(DISTINCT i.dep)                                        AS departements
        FROM ifm_dep i
        LEFT JOIN feu_dep f USING (dep, date)
        GROUP BY 1, 2
    """).fetchall()
    con.close()
    table = {}
    for annee, groupe, jf, jfc, js, nd in lignes:
        table.setdefault(annee, {})[groupe] = (jf, jfc, js, nd)
    return table


def reunir(table: dict, annees, groupe: str):
    jf = sum(table[a][groupe][0] for a in annees)
    jfc = sum(table[a][groupe][1] for a in annees)
    js = sum(table[a][groupe][2] for a in annees)
    return jf, jfc, js, table[annees[0]][groupe][3]


def part(num, den):
    return 100 * num / den if den else float("nan")


def correlation(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return num / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seuil", type=float, default=21.3, help="seuil d'IFM (défaut : 21,3, plutôt jaune, D031)")
    parser.add_argument("--entrepot", type=Path, default=Path("entrepot.duckdb"))
    args = parser.parse_args()

    table = charger(args.entrepot, args.seuil)
    annees = sorted(table)
    print(f"Seuil IFM {args.seuil}, {annees[0]}-{annees[-1]}, années entières\n")

    # 1. Sur toute la période
    ref = {g: reunir(table, annees, g) for g in ("cote_dor", "reste")}
    tous_jf = ref["cote_dor"][0] + ref["reste"][0]
    tous_jfc = ref["cote_dor"][1] + ref["reste"][1]
    print(f"Couverture de la région : {part(tous_jfc, tous_jf):.1f} % ({tous_jf} jours de feu)")
    print(f"Jours de dispositif en Côte-d'Or : {ref['cote_dor'][2] / len(annees):.1f} par an")
    for g, nom in (("cote_dor", "Côte-d'Or"), ("reste", "Reste de la région")):
        jf, jfc, js, nd = ref[g]
        print(f"{nom} : couverture {part(jfc, jf):.1f} % ({jfc} sur {jf} jours de feu) ; "
              f"taux de feu les jours de dispositif {part(jfc, js):.1f} % ({jfc} sur {js}) ; "
              f"{js / nd / len(annees):.1f} jours au-dessus du seuil par département et par an")
    ecart_couv = part(ref["cote_dor"][1], ref["cote_dor"][0]) - part(ref["reste"][1], ref["reste"][0])
    ecart_taux = part(ref["cote_dor"][1], ref["cote_dor"][2]) - part(ref["reste"][1], ref["reste"][2])
    print(f"Écart de référence (Côte-d'Or − reste) : couverture {ecart_couv:+.1f} points ; taux {ecart_taux:+.1f} points\n")

    # 2. Comparabilité année par année
    jd_cdo = [table[a]["cote_dor"][2] for a in annees]
    jd_reste = [table[a]["reste"][2] / table[a]["reste"][3] for a in annees]
    print(f"Corrélation des jours au-dessus du seuil par an (Côte-d'Or / reste par département) : "
          f"{correlation(jd_cdo, jd_reste):.2f}")
    comparables = [a for a in annees
                   if table[a]["cote_dor"][0] >= MIN_JOURS_FEU_ANNEE and table[a]["reste"][0] >= MIN_JOURS_FEU_ANNEE]
    couv_cdo = [part(table[a]["cote_dor"][1], table[a]["cote_dor"][0]) for a in comparables]
    couv_reste = [part(table[a]["reste"][1], table[a]["reste"][0]) for a in comparables]
    print(f"Corrélation des couvertures annuelles ({len(comparables)} années d'au moins "
          f"{MIN_JOURS_FEU_ANNEE} jours de feu dans chaque groupe : {comparables}) : "
          f"{correlation(couv_cdo, couv_reste):.2f}\n")

    # 3. Fenêtres de 3 saisons : de combien l'écart s'éloigne de son niveau de référence
    print("Fenêtre   | jours de feu CdO | couverture CdO / reste | écart − réf. | taux CdO / reste | écart − réf.")
    ecarts_couv, ecarts_taux, couv_reste_fenetres = [], [], []
    for debut in annees[: len(annees) - DUREE_FENETRE + 1]:
        fen = list(range(debut, debut + DUREE_FENETRE))
        c, r = reunir(table, fen, "cote_dor"), reunir(table, fen, "reste")
        dc = part(c[1], c[0]) - part(r[1], r[0]) - ecart_couv
        dt = part(c[1], c[2]) - part(r[1], r[2]) - ecart_taux
        couv_reste_fenetres.append(part(r[1], r[0]))
        assez = c[0] >= MIN_JOURS_FEU_FENETRE
        if assez:
            ecarts_couv.append(abs(dc))
            ecarts_taux.append(abs(dt))
        note = "" if assez else "  (trop peu de jours de feu)"
        print(f"{fen[0]}-{fen[-1]} | {c[0]:16} | {part(c[1], c[0]):5.1f} % / {part(r[1], r[0]):5.1f} % "
              f"| {dc:+6.1f} | {part(c[1], c[2]):5.1f} % / {part(r[1], r[2]):5.1f} % | {dt:+6.1f}{note}")
    print(f"\nFenêtres d'au moins {MIN_JOURS_FEU_FENETRE} jours de feu en Côte-d'Or : {len(ecarts_couv)}")
    print(f"Écart de couverture : s'éloigne de la référence de {statistics.median(ecarts_couv):.1f} points "
          f"(médiane), au plus {max(ecarts_couv):.1f}")
    print(f"Écart de taux de feu : s'éloigne de la référence de {statistics.median(ecarts_taux):.1f} points "
          f"(médiane), au plus {max(ecarts_taux):.1f}")
    print(f"Couverture du reste de la région sur 3 saisons : de {min(couv_reste_fenetres):.1f} % "
          f"à {max(couv_reste_fenetres):.1f} %")
    taux_reste = part(ref["reste"][1], ref["reste"][2])
    print(f"Taux de feu les jours de dispositif à atteindre en Côte-d'Or pour conclure (reste inchangé) : "
          f"moins de {taux_reste + ecart_taux - max(ecarts_taux):.1f} %")


if __name__ == "__main__":
    main()
