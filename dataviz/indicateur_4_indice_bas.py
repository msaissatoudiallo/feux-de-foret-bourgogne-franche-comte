"""Indicateur 4 (H5) : part des feux de Côte-d'Or partis par indice bas (ticket #274).

Fiche : kpi/indicateurs/fiche-kpi-h5.md (branche documentation). Lit la couche silver
(entrepot.duckdb, lecture seule) en attendant la couche gold (#269), calcule le nombre de
feux de Côte-d'Or par classe d'IFM du jour de première alerte, et enregistre le graphique
dans dataviz/indicateur_4_indice_bas.html. Le graphique ne contient que des nombres de feux
et des parts, jamais les lignes de la BDIFF (D005).

- Feux de forêt de Côte-d'Or, première alerte de 2015 à 2025 (D021).
- IFM du jour : moyenne des mailles dont le centre est dans le département (fiche, étape 1).
- Indice bas : IFM inférieur à 11,2, affiché « (vert) » ; les autres classes sont nommées
  par leur couleur la plus fréquente de la Météo des forêts (D031).
- Référence (fiche) : part des jours à indice bas sur les mêmes mois que les feux comparés,
  pour l'année entière, juin à septembre et hors de juin-septembre.

Utilisation (environnement activé, depuis la racine du dépôt, après src/construire_silver.py) :
    python dataviz/indicateur_4_indice_bas.py
"""

import sys
from pathlib import Path

import duckdb
import plotly.graph_objects as go

RACINE = Path(__file__).resolve().parent.parent
ENTREPOT = RACINE / "entrepot.duckdb"
SORTIE = Path(__file__).resolve().parent / "indicateur_4_indice_bas.html"

DEPARTEMENT = "21"
DEBUT, FIN = 2015, 2025  # D021
INDICE_BAS = 11.2        # classe « faible » d'EFFIS (D008), affichée « (vert) » (D031)
MOIS_ETE = (6, 9)        # juin à septembre, même découpage que l'indicateur 1

# Classes d'IFM (bornes basses incluses) et leur nom (D031)
CLASSES = [
    (0.0, 11.2, "moins de 11,2<br>(vert)"),
    (11.2, 21.3, "11,2 à 21,3<br>(plutôt vert)"),
    (21.3, 30.0, "21,3 à 30<br>(plutôt jaune)"),
    (30.0, 38.0, "30 à 38<br>(jaune, parfois orange)"),
    (38.0, 1000.0, "38 et plus<br>(plutôt orange)"),
]

COULEUR_BAS = "#f47230"     # mis en évidence
COULEUR_AUTRES = "#bdbdbd"  # en retrait
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def pct(x: float, decimales: int = 0) -> str:
    """Pourcentage écrit à la française : 24,6 %."""
    return f"{x * 100:.{decimales}f} %".replace(".", ",")


def charger() -> dict:
    """Feux par classe d'IFM, et feux et jours à indice bas par période de l'année."""
    if not ENTREPOT.exists():
        sys.exit("Entrepôt introuvable : lancer d'abord python src/construire_silver.py")
    con = duckdb.connect(str(ENTREPOT), read_only=True)
    con.sql(f"""
        CREATE TEMP TABLE ifm_jour AS
        SELECT f.date, AVG(f.ifm) AS ifm
        FROM fait_ifm_jour f JOIN dim_maille m USING (id_maille)
        WHERE m.code_departement = '{DEPARTEMENT}' AND year(f.date) BETWEEN {DEBUT} AND {FIN}
        GROUP BY 1
    """)
    con.sql(f"""
        CREATE TEMP TABLE feux AS
        SELECT i.ifm, month(f.date_alerte) AS mois
        FROM fait_feu f JOIN ifm_jour i ON i.date = f.date_alerte
        WHERE f.code_departement = '{DEPARTEMENT}' AND f.annee BETWEEN {DEBUT} AND {FIN}
    """)
    total = con.sql(f"""
        SELECT COUNT(*) FROM fait_feu
        WHERE code_departement = '{DEPARTEMENT}' AND annee BETWEEN {DEBUT} AND {FIN}
    """).fetchall()[0][0]
    par_classe = [
        con.sql(f"SELECT COUNT(*) FROM feux WHERE ifm >= {bas} AND ifm < {haut}").fetchall()[0][0]
        for bas, haut, _ in CLASSES
    ]
    periodes = {}
    for nom, condition in (
        ("année entière", "TRUE"),
        ("juin à septembre", f"mois BETWEEN {MOIS_ETE[0]} AND {MOIS_ETE[1]}"),
        ("hors de juin-septembre", f"mois NOT BETWEEN {MOIS_ETE[0]} AND {MOIS_ETE[1]}"),
    ):
        feux_bas, feux_tous = con.sql(f"""
            SELECT COUNT(*) FILTER (WHERE ifm < {INDICE_BAS}), COUNT(*) FROM feux WHERE {condition}
        """).fetchall()[0]
        jours_bas, jours_tous = con.sql(f"""
            SELECT COUNT(*) FILTER (WHERE ifm < {INDICE_BAS}), COUNT(*)
            FROM (SELECT ifm, month(date) AS mois FROM ifm_jour) WHERE {condition}
        """).fetchall()[0]
        periodes[nom] = (feux_bas, feux_tous, jours_bas / jours_tous)
    con.close()
    return {"par_classe": par_classe, "total": total, "periodes": periodes}


