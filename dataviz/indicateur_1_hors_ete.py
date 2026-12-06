"""Indicateur 1 (H4) : part des feux de Côte-d'Or hors juin-septembre (ticket #192).

Fiche : docs/indicateurs/fiche-kpi-h4.md. Lit les exports bruts de la BDIFF
(data/raw/bdiff/, téléchargés par src/charger_bdiff.py) sans les modifier
(D005), calcule l'indicateur et son test, et enregistre le graphique dans
dataviz/indicateur_1_hors_ete.html. Le graphique ne contient que des nombres
de feux par mois, calculés à partir de la BDIFF, jamais les lignes brutes.

- Feux de forêt de Côte-d'Or, première alerte de 2015 à 2025 (D021).
- Hors saison = de janvier à mai et d'octobre à décembre (fiche, valeur de départ).
- Hypothèse confirmée si la part dépasse 25 % et si le test binomial unilatéral
  le confirme au seuil de 5 % (objectif SMART de H4).
- Robustesse (fiche) : même calcul sans l'année 2020 (42 feux).

Utilisation (environnement activé, depuis la racine du dépôt) :
    python dataviz/indicateur_1_hors_ete.py
"""

import csv
import io
import math
import sys
import zipfile
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

RACINE = Path(__file__).resolve().parent.parent
BDIFF = RACINE / "data" / "raw" / "bdiff"
SORTIE = Path(__file__).resolve().parent / "indicateur_1_hors_ete.html"

DEPARTEMENT = "21"
DEBUT, FIN = 2015, 2025  # D021
MOIS_SAISON = {6, 7, 8, 9}  # juin à septembre
REFERENCE = 0.25  # objectif SMART de H4
SEUIL_TEST = 0.05
NOMS_MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
             "juil.", "août", "sept.", "oct.", "nov.", "déc."]

COULEUR_HORS_SAISON = "#f47230"  # mis en évidence
COULEUR_SAISON = "#bdbdbd"       # en retrait
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def pct(x: float, decimales: int = 0) -> str:
    """Pourcentage écrit à la française : 29,7 %."""
    return f"{x * 100:.{decimales}f} %".replace(".", ",")


def nb(x: float, decimales: int = 2) -> str:
    """Nombre décimal écrit à la française : 0,14."""
    return f"{x:.{decimales}f}".replace(".", ",")


