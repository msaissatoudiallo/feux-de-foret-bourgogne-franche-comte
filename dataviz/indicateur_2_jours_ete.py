"""Indicateur 2 (H9) : évolution des jours d'été à IFM 21,3 ou plus (plutôt jaune) en Côte-d'Or (ticket #272).

Fiche : kpi/indicateurs/fiche-kpi-g11.md. C'est l'indicateur de l'objectif O2 (kpi/objectifs.md) :
prévoir au budget le bon nombre de jours de dispositif. Le script lit l'entrepôt (entrepot.duckdb,
lecture seule) : la table gold_departement_jour si elle existe, sinon la couche silver, qui
donne le même IFM par département et par jour. Il enregistre le graphique dans
dataviz/indicateur_2_jours_ete.html. Le graphique ne contient que des nombres de jours par été.

- IFM de la Côte-d'Or pour un jour : moyenne des mailles dont le centre est dans le département.
- Jour compté : du 1er juin au 30 septembre, IFM d'au moins 21,3 (plutôt jaune) ; le seuil est toujours
  nommé par sa valeur et sa couleur de la Météo des forêts, jamais « IFM élevé » seul (D031).
- Les 30 étés de 1996 à 2025 (D025). Tendance : pente de Sen, confirmée par le test de
  Mann-Kendall unilatéral (on ne cherche qu'une hausse), au seuil de 5 %.
- Repères : moyenne des 30 étés, tendance pour 2027, budget de l'objectif O2 (22 jours :
  17 de tendance + 5 de réserve) et seuil d'alerte (tendance + plus forte variation observée).
- Lisibilité (relecture de la formatrice, #303) : « 0 » écrit sur les étés sans aucun jour, repères
  écrits dans la marge de droite, légende au-dessus du graphique, axes bloqués (pas de zoom qui
  déplace le zéro).

Utilisation (environnement activé, depuis la racine du dépôt) :
    python dataviz/indicateur_2_jours_ete.py              (seuil 21,3)
    python dataviz/indicateur_2_jours_ete.py --seuil 30   (seuil 30, jaune, parfois orange)
"""

import argparse
import math
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

import duckdb
import plotly.graph_objects as go

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "entrepot.duckdb"
DOSSIER = Path(__file__).resolve().parent

DEPARTEMENT = "21"
DEBUT, FIN = 1996, 2025          # D025
ANNEE_BUDGET = 2027
NOMS_SEUILS = {21.3: "plutôt jaune", 30.0: "jaune, parfois orange", 38.0: "plutôt orange"}  # D031
BUDGET_O2 = {21.3: 22}           # objectif O2, au seuil 21,3 (kpi/objectifs.md)
SEUIL_TEST = 0.05

COULEUR_BARRE = "#9fb8d6"
COULEUR_DERNIER = "#1f5fa8"
COULEUR_TENDANCE = "#e8590c"
COULEUR_BUDGET = "#2e9d5b"
COULEUR_ALERTE = "#c92a2a"
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def nb(x: float, decimales: int = 1) -> str:
    """Nombre décimal écrit à la française : 16,8."""
    return f"{x:.{decimales}f}".replace(".", ",")


def nom_seuil(s: float) -> str:
    """IFM 21,3 (plutôt jaune) : valeur et couleur de la Météo des forêts (D031)."""
    valeur = nb(s) if s != int(s) else str(int(s))
    return f"IFM {valeur} ({NOMS_SEUILS[s]})" if s in NOMS_SEUILS else f"IFM {valeur}"


def nom_jours(s: float) -> str:
    """« IFM 21,3 ou plus (plutôt jaune) » : le seuil nommé par sa valeur et sa couleur (D031)."""
    nom = nom_seuil(s)
    return nom.replace(" (", " ou plus (", 1) if "(" in nom else nom + " ou plus"


def jours_par_ete(con: duckdb.DuckDBPyConnection, seuil: float) -> tuple[list[tuple[int, int]], str]:
    """Nombre de jours d'été (juin-septembre) à IFM ≥ seuil en Côte-d'Or, pour chaque été, et table lue."""
    gold = con.sql("SELECT count(*) FROM information_schema.tables WHERE table_name = 'gold_departement_jour'").fetchall()[0][0]
    if gold:
        source, ifm = "couche gold (gold_departement_jour)", f"""
            SELECT date, ifm_moyen AS ifm FROM gold_departement_jour WHERE code_departement = '{DEPARTEMENT}'"""
    else:
        source, ifm = "couche silver", f"""
            SELECT i.date, avg(i.ifm) AS ifm
            FROM fait_ifm_jour i JOIN dim_maille m USING (id_maille)
            WHERE m.code_departement = '{DEPARTEMENT}' GROUP BY i.date"""
    lignes = con.sql(f"""
        WITH ifm AS ({ifm})
        SELECT year(date) AS annee, count(*) FILTER (WHERE ifm >= {seuil}) AS jours, count(*) AS jours_ete
        FROM ifm WHERE month(date) BETWEEN 6 AND 9 AND year(date) BETWEEN {DEBUT} AND {FIN}
        GROUP BY 1 ORDER BY 1
    """).fetchall()
    incomplets = [a for a, _, n in lignes if n != 122]
    if len(lignes) != FIN - DEBUT + 1 or incomplets:
        sys.exit(f"Étés manquants ou incomplets dans l'entrepôt ({incomplets or 'années manquantes'})")
    return [(a, j) for a, j, _ in lignes], source