def graphique(r: dict) -> go.Figure:
    """Feux par classe d'IFM du jour de départ, indice bas mis en évidence, avec la référence et la source."""
    noms = [nom for _, _, nom in CLASSES]
    couleurs = [COULEUR_BAS if bas < INDICE_BAS else COULEUR_AUTRES for bas, _, _ in CLASSES]
    figure = go.Figure(go.Bar(
        x=noms, y=r["par_classe"], marker_color=couleurs, marker_line_width=0,
        text=r["par_classe"], textposition="outside", textfont_color=TEXTE_SECONDAIRE,
        hovertemplate="IFM %{x} : %{y} feux<extra></extra>",
    ))
    bas, tous, ref = r["periodes"]["année entière"]
    titre = (
        f"<b>{bas} feux sur {tous} sont partis un jour d'indice bas (vert) en Côte-d'Or</b>"
        f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>"
        f"soit {pct(bas / tous, 1)} des feux, {DEBUT}-{FIN} · "
        f"référence : {pct(ref)} des jours sont à indice bas sur la même période</span>"
    )
    figure.update_layout(
        title={"text": titre, "x": 0, "xanchor": "left", "font": {"size": 20, "color": TEXTE}},
        template="plotly_white", bargap=0.3, showlegend=False,
        height=580, margin={"l": 60, "r": 30, "t": 110, "b": 170},
        yaxis={"title": f"Nombre de feux ({DEBUT}-{FIN})", "gridcolor": "#ececec", "zeroline": False,
               "range": [0, max(r["par_classe"]) * 1.2]},
        xaxis={"title": "IFM du jour de première alerte (couleur la plus fréquente de la Météo des forêts)"},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    lignes = [
        f"{nom} : {b} feux sur {t} à indice bas ({pct(b / t)}), pour {pct(j)} des jours"
        for nom, (b, t, j) in r["periodes"].items() if nom != "année entière"
    ]
    note = (
        f"<span style='color:{COULEUR_BAS}'>■</span> indice bas, IFM inférieur à 11,2 (vert)   "
        f"<span style='color:{COULEUR_AUTRES}'>■</span> autres jours<br>"
        + " · ".join(lignes) + "<br>"
        "Si l'indice ne servait à rien, la part des feux à indice bas serait proche de la part des jours.<br>"
        "Source : BDIFF (feux de forêt, date de première alerte) et IFM de Copernicus EWDS, couche silver, "
        "calcul du groupe. Fiche : kpi/indicateurs/fiche-kpi-h5.md."
    )
    figure.add_annotation(x=0, y=-0.3, xref="paper", yref="paper", xanchor="left", yanchor="top",
                          align="left", showarrow=False, text=note,
                          font={"size": 12, "color": TEXTE_SECONDAIRE})
    return figure


def main() -> None:
    """Calcule l'indicateur, affiche les résultats et enregistre le graphique."""
    r = charger()
    sans_ifm = r["total"] - sum(r["par_classe"])
    print(f"Indicateur 4 (H5), Côte-d'Or {DEBUT}-{FIN}, feux par classe d'IFM du jour de première alerte :")
    for (_, _, nom), n in zip(CLASSES, r["par_classe"]):
        print(f"  {nom.replace('<br>', ' ')} : {n}")
    for nom, (b, t, j) in r["periodes"].items():
        print(f"{nom} : {b} feux sur {t} à indice bas ({pct(b / t, 1)}) ; référence : {pct(j, 1)} des jours à indice bas")
    print(f"Feux sans IFM le jour de l'alerte, non comptés : {sans_ifm}")
    graphique(r).write_html(SORTIE, include_plotlyjs="cdn", full_html=True)
    print(f"Graphique : {SORTIE}")


if __name__ == "__main__":
    main()