def lire_feux() -> tuple[pd.DataFrame, int]:
    """Feux de la Côte-d'Or, lus dans les exports bruts (non modifiés), et nombre de feux retirés faute de date d'alerte."""
    fichiers = [BDIFF / f"bdiff_{annee}.zip" for annee in range(DEBUT, FIN + 1)]
    manquants = [f.name for f in fichiers if not f.exists()]
    if manquants:
        sys.exit(f"Exports BDIFF manquants ({', '.join(manquants)}) : lancer d'abord python src/charger_bdiff.py")
    morceaux = []
    for fichier in fichiers:
        with zipfile.ZipFile(fichier) as archive:
            lignes = archive.read("Incendies.csv").decode("utf-8-sig").splitlines()
        debut = next(i for i, ligne in enumerate(lignes) if ligne.startswith("Année;"))
        morceaux.append(pd.read_csv(io.StringIO("\n".join(lignes[debut:])), sep=";", dtype=str,
                                    keep_default_na=False, quoting=csv.QUOTE_MINIMAL))
    feux = pd.concat(morceaux, ignore_index=True)
    feux = feux[feux["Département"] == DEPARTEMENT].copy()
    # Une date vide ou illisible devient NaT : le feu est retiré et compté (fiche, Robustesse).
    feux["date"] = pd.to_datetime(feux["Date de première alerte"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    sans_date = int(feux["date"].isna().sum())
    return feux.dropna(subset=["date"]), sans_date


def p_valeur_binomiale(k: int, n: int, p: float) -> float:
    """Test binomial unilatéral : probabilité d'avoir au moins k feux hors saison sur n si la vraie part était p."""
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def calculer(feux: pd.DataFrame) -> dict:
    """Nombre de feux hors saison (k), nombre total (n), part et p-valeur du test binomial unilatéral."""
    hors = ~feux["date"].dt.month.isin(MOIS_SAISON)
    k, n = int(hors.sum()), len(feux)
    return {"k": k, "n": n, "part": k / n, "p": p_valeur_binomiale(k, n, REFERENCE)}


def verdict(r: dict) -> str:
    """Conclusion pour H4 : part au-dessus de 25 % et test significatif au seuil de 5 % (objectif SMART)."""
    if r["part"] > REFERENCE and r["p"] < SEUIL_TEST:
        return "confirmée"
    if r["part"] > REFERENCE:
        return "non confirmée : la part dépasse 25 %, mais l'écart peut venir du hasard"
    return "non confirmée : la part ne dépasse pas 25 %"


def graphique(feux: pd.DataFrame, r: dict, sans_2020: dict, sans_date: int) -> go.Figure:
    """Feux par mois, mois hors saison mis en évidence, avec le résultat, la robustesse et la source."""
    par_mois = feux["date"].dt.month.value_counts().reindex(range(1, 13), fill_value=0)
    couleurs = [COULEUR_SAISON if m in MOIS_SAISON else COULEUR_HORS_SAISON for m in range(1, 13)]
    figure = go.Figure(go.Bar(
        x=NOMS_MOIS, y=par_mois.to_numpy(), marker_color=couleurs, marker_line_width=0,
        text=par_mois.to_numpy(), textposition="outside", textfont_color=TEXTE_SECONDAIRE,
        hovertemplate="%{x} : %{y} feux<extra></extra>",
    ))
    annees = FIN - DEBUT + 1
    titre = (
        f"<b>{pct(r['part'])} des feux de Côte-d'Or partent hors de juin-septembre</b>"
        f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>"
        f"{r['k']} feux sur {r['n']}, {DEBUT}-{FIN} · référence 25 % · "
        f"test binomial unilatéral : p = {nb(r['p'])}, hypothèse H4 {verdict(r).split(' :')[0]}</span>"
    )
    figure.update_layout(
        title={"text": titre, "x": 0, "xanchor": "left", "font": {"size": 20, "color": TEXTE}},
        template="plotly_white", bargap=0.25, showlegend=False,
        height=560, margin={"l": 60, "r": 30, "t": 110, "b": 120},
        yaxis={"title": "Nombre de feux (2015-2025)", "gridcolor": "#ececec", "zeroline": False},
        xaxis={"title": None},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    figure.add_annotation(
        x=7.5, y=max(par_mois) * 1.12, text="Saison retenue (juin-septembre, proche de la saison de la Météo des forêts)",
        showarrow=False, font={"color": TEXTE_SECONDAIRE, "size": 12},
    )
    figure.add_shape(type="line", x0=4.6, x1=8.4, y0=max(par_mois) * 1.06, y1=max(par_mois) * 1.06,
                     line={"color": TEXTE_SECONDAIRE, "width": 1})
    note = (
        f"<span style='color:{COULEUR_HORS_SAISON}'>■</span> hors juin-septembre   "
        f"<span style='color:{COULEUR_SAISON}'>■</span> juin-septembre (saison retenue)<br>"
        f"Sans l'année 2020 ({r['n'] - sans_2020['n']} feux) : {pct(sans_2020['part'])} ({sans_2020['k']} sur {sans_2020['n']}, "
        f"p = {nb(sans_2020['p'])}). Mars-avril : {par_mois[3] + par_mois[4]} feux, "
        f"soit {nb((par_mois[3] + par_mois[4]) / annees, 1)} par an. "
        f"Feux retirés faute de date d'alerte : {sans_date}.<br>"
        "Source : BDIFF (feux de forêt, date de première alerte), calcul du groupe. "
        "Fiche : docs/indicateurs/fiche-kpi-h4.md."
    )
    figure.add_annotation(x=0, y=-0.2, xref="paper", yref="paper", xanchor="left", yanchor="top",
                          align="left", showarrow=False, text=note,
                          font={"size": 12, "color": TEXTE_SECONDAIRE})
    figure.update_yaxes(range=[0, max(par_mois) * 1.2])
    return figure


def main() -> None:
    """Calcule l'indicateur, affiche les résultats et enregistre le graphique."""
    feux, sans_date = lire_feux()
    feux = feux[feux["date"].dt.year.between(DEBUT, FIN)]
    r = calculer(feux)
    sans_2020 = calculer(feux[feux["date"].dt.year != 2020])

    print(f"Indicateur 1 (H4), Côte-d'Or {DEBUT}-{FIN} : {r['k']} feux hors juin-septembre sur {r['n']}, "
          f"soit {pct(r['part'], 1)} (référence {pct(REFERENCE)})")
    print(f"Test binomial unilatéral : p = {nb(r['p'], 3)} -> hypothèse H4 {verdict(r)}")
    print(f"Robustesse, sans 2020 : {sans_2020['k']} sur {sans_2020['n']}, soit {pct(sans_2020['part'], 1)}, "
          f"p = {nb(sans_2020['p'], 3)} -> {verdict(sans_2020)}")
    print(f"Feux retirés faute de date d'alerte : {sans_date}")

    graphique(feux, r, sans_2020, sans_date).write_html(SORTIE, include_plotlyjs="cdn", full_html=True)
    print(f"Graphique : {SORTIE}")


if __name__ == "__main__":
    main()