def sen(etes: list[tuple[int, int]]) -> tuple[float, float]:
    """Pente de Sen (médiane des pentes entre toutes les paires d'étés) et ordonnée à l'origine."""
    pente = median((y2 - y1) / (a2 - a1) for (a1, y1), (a2, y2) in combinations(etes, 2))
    return pente, median(y - pente * a for a, y in etes)


def mann_kendall(valeurs: list[int]) -> tuple[int, float, float]:
    """Test de Mann-Kendall unilatéral (hausse) : statistique S, z (correction des ex aequo) et p-valeur."""
    n = len(valeurs)
    s = sum((valeurs[j] > valeurs[i]) - (valeurs[j] < valeurs[i]) for i, j in combinations(range(n), 2))
    groupes = [valeurs.count(v) for v in set(valeurs)]
    variance = (n * (n - 1) * (2 * n + 5) - sum(t * (t - 1) * (2 * t + 5) for t in groupes)) / 18
    z = (s - 1) / math.sqrt(variance) if s > 0 else (s + 1) / math.sqrt(variance) if s < 0 else 0.0
    return s, z, 0.5 * math.erfc(z / math.sqrt(2))


def calculer(etes: list[tuple[int, int]]) -> dict:
    """Moyenne, tendance, test, tendance pour 2027, bruit autour de la tendance et seuil d'alerte."""
    pente, origine = sen(etes)
    s, z, p = mann_kendall([j for _, j in etes])
    ecarts = {a: j - (origine + pente * a) for a, j in etes}
    annee_max = max(ecarts, key=ecarts.get)
    tendance_budget = origine + pente * ANNEE_BUDGET
    return {
        "moyenne": sum(j for _, j in etes) / len(etes), "pente": pente, "origine": origine,
        "s": s, "z": z, "p": p, "tendance_budget": tendance_budget,
        "ecart_median": median(abs(e) for e in ecarts.values()),
        "ecart_max": ecarts[annee_max], "annee_max": annee_max,
        "alerte": tendance_budget + ecarts[annee_max],
    }


