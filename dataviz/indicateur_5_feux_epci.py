"""Indicateur 5 (H1) : feux pour 100 km² de forêt, par EPCI de Côte-d'Or (ticket #275).

Fiche : kpi/indicateurs/fiche-kpi-h1.md (question Q1, objectif O3). Le script lit la couche silver
(entrepot.duckdb, lecture seule) en attendant la couche gold (#269) : les feux par commune
(fait_feu) et la surface de forêt par commune (dim_commune). Le rattachement des communes à leur
EPCI vient d'Admin Express (colonne codes_siren_des_epci du fichier des communes de Côte-d'Or).
Les noms des EPCI ne sont pas dans ce fichier : s'ils manquent, le script les télécharge une fois
depuis le service WFS de l'IGN (le même que src/charger_admin_express.py), sans les contours, et
les dépose dans data/raw/admin_express/epci_AAAA_21.geojson. Le graphique est enregistré dans
dataviz/indicateur_5_feux_epci.html. Il ne contient que des nombres de feux et des surfaces par
EPCI, jamais les lignes de la BDIFF (D005).

- Feux de forêt de Côte-d'Or, première alerte de 2015 à 2025 (D021), rattachés à leur commune.
- Forêt : forêts fermées et ouvertes de la BD Forêt V2 (état 2014), en km², par commune.
- Taux d'un EPCI : feux de l'EPCI / surface de forêt de l'EPCI × 100. Les EPCI de moins de 5 km²
  de forêt seraient regroupés en une ligne « petites surfaces de forêt » (aucun en Côte-d'Or).
- Repère : taux de la Côte-d'Or entière (total des feux / total de la forêt × 100), pas la
  moyenne des taux des EPCI.
- Test de la fiche : un EPCI a nettement plus de feux qu'attendu avec le taux de la Côte-d'Or
  (test de Poisson unilatéral, seuil de 5 %, correction de Benjamini-Hochberg).

Utilisation (environnement activé, depuis la racine du dépôt, après src/construire_silver.py) :
    python dataviz/indicateur_5_feux_epci.py
"""

import json
import math
import sys
from pathlib import Path

import duckdb
import plotly.graph_objects as go
import requests

RACINE = Path(__file__).resolve().parent.parent
ENTREPOT = RACINE / "entrepot.duckdb"
ADMIN_EXPRESS = RACINE / "data" / "raw" / "admin_express"
SORTIE = Path(__file__).resolve().parent / "indicateur_5_feux_epci.html"

WFS = "https://data.geopf.fr/wfs/ows"
ENTETES = {"User-Agent": "Mozilla/5.0 (projet etudiant feux de foret BFC)"}

DEPARTEMENT = "21"
DEBUT, FIN = 2015, 2025  # D021
FORET_MIN_KM2 = 5.0      # fiche : en dessous, EPCI regroupés en « petites surfaces de forêt »
SEUIL = 0.05             # test de Poisson unilatéral, après Benjamini-Hochberg
FEUX_MIN_H1 = 11         # fiche : au moins 1 feu par an en moyenne dans les EPCI prioritaires

COULEUR_PRIORITAIRE = "#f47230"  # mis en évidence
COULEUR_AUTRES = "#bdbdbd"       # en retrait
TEXTE, TEXTE_SECONDAIRE = "#191919", "#666666"


def nombre(x: float, decimales: int = 1) -> str:
    """Nombre écrit à la française : 3,5 ou 3 378."""
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def n_feux(n: int) -> str:
    """« 1 feu », « 0 feu », « 2 feux »."""
    return f"{n} feu" if n < 2 else f"{n} feux"


def fichier_communes() -> Path:
    """Fichier des communes de Côte-d'Or de l'édition la plus récente d'Admin Express."""
    fichiers = sorted(ADMIN_EXPRESS.glob(f"communes_20[2-9][0-9]_{DEPARTEMENT}.geojson"))
    if not fichiers:
        sys.exit("Admin Express introuvable : lancer d'abord python src/charger_admin_express.py --departement 21")
    return fichiers[-1]


