"""H7 : part des feux partis un samedi, un dimanche ou un jour férié (ticket #194).

Fiche : docs/indicateurs/fiche-kpi-g3.md (H7, hypothèse secondaire, D020).
Lit les exports bruts de la BDIFF (data/raw/bdiff/) sans les modifier (D005),
calcule l'indicateur pour la Côte-d'Or et la Bourgogne-Franche-Comté sur
2015-2025 (D021), et enregistre le graphique dans dataviz/h7_week_end_feries.html.
Le graphique ne contient que des parts et des nombres de feux, jamais les lignes brutes.

- Part attendue = part des samedis, dimanches et jours fériés parmi les jours
  de la période (si les feux tombaient au hasard dans la semaine).
- Jours fériés : 8 dates fixes et 3 liées à Pâques, calculés par règle (spec, H7).
- Hypothèse confirmée si la part est nettement plus élevée (test binomial
  unilatéral, seuil de 5 %) et si l'écart atteint au moins 1 feu par an (fiche).

Utilisation (environnement activé, depuis la racine du dépôt) :
    python dataviz/h7_week_end_feries.py
"""

import csv
import datetime as dt
import io
import math
import sys
import zipfile
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

RACINE = Path(__file__).resolve().parent.parent
BDIFF = RACINE / "data" / "raw" / "bdiff"
SORTIE = Path(__file__).resolve().parent / "h7_week_end_feries.html"

DEBUT, FIN = 2015, 2025  # D021
TERRITOIRES = {
    "Côte-d'Or": {"21"},
    "Bourgogne-Franche-Comté": {"21", "25", "39", "58", "70", "71", "89", "90"},  # D007
}
SEUIL_TEST = 0.05

COULEUR_OBSERVE = "#257de0"
COULEUR_ATTENDU = "#191919"
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def pct(x: float, decimales: int = 0) -> str:
    return f"{x * 100:.{decimales}f} %".replace(".", ",")


def nb(x: float, decimales: int = 2) -> str:
    return f"{x:.{decimales}f}".replace(".", ",")


def paques(annee: int) -> dt.date:
    """Date de Pâques (algorithme de Meeus/Jones/Butcher, calendrier grégorien)."""
    a = annee % 19
    b, c = divmod(annee, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mois, jour = divmod(h + l - 7 * m + 114, 31)
    return dt.date(annee, mois, jour + 1)


def jours_feries(annee: int) -> set[dt.date]:
    """Les 11 jours fériés : 8 dates fixes, lundi de Pâques, Ascension, lundi de Pentecôte."""
    p = paques(annee)
    fixes = [(1, 1), (5, 1), (5, 8), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25)]
    return {dt.date(annee, m, j) for m, j in fixes} | {p + dt.timedelta(1), p + dt.timedelta(39), p + dt.timedelta(50)}


FERIES = set().union(*(jours_feries(a) for a in range(DEBUT, FIN + 1)))


def est_jour_off(jour: dt.date) -> bool:
    return jour.weekday() >= 5 or jour in FERIES


def part_attendue() -> float:
    jours = pd.date_range(f"{DEBUT}-01-01", f"{FIN}-12-31", freq="D").date
    return sum(est_jour_off(j) for j in jours) / len(jours)


def lire_feux() -> pd.DataFrame:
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
    feux["date"] = pd.to_datetime(feux["Date de première alerte"], format="%Y-%m-%d %H:%M:%S").dt.date
    return feux[[DEBUT <= d.year <= FIN for d in feux["date"]]]


def p_valeur_binomiale(k: int, n: int, p: float) -> float:
    """Test binomial unilatéral : probabilité d'avoir au moins k feux le week-end ou un jour férié si la vraie part était p."""
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def calculer(feux: pd.DataFrame, attendue: float) -> dict:
    n = len(feux)
    k = sum(est_jour_off(d) for d in feux["date"])
    p = p_valeur_binomiale(k, n, attendue)
    annees = FIN - DEBUT + 1
    ecart_par_an = (k - n * attendue) / annees
    confirmee = p < SEUIL_TEST and ecart_par_an >= 1
    return {"n": n, "k": k, "part": k / n, "p": p, "ecart_par_an": ecart_par_an, "confirmee": confirmee}


