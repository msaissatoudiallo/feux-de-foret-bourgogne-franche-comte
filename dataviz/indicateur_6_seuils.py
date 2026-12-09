"""Indicateur 6 (H3) : jours de feu couverts et jours de dispositif pour chaque seuil d'IFM (ticket #271).

Fiche : kpi/indicateurs/fiche-kpi-h3.md. C'est l'indicateur de suivi de l'objectif O1
(kpi/objectifs.md) : déclencher le dispositif renforcé au bon seuil. Le script lit la
couche silver (entrepot.duckdb, lecture seule), calcule pour chaque seuil les deux nombres
de l'indicateur et enregistre la courbe dans dataviz/indicateur_6_seuils.html. Le graphique
ne contient que des nombres calculés (parts et jours par an), jamais les lignes de la BDIFF (D005).

- (a) Part des jours de feu couverts : départements-jours de la région avec au moins un feu
  où l'IFM du département atteint le seuil, sur tous les départements-jours de feu de la région.
- (b) Jours de dispositif : nombre moyen de jours par an où l'IFM de la Côte-d'Or atteint le seuil.
- IFM d'un département pour un jour : moyenne des mailles dont le centre est dans le département.
- Années entières, 2015-2025 (D021). Courbe de vérification : 2023-2025, années qui n'ont pas
  servi à choisir le seuil (garde-fou de la fiche : les deux couvertures côte à côte).
- Les seuils sont nommés par leur valeur et leur couleur de la Météo des forêts (D031).

Quand la couche gold sera construite (#269), le calcul pourra lire gold_departement_jour,
qui contient le même IFM par département et par jour.

Utilisation (environnement activé, depuis la racine du dépôt) :
    python dataviz/indicateur_6_seuils.py
"""

import argparse
import math
import sys
from pathlib import Path

import duckdb
import plotly.graph_objects as go

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "entrepot.duckdb"
SORTIE = Path(__file__).resolve().parent / "indicateur_6_seuils.html"

DEPARTEMENT = "21"
DEBUT, FIN = 2015, 2025          # D021
VERIF_DEBUT = 2023               # vérification sur 2023-2025
OBJECTIF_COUVERTURE = 0.45       # objectif O1 : au moins 45 % des jours de feu couverts
OBJECTIF_JOURS = 30              # objectif O1 : au plus 30 jours de dispositif par an
# Seuils de 1 en 1, plus les limites des classes d'EFFIS (fiche, étape 2 ; D008).
SEUILS = sorted(set(range(1, 61)) | {11.2, 21.3, 38.0, 50.0})
# Seuils mis en évidence, avec leur couleur de la Météo des forêts (D031).
SEUILS_NOMMES = {21.3: "plutôt jaune", 30.0: "jaune, parfois orange", 38.0: "plutôt orange"}

COULEUR_COURBE = "#1f5fa8"        # ce qui rapporte (jours de feu couverts) : bleu
COULEUR_VERIF = "#9e9e9e"
COULEUR_ZONE = "#1f5fa8"          # zone de l'objectif : bleu clair (gain)
COULEUR_COUT = "#c92a2a"          # ce qui coûte : rouge ; ce qui rapporte : bleu
COULEURS_SEUILS = {21.3: "#e0b000", 30.0: "#f08c00", 38.0: "#e8590c"}
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def nb(x: float, decimales: int = 1) -> str:
    """Nombre décimal écrit à la française : 25,9."""
    return f"{x:.{decimales}f}".replace(".", ",")


def pct(x: float, decimales: int = 1) -> str:
    """Pourcentage écrit à la française : 42,8 %."""
    return f"{nb(x * 100, decimales)} %"


def nom_seuil(s: float) -> str:
    """IFM 21,3 (plutôt jaune) : valeur, et couleur pour les seuils nommés (D031)."""
    valeur = nb(s, 1) if s != int(s) else str(int(s))
    return f"IFM {valeur} ({SEUILS_NOMMES[s]})" if s in SEUILS_NOMMES else f"IFM {valeur}"


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalle de confiance à 95 % d'une part (méthode de Wilson, fiche, ligne Robustesse)."""
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    demi = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - demi, centre + demi


def preparer(con: duckdb.DuckDBPyConnection) -> None:
    """IFM par département et par jour, et jours de feu de la région, en tables temporaires."""
    con.sql(f"""
        CREATE TEMP TABLE ifm_dep AS
        SELECT m.code_departement, i.date, avg(i.ifm) AS ifm
        FROM fait_ifm_jour i JOIN dim_maille m USING (id_maille)
        WHERE m.code_departement IS NOT NULL AND year(i.date) BETWEEN {DEBUT} AND {FIN}
        GROUP BY ALL
    """)
    # Un département et un jour comptent une fois, quel que soit le nombre de feux (fiche, Calcul).
    con.sql(f"""
        CREATE TEMP TABLE jours_feu AS
        SELECT DISTINCT f.code_departement, f.date_alerte AS date
        FROM fait_feu f JOIN dim_departement d USING (code_departement)
        WHERE d.est_bfc AND year(f.date_alerte) BETWEEN {DEBUT} AND {FIN}
    """)


