"""Indicateur 3 (H2) : taux de jours avec au moins un feu, par classe d'IFM (ticket #273).

Fiche : kpi/indicateurs/fiche-kpi-h2.md (questions Q2 et Q6, objectif O1). Le script lit l'entrepôt
(entrepot.duckdb, lecture seule) : la table gold_departement_jour si elle existe, sinon la couche
silver, qui donne le même IFM par département et par jour. Il enregistre le graphique dans
dataviz/indicateur_3_taux_par_classe.html. Le graphique ne contient que des taux et des nombres
de jours, jamais les lignes de la BDIFF (D005).

- IFM d'un département pour un jour : moyenne des mailles dont le centre est dans le département.
- Jour de feu : un département et un jour avec au moins un feu de forêt (un jour avec 3 feux compte 1).
- Taux d'une classe : jours de feu de la classe / jours de la classe, sur 2015-2025 (D021).
- Trois emprises qui ne se recouvrent pas : la Côte-d'Or, le reste de la région (7 départements)
  et le reste de la France métropolitaine hors de la région (départements qui ont une maille d'IFM).
- Classes d'EFFIS (D008), nommées par leur valeur et leur couleur de la Météo des forêts (D031) ;
  au-delà de 38, les classes sont regroupées, car la Côte-d'Or n'y compte que quelques jours de feu.
- Intervalles de confiance à 95 % (Wilson) ; hausse avec la classe testée en Côte-d'Or par le
  test de tendance de Cochran-Armitage unilatéral (seuil de 5 %).

Utilisation (environnement activé, depuis la racine du dépôt) :
    python dataviz/indicateur_3_taux_par_classe.py
"""

import argparse
import math
import sys
from pathlib import Path

import duckdb
import plotly.graph_objects as go

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "entrepot.duckdb"
SORTIE = Path(__file__).resolve().parent / "indicateur_3_taux_par_classe.html"

DEPARTEMENT = "21"
DEBUT, FIN = 2015, 2025  # D021
# Classes : (borne basse incluse, borne haute exclue, nom affiché, score du test de tendance).
CLASSES = [
    (0.0, 11.2, "moins de 11,2<br>(vert)", 1),
    (11.2, 21.3, "11,2 à 21,3", 2),
    (21.3, 38.0, "21,3 à 38<br>(plutôt jaune)", 3),
    (38.0, 1e9, "38 et plus<br>(plutôt orange)", 4),
]
EMPRISES = [
    ("cote_d_or", "Côte-d'Or", "#1f5fa8"),
    ("region", "Reste de la région (7 départements)", "#8fb3dc"),
    ("france", "Reste de la France (hors région)", "#bdbdbd"),
]
SEUIL_TEST = 0.05
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def nb(x: float, decimales: int = 1) -> str:
    """Nombre décimal écrit à la française : 15,1."""
    return f"{x:.{decimales}f}".replace(".", ",")


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalle de confiance à 95 % d'une part (méthode de Wilson, adaptée aux petits nombres)."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    demi = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - demi), min(1.0, centre + demi)


def cochran_armitage(comptes: list[tuple[int, int, int]]) -> tuple[float, float]:
    """Test de tendance de Cochran-Armitage unilatéral (hausse) : (score, jours de feu, jours) par classe -> z, p."""
    n_total = sum(n for _, _, n in comptes)
    k_total = sum(k for _, k, _ in comptes)
    p = k_total / n_total
    t = sum(s * (k - n * p) for s, k, n in comptes)
    variance = p * (1 - p) * (sum(n * s * s for s, _, n in comptes) - sum(n * s for s, _, n in comptes) ** 2 / n_total)
    z = t / math.sqrt(variance)
    return z, 0.5 * math.erfc(z / math.sqrt(2))