def epci_des_communes(fichier: Path) -> dict[str, str]:
    """Code INSEE de chaque commune -> SIREN de son EPCI (une commune n'est que dans un EPCI)."""
    objets = json.loads(fichier.read_text(encoding="utf-8"))["features"]
    rattachement = {}
    for objet in objets:
        p = objet["properties"]
        sirens = [s for s in (p.get("codes_siren_des_epci") or "").split("/") if s]
        if len(sirens) != 1:
            sys.exit(f"Commune {p['code_insee']} : {len(sirens)} EPCI dans Admin Express, 1 attendu.")
        rattachement[p["code_insee"]] = sirens[0]
    return rattachement


def noms_epci(edition: str, sirens: set[str]) -> dict[str, str]:
    """Nom de chaque EPCI ; le télécharge depuis l'IGN si le fichier est absent ou incomplet."""
    fichier = ADMIN_EXPRESS / f"epci_{edition}_{DEPARTEMENT}.geojson"
    if not fichier.exists():
        liste = ",".join(f"'{s}'" for s in sorted(sirens))
        reponse = requests.get(WFS, params={
            "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
            "TYPENAMES": f"ADMINEXPRESS-COG.{edition}:epci", "OUTPUTFORMAT": "application/json",
            "PROPERTYNAME": "code_siren,nom_officiel,nature", "CQL_FILTER": f"code_siren IN ({liste})",
        }, headers=ENTETES, timeout=120)
        reponse.raise_for_status()
        recus = {o["properties"]["code_siren"] for o in reponse.json()["features"]}
        if recus != sirens:
            sys.exit(f"EPCI reçus de l'IGN : {len(recus)}, attendus : {len(sirens)}. Rien n'est écrit.")
        temporaire = fichier.with_name(fichier.name + ".tmp")
        temporaire.write_bytes(reponse.content)
        temporaire.replace(fichier)
        print(f"Noms des EPCI téléchargés : {fichier}")
    objets = json.loads(fichier.read_text(encoding="utf-8"))["features"]
    noms = {o["properties"]["code_siren"]: o["properties"]["nom_officiel"] for o in objets}
    if not sirens <= noms.keys():
        sys.exit(f"{fichier.name} incomplet : le supprimer pour le retélécharger.")
    return noms


def poisson_au_moins(k: int, attendu: float) -> float:
    """Probabilité d'avoir au moins k feux quand on en attend « attendu » (loi de Poisson)."""
    terme, cumul = math.exp(-attendu), 0.0
    for i in range(k):
        cumul += terme
        terme *= attendu / (i + 1)
    return max(0.0, 1.0 - cumul)


def benjamini_hochberg(p: list[float]) -> list[float]:
    """p-valeurs corrigées pour plusieurs tests à la fois (Benjamini-Hochberg)."""
    n = len(p)
    ordre = sorted(range(n), key=lambda i: p[i])
    corrigees, minimum = [0.0] * n, 1.0
    for rang in range(n, 0, -1):
        i = ordre[rang - 1]
        minimum = min(minimum, p[i] * n / rang)
        corrigees[i] = minimum
    return corrigees


