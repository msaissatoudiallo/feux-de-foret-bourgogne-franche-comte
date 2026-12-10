"""Indicateur 7 (H8) : communes à fort enjeu de Côte-d'Or et part des feux qui y partent (ticket #276).

Fiche : kpi/indicateurs/fiche-kpi-g10.md (question Q8, objectif O3). Le script lit la couche silver
de l'entrepôt (entrepot.duckdb, lecture seule : dim_commune et fait_feu) et enregistre le graphique
dans dataviz/indicateur_7_communes_enjeu.html.

- Commune à fort enjeu : strictement au-dessus de la médiane des 698 communes pour la part de forêt
  ET pour la population (une commune égale à la médiane ne compte pas, fiche, ligne Robustesse).
- Part attendue si forêt et population n'avaient aucun lien : 25 % ; test exact de Fisher
  unilatéral (moins de communes à fort enjeu que prévu), seuil de 5 %.
- KPI secondaire : part des feux de forêt de 2015-2025 (D021) partis dans ces communes.
- Relecture de la formatrice (#303) : la somme des 11 ans peut cacher des années exceptionnelles.
  Le graphique dit donc combien de ces feux sont partis en 2020 et 2022, deux années sèches, et
  combien de ces communes ont eu au moins un feu (totaux seulement, D005). Axes bloqués.

Données : les communes (nom, population, part de forêt) sont publiques (Admin Express, BD Forêt V2).
Pour les feux, le graphique ne donne que des totaux par groupe de communes, jamais le nombre de feux
d'une commune, qui dirait où et quand un feu précis a eu lieu (D005).

Utilisation (environnement activé, depuis la racine du dépôt) :
    python dataviz/indicateur_7_communes_enjeu.py
"""

import argparse
import math
import sys
from pathlib import Path

import duckdb
import plotly.graph_objects as go
from plotly.subplots import make_subplots

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "entrepot.duckdb"
SORTIE = Path(__file__).resolve().parent / "indicateur_7_communes_enjeu.html"

DEPARTEMENT = "21"
DEBUT, FIN = 2015, 2025  # D021
ANNEES_SECHES = (2020, 2022)  # les deux années aux plus de feux (indicateur 1)
PART_ATTENDUE = 0.25
SEUIL_TEST = 0.05
COULEUR_ENJEU, COULEUR_AUTRES = "#c92a2a", "#c8c8c8"
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def nb(x: float, decimales: int = 1) -> str:
    """Nombre décimal écrit à la française : 22,5."""
    return f"{x:.{decimales}f}".replace(".", ",")


def entier(x: int) -> str:
    """Entier avec une espace pour les milliers : 1 234."""
    return f"{x:,}".replace(",", " ")


def fisher_unilateral(a: int, b: int, c: int, d: int) -> float:
    """Test exact de Fisher, unilatéral (case a plus petite que prévu) : tableau [[a, b], [c, d]]."""
    ligne, colonne, n = a + b, a + c, a + b + c + d

    def proba(x: int) -> float:
        return math.comb(colonne, x) * math.comb(n - colonne, ligne - x) / math.comb(n, ligne)

    return sum(proba(x) for x in range(max(0, ligne + colonne - n), a + 1))


def lire(con: duckdb.DuckDBPyConnection) -> list[tuple]:
    """Une ligne par commune : nom, population, part de forêt, nombre de feux 2015-2025."""
    return con.sql(f"""
        SELECT c.nom, c.population, c.part_foret, count(f.id_feu) AS feux,
               count(f.id_feu) FILTER (WHERE f.annee IN {ANNEES_SECHES}) AS feux_secs
        FROM dim_commune c
        LEFT JOIN fait_feu f ON f.code_insee = c.code_insee AND f.annee BETWEEN {DEBUT} AND {FIN}
        WHERE c.code_departement = '{DEPARTEMENT}'
        GROUP BY ALL
    """).fetchall()