def compter(con: duckdb.DuckDBPyConnection) -> tuple[dict, str]:
    """Jours de feu et jours, par emprise et par classe, et table lue."""
    gold = con.sql("SELECT count(*) FROM information_schema.tables WHERE table_name = 'gold_departement_jour'").fetchall()[0][0]
    if gold:
        source, jours = "couche gold (gold_departement_jour)", "SELECT code_departement, date, ifm_moyen AS ifm, est_jour_de_feu FROM gold_departement_jour"
    else:
        source, jours = "couche silver", """
            WITH ifm AS (
                SELECT m.code_departement, i.date, avg(i.ifm) AS ifm
                FROM fait_ifm_jour i JOIN dim_maille m USING (id_maille)
                WHERE m.code_departement IS NOT NULL GROUP BY ALL),
            feux AS (SELECT DISTINCT code_departement, date_alerte AS date FROM fait_feu)
            SELECT ifm.*, feux.date IS NOT NULL AS est_jour_de_feu FROM ifm LEFT JOIN feux USING (code_departement, date)"""
    cas = " ".join(f"WHEN j.ifm >= {bas} AND j.ifm < {haut} THEN {i}" for i, (bas, haut, _, _) in enumerate(CLASSES))
    lignes = con.sql(f"""
        WITH j AS ({jours})
        SELECT CASE WHEN j.code_departement = '{DEPARTEMENT}' THEN 'cote_d_or'
                    WHEN d.est_bfc THEN 'region' ELSE 'france' END AS emprise,
               CASE {cas} END AS classe,
               count(*) FILTER (WHERE j.est_jour_de_feu) AS jours_feu, count(*) AS jours,
               count(DISTINCT j.code_departement) AS departements
        FROM j JOIN dim_departement d USING (code_departement)
        WHERE year(j.date) BETWEEN {DEBUT} AND {FIN}
        GROUP BY ALL
    """).fetchall()
    comptes = {(e, c): (k, n) for e, c, k, n, _ in lignes}
    departements = {}
    for e, _, _, _, d in lignes:
        departements[e] = max(departements.get(e, 0), d)
    return {"comptes": comptes, "departements": departements}, source