def charger() -> dict:
    """Feux, forêt, taux, nombre attendu et test de chaque EPCI de Côte-d'Or."""
    if not ENTREPOT.exists():
        sys.exit("Entrepôt introuvable : lancer d'abord python src/construire_silver.py")
    communes = fichier_communes()
    edition = communes.stem.split("_")[1]
    rattachement = epci_des_communes(communes)
    noms = noms_epci(edition, set(rattachement.values()))

    con = duckdb.connect(str(ENTREPOT), read_only=True)
    con.execute("CREATE TEMP TABLE rattachement (code_insee VARCHAR, siren VARCHAR)")
    con.executemany("INSERT INTO rattachement VALUES (?, ?)", list(rattachement.items()))
    sans_epci = con.sql(f"""
        SELECT COUNT(*) FROM dim_commune c ANTI JOIN rattachement r USING (code_insee)
        WHERE c.code_departement = '{DEPARTEMENT}'
    """).fetchall()[0][0]
    total_feux, feux_sans_epci = con.sql(f"""
        SELECT COUNT(*), COUNT(*) FILTER (WHERE r.siren IS NULL)
        FROM fait_feu f LEFT JOIN rattachement r USING (code_insee)
        WHERE f.code_departement = '{DEPARTEMENT}' AND f.annee BETWEEN {DEBUT} AND {FIN}
    """).fetchall()[0]
    lignes = con.sql(f"""
        WITH feux AS (
            SELECT code_insee, COUNT(*) AS n FROM fait_feu
            WHERE code_departement = '{DEPARTEMENT}' AND annee BETWEEN {DEBUT} AND {FIN}
            GROUP BY 1
        )
        SELECT r.siren, SUM(COALESCE(f.n, 0))::INTEGER, SUM(c.surface_foret_km2)
        FROM rattachement r
        JOIN dim_commune c USING (code_insee)
        LEFT JOIN feux f USING (code_insee)
        GROUP BY 1
    """).fetchall()
    con.close()
    if sans_epci or feux_sans_epci:
        sys.exit(f"{sans_epci} communes et {feux_sans_epci} feux sans EPCI : vérifier l'édition d'Admin Express.")

    # EPCI de moins de 5 km² de forêt : une seule ligne « petites surfaces de forêt » (fiche)
    epci, petits = [], [0, 0.0, 0]
    for siren, feux, foret in lignes:
        if foret >= FORET_MIN_KM2:
            epci.append({"nom": noms[siren], "feux": feux, "foret": foret})
        else:
            petits = [petits[0] + feux, petits[1] + foret, petits[2] + 1]
    if petits[2]:
        epci.append({"nom": f"petites surfaces de forêt ({petits[2]} EPCI)", "feux": petits[0], "foret": petits[1]})

    feux_cd = sum(e["feux"] for e in epci)
    foret_cd = sum(e["foret"] for e in epci)
    reference = feux_cd / foret_cd * 100
    for e in epci:
        e["taux"] = e["feux"] / e["foret"] * 100
        e["attendu"] = e["foret"] * reference / 100
        e["p"] = poisson_au_moins(e["feux"], e["attendu"])
    for e, p in zip(epci, benjamini_hochberg([e["p"] for e in epci])):
        e["p_corrigee"] = p
        e["prioritaire"] = p < SEUIL
    epci.sort(key=lambda e: e["taux"], reverse=True)
    return {"epci": epci, "reference": reference, "feux": feux_cd, "foret": foret_cd,
            "total_feux": total_feux, "edition": edition}