def courbe(con: duckdb.DuckDBPyConnection, debut: int, fin: int) -> list[dict]:
    """Pour chaque seuil : jours de feu couverts (k sur n) et jours de dispositif par an en Côte-d'Or."""
    feux = con.sql(f"""
        SELECT i.ifm FROM jours_feu j JOIN ifm_dep i USING (code_departement, date)
        WHERE year(j.date) BETWEEN {debut} AND {fin}
    """).fetchall()
    sans_ifm = con.sql(f"""
        SELECT count(*) FROM jours_feu j LEFT JOIN ifm_dep i USING (code_departement, date)
        WHERE i.ifm IS NULL AND year(j.date) BETWEEN {debut} AND {fin}
    """).fetchall()[0][0]
    cote_d_or = con.sql(f"""
        SELECT ifm FROM ifm_dep WHERE code_departement = '{DEPARTEMENT}' AND year(date) BETWEEN {debut} AND {fin}
    """).fetchall()
    ifm_feux = [v for (v,) in feux]
    ifm_cdo = [v for (v,) in cote_d_or]
    annees = fin - debut + 1
    lignes = []
    for s in SEUILS:
        k = sum(v >= s for v in ifm_feux)
        lignes.append({"seuil": s, "k": k, "n": len(ifm_feux), "part": k / len(ifm_feux),
                       "jours": sum(v >= s for v in ifm_cdo) / annees, "sans_ifm": sans_ifm})
    return lignes


def phrase(ligne: dict) -> str:
    """« Au seuil X, on couvre Y % des jours de feu pour Z jours de dispositif par an » (fiche, RACER)."""
    return (f"Au seuil {nom_seuil(ligne['seuil'])}, on couvre {pct(ligne['part'])} des jours de feu "
            f"pour {nb(ligne['jours'])} jours de dispositif par an")