def graphique(etes: list[tuple[int, int]], r: dict, seuil: float, source: str) -> go.Figure:
    """Une barre par été, dernier été mis en évidence, tendance, moyenne, budget O2 et alerte."""
    annees, jours = [a for a, _ in etes], [j for _, j in etes]
    figure = go.Figure(go.Bar(
        x=annees, y=jours, marker_line_width=0, name=f"Jours d'été à {nom_jours(seuil)}",
        marker_color=[COULEUR_DERNIER if a == FIN else COULEUR_BARRE for a in annees],
        hovertemplate="Été %{x} : %{y} jours<extra></extra>",
        # « 0 » écrit sur les étés sans aucun jour, pour qu'on ne les prenne pas pour un trou
        text=["0" if j == 0 else "" for j in jours], textposition="outside", cliponaxis=False,
        textfont={"size": 13, "color": TEXTE},
    ))
    x_tendance = [DEBUT, ANNEE_BUDGET]
    figure.add_trace(go.Scatter(
        x=x_tendance, y=[r["origine"] + r["pente"] * a for a in x_tendance], mode="lines",
        name="Tendance (pente de Sen)", line={"color": COULEUR_TENDANCE, "width": 3},
        hoverinfo="skip",
    ))
    figure.add_trace(go.Scatter(
        x=[ANNEE_BUDGET], y=[r["tendance_budget"]], mode="markers", showlegend=False,
        marker={"size": 12, "color": COULEUR_TENDANCE, "line": {"color": TEXTE, "width": 1}},
        hovertemplate=f"Tendance pour {ANNEE_BUDGET} : {nb(r['tendance_budget'])} jours<extra></extra>",
    ))
    figure.add_annotation(x=ANNEE_BUDGET, y=r["tendance_budget"], ax=-25, ay=-70,
                          text=f"<b>Tendance {ANNEE_BUDGET}</b><br>{nb(r['tendance_budget'])} jours",
                          font={"size": 12, "color": COULEUR_TENDANCE}, arrowcolor=COULEUR_TENDANCE)

    def repere(y: float, texte: str, couleur: str, tirets: str) -> None:
        figure.add_hline(y=y, line={"color": couleur, "width": 1.5, "dash": tirets})
        # Repère écrit dans la marge de droite, hors des barres
        figure.add_annotation(x=1, xref="paper", y=y, xanchor="left", yanchor="middle", showarrow=False, xshift=8,
                              text=texte, font={"size": 12, "color": couleur}, align="left")

    repere(r["moyenne"], f"Moyenne des 30 étés :<br>{nb(r['moyenne'])} jours", TEXTE_SECONDAIRE, "dot")
    if seuil in BUDGET_O2:
        repere(BUDGET_O2[seuil], f"<b>Budget {ANNEE_BUDGET} (O2) :<br>{BUDGET_O2[seuil]} jours</b>", COULEUR_BUDGET, "dash")
    repere(r["alerte"], f"Alerte : au-delà de<br>{nb(r['alerte'])} jours", COULEUR_ALERTE, "dash")

    hausse = r["p"] < SEUIL_TEST and r["pente"] > 0
    titre = (
        f"<b>Les jours d'été à {nom_jours(seuil)} {'augmentent' if hausse else 'n’augmentent pas nettement'} en Côte-d'Or : "
        f"{'+' if r['pente'] >= 0 else ''}{nb(r['pente'] * 10)} jours par décennie</b>"
        f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>"
        f"Jours de juin à septembre à {nom_jours(seuil)}, étés {DEBUT}-{FIN} · "
        f"dernier été ({FIN}) : {etes[-1][1]} jours · "
        f"test de Mann-Kendall unilatéral : p = {nb(r['p'], 3)}, "
        f"hausse {'confirmée' if hausse else 'non confirmée'} au seuil de 5 %</span>"
    )
    figure.update_layout(
        title={"text": titre, "x": 0, "xanchor": "left", "font": {"size": 19, "color": TEXTE}},
        template="plotly_white", height=600, bargap=0.2, margin={"l": 70, "r": 190, "t": 140, "b": 140},
        # Axes bloqués : pas de zoom ni de déplacement, le zéro reste en bas
        xaxis={"title": None, "range": [DEBUT - 0.8, ANNEE_BUDGET + 0.8], "dtick": 2, "fixedrange": True},
        yaxis={"title": f"Jours d'été à {nom_jours(seuil)}", "gridcolor": "#ececec", "zeroline": False,
               "range": [0, max(max(jours), r["alerte"]) * 1.12], "fixedrange": True},
        legend={"orientation": "h", "x": 0, "y": 1.02, "xanchor": "left", "yanchor": "bottom", "font": {"size": 13}},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    note = (
        f"Écart habituel d'un été à la tendance : {nb(r['ecart_median'])} jours (écart médian) ; plus forte hausse : "
        f"+{nb(r['ecart_max'])} jours ({r['annee_max']}). Alerte = tendance {ANNEE_BUDGET} + cette plus forte hausse.<br>"
        "Un été = 122 jours, du 1er juin au 30 septembre. IFM de la Côte-d'Or = moyenne des mailles dont le centre est dans le département.<br>"
        f"Source : Copernicus EWDS (IFM), {source} ; calcul du groupe. Fiche : kpi/indicateurs/fiche-kpi-g11.md."
    )
    figure.add_annotation(x=0, y=-0.1, xref="paper", yref="paper", xanchor="left", yanchor="top",
                          align="left", showarrow=False, text=note, font={"size": 12, "color": TEXTE_SECONDAIRE})
    return figure


def main() -> None:
    """Calcule l'indicateur, affiche les résultats et enregistre le graphique."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seuil", type=float, default=21.3, help="seuil d'IFM (21,3 par défaut, ou 30)")
    parser.add_argument("--base", type=Path, default=BASE, help="entrepôt DuckDB (par défaut : entrepot.duckdb)")
    args = parser.parse_args()
    if not args.base.exists():
        sys.exit(f"Entrepôt introuvable ({args.base}) : lancer d'abord python src/construire_silver.py")
    con = duckdb.connect(str(args.base), read_only=True)
    etes, source = jours_par_ete(con, args.seuil)
    r = calculer(etes)

    print(f"Indicateur 2 (H9), Côte-d'Or, étés {DEBUT}-{FIN}, {nom_seuil(args.seuil)} ({source})")
    print(f"  moyenne {nb(r['moyenne'])} jours par été ; dernier été ({FIN}) : {etes[-1][1]} jours")
    print(f"  pente de Sen {nb(r['pente'], 2)} jour par été ; tendance pour {ANNEE_BUDGET} : {nb(r['tendance_budget'])} jours")
    print(f"  Mann-Kendall unilatéral : S = {r['s']}, z = {nb(r['z'], 2)}, p = {nb(r['p'], 3)}")
    print(f"  écart médian à la tendance {nb(r['ecart_median'])} jours ; plus forte hausse +{nb(r['ecart_max'])} ({r['annee_max']}) ; "
          f"alerte pour {ANNEE_BUDGET} : au-delà de {nb(r['alerte'])} jours")

    suffixe = "" if args.seuil == 21.3 else "_seuil_" + nom_seuil(args.seuil).split()[1].replace(",", "_")
    sortie = DOSSIER / f"indicateur_2_jours_ete{suffixe}.html"
    graphique(etes, r, args.seuil, source).write_html(sortie, include_plotlyjs="cdn", full_html=True,
                                                      config={"displayModeBar": False, "scrollZoom": False})
    print(f"Graphique : {sortie}")


if __name__ == "__main__":
    main()