def graphique(r: dict, z: float, p: float, source: str) -> go.Figure:
    """Barres groupées par classe, une couleur par emprise, intervalles de confiance."""
    figure = go.Figure()
    noms_classes = [nom for _, _, nom, _ in CLASSES]
    for cle, nom, couleur in EMPRISES:
        valeurs, bas, haut, textes, survols = [], [], [], [], []
        for i in range(len(CLASSES)):
            k, n = r["comptes"].get((cle, i), (0, 0))
            taux = k / n if n else 0.0
            ic = wilson(k, n)
            valeurs.append(taux * 100)
            bas.append((taux - ic[0]) * 100)
            haut.append((ic[1] - taux) * 100)
            textes.append(f"{nb(taux * 100)} %")
            survols.append(f"{nom} : {k} jours de feu sur {n} jours ({nb(taux * 100)} %, "
                           f"intervalle de {nb(ic[0] * 100)} à {nb(ic[1] * 100)} %)")
        figure.add_trace(go.Bar(
            x=noms_classes, y=valeurs, name=nom, marker_color=couleur, marker_line_width=0,
            error_y={"type": "data", "symmetric": False, "array": haut, "arrayminus": bas,
                     "color": TEXTE_SECONDAIRE, "thickness": 1, "width": 3},
            text=textes, textposition="outside", textfont={"size": 11, "color": TEXTE_SECONDAIRE},
            customdata=survols, hovertemplate="%{customdata}<extra></extra>",
        ))
    co = [r["comptes"].get(("cote_d_or", i), (0, 0)) for i in range(len(CLASSES))]
    hausse = p < SEUIL_TEST
    titre = (
        f"<b>Plus l'indice est haut, plus les jours de feu sont fréquents : "
        f"{nb(co[0][0] / co[0][1] * 100)} % des jours verts, {nb(co[3][0] / co[3][1] * 100)} % des jours orange en Côte-d'Or</b>"
        f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>"
        f"Part des jours avec au moins un feu de forêt, par classe d'IFM, {DEBUT}-{FIN} · "
        f"test de Cochran-Armitage unilatéral en Côte-d'Or : z = {nb(z)}, p {'< 0,001' if p < 0.001 else '= ' + nb(p, 3)}, "
        f"hausse {'confirmée' if hausse else 'non confirmée'}</span>"
    )
    figure.update_layout(
        title={"text": titre, "x": 0, "xanchor": "left", "font": {"size": 18, "color": TEXTE}},
        template="plotly_white", barmode="group", bargap=0.25, bargroupgap=0.05,
        height=600, margin={"l": 70, "r": 30, "t": 110, "b": 160},
        xaxis={"title": "Classe d'IFM du jour (couleur de la Météo des forêts la plus fréquente)"},
        yaxis={"title": "Jours avec au moins un feu (%)", "gridcolor": "#ececec", "zeroline": False, "ticksuffix": " %"},
        legend={"x": 0.01, "y": 0.99, "bgcolor": "rgba(255,255,255,0.8)"},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    d = r["departements"]
    note = (
        "Lecture : en Côte-d'Or, sur 100 jours à IFM 21,3 à 38 (plutôt jaune), environ "
        f"{round(co[2][0] / co[2][1] * 100)} ont connu au moins un feu de forêt. Les traits verticaux sont les intervalles de confiance à 95 % (Wilson).<br>"
        f"Emprises sans recouvrement : Côte-d'Or ; reste de la région ({d.get('region', 0)} départements) ; reste de la France métropolitaine "
        f"hors région ({d.get('france', 0)} départements avec une maille d'IFM). Une classe haute tombe surtout l'été : "
        "le modèle de l'analyse confirme l'effet de l'IFM à saison égale (#264). Au-delà de 38, les classes d'EFFIS sont regroupées "
        "(la fiche donne aussi la classe 38 à 50 seule : 37,7 % dans le reste de la France).<br>"
        f"Sources : Copernicus EWDS (IFM, moyenne des mailles du département), BDIFF (feux de forêt), {source} ; calcul du groupe. "
        "Fiche : kpi/indicateurs/fiche-kpi-h2.md."
    )
    figure.add_annotation(x=0, y=-0.2, xref="paper", yref="paper", xanchor="left", yanchor="top",
                          align="left", showarrow=False, text=note, font={"size": 11, "color": TEXTE_SECONDAIRE})
    return figure


def main() -> None:
    """Calcule les taux, affiche les résultats et enregistre le graphique."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", type=Path, default=BASE, help="entrepôt DuckDB (par défaut : entrepot.duckdb)")
    base = parser.parse_args().base
    if not base.exists():
        sys.exit(f"Entrepôt introuvable ({base}) : lancer d'abord python src/construire_silver.py")
    con = duckdb.connect(str(base), read_only=True)
    r, source = compter(con)
    z, p = cochran_armitage([(CLASSES[i][3], *r["comptes"].get(("cote_d_or", i), (0, 0))) for i in range(len(CLASSES))])

    print(f"Indicateur 3 (H2), {DEBUT}-{FIN} ({source}) ; départements : {r['departements']}")
    for cle, nom, _ in EMPRISES:
        taux = []
        for i in range(len(CLASSES)):
            k, n = r["comptes"].get((cle, i), (0, 0))
            taux.append(f"{nb(k / n * 100 if n else 0)} % ({k}/{n})")
        print(f"  {nom} : " + " ; ".join(taux))
    print(f"  Cochran-Armitage unilatéral, Côte-d'Or : z = {nb(z, 2)}, p = {p:.2g}")

    graphique(r, z, p, source).write_html(SORTIE, include_plotlyjs="cdn", full_html=True)
    print(f"Graphique : {SORTIE}")


if __name__ == "__main__":
    main()