def graphique(principale: list[dict], verif: list[dict]) -> go.Figure:
    """Courbe des seuils 2015-2025, courbe de vérification 2023-2025, zone de l'objectif O1."""
    figure = go.Figure()
    x_max = 160
    # Zone de l'objectif O1 : au plus 30 jours, au moins 45 % couverts.
    figure.add_shape(type="rect", x0=0, x1=OBJECTIF_JOURS, y0=OBJECTIF_COUVERTURE * 100, y1=100,
                     fillcolor=COULEUR_ZONE, opacity=0.10, line_width=0, layer="below")
    # Plafond de l'objectif O1 : ce que le SDIS accepte de payer, en rouge comme tout ce qui coûte.
    figure.add_shape(type="line", x0=OBJECTIF_JOURS, x1=OBJECTIF_JOURS, y0=0, y1=100,
                     line={"color": COULEUR_COUT, "width": 1.5, "dash": "dash"}, layer="below")
    figure.add_annotation(x=OBJECTIF_JOURS, y=3, xanchor="left", showarrow=False, text=" plafond : 30 jours par an",
                          font={"size": 11, "color": COULEUR_COUT})
    figure.add_annotation(x=OBJECTIF_JOURS / 2, y=97, showarrow=False, align="center",
                          text="<b>Objectif O1</b><br>au moins 45 % couverts<br>au plus 30 jours par an",
                          font={"size": 12, "color": COULEUR_ZONE})

    def trace(lignes: list[dict], nom: str, couleur: str, tirets: str | None, largeur: float) -> None:
        visibles = [l for l in lignes if l["jours"] <= x_max]
        figure.add_trace(go.Scatter(
            x=[l["jours"] for l in visibles], y=[l["part"] * 100 for l in visibles],
            mode="lines", name=nom, line={"color": couleur, "width": largeur, "dash": tirets},
            text=[phrase(l) for l in visibles], hovertemplate="%{text}<extra>" + nom + "</extra>",
        ))

    trace(verif, f"{VERIF_DEBUT}-{FIN} (vérification)", COULEUR_VERIF, "dash", 2)
    trace(principale, f"{DEBUT}-{FIN}", COULEUR_COURBE, None, 3)

    for s, couleur in COULEURS_SEUILS.items():
        l = next(l for l in principale if l["seuil"] == s)
        figure.add_trace(go.Scatter(
            x=[l["jours"]], y=[l["part"] * 100], mode="markers", showlegend=False,
            marker={"size": 13, "color": couleur, "line": {"color": TEXTE, "width": 1}},
            text=[phrase(l)], hovertemplate="%{text}<extra></extra>",
        ))
        figure.add_annotation(
            x=l["jours"], y=l["part"] * 100, ax=60, ay=-28 if s == 21.3 else 28,
            text=f"<b>{nom_seuil(s)}</b><br>{pct(l['part'])} couverts · {nb(l['jours'])} j/an",
            showarrow=True, arrowcolor=TEXTE_SECONDAIRE, arrowwidth=1, align="left",
            font={"size": 12, "color": TEXTE}, bgcolor="rgba(255,255,255,0.85)",
        )

    ref = next(l for l in principale if l["seuil"] == 21.3)
    titre = (
        f"<b>Plus le seuil est bas, plus il couvre de jours de feu… et plus il coûte de jours de dispositif</b>"
        f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>"
        f"{phrase(ref)} ({DEBUT}-{FIN}) · un point par seuil d'IFM</span>"
    )
    figure.update_layout(
        title={"text": titre, "x": 0, "xanchor": "left", "font": {"size": 19, "color": TEXTE}},
        template="plotly_white", height=620, margin={"l": 70, "r": 30, "t": 110, "b": 150},
        xaxis={"title": {"text": "<b>Ce que ça coûte</b> : jours de dispositif par an en Côte-d'Or",
                         "font": {"color": COULEUR_COUT}},
               "range": [0, x_max], "gridcolor": "#ececec", "zeroline": False, "tickfont": {"color": COULEUR_COUT}},
        yaxis={"title": {"text": "<b>Ce que ça rapporte</b> : part des jours de feu de la région couverts",
                         "font": {"color": COULEUR_COURBE}},
               "range": [0, 100], "gridcolor": "#ececec", "zeroline": False, "ticksuffix": " %",
               "tickfont": {"color": COULEUR_COURBE}},
        legend={"x": 0.99, "y": 0.02, "xanchor": "right", "yanchor": "bottom", "bgcolor": "rgba(255,255,255,0.8)"},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    bas, haut = wilson(ref["k"], ref["n"])
    v = next(l for l in verif if l["seuil"] == 21.3)
    note = (
        f"À IFM 21,3 : {ref['k']} jours de feu couverts sur {ref['n']} (intervalle de confiance à 95 % : "
        f"{pct(bas, 0)} à {pct(haut, 0)}) ; sur {VERIF_DEBUT}-{FIN} seulement : {pct(v['part'])} ({v['k']} sur {v['n']}).<br>"
        "Un jour de feu = un département de la région et un jour avec au moins un feu. Années entières, printemps compris. "
        "L'IFM réellement observé est un peu plus favorable que la prévision de la veille utilisée par le SDIS.<br>"
        "Sources : Copernicus EWDS (IFM, moyenne des mailles du département), BDIFF (feux de forêt), couche silver ; calcul du groupe. "
        "Fiche : kpi/indicateurs/fiche-kpi-h3.md."
    )
    figure.add_annotation(x=0, y=-0.17, xref="paper", yref="paper", xanchor="left", yanchor="top",
                          align="left", showarrow=False, text=note, font={"size": 11, "color": TEXTE_SECONDAIRE})
    return figure


def main() -> None:
    """Calcule la courbe, affiche les seuils clés et enregistre le graphique."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", type=Path, default=BASE, help="entrepôt DuckDB (par défaut : entrepot.duckdb)")
    base = parser.parse_args().base
    if not base.exists():
        sys.exit(f"Entrepôt introuvable ({base}) : lancer d'abord python src/construire_silver.py")
    con = duckdb.connect(str(base), read_only=True)
    preparer(con)
    principale = courbe(con, DEBUT, FIN)
    verif = courbe(con, VERIF_DEBUT, FIN)

    print(f"Indicateur 6 (H3), {DEBUT}-{FIN} : {principale[0]['n']} départements-jours de feu dans la région "
          f"({principale[0]['sans_ifm']} sans IFM, retirés)")
    for s in (9, 10, 20, 21.3, 30, 38):
        l = next(l for l in principale if l["seuil"] == s)
        v = next(l for l in verif if l["seuil"] == s)
        print(f"  {phrase(l)} ; sur {VERIF_DEBUT}-{FIN} : {pct(v['part'])}")
    dans_objectif = [l for l in principale if l["part"] >= OBJECTIF_COUVERTURE and l["jours"] <= OBJECTIF_JOURS]
    print("Seuils dans la zone de l'objectif O1 :",
          ", ".join(nom_seuil(l["seuil"]) for l in dans_objectif) or "aucun")

    graphique(principale, verif).write_html(SORTIE, include_plotlyjs="cdn", full_html=True)
    print(f"Graphique : {SORTIE}")


if __name__ == "__main__":
    main()