def graphique(resultats: dict, attendue: float) -> go.Figure:
    noms = list(resultats)
    figure = go.Figure(go.Bar(
        x=[resultats[t]["part"] for t in noms], y=noms, orientation="h",
        marker_color=COULEUR_OBSERVE, marker_line_width=0, width=0.5,
        text=[f"{pct(resultats[t]['part'], 1)} ({resultats[t]['k']} feux sur {resultats[t]['n']})" for t in noms],
        textposition="inside", insidetextanchor="start", textfont_color="#ffffff",
        hovertemplate="%{y} : %{x:.1%}<extra></extra>",
    ))
    figure.add_vline(x=attendue, line={"color": COULEUR_ATTENDU, "width": 2, "dash": "dash"})
    figure.add_annotation(x=attendue, y=1.08, yref="paper", showarrow=False, xanchor="left", xshift=6,
                          text=f"part attendue au hasard : {pct(attendue, 1)}",
                          font={"color": TEXTE_SECONDAIRE, "size": 12})
    confirmees = [t for t in noms if resultats[t]["confirmee"]]
    titre = ("H7 confirmée pour " + " et ".join(confirmees)) if confirmees else "H7 n'est pas confirmée"
    figure.update_layout(
        title={"text": f"<b>Feux partis un samedi, un dimanche ou un jour férié : {titre}</b>"
                       f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>"
                       f"Part des feux de forêt, {DEBUT}-{FIN}, comparée à la part de ces jours dans l'année</span>",
               "x": 0, "xanchor": "left", "font": {"size": 19, "color": TEXTE}},
        template="plotly_white", showlegend=False, height=420,
        margin={"l": 190, "r": 60, "t": 120, "b": 130},
        xaxis={"tickformat": ".0%", "range": [0, 0.45], "gridcolor": "#ececec", "title": None},
        yaxis={"autorange": "reversed", "title": None},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    lignes = [
        f"{t} : test binomial unilatéral p = {nb(r['p'])} ; écart {nb(r['ecart_par_an'], 1)} feu(x) par an "
        f"par rapport au nombre attendu (seuil : 1 par an) -> {'confirmée' if r['confirmee'] else 'non confirmée'}"
        for t, r in resultats.items()
    ]
    note = "<br>".join(lignes + [
        "Jours fériés calculés par règle (8 dates fixes, lundi de Pâques, Ascension, lundi de Pentecôte). "
        "Hypothèse secondaire (D020).",
        "Source : BDIFF (date de première alerte), calculé à partir de la BDIFF. Fiche : docs/indicateurs/fiche-kpi-g3.md.",
    ])
    figure.add_annotation(x=0, y=-0.18, xref="paper", yref="paper", xanchor="left", yanchor="top",
                          align="left", showarrow=False, text=note, font={"size": 12, "color": TEXTE_SECONDAIRE})
    return figure


def main() -> None:
    feux = lire_feux()
    attendue = part_attendue()
    resultats = {nom: calculer(feux[feux["Département"].isin(codes)], attendue) for nom, codes in TERRITOIRES.items()}
    print(f"Part attendue (samedis, dimanches et jours fériés, {DEBUT}-{FIN}) : {pct(attendue, 1)}")
    for nom, r in resultats.items():
        print(f"{nom} : {r['k']} feux sur {r['n']}, soit {pct(r['part'], 1)} ; p = {nb(r['p'], 3)} ; "
              f"écart {nb(r['ecart_par_an'], 1)} feu(x) par an -> {'confirmée' if r['confirmee'] else 'non confirmée'}")
    graphique(resultats, attendue).write_html(SORTIE, include_plotlyjs="cdn", full_html=True)
    print(f"Graphique : {SORTIE}")


if __name__ == "__main__":
    main()