def graphique(r: dict) -> go.Figure:
    """EPCI classés du plus touché au moins touché, taux de la Côte-d'Or en repère."""
    epci = r["epci"][::-1]  # Plotly dessine de bas en haut : le plus touché en haut
    prioritaires = [e for e in r["epci"] if e["prioritaire"]]
    figure = go.Figure(go.Bar(
        orientation="h", y=[e["nom"] for e in epci], x=[e["taux"] for e in epci],
        marker_color=[COULEUR_PRIORITAIRE if e["prioritaire"] else COULEUR_AUTRES for e in epci],
        marker_line_width=0,
        customdata=[[e["feux"], nombre(e["foret"]), nombre(e["attendu"])] for e in epci],
        hovertemplate="%{y}<br>%{x:.1f} feux pour 100 km² de forêt<br>"
                      "%{customdata[0]} feux pour %{customdata[1]} km² de forêt "
                      "(%{customdata[2]} attendus)<extra></extra>",
    ))
    # Étiquettes au bout de la barre, ou à droite du repère si la barre est plus courte que lui
    marge = max(e["taux"] for e in epci) * 0.01
    figure.add_trace(go.Scatter(
        y=[e["nom"] for e in epci], x=[max(e["taux"], r["reference"]) + marge for e in epci],
        mode="text", textposition="middle right", textfont={"size": 12, "color": TEXTE_SECONDAIRE},
        text=[f"{nombre(e['taux'])}  ({n_feux(e['feux'])}, {nombre(e['foret'])} km²)" for e in epci],
        hoverinfo="skip", cliponaxis=False,
    ))
    figure.add_vline(x=r["reference"], line_dash="dash", line_color=TEXTE, line_width=1.5)
    figure.add_annotation(
        x=r["reference"], y=1, xref="x", yref="paper", yanchor="bottom", xanchor="left", showarrow=False,
        text=f" Côte-d'Or : {nombre(r['reference'])}", font={"size": 12, "color": TEXTE},
    )
    n = len(prioritaires)
    titre = (
        f"<b>{n} EPCI sur {len(r['epci'])} ont nettement plus de feux que la Côte-d'Or "
        f"pour leur surface de forêt</b>"
        f"<br><span style='font-size:14px;color:{TEXTE_SECONDAIRE}'>"
        f"feux de forêt pour 100 km² de forêt, {DEBUT}-{FIN} · "
        f"Côte-d'Or : {r['feux']} feux pour {nombre(r['foret'], 0)} km² de forêt, "
        f"soit {nombre(r['reference'])}</span>"
    )
    figure.update_layout(
        title={"text": titre, "x": 0, "xanchor": "left", "font": {"size": 20, "color": TEXTE}},
        template="plotly_white", bargap=0.25, showlegend=False,
        height=260 + 30 * len(epci), margin={"l": 60, "r": 40, "t": 110, "b": 150},
        xaxis={"title": f"Feux de forêt pour 100 km² de forêt ({DEBUT}-{FIN})", "gridcolor": "#ececec",
               "zeroline": False, "range": [0, max(e["taux"] for e in epci) * 1.45]},
        yaxis={"automargin": True},
        font={"family": "Arial, sans-serif", "color": TEXTE},
    )
    note = (
        f"<span style='color:{COULEUR_PRIORITAIRE}'>■</span> nettement plus de feux qu'attendu avec le taux "
        f"de la Côte-d'Or (test de Poisson, seuil de 5 %, correction de Benjamini-Hochberg)   "
        f"<span style='color:{COULEUR_AUTRES}'>■</span> autres EPCI<br>"
        "Les feux se regroupent pendant les périodes sèches : le test surestime un peu la netteté des écarts.<br>"
        "Feu rattaché à la commune de l'alerte · forêts fermées et ouvertes de la BD Forêt V2 (état 2014).<br>"
        f"Source : BDIFF, BD Forêt V2 et Admin Express {r['edition']} (IGN), couche silver, calcul du groupe. "
        "Fiche : kpi/indicateurs/fiche-kpi-h1.md."
    )
    figure.add_annotation(x=0, y=0, xref="paper", yref="paper", xanchor="left", yanchor="top", yshift=-60,
                          align="left", showarrow=False, text=note,
                          font={"size": 12, "color": TEXTE_SECONDAIRE})
    return figure


def main() -> None:
    """Calcule l'indicateur, affiche les résultats et enregistre le graphique."""
    r = charger()
    print(f"Indicateur 5 (H1), Côte-d'Or {DEBUT}-{FIN} : {r['feux']} feux sur {r['total_feux']}, "
          f"{nombre(r['foret'])} km² de forêt, taux de référence {nombre(r['reference'], 2)} pour 100 km²")
    for e in r["epci"]:
        marque = "  PRIORITAIRE" if e["prioritaire"] else ""
        print(f"  {e['nom']} : {n_feux(e['feux'])} / {nombre(e['foret'])} km² = {nombre(e['taux'])} "
              f"(attendu {nombre(e['attendu'])}, p corrigée {e['p_corrigee']:.2g}){marque}")
    prioritaires = [e for e in r["epci"] if e["prioritaire"]]
    feux_prioritaires = sum(e["feux"] for e in prioritaires)
    print(f"EPCI prioritaires : {len(prioritaires)}, {feux_prioritaires} feux "
          f"(critère de la fiche : au moins {FEUX_MIN_H1})")
    graphique(r).write_html(SORTIE, include_plotlyjs="cdn", full_html=True)
    print(f"Graphique : {SORTIE}")


if __name__ == "__main__":
    main()