def calculer(communes: list[tuple]) -> dict:
    """Médianes, communes à fort enjeu, test de Fisher et part des feux."""
    retirees = [c for c in communes if c[1] is None or c[2] is None]
    communes = [c for c in communes if c[1] is not None and c[2] is not None]
    pops, forets = sorted(c[1] for c in communes), sorted(c[2] for c in communes)
    n = len(communes)
    med = lambda v: (v[(n - 1) // 2] + v[n // 2]) / 2  # noqa: E731
    med_pop, med_foret = med(pops), med(forets)
    boisee = [c[2] > med_foret for c in communes]
    habitee = [c[1] > med_pop for c in communes]
    a = sum(x and y for x, y in zip(boisee, habitee))
    b = sum(x and not y for x, y in zip(boisee, habitee))
    c_ = sum(y and not x for x, y in zip(boisee, habitee))
    d = n - a - b - c_
    feux_total = sum(c[3] for c in communes)
    feux_enjeu = sum(c[3] for c, x, y in zip(communes, boisee, habitee) if x and y)
    feux_enjeu_secs = sum(c[4] for c, x, y in zip(communes, boisee, habitee) if x and y)
    touchees = sum(c[3] > 0 for c, x, y in zip(communes, boisee, habitee) if x and y)
    return {
        "communes": communes, "enjeu": [x and y for x, y in zip(boisee, habitee)], "n": n,
        "retirees": len(retirees), "med_pop": med_pop, "med_foret": med_foret,
        "egales_pop": sum(c[1] == med_pop for c in communes), "nb_enjeu": a,
        "p": fisher_unilateral(a, b, c_, d), "feux_total": feux_total, "feux_enjeu": feux_enjeu,
        "feux_enjeu_secs": feux_enjeu_secs, "touchees": touchees,
        # communes à fort enjeu attendues sans lien : (communes boisées × communes habitées) / communes
        "attendues": (a + b) * (a + c_) / n, "boisees": a + b, "habitees": a + c_,
    }


def graphique(r: dict) -> go.Figure:
    """À gauche, le nuage des communes et les deux médianes ; à droite, part des communes et part des feux."""
    figure = make_subplots(rows=1, cols=2, column_widths=[0.68, 0.32], horizontal_spacing=0.1,
                           subplot_titles=("Les 698 communes de Côte-d'Or", f"Part des communes et part des feux ({DEBUT}-{FIN})"))
    for est_enjeu, nom, couleur, taille in [(False, "Autres communes", COULEUR_AUTRES, 5),
                                             (True, "Communes à fort enjeu", COULEUR_ENJEU, 7)]:
        choix = [c for c, e in zip(r["communes"], r["enjeu"]) if e == est_enjeu]
        figure.add_trace(go.Scatter(
            x=[c[2] * 100 for c in choix], y=[max(c[1], 1) for c in choix], mode="markers", name=f"{nom} ({len(choix)})",
            marker={"color": couleur, "size": taille, "opacity": 0.85 if est_enjeu else 0.7, "line": {"width": 0}},
            customdata=[[c[0], entier(c[1]), nb(c[2] * 100)] for c in choix],
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} habitants · %{customdata[2]} % de forêt<extra></extra>",
        ), row=1, col=1)
    figure.add_vline(x=r["med_foret"] * 100, line={"color": TEXTE_SECONDAIRE, "dash": "dash", "width": 1}, row=1, col=1)
    figure.add_hline(y=r["med_pop"], line={"color": TEXTE_SECONDAIRE, "dash": "dash", "width": 1}, row=1, col=1)
    figure.add_annotation(x=r["med_foret"] * 100, y=1, yref="y domain", xanchor="left", yanchor="top", showarrow=False,
                          text=f" médiane : {nb(r['med_foret'] * 100)} % de forêt", font={"size": 11, "color": TEXTE_SECONDAIRE}, row=1, col=1)
    figure.add_annotation(x=1, xref="x domain", y=math.log10(r["med_pop"]), xanchor="right", yanchor="bottom", showarrow=False,
                          text=f"médiane : {entier(round(r['med_pop']))} habitants", font={"size": 11, "color": TEXTE_SECONDAIRE}, row=1, col=1)
    figure.add_annotation(x=0.99, xref="x domain", y=0.99, yref="y domain", xanchor="right", yanchor="top", showarrow=False,
                          text="<b>plus boisées<br>et plus peuplées</b>", font={"size": 12, "color": COULEUR_ENJEU}, row=1, col=1)

    part_communes = r["nb_enjeu"] / r["n"] * 100
    part_feux = r["feux_enjeu"] / r["feux_total"] * 100
    figure.add_trace(go.Bar(
        x=["Communes", "Feux de forêt"], y=[part_communes, part_feux], marker_color=COULEUR_ENJEU, showlegend=False,
        text=[f"{nb(part_communes)} %<br>({r['nb_enjeu']} sur {r['n']})", f"{nb(part_feux)} %<br>({r['feux_enjeu']} sur {r['feux_total']})"],
        textposition="inside", insidetextanchor="end", textfont={"size": 12, "color": "white"}, hoverinfo="skip",
    ), row=1, col=2)
    # Chaque barre a son propre repère : 25 % pour les communes, leur part des communes pour les feux.
    for x, y, texte in [(0, PART_ATTENDUE * 100, "25 % attendu<br>sans lien"),
                        (1, part_communes, f"{nb(part_communes)} % : leur part<br>des communes")]:
        figure.add_shape(type="line", x0=x - 0.45, x1=x + 0.45, y0=y, y1=y, xref="x2", yref="y2",
                         line={"color": TEXTE, "dash": "dot", "width": 1.5})
        figure.add_annotation(x=x, y=y, xref="x2", yref="y2", yanchor="bottom", showarrow=False, yshift=2,
                              text=texte, font={"size": 11, "color": TEXTE})

    titre = (
        f"<b>Zones touchées ces 11 dernières années : {r['nb_enjeu']} communes à fort enjeu ({nb(part_communes)} %) "
        f"ont eu {nb(part_feux)} % des feux de {DEBUT}-{FIN}</b>"
        f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>Mais {r['feux_enjeu_secs']} de ces {r['feux_enjeu']} feux sont partis "
        f"en {ANNEES_SECHES[0]} et {ANNEES_SECHES[1]}, deux années sèches, et seules {r['touchees']} de ces {r['nb_enjeu']} communes "
        f"ont eu au moins un feu en 11 ans</span>"
    )
    figure.update_layout(
        title={"text": titre, "x": 0, "xanchor": "left", "font": {"size": 18, "color": TEXTE}},
        template="plotly_white", height=640, margin={"l": 70, "r": 30, "t": 120, "b": 170},
        legend={"x": 0.01, "y": 0.99, "bgcolor": "rgba(255,255,255,0.85)"},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    figure.update_xaxes(fixedrange=True)
    figure.update_yaxes(fixedrange=True)  # axes bloqués : pas de zoom ni de déplacement
    figure.update_xaxes(title="Part de la commune couverte de forêt (%)", ticksuffix=" %", gridcolor="#ececec", row=1, col=1)
    figure.update_yaxes(title="Habitants (échelle logarithmique)", type="log", gridcolor="#ececec", row=1, col=1)
    figure.update_yaxes(title="Part du total (%)", ticksuffix=" %", range=[0, max(part_feux, 25) * 1.15], gridcolor="#ececec", row=1, col=2)
    note = (
        f"Lecture : les {r['nb_enjeu']} communes en rouge sont au-dessus des deux médianes ; elles sont {nb(part_communes)} % des communes, "
        f"mais {nb(part_feux)} % des feux de {DEBUT}-{FIN} y sont partis. Survoler un point donne le nom de la commune.<br>"
        f"Communes à fort enjeu attendues sans lien entre forêt et population : {r['boisees']} plus boisées × {r['habitees']} plus peuplées / {r['n']} "
        f"= {nb(r['attendues'])} ; test de Fisher unilatéral : p = {nb(r['p'], 3)}, écart {'significatif' if r['p'] < SEUIL_TEST else 'non significatif'}.<br>"
        f"Une commune égale à la médiane n'est pas comptée au-dessus ({r['egales_pop']} pour la population) ; communes retirées faute de données : {r['retirees']}.<br>"
        "Pour les feux, seuls les totaux sont montrés, jamais le détail d'une commune (D005).<br>"
        "Sources : Admin Express (population, contours), BD Forêt V2 (forêts fermées et ouvertes, état 2014), BDIFF (feux de forêt), "
        "couche silver ; calcul du groupe. Fiche : kpi/indicateurs/fiche-kpi-g10.md."
    )
    figure.add_annotation(x=0, y=-0.17, xref="paper", yref="paper", xanchor="left", yanchor="top", align="left",
                          showarrow=False, text=note, font={"size": 11, "color": TEXTE_SECONDAIRE})
    return figure


def main() -> None:
    """Calcule l'indicateur, affiche les résultats et enregistre le graphique."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", type=Path, default=BASE, help="entrepôt DuckDB (par défaut : entrepot.duckdb)")
    base = parser.parse_args().base
    if not base.exists():
        sys.exit(f"Entrepôt introuvable ({base}) : lancer d'abord python src/construire_silver.py")
    con = duckdb.connect(str(base), read_only=True)
    r = calculer(lire(con))
    print(f"Indicateur 7 (H8), Côte-d'Or : {r['n']} communes ({r['retirees']} retirées)")
    print(f"  médianes : {nb(r['med_foret'] * 100)} % de forêt, {r['med_pop']} habitants ({r['egales_pop']} communes égales)")
    print(f"  communes à fort enjeu : {r['nb_enjeu']} ({nb(r['nb_enjeu'] / r['n'] * 100)} %) au lieu de {nb(r['attendues'])} attendues "
          f"({r['boisees']} × {r['habitees']} / {r['n']}), Fisher unilatéral p = {r['p']:.3g}")
    print(f"  feux {DEBUT}-{FIN} : {r['feux_enjeu']} sur {r['feux_total']} ({nb(r['feux_enjeu'] / r['feux_total'] * 100)} %)")
    print(f"  dont {r['feux_enjeu_secs']} en {ANNEES_SECHES[0]} et {ANNEES_SECHES[1]} ; communes à fort enjeu avec au moins un feu : {r['touchees']}")
    graphique(r).write_html(SORTIE, include_plotlyjs="cdn", full_html=True, config={"displayModeBar": False, "scrollZoom": False})
    print(f"Graphique : {SORTIE}")


if __name__ == "__main__":
    main()
