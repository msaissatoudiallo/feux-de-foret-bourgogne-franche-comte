"""Maquette de l'application SDIS 21 : une page HTML à onglets, un onglet par future
page Streamlit (st.tabs), pour présenter l'étude à un public non technique (pompiers).

Chaque onglet suit la même structure : la question du SDIS, la réponse en titre
(un message, un chiffre clé en pastille), le visuel qui la porte, une ligne « À noter »
honnête, puis la recommandation qui en découle. Le ROI n'est pas traité ici (plus tard).

Onglets :
  Accueil       la question, le verdict, les 4 recommandations
  1 L'indice    l'indice annonce-t-il les feux ? (Q2, indicateur 3)
  2 Le seuil    à partir de quel niveau lancer le dispositif ? (Q3, indicateur 6) - curseur
  3 Le budget   combien de jours prévoir ? (Q9, indicateur 2) - graphique interactif
  4 Les communes  où surveiller ? (Q8, indicateur 7) - carte interactive (Leaflet)
  5 Le printemps  que faire des feux que l'indice ne voit pas ? (Q4, Q5, indicateurs 1 et 4)

Données : couche silver (entrepot.duckdb, lecture seule) en attendant la couche gold
(PR #292). Tous les chiffres sont calculés ici, jamais tapés à la main.
Règles du projet : D005 (aucun nombre de feux par commune), D031 (« 21,3 (plutôt
jaune) », jamais « danger élevé » seul).

Utilisation : python maquette_sdis21.py  ->  maquette_sdis21.html
"""

import json
from pathlib import Path
from statistics import median

import duckdb
import plotly.graph_objects as go
# Plotly est intégré dans la page : elle s'ouvre comme un simple fichier, sans serveur.
from plotly.offline import get_plotlyjs

# La carte et ses calculs existent déjà dans le visuel 1 : on les réutilise au lieu de
# les recopier, pour qu'un seul endroit définisse les communes à fort enjeu.
import geopandas as gpd
from visuel_1_carte import (ENTREPOT, CONTOURS, ROUGE, ROUGE_PALE, ENCRE, GRIS, PISTE,
                            calculer, fr, lire_communes)

SORTIE = Path(__file__).resolve().parent / "maquette_sdis21.html"

COTE_D_OR = "21"
DEBUT, FIN = 2015, 2025            # période commune des fiches (D021)
SEUIL = 21.3                       # seuil proposé, « plutôt jaune » (D031)
BUDGET_ANNEE = 2027                # saison de la commande

# Version 2 des recommandations (Jane, kpi/recommandations.md, ticket #301, 10/12).
# Prix d'une journée de dispositif : SUPPOSÉ par l'équipe, demandé au SDIS (D009). Il sert
# seulement à traduire des jours en euros ; c'est le premier chiffre à faire confirmer.
PRIX_JOUR = 850
PRIX_PATROUILLE = PRIX_JOUR / 2    # une journée compte déjà 2 patrouilles (même base, kpi/roi.md)
BUDGET_PRUDENT = 37                # budget plus prudent proposé dans la recommandation 2 (objectif O2)
MAX_FEUX_PRINTEMPS = 15            # objectif O4 : jamais plus de 15 feux de mars-avril dans une année
# Les 3 secteurs de la recommandation 3 (D037) : les EPCI que l'indicateur 5 retient (nettement
# plus de feux qu'attendu pour leur surface de forêt). Les noms ne sont pas dans l'entrepôt :
# ils sont écrits ici, rattachés à leur numéro SIREN (vérifié : Dijon, Beaune, Nuits-Saint-Georges).
# SIREN -> (nom dans les textes, nom court écrit sur la carte).
SECTEURS = {"242100410": ("Dijon Métropole", "Dijon Métropole"),
            "200006682": ("la communauté d'agglomération de Beaune", "Beaune"),
            "200070894": ("Gevrey-Chambertin et Nuits-Saint-Georges", "Gevrey-Nuits")}

# Couleurs des classes d'indice : elles suivent à peu près la Météo des forêts, sans
# prétendre la recopier (elle n'existe que depuis 2024, D031).
CLASSES = [  # (borne basse, borne haute, libellé, couleur)
    (0, 11.2, "IFM sous 11,2 (vert)", "#3E9B5B"),
    (11.2, 21.3, "IFM de 11,2 à 21,3", "#B5BE45"),
    (21.3, 38, "IFM de 21,3 à 38 (plutôt jaune)", "#E6BF5C"),  # jaune doux (Melvyn, 10/12)
    (38, 999, "IFM 38 et plus (plutôt orange)", "#E8772E"),
]
VERT_PRINTEMPS, VERT_TEXTE = "#1BAF7A", "#12805A"   # entité « printemps » (texte : variante lisible)
# Retour du prof (2026-12-09) : le chiffre clé prend la couleur de l'indice dont il parle
# (orange pour l'onglet 1, jaune pour les onglets 2 et 3, vert pour l'onglet 5). Un jaune vif
# se lit mal en texte sur fond blanc : le texte utilise un jaune foncé, la pastille un jaune
# vif avec un texte noir.
JAUNE, JAUNE_TEXTE, JAUNE_PALE = "#EDB021", "#946800", "#F8E7B5"
ORANGE, ORANGE_TEXTE = "#E8772E", "#B8541A"


# =============================================================================
# Données
# =============================================================================

def lire_jours(con: duckdb.DuckDBPyConnection) -> list[tuple]:
    """Un IFM par département et par jour (moyenne des mailles dont le centre est dans
    le département, comme les fiches) et s'il y a eu au moins un feu ce jour-là."""
    return con.execute(
        """
        WITH i AS (
            SELECT m.code_departement AS dep, i.date AS jour, avg(i.ifm) AS ifm
            FROM fait_ifm_jour i JOIN dim_maille m USING (id_maille)
            WHERE m.code_departement IN (SELECT code_departement FROM dim_departement WHERE est_bfc)
            GROUP BY ALL
        ),
        f AS (SELECT code_departement AS dep, date_alerte AS jour, count(*) AS n FROM fait_feu GROUP BY ALL)
        SELECT i.dep, i.jour, i.ifm, coalesce(f.n, 0) > 0 AS feu
        FROM i LEFT JOIN f USING (dep, jour)
        """
    ).fetchall()


def calculer_indice(jours: list[tuple]) -> list[dict]:
    """Onglet 1 : pour chaque classe d'indice, part des jours de Côte-d'Or 2015-2025
    où au moins un feu est parti."""
    cote = [j for j in jours if j[0] == COTE_D_OR and DEBUT <= j[1].year <= FIN]
    resultat = []
    for bas, haut, libelle, couleur in CLASSES:
        dans = [j for j in cote if bas <= j[2] < haut]
        feux = sum(j[3] for j in dans)
        resultat.append({"libelle": libelle, "couleur": couleur, "jours": len(dans),
                         "feux": feux, "taux": 100 * feux / len(dans)})
    return resultat


def calculer_seuils(jours: list[tuple]) -> list[dict]:
    """Onglet 2 : pour chaque seuil possible, part des jours de feu de la région couverts
    (2015-2025, et 2023-2025 seules) et jours de dispositif par an en Côte-d'Or, séparés en
    jours où un feu est parti et jours sans feu (« mobilisés pour rien », demande du prof :
    montrer le coût autant que le gain)."""
    periode = [j for j in jours if DEBUT <= j[1].year <= FIN]
    feux = [j[2] for j in periode if j[3]]                                  # 530 jours de feu
    feux_recents = [j[2] for j in periode if j[3] and j[1].year >= 2023]    # 86 jours de feu
    cote = [(j[2], j[3]) for j in periode if j[0] == COTE_D_OR]             # 4 018 jours (IFM, feu)
    annees = FIN - DEBUT + 1
    # Seuils de 5 en 5 dixièmes, plus les limites de classes : le curseur s'arrête dessus.
    valeurs = sorted({round(s / 2, 1) for s in range(10, 121)} | {11.2, 21.3, 38.0})
    resultat = []
    for s in valeurs:
        declenches = [feu for v, feu in cote if v >= s]          # jours de dispositif en Côte-d'Or
        resultat.append({
            "seuil": s,
            "couverts": 100 * sum(v >= s for v in feux) / len(feux),
            "recents": 100 * sum(v >= s for v in feux_recents) / len(feux_recents),
            "jours_an": len(declenches) / annees,
            "avec_feu_an": sum(declenches) / annees,
            "sans_feu_an": (len(declenches) - sum(declenches)) / annees,
        })
    return resultat


def calculer_budget(jours: list[tuple]) -> dict:
    """Onglet 3 : jours d'été (juin-septembre) à IFM >= 21,3 en Côte-d'Or, 1996-2025,
    tendance par la pente de Sen (comme la fiche de l'indicateur 2) et budget 2027 :
    tendance + écart habituel (écart médian à la tendance), comme l'objectif O2."""
    par_ete = {}
    for dep, jour, ifm, _ in jours:
        if dep == COTE_D_OR and 6 <= jour.month <= 9:
            par_ete.setdefault(jour.year, 0)
            par_ete[jour.year] += ifm >= SEUIL
    histoire = {a: n for a, n in par_ete.items() if 1996 <= a <= 2025}
    x, y = list(histoire), list(histoire.values())
    # Pente de Sen : médiane des pentes entre toutes les paires d'années (résiste aux étés extrêmes).
    pente = median((y[j] - y[i]) / (x[j] - x[i]) for i in range(len(x)) for j in range(i + 1, len(x)))
    origine = median(yi - pente * xi for xi, yi in zip(x, y))
    tendance = origine + pente * BUDGET_ANNEE
    reserve = median(abs(yi - (origine + pente * xi)) for xi, yi in zip(x, y))
    return {"histoire": histoire, "ete_2026": par_ete.get(2026), "pente": pente, "origine": origine,
            "tendance": tendance, "reserve": reserve, "budget": round(tendance) + round(reserve),
            "moyenne": sum(y) / len(y)}


def calculer_printemps(con: duckdb.DuckDBPyConnection, jours: list[tuple]) -> dict:
    """Onglet 5 : feux de Côte-d'Or 2015-2025 par mois et par classe d'indice du jour (graphique
    empilé), et cause des feux partis un jour à IFM < 11,2 (vert). La cause (colonne nature de
    la BDIFF) est souvent vide : on compte les inconnues au lieu de les cacher."""
    ifm = {(j[0], j[1]): j[2] for j in jours}
    feux = con.execute(
        f"SELECT date_alerte, nature FROM fait_feu WHERE code_departement = '{COTE_D_OR}' "
        f"AND annee BETWEEN {DEBUT} AND {FIN}"
    ).fetchall()
    par_classe = [[0] * 12 for _ in CLASSES]      # une ligne par classe d'indice, une colonne par mois
    vert = vert_printemps = 0
    causes = {"humaine": 0, "naturelle": 0, "inconnue": 0}
    for date, nature in feux:
        valeur = ifm[(COTE_D_OR, date)]
        k = next(i for i, (bas, haut, _, _) in enumerate(CLASSES) if bas <= valeur < haut)
        par_classe[k][date.month - 1] += 1
        if valeur < 11.2:
            vert += 1
            vert_printemps += 3 <= date.month <= 5
            # « Involontaire (travaux / particulier) », « Accidentelle », « Malveillance » : humaine.
            causes["inconnue" if nature is None else "naturelle" if nature == "Naturelle" else "humaine"] += 1
    total = len(feux)
    # Feux de mars-avril de toute la région : la part de la Côte-d'Or sert d'objectif O4 (version 2).
    region_ma = con.execute(
        f"SELECT count(*) FROM fait_feu WHERE month(date_alerte) IN (3, 4) AND annee BETWEEN {DEBUT} AND {FIN} "
        "AND code_departement IN (SELECT code_departement FROM dim_departement WHERE est_bfc)").fetchall()[0][0]
    return {"par_classe": par_classe, "total": total, "vert": vert, "part_vert": 100 * vert / total,
            "region_ma": region_ma,
            "vert_printemps": vert_printemps, "mars_vert": par_classe[0][2],
            "mars": sum(c[2] for c in par_classe), "causes": causes}


def calculer_annees_communes(con: duckdb.DuckDBPyConnection) -> dict:
    """Onglet 4 : pour chaque commune, les années où au moins un feu y est parti, et par
    année le nombre de feux et de communes touchées du département. Répond au prof : la
    carte additionnait 11 ans ; on regarde maintenant une année à la fois.
    D005 : aucun nombre de feux par commune n'est affiché, seulement « au moins un feu »
    (à confirmer par l'équipe)."""
    lignes = con.execute(
        f"SELECT code_insee, annee FROM fait_feu WHERE code_departement = '{COTE_D_OR}' "
        f"AND annee BETWEEN {DEBUT} AND {FIN}"
    ).fetchall()
    par_commune = {}
    for code, annee in lignes:
        par_commune.setdefault(code, set()).add(annee)
    par_annee = {a: {"feux": sum(1 for _, x in lignes if x == a),
                     "communes": sum(1 for v in par_commune.values() if a in v)}
                 for a in range(DEBUT, FIN + 1)}
    return {"par_commune": {c: sorted(v) for c, v in par_commune.items()}, "par_annee": par_annee,
            "n_touchees": len(par_commune), "n_plusieurs": sum(len(v) >= 2 for v in par_commune.values())}


def calculer_secteurs(con: duckdb.DuckDBPyConnection) -> dict:
    """Onglet 4, recommandation 3 (D037) : feux de chacun des 3 secteurs par année, et communes
    de chaque secteur (pour dessiner son contour). Le rattachement commune -> EPCI vient de
    dim_commune (le même qu'Admin Express, utilisé par l'indicateur 5).
    D005 : on compte les feux par secteur (une vingtaine à une cinquantaine de communes),
    jamais par commune."""
    liste = ", ".join(f"'{s}'" for s in SECTEURS)
    feux = con.execute(
        f"SELECT c.code_epci, f.annee, count(*) FROM fait_feu f JOIN dim_commune c USING (code_insee) "
        f"WHERE f.code_departement = '{COTE_D_OR}' AND f.annee BETWEEN {DEBUT} AND {FIN} "
        f"AND c.code_epci IN ({liste}) GROUP BY ALL").fetchall()
    communes = con.execute(
        f"SELECT code_insee, code_epci FROM dim_commune WHERE code_epci IN ({liste})").fetchall()
    return {"feux": [(s, a, n) for s, a, n in feux], "communes": dict(communes)}


def resume_secteurs(feux: list[tuple]) -> dict:
    """Chiffres de la recommandation 3, à partir des feux par secteur et par année : total, par
    an, feux des deux années sèches (2020 et 2022) et années avec au moins un feu par secteur,
    comparées aux années où la Côte-d'Or en a eu."""
    total = sum(n for _, _, n in feux)
    return {"total": total, "par_an": total / (FIN - DEBUT + 1),
            "secs": sum(n for _, a, n in feux if a in (2020, 2022)),
            "annees": {s: len({a for x, a, _ in feux if x == s}) for s in SECTEURS}}


# =============================================================================
# Graphiques interactifs (Plotly : repris tels quels par st.plotly_chart)
# =============================================================================

POLICE = dict(family="Poppins, Segoe UI, sans-serif", color=ENCRE)
# Bulle de survol : sans couleur de texte imposée, Plotly reprend celle de la barre (jaune
# ou vert pâle), illisible sur fond blanc. Texte foncé et cadre gris pour qu'elle se détache.
BULLE = dict(bgcolor="white", bordercolor="#9A9591", font=dict(size=13, family="Poppins", color=ENCRE))


def figure_budget(b: dict) -> go.Figure:
    """Une barre par été (1996-2025) en jaune (jours au jaune ou plus), la tendance en trait
    foncé, le budget en point. Retours du prof : l'été 2026 en hachures était illisible
    (retiré) ; les étés à 0 jour ressemblaient à des données manquantes (le 0 est écrit)."""
    annees = list(b["histoire"])
    valeurs = list(b["histoire"].values())
    fig = go.Figure()
    fig.add_bar(x=annees, y=valeurs, marker_color=JAUNE_PALE, marker_line=dict(color=JAUNE, width=1),
                marker_cornerradius=3, name="Été",
                # Le 0 est écrit au pied de la barre : un été sans jour au jaune n'est pas un trou.
                text=["0" if v == 0 else "" for v in valeurs], textposition="outside",
                textfont=dict(size=11, color=GRIS), cliponaxis=False,
                hovertemplate="Été %{x} : <b>%{y} jours</b> au jaune ou plus<extra></extra>")
    xs = [1996, BUDGET_ANNEE]
    fig.add_scatter(x=xs, y=[b["origine"] + b["pente"] * a for a in xs], mode="lines",
                    line=dict(color=JAUNE_TEXTE, width=2.5), hoverinfo="skip")
    fig.add_scatter(x=[BUDGET_ANNEE], y=[b["budget"]], mode="markers+text",
                    marker=dict(size=11, color=ENCRE, line=dict(color="white", width=2.5)),
                    text=[f"Budget {BUDGET_ANNEE}<br><b>{b['budget']} jours</b>"], textposition="middle right",
                    textfont=dict(size=12, color=ENCRE, family="Poppins"),
                    hovertemplate=f"Budget proposé pour {BUDGET_ANNEE} : <b>%{{y}} jours</b><extra></extra>")
    fig.add_annotation(x=2003, y=b["histoire"][2003], text="canicule 2003", showarrow=False, yshift=12,
                       font=dict(size=11, color=GRIS))
    fig.update_layout(
        showlegend=False, height=340, margin=dict(l=8, r=8, t=10, b=8), bargap=0.25,
        plot_bgcolor="white", paper_bgcolor="white", font=POLICE,
        # Axes figés (fixedrange) : le prof a montré qu'un zoom libre décale le 0 et fausse la
        # lecture. La seule interaction gardée est utile : cliquer sur un été pour son détail.
        # Graduations choisies à la main : 1996 (premier été de la série, sinon on croit que les
        # années avant 2000 manquent), puis tous les 5 ans, et 2027 (l'année du budget).
        xaxis=dict(showgrid=False, tickfont=dict(size=11, color=GRIS), range=[1995.3, 2031.5],
                   tickvals=[1996, 2000, 2005, 2010, 2015, 2020, 2025, BUDGET_ANNEE], fixedrange=True),
        yaxis=dict(gridcolor=PISTE, zeroline=False, tickfont=dict(size=11, color=GRIS), fixedrange=True,
                   range=[0, max(valeurs) * 1.1],
                   title=dict(text="jours d'été au jaune ou plus", font=dict(size=11, color=GRIS))),
        hoverlabel=BULLE,
    )
    return fig


def figure_mois(p: dict) -> go.Figure:
    """Feux par mois, empilés selon la couleur de l'indice le jour du départ (demande du prof :
    un graphique empilé qui classe les départs). On y lit qu'en mars, tous les feux sont
    partis un jour vert, alors qu'en été ils partent surtout au jaune ou à l'orange."""
    mois = ["janv.", "févr.", "mars", "avril", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    noms = ["vert", "entre vert et jaune", "jaune", "orange"]
    fig = go.Figure()
    for (_, _, _, couleur), nom, valeurs in zip(CLASSES, noms, p["par_classe"]):
        fig.add_bar(x=mois, y=valeurs, name=f"Jour {nom}", marker_color=couleur,
                    hovertemplate=f"%{{x}}, jour {nom} : <b>%{{y}} feux</b><extra></extra>")
    totaux = [sum(c[i] for c in p["par_classe"]) for i in range(12)]
    # Le total du mois au-dessus de chaque barre, pour garder la lecture du graphique d'origine.
    fig.add_scatter(x=mois, y=totaux, mode="text", text=[t if t else "" for t in totaux],
                    textposition="top center", textfont=dict(size=11, color=ENCRE), hoverinfo="skip",
                    showlegend=False)
    fig.update_layout(barmode="stack", height=300, margin=dict(l=8, r=8, t=16, b=8), plot_bgcolor="white",
                      paper_bgcolor="white", font=POLICE, bargap=0.3,
                      legend=dict(orientation="h", y=-0.12, font=dict(size=11, color=GRIS)),
                      xaxis=dict(showgrid=False, tickfont=dict(size=11, color=GRIS), fixedrange=True),
                      yaxis=dict(visible=False, range=[0, max(totaux) * 1.18], fixedrange=True),
                      hoverlabel=BULLE)
    return fig


def html_plotly(fig: go.Figure, ident: str | None = None) -> str:
    """Fragment HTML d'une figure Plotly (bibliothèque chargée une seule fois dans l'en-tête).
    Pas de zoom ni de barre d'outils : le prof a demandé que seules les interactions utiles
    restent (survol pour lire une valeur, clic quand il met à jour un détail)."""
    return fig.to_html(full_html=False, include_plotlyjs=False, div_id=ident,
                       config={"displayModeBar": False, "scrollZoom": False, "responsive": True})


# =============================================================================
# Onglets (HTML)
# =============================================================================

def un_sur(taux: float) -> str:
    """Traduit un pourcentage en « 1 jour sur N » ou « N sur 10 », plus parlant."""
    return f"1 jour sur {round(100 / taux)}" if taux < 25 else f"{round(taux / 10)} jours sur 10"


def entete(numero: str, sujet: str, icone: str, question: str, titre: str) -> str:
    """En-tête commun à chaque onglet : bandeau, question du SDIS, titre-message."""
    return (f'<div class="kicker"><i class="fa-solid {icone}"></i>SDIS 21 · Feux de forêt · {numero} · {sujet}</div>'
            f'<div class="question">Votre question : <b>{question.replace(" ?", "&nbsp;?")}</b></div><h1>{titre}</h1>')


def recommandation(numero: int, conseil: str, details: list[tuple[str, str]], icone: str = "fa-truck-droplet",
                   a_valider: bool = False) -> str:
    """Encadré de la recommandation. Retour du prof : il doit se lire seul, comme un résumé de
    la page (rien qui n'ait pas été montré au-dessus), avec l'impact, le coût et un objectif
    chiffré. details = lignes (libellé, texte), par exemple ("Coût", "...").
    a_valider : la recommandation est encore discutée dans l'équipe, on l'écrit sur l'encadré."""
    lignes = "".join(f'<li><b>{libelle} :</b> {texte}</li>' for libelle, texte in details)
    mention = '<span class="a-valider">à valider par l\'équipe</span>' if a_valider else ""
    return (f'<div class="reco"><div class="badge"><i class="fa-solid {icone}"></i></div><div>'
            f'<div class="titre">Notre recommandation {numero}{mention}</div><p>{conseil}</p>'
            f'<ul>{lignes}</ul></div></div>')


def euros(x: float, arrondi: int = -3) -> str:
    """Montant arrondi à la française : 22 015 -> « 22 000 € » (le prix d'une journée est
    supposé : afficher les unités donnerait une fausse précision)."""
    return f"{fr(round(x, arrondi))} €"


def printemps_ma(p: dict) -> tuple[int, int]:
    """Feux de Côte-d'Or de mars-avril : total, et partis sous 21,3 (classes vert et
    vert-jaune). Calculé depuis le tableau par mois et par classe de l'onglet 5."""
    total = sum(ligne[2] + ligne[3] for ligne in p["par_classe"])
    sous = sum(ligne[2] + ligne[3] for (bas, _, _, _), ligne in zip(CLASSES, p["par_classe"]) if bas < SEUIL)
    return total, sous


def onglet_accueil(classes, seuil_choisi, b, a, p, sec) -> str:
    """Accueil : la question du SDIS, le verdict en une phrase, les 4 recommandations,
    chacune avec son gain et son coût (retour du prof : pas de publicité).
    Cartes à jour de la version 2 des recommandations (Jane, #301) : coût en euros, 3 secteurs
    au lieu de « pas de liste de communes », feux de mars-avril que l'indice ne voit pas."""
    ma, ma_sous = printemps_ma(p)
    cartes = [
        ("seuil", "fa-gauge-high", "Lancer le dispositif dès le jaune",
         f"Vos équipes déjà sur le terrain <b>{round(seuil_choisi['couverts'] / 10)} jours de feu sur 10</b>, "
         f"pour environ {fr(seuil_choisi['jours_an'])} jours par an (≈ {euros(seuil_choisi['jours_an'] * PRIX_JOUR)}), "
         f"dont <b>{fr(seuil_choisi['sans_feu_an'])} sans aucun feu</b>."),
        ("budget", "fa-calendar-days", f"Prévoir {b['budget']} jours au budget {BUDGET_ANNEE}",
         "Et décider au <b>" + str(b["budget"]) + "ᵉ jour</b> s'il faut prolonger : le danger monte."),
        ("communes", "fa-map-location-dot", "Surveiller 3 secteurs",
         f"<b>{sec['total']} des {sum(x['feux'] for x in a['par_annee'].values())} feux</b> dans Dijon Métropole, "
         "Beaune et Gevrey-Nuits : une patrouille de plus les jours de dispositif."),
        ("printemps", "fa-seedling", "Prévenir en mars-avril",
         f"<b>{ma_sous} des {ma} feux</b> de mars-avril partent sous 21,3 : l'indice ne les voit pas."),
    ]
    blocs = "".join(
        f'<button class="reco-carte" onclick="montrer(\'{cle}\')"><span class="num">{i}</span>'
        f'<i class="fa-solid {icone}"></i><b>{titre}</b><span>{texte}</span>'
        f'<em>Voir l\'onglet <i class="fa-solid fa-arrow-right"></i></em></button>'
        for i, (cle, icone, titre, texte) in enumerate(cartes, 1))
    ratio = classes[-1]["taux"] / classes[0]["taux"]
    return f"""
    <div class="kicker"><i class="fa-solid fa-helmet-safety"></i>SDIS 21 · Feux de forêt · Étude 2015-2025</div>
    <div class="question">Votre commande pour l'été {BUDGET_ANNEE} : <b>à partir de quel niveau de danger lancer
      le dispositif renforcé, et où concentrer vos moyens&nbsp;?</b></div>
    <h1>L'indice de danger annonce bien les feux,<br>mais il ne voit pas tout
      <span class="pastille">4 actions</span></h1>
    <div class="verdict">
      <div><i class="fa-solid fa-circle-check" style="color:#3E9B5B"></i><b>Ce qui marche :</b> un jour à l'orange
        connaît un feu environ {round(ratio, -1):.0f} fois plus souvent qu'un jour au vert, et le lien tient même à saison égale.</div>
      <div><i class="fa-solid fa-triangle-exclamation" style="color:#E8772E"></i><b>La limite :</b> aucun niveau
        ne couvre la plupart des feux sans mobiliser vos équipes trop souvent, et {round(p['part_vert'])} % des
        feux partent par un jour vert.</div>
    </div>
    <div class="grille-reco">{blocs}</div>
    <div class="source">Côte-d'Or et Bourgogne-Franche-Comté, 2015 à 2025 · feux : base nationale BDIFF ·
      indice : Copernicus (indice forêt météo, IFM), traduit en couleurs par la Météo des forêts.</div>"""


def onglet_indice(classes) -> str:
    """Onglet 1 : taux de jours de feu par classe d'indice, en barres colorées comme l'échelle."""
    plus_haut = max(c["taux"] for c in classes)
    lignes = "".join(
        f'<div class="classe"><div class="lib">{c["libelle"]}</div>'
        f'<div class="piste"><div class="barre" style="width:{max(c["taux"] / plus_haut * 100, 1.5):.1f}%;'
        f'background:{c["couleur"]}"></div></div>'
        f'<div class="val"><b>{un_sur(c["taux"])}</b><span>{fr(c["taux"], 1)} % · {c["jours"]} jours en 11 ans</span></div></div>'
        for c in classes)
    orange = classes[-1]
    return (entete("1/5", "L'indice", "fa-temperature-high", "l'indice de danger annonce-t-il vraiment les feux ?",
                    "Plus l'indice monte, plus les feux partent :<br>"
                    f"<span class='entite vert'>{un_sur(classes[0]['taux'])}</span> au vert, "
                    f"<span class='entite orange'>{round(orange['taux'] / 10)} sur 10</span> à l'orange")
            + f'<div class="etiquette">Part des jours où au moins un feu de forêt est parti, Côte-d\'Or</div>'
            + f'<div class="classes">{lignes}</div>'
            + f"""<div class="noter"><b>À noter :</b> ce n'est pas seulement parce qu'il fait chaud l'été. En comparant
              des jours du même mois, l'indice annonce toujours les feux (vérifié par notre modèle).</div>"""
            + recommandation(1, "S'appuyer sur l'indice pour lancer le dispositif renforcé : plus il monte, plus "
                             "les feux partent.",
                             [("Limite", f"les jours à l'orange sont rares ({orange['jours']} en 11 ans) ; "
                                         "le niveau de déclenchement reste à choisir, voir l'onglet <b>2 Le seuil</b>")],
                             "fa-gauge-high"))


# Bleu marine de la tenue des sapeurs-pompiers (arrêté du 8 avril 2015 ; teinte approchée,
# l'arrêté ne donne pas de code couleur) et jaune des bandes réfléchissantes. Utilisés
# seulement sur la jauge des équipes (onglet 2), à la demande de Melvyn : pas ailleurs.
MARINE = "#1F3354"
BANDE = "#D8E36A"


def isotype_pompiers(part: float) -> str:
    """Rangée de 10 petits pompiers (casque, tête, veste à deux bandes) : chacun vaut 10 % des
    jours de feu ; le dernier est rempli en partie. Même mécanique que isotype() (un pompier
    gris dessous, un pompier en tenue par-dessus, coupé à la largeur voulue) pour que le
    curseur le fasse varier avec la même fonction JavaScript."""
    def dessin(tenue: str, bandes: str) -> str:
        # Dessin de 24 x 30 : casque arrondi avec visière, tête, veste avec deux bandes.
        return (f'<svg viewBox="0 0 24 30" width="24" height="30">'
                f'<path d="M6 8 Q6 2 12 2 Q18 2 18 8 Z" fill="{tenue}"/>'
                f'<rect x="4.5" y="7.5" width="15" height="2" rx="1" fill="{tenue}"/>'
                f'<circle cx="12" cy="12.5" r="3" fill="{tenue}"/>'
                f'<path d="M4 30 V20 Q4 16 9 16 H15 Q20 16 20 20 V30 Z" fill="{tenue}"/>'
                f'<rect x="4" y="22" width="16" height="1.6" fill="{bandes}"/>'
                f'<rect x="4" y="25.5" width="16" height="1.6" fill="{bandes}"/></svg>')
    cases = []
    for i in range(10):
        remplissage = max(0.0, min(1.0, part / 10 - i)) * 100
        cases.append(f'<span class="picto">{dessin("#E9E5E0", "#E9E5E0")}'
                     f'<span class="plein" style="width:{remplissage:.0f}%">{dessin(MARINE, BANDE)}</span></span>')
    return "".join(cases)


def onglet_seuil(seuils, choisi) -> str:
    """Onglet 2 : curseur interactif. Le SDIS choisit un niveau et voit le gain (jours de feu
    où ses équipes sont déjà en place) et le coût (jours de dispositif, dont ceux sans aucun
    feu). Retour du prof : montrer les deux, pas seulement le gain. Données dans la page (JSON)."""
    donnees = json.dumps([[s["seuil"], round(s["couverts"], 1), round(s["recents"], 1), round(s["jours_an"], 1),
                           round(s["avec_feu_an"], 1), round(s["sans_feu_an"], 1)] for s in seuils])
    index = next(i for i, s in enumerate(seuils) if s["seuil"] == SEUIL)
    equipes = isotype_pompiers(choisi["couverts"])
    return (entete("2/5", "Le seuil", "fa-gauge-high", "à partir de quel niveau lancer le dispositif renforcé ?",
                    f"Au jaune, vos équipes sont prêtes <span class='entite jaune'>{round(choisi['couverts'] / 10)} jours "
                    f"de feu sur 10</span>,<br>mais mobilisées {fr(choisi['sans_feu_an'])} jours par an sans aucun feu "
                    f"<span class='pastille jaune'>{fr(choisi['jours_an'])} jours par an</span>")
            + f"""
    <div class="curseur">
      <div class="etiquette">Faites varier le niveau de déclenchement (indice IFM)</div>
      <input type="range" id="seuil" min="0" max="{len(seuils) - 1}" value="{index}" step="1">
      <div class="graduation"><span>bas : on sort souvent</span><span>haut : on sort rarement</span></div>
    </div>
    <div class="deux">
      <div class="tuile">
        <div class="etiquette">Niveau choisi</div>
        <div class="gros" id="v-seuil"></div><div class="petit" id="v-couleur"></div>
      </div>
      <div class="tuile">
        <div class="etiquette">Ce que vous gagnez : jours de feu où vos équipes sont déjà en place (région)</div>
        <div id="v-equipes" class="equipes">{equipes}</div>
        <div class="gros" id="v-couverts" style="color:{MARINE}"></div>
        <div class="petit" id="v-recents"></div>
      </div>
      <div class="tuile">
        <div class="etiquette">Ce que ça coûte : jours de dispositif par an (Côte-d'Or)</div>
        <div class="gros" id="v-jours"></div>
        <!-- Barre en deux parties : jours où un feu est parti / jours sans aucun feu. -->
        <div class="cout"><div class="avec" id="v-avec"></div><div class="sans" id="v-sans"></div></div>
        <div class="legende-cout"><span class="l-avec" id="t-avec"></span><span class="l-sans" id="t-sans"></span></div>
      </div>
    </div>
    <div class="noter"><b>À noter :</b> c'est un compromis. Plus le niveau est bas, plus vos équipes sont prêtes,
      mais plus elles sont mobilisées des jours où rien ne se passe, au risque d'être fatiguées le jour où il y
      a vraiment un feu. Les jours de feu sont comptés dans toute la région, car la Côte-d'Or seule en a trop peu.</div>
    <script>
      const SEUILS = {donnees};
      function couleur(s) {{ return s < 11.2 ? "plutôt vert" : s < 21.3 ? "entre vert et jaune"
                              : s < 38 ? "plutôt jaune" : "plutôt orange ou plus"; }}
      function remplirEquipes(part) {{
        document.querySelectorAll('#v-equipes .plein').forEach((el, i) => {{
          el.style.width = Math.max(0, Math.min(1, part / 10 - i)) * 100 + '%'; }});
      }}
      function majSeuil() {{
        const [s, couv, rec, jours, avec, sans] = SEUILS[document.getElementById('seuil').value];
        const f = x => x.toLocaleString('fr-FR', {{maximumFractionDigits: 1}});
        document.getElementById('v-seuil').textContent = 'IFM ' + f(s);
        document.getElementById('v-couleur').textContent = couleur(s);
        document.getElementById('v-couverts').textContent = Math.round(couv / 10) + ' sur 10 (' + f(couv) + ' %)';
        document.getElementById('v-recents').textContent = 'sur les 3 dernières années : ' + Math.round(rec / 10) + ' sur 10';
        document.getElementById('v-jours').textContent = f(jours) + ' jours';
        // Les deux parts de la barre de coût, en proportion des jours de dispositif.
        document.getElementById('v-avec').style.width = (jours ? avec / jours * 100 : 0) + '%';
        document.getElementById('v-sans').style.width = (jours ? sans / jours * 100 : 0) + '%';
        document.getElementById('t-avec').textContent = f(avec) + ' avec un feu';
        document.getElementById('t-sans').textContent = f(sans) + ' sans aucun feu';
        remplirEquipes(couv);
      }}
      document.getElementById('seuil').addEventListener('input', majSeuil);
      majSeuil();
    </script>"""
            + recommandation(1, "Lancer le dispositif renforcé dès que l'indice atteint <b>21,3 (le jaune, le plus "
                             "souvent)</b>, comme un élément de votre décision et non comme une règle automatique.",
                             [("Impact", f"vos équipes déjà en place environ {round(choisi['couverts'] / 10)} jours de feu "
                                         f"sur 10 ({fr(choisi['couverts'])} %), {round(choisi['recents'] / 10)} sur 10 ces 3 dernières années"),
                              ("Coût", f"environ {fr(choisi['jours_an'])} jours de dispositif par an, dont "
                                       f"{fr(choisi['sans_feu_an'])} sans aucun feu"),
                              # Objectif O1 du dossier (kpi/attribution.md), proposition de l'équipe (D009).
                              ("Objectif 2027-2029", "au moins 45 % des jours de feu couverts, avec au plus 30 jours de "
                                                     "dispositif par an (proposition de l'équipe, à revoir quand le coût "
                                                     "d'une journée sera connu)")],
                             "fa-gauge-high"))


def onglet_budget(b, figure, choisi) -> str:
    """Onglet 3 : les étés de 1996 à 2025, la tendance et le budget 2027. Cliquer sur un été
    affiche son détail à côté (seule interaction gardée, demande du prof)."""
    jours_par_an = round(1 / b["pente"]) if b["pente"] > 0 else None
    depasse = sum(n > b["budget"] for a, n in b["histoire"].items() if a >= DEBUT)
    recents = [n for a, n in b["histoire"].items() if a >= FIN - 9]          # les 10 derniers étés
    moyenne_recente = sum(recents) / len(recents)
    part_sans_feu = choisi["sans_feu_an"] / choisi["jours_an"]
    depasse_prudent = sum(n > BUDGET_PRUDENT for a, n in b["histoire"].items() if a >= DEBUT)
    return (entete("3/5", "Le budget", "fa-calendar-days", f"combien de jours de dispositif prévoir pour {BUDGET_ANNEE} ?",
                    f"Le danger monte : <span class='entite jaune'>+1 jour</span> au jaune ou plus<br>tous les {jours_par_an} ans "
                    f"<span class='pastille jaune'>{b['budget']} jours en {BUDGET_ANNEE}</span>")
            + '<div class="etiquette">Jours d\'été (juin à septembre) où l\'indice a atteint 21,3 (plutôt jaune), Côte-d\'Or. '
              '<b>Cliquez sur un été</b> pour le comparer au budget.</div>'
            + f'<div class="cadre-graphe">{figure}</div>'
            + f'<div class="detail-ete" id="detail-ete">Cliquez sur une barre : le détail de l\'été s\'affiche ici.</div>'
            + f"""<script>
              // Clic sur une barre : l'été choisi est comparé au budget proposé.
              document.getElementById('graphe-budget').on('plotly_click', e => {{
                const p = e.points[0]; if (p.curveNumber !== 0) return;
                const ecart = p.y - {b['budget']};
                document.getElementById('detail-ete').innerHTML = '<b>Été ' + p.x + ' : ' + p.y + ' jours</b> au jaune ou plus, '
                  + (ecart > 0 ? '<b>' + ecart + ' jours de plus</b> que le budget de {b['budget']} jours : la rallonge aurait servi.'
                     : 'dans le budget de {b['budget']} jours.');
              }});
            </script>"""
            + f"""<div class="noter"><b>À noter :</b> {b['budget']} jours = la tendance pour {BUDGET_ANNEE}
              ({fr(b['tendance'])} jours) plus une réserve de {fr(b['reserve'])} jours. C'est moins que la moyenne des
              10 derniers étés ({fr(moyenne_recente)} jours) : sur 2015-2025, {depasse} étés sur 11 auraient dépassé
              {b['budget']} jours, et l'été 2026 en compte déjà {b['ete_2026']} de juin à août. Les étés 2007 et 2008
              n'ont eu aucun jour au jaune : ce ne sont pas des données manquantes.</div>"""
            + recommandation(2, f"Inscrire <b>{b['budget']} jours</b> au budget {BUDGET_ANNEE}. <b>Au {b['budget']}ᵉ jour</b>, "
                             "décider de prolonger (avec une rallonge) ou de relever le niveau jusqu'à la fin de l'été.",
                             [("Impact", "un budget qui suit la hausse du danger, recalculé chaque année"),
                              # Version 2 (Jane, #301) : le coût en euros, au prix supposé d'une journée.
                              # Part sans feu calculée sur l'année entière 2015-2025 (onglet 2), pas sur l'été seul.
                              ("Coût", f"environ {euros(b['budget'] * PRIX_JOUR, -2)} ({b['budget']} jours à "
                                       f"{fr(PRIX_JOUR)} €, prix supposé), plus la rallonge ; au niveau 21,3, environ "
                                       f"{round(part_sans_feu * 10)} jours de dispositif sur 10 se passent sans aucun feu"),
                              ("Limite", f"{depasse} étés sur 11 auraient dépassé ce budget : la rallonge sera "
                                         "probablement nécessaire un été sur deux"),
                              ("Plus prudent", f"{BUDGET_PRUDENT} jours, dépassés seulement {depasse_prudent} étés sur 11, "
                                               "mais au-delà des 30 jours par an de la recommandation 1 : le choix "
                                               "vous revient")],
                             "fa-calendar-days"))


def carte_annees(r: dict, a: dict, ident: str = "carte-annees", annee: int | list[int] = FIN,
                 contours: Path = CONTOURS, departement: Path | None = None,
                 secteurs: Path | None = None) -> str:
    """Carte Leaflet des communes, une année à la fois : une commune est en rouge si au moins
    un feu y est parti l'année choisie par le curseur (retour du prof : la somme de 11 ans
    laissait croire que les feux partent chaque année aux mêmes endroits).
    Même fond et même survol que carte_leaflet() du visuel 1 ; aucun nombre de feux par
    commune (D005), seulement les années où il y en a eu au moins un.
    Application : contours et departement pointent vers les fichiers déjà allégés de
    donnees/ (exporter_donnees.py), ce qui évite de les simplifier à chaque carte.
    annee : une année (maquette) ou une liste d'années (application, barre de recherche à
    choix multiples) ; une commune est en rouge si un feu y est parti l'une de ces années.
    secteurs : contours des 3 secteurs de la recommandation 3 (D037), tracés en pointillés
    par-dessus les communes, avec leur nom ; facultatif (la maquette HTML ne les a pas)."""
    choisies = annee if isinstance(annee, list) else [annee]
    g = gpd.read_file(contours)
    if departement is None:                               # maquette : contours d'origine (11 Mo)
        g["geometry"] = g.geometry.simplify(0.0005)       # environ 50 m : invisible, allège la page
    g["annees"] = g["code_insee"].map(lambda c: a["par_commune"].get(c, []))

    def survol(c) -> str:
        pop, foret = r["infos"].get(c["code_insee"], (None, None))
        return (f"<b>{c['nom_officiel']}</b><br>{fr(pop) if pop is not None else '?'} habitants · "
                f"forêt : {fr(100 * foret) if foret is not None else '?'} % de la surface")

    g["survol"] = g.apply(survol, axis=1)
    communes = g[["annees", "survol", "geometry"]].to_json()
    contour = (Path(departement).read_text(encoding="utf-8") if departement is not None
               else gpd.GeoSeries([g.geometry.union_all()], crs=g.crs).to_json())
    # Pointillés foncés : ils se voient sur le rouge comme sur le gris, sans cacher les communes.
    # Le nom est posé au centre du secteur ; non cliquable, pour garder le survol des communes.
    trace_secteurs = "" if secteurs is None else f"""
      L.geoJSON({Path(secteurs).read_text(encoding="utf-8")}, {{
        style: {{fill: false, color: '{ENCRE}', weight: 2.2, dashArray: '5 4', opacity: 0.9}},
        interactive: false,
        onEachFeature: (f, c) => c.bindTooltip(f.properties.court, {{permanent: true, direction: 'center',
                                                                    className: 'nom-secteur'}})
      }}).addTo(carte);"""
    return f"""
    <div id="{ident}" class="leaflet-cadre" style="height:470px"></div>
    <script>
    (function () {{
      const carte = L.map('{ident}', {{scrollWheelZoom: true, zoomSnap: 0.25}});
      L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
        attribution: 'Fond &copy; Esri, HERE, Garmin, &copy; OpenStreetMap', maxZoom: 16 }}).addTo(carte);
      let choisies = {json.dumps(choisies)};   // années affichées à l'ouverture
      // Rouge si au moins un feu l'année choisie, gris très pâle sinon.
      const style = f => {{ const touchee = f.properties.annees.some(x => choisies.includes(x));
        return {{ fillColor: touchee ? '{ROUGE}' : '#ECE8E3', fillOpacity: touchee ? 0.85 : 0.6,
                  color: 'white', weight: 0.6 }}; }};
      const couche = L.geoJSON({communes}, {{
        style: style,
        onEachFeature: (f, c) => {{
          c.bindTooltip(f.properties.survol, {{sticky: true, className: 'bulle'}});
          c.on('mouseover', () => c.setStyle({{weight: 2, color: '{ENCRE}'}}));
          c.on('mouseout', () => c.setStyle(style(f)));
        }}
      }}).addTo(carte);
      L.geoJSON({contour}, {{style: {{fill: false, color: '{ENCRE}', weight: 1.2, opacity: 0.55}},
                            interactive: false}}).addTo(carte);
      {trace_secteurs}
      carte.fitBounds(couche.getBounds(), {{padding: [8, 8]}});
      // Appelée avec une année ou une liste d'années : recolore les communes.
      window.majCarteAnnee = x => {{ choisies = [].concat(x); couche.setStyle(style); }};
      (window.CARTES = window.CARTES || []).push(() => {{ carte.invalidateSize(); carte.fitBounds(couche.getBounds(), {{padding: [8, 8]}}); }});
    }})();
    </script>"""


def onglet_communes(r, a, carte, sec, choisi) -> str:
    """Onglet 4 : une année à la fois, les communes où un feu est parti, et les 3 secteurs à
    surveiller. Version 2 (Jane, D037, #301) : les feux changent de commune d'une année à
    l'autre, mais 3 secteurs (EPCI) en ont eu la moitié, 6 ou 7 années sur 9 ; c'est là que
    la recommandation 3 envoie une patrouille de plus."""
    par_annee = json.dumps(a["par_annee"])
    total = sum(x["feux"] for x in a["par_annee"].values())
    annees_feu = sum(x["feux"] > 0 for x in a["par_annee"].values())
    mini, maxi = min(sec["annees"].values()), max(sec["annees"].values())
    return (entete("4/5", "Les communes", "fa-map-location-dot", "où concentrer vos moyens ?",
                    "Les feux changent de commune chaque année,<br>mais la moitié part de 3 secteurs "
                    f"<span class='pastille'>{sec['total']} sur {total}</span>")
            + f"""
    <div class="curseur">
      <div class="etiquette">Faites varier l'année</div>
      <input type="range" id="annee" min="{DEBUT}" max="{FIN}" value="{FIN}" step="1">
      <div class="graduation"><span>{DEBUT}</span><span>{FIN}</span></div>
    </div>
    <div class="corps">
      <div>
        <div class="cadre-carte">{carte}</div>
        <div class="legende">
          <span style="--c:{ROUGE}">Au moins un feu de forêt l'année choisie</span>
          <span style="--c:#ECE8E3">Aucun feu cette année-là</span>
          <span class="secteur">Les 3 secteurs à surveiller</span>
        </div>
      </div>
      <div>
        <div class="annee-choisie" id="v-annee"></div>
        <div class="ligne"><div class="etiquette">Feux de forêt en Côte-d'Or cette année-là</div>
          <div class="chiffre" id="v-feux"></div></div>
        <div class="ligne"><div class="etiquette">Communes touchées</div>
          <div class="chiffre" id="v-communes"></div></div>
        <div class="noter"><b>À noter :</b> sur 11 ans, seulement {a['n_plusieurs']} des {a['n_touchees']} communes
          touchées l'ont été plus d'une année ; les 3 secteurs, eux, ont eu des feux {mini} ou {maxi} années sur les
          {annees_feu} où la Côte-d'Or en a eu. Mais {sec['secs']} de leurs {sec['total']} feux sont partis en 2020 et
          2022, deux années sèches.</div>
      </div>
    </div>
    <script>
      const PAR_ANNEE = {par_annee};
      function majAnnee() {{
        const x = +document.getElementById('annee').value, d = PAR_ANNEE[x];
        document.getElementById('v-annee').textContent = x;
        document.getElementById('v-feux').textContent = d.feux ? d.feux + ' feux' : 'Aucun feu de forêt cette année';
        document.getElementById('v-communes').textContent = d.communes ? d.communes + ' communes' : '-';
        if (window.majCarteAnnee) window.majCarteAnnee(x);
      }}
      document.getElementById('annee').addEventListener('input', majAnnee);
      majAnnee();
    </script>"""
            + recommandation(3, "Les jours de dispositif, faire tourner <b>une patrouille par secteur</b> dans les 3 "
                             "secteurs : Dijon Métropole, Beaune et Gevrey-Nuits.",
                             [("Objectif 2027-2029", f"moins de {fr(sec['par_an'], 1)} feux par an dans ces 3 secteurs "
                                                     f"({fr(sec['par_an'], 1)} par an sur {DEBUT}-{FIN})"),
                              # Une patrouille de plus que les 2 comptées dans le prix d'une journée (D037).
                              ("Coût", f"une patrouille de plus, environ {euros(PRIX_PATROUILLE, 0)} par jour, soit environ "
                                       f"{euros(PRIX_PATROUILLE * choisi['jours_an'])} par été ; les tournées ont lieu aussi "
                                       "les nombreux jours sans feu"),
                              ("Limite", f"{sec['secs']} de leurs {sec['total']} feux sont partis les années sèches, "
                                         "et on ne sait pas combien de feux une patrouille évite")],
                             "fa-route")
            + '<div class="source">Feux : BDIFF, Côte-d\'Or, 2015 à 2025 · communes : IGN Admin Express · '
              'fond de carte : Esri, OpenStreetMap.</div>')


def onglet_printemps(p, figure) -> str:
    """Onglet 5 : les feux que l'indice ne voit pas. À gauche, les feux par mois empilés selon
    la couleur de l'indice ; à droite, la cause des feux partis un jour vert (demande du prof :
    montrer sur la page ce qui justifie la recommandation, avec ses limites)."""
    c = p["causes"]
    connues = c["humaine"] + c["naturelle"]
    ma, _ = printemps_ma(p)
    # Barre empilée des causes, en HTML : 3 morceaux, largeur proportionnelle au nombre de feux.
    morceaux = [("humaine", "Humaine (travaux, particulier, accident)", VERT_TEXTE),
                ("naturelle", "Naturelle", "#8FCFB5"), ("inconnue", "Cause inconnue", "#E3DFD9")]
    barre = "".join(f'<div style="width:{100 * c[k] / p["vert"]:.1f}%;background:{coul}" title="{lib} : {c[k]}"></div>'
                    for k, lib, coul in morceaux)
    legende = "".join(f'<span style="--c:{coul}">{lib} : <b>{c[k]}</b></span>' for k, lib, coul in morceaux)
    return (entete("5/5", "Le printemps", "fa-seedling", "que faire des feux que l'indice ne voit pas ?",
                    f"<span class='entite vert'>1 feu sur 4</span> part par un jour vert,<br>surtout au printemps "
                    f"<span class='pastille vert'>{p['vert']} feux</span>")
            + f"""
    <div class="corps corps-egal">
      <div><div class="etiquette">Feux de forêt par mois, selon la couleur de l'indice le jour du départ
        (Côte-d'Or, 2015-2025, {p['total']} feux)</div>
        <div class="cadre-graphe">{figure}</div></div>
      <div>
        <div class="ligne"><div class="etiquette">Les {p['vert']} feux partis un jour vert : leur cause</div>
          <div class="causes">{barre}</div>
          <div class="legende legende-col">{legende}</div></div>
        <div class="noter"><b>À noter :</b> en mars, les {p['mars']} feux sont tous partis un jour vert. La cause
          n'est connue que pour {connues} des {p['vert']} feux partis un jour vert : {c['humaine']} sont d'origine
          humaine. C'est un indice en faveur de la prévention, pas une preuve. Autre lecture possible : l'indice
          sous-estime le danger au printemps.</div>
      </div>
    </div>"""
            + recommandation(4, "Mener chaque année une <b>campagne de prévention en mars-avril</b>, quelle que soit "
                             "la couleur du jour, en visant les départs d'origine humaine.",
                             # Version 2 (Jane, objectif O4) : la part de la Côte-d'Or dans les feux de
                             # mars-avril de la région ; les voisins, sans campagne, servent de comparaison.
                             [("Objectif 2027-2029", f"passer sous {round(100 * ma / p['region_ma'])} % des feux de "
                                                     f"mars-avril de la région ({ma} sur {p['region_ma']} en "
                                                     f"{DEBUT}-{FIN}), et jamais plus de {MAX_FEUX_PRINTEMPS} "
                                                     "feux de mars-avril dans une année"),
                              ("Coût", "à chiffrer par vous ; la campagne ne demande aucune journée de dispositif"),
                              ("Limite", f"environ {round(p['region_ma'] / (FIN - DEBUT + 1))} feux de mars-avril par "
                                         "an dans la région : seule une très forte baisse se verra en 3 ans")],
                             "fa-bullhorn"))


# =============================================================================
# Page
# =============================================================================

CSS = """
  body { margin:0; background:#FAF8F5; font-family:Poppins,'Segoe UI',sans-serif; color:#1F2328; }
  .app { max-width:960px; margin:0 auto; padding:18px 18px 40px; }
  .onglets { display:flex; gap:6px; flex-wrap:wrap; margin:6px 0 14px; }
  .onglets button { font:500 13px Poppins,sans-serif; color:#5F6670; background:white; border:1px solid #E9E5E0;
                    border-radius:999px; padding:8px 16px; cursor:pointer; }
  .onglets button i { margin-right:6px; }
  .onglets button.actif { background:#C62828; border-color:#C62828; color:white; }
  .panneau { display:none; background:white; border-radius:14px; border-left:6px solid #C62828;
             padding:38px 46px 26px; box-shadow:0 1px 3px rgba(0,0,0,.06); }
  .panneau.actif { display:block; }
  .kicker { font-size:11px; font-weight:600; letter-spacing:.12em; text-transform:uppercase; color:#C62828; }
  .kicker i { margin-right:6px; }
  .question { margin-top:14px; font-size:13.5px; color:#5F6670; }
  .question b { color:#1F2328; font-weight:600; }
  h1 { font-weight:800; font-size:27px; line-height:1.25; letter-spacing:-.01em; margin:6px 0 24px; }
  h1 .entite { color:#C62828; }  h1 .entite.vert { color:#12805A; }
  .pastille { display:inline-block; background:#C62828; color:white; border-radius:999px; padding:0 13px;
              font-size:20px; line-height:1.5; vertical-align:2px; margin-left:8px; }
  .pastille.vert { background:#12805A; }
  .etiquette { font-size:12px; color:#5F6670; margin-bottom:8px; }
  .corps { display:grid; grid-template-columns:1.35fr 1fr; gap:34px; align-items:center; }
  .corps-egal { grid-template-columns:1.2fr 1fr; }
  .corps > div, .deux > div { min-width:0; }  /* sinon Plotly élargit la colonne et écrase l'autre */
  .cadre-carte, .cadre-graphe { border-radius:10px; overflow:hidden; border:1px solid #E9E5E0; }
  .bulle { font-family:Poppins,sans-serif; font-size:12px; line-height:1.45; }
  .aide { font-size:11px; color:#5F6670; margin-top:8px; }  .aide i { margin-right:5px; }
  .legende { font-size:12px; color:#5F6670; margin-top:6px; display:flex; gap:18px; flex-wrap:wrap; }
  .legende span::before { content:''; display:inline-block; width:11px; height:11px; border-radius:3px;
                          margin-right:6px; vertical-align:-1px; background:var(--c); }
  .ligne { margin-bottom:22px; }
  .chiffre { font-weight:700; font-size:18px; color:#C62828; margin-top:4px; }
  .chiffre.pale { color:#5F6670; }  .chiffre.vert { color:#12805A; }
  .picto { position:relative; display:inline-block; width:24px; font-size:20px; text-align:center; margin-right:2px; }
  .picto .fantome { color:#E9E5E0; }
  .picto .plein { position:absolute; left:0; top:0; overflow:hidden; white-space:nowrap; }
  .picto .plein i { width:24px; text-align:center; }
  .picto svg { display:block; }  .equipes { display:flex; margin:4px 0 2px; }
  .noter { font-size:12px; color:#5F6670; border-top:1px solid #E9E5E0; padding-top:10px; margin-top:16px; line-height:1.55; }
  .noter b { color:#1F2328; font-weight:600; }
  .reco { margin-top:24px; background:#FBEDEC; border-radius:12px; padding:18px 22px; display:flex; gap:16px; }
  .badge { flex:none; width:38px; height:38px; border-radius:50%; background:#C62828; color:white;
           display:flex; align-items:center; justify-content:center; font-size:16px; }
  .reco .titre { font-size:11px; font-weight:600; letter-spacing:.12em; text-transform:uppercase; color:#C62828; }
  .reco p { margin:4px 0 0; font-size:14px; line-height:1.5; }
  .source { font-size:10.5px; color:#9A9591; margin-top:18px; }
  /* Accueil */
  .verdict { display:grid; gap:10px; margin-bottom:22px; font-size:14px; line-height:1.5; }
  .verdict i { margin-right:8px; }
  .grille-reco { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
  .reco-carte { text-align:left; font:inherit; color:inherit; background:#FAF8F5; border:1px solid #E9E5E0;
                border-radius:12px; padding:18px 20px; cursor:pointer; display:flex; flex-direction:column; gap:6px; position:relative; }
  .reco-carte:hover { border-color:#C62828; }
  .reco-carte > i { color:#C62828; font-size:20px; }
  .reco-carte b { font-size:15px; }  .reco-carte span { font-size:13px; color:#5F6670; line-height:1.5; }
  .reco-carte span b { color:#1F2328; font-size:13px; }
  .reco-carte em { font-style:normal; font-size:12px; color:#C62828; font-weight:600; margin-top:4px; }
  .reco-carte .num { position:absolute; top:14px; right:16px; font-weight:800; color:#E9E5E0; font-size:26px; }
  /* Onglet 1 : classes d'indice */
  .classes { display:grid; gap:14px; }
  .classe { display:grid; grid-template-columns:210px 1fr 190px; gap:14px; align-items:center; }
  .classe .lib { font-size:13px; font-weight:500; }
  .piste { background:#F1EEEA; border-radius:999px; height:22px; }
  .barre { height:22px; border-radius:999px; }
  .val b { display:block; font-size:16px; }  .val span { font-size:11px; color:#5F6670; }
  /* Onglet 2 : curseur */
  .curseur { margin-bottom:18px; }
  .curseur input { width:100%; accent-color:#C62828; }
  .graduation { display:flex; justify-content:space-between; font-size:11px; color:#5F6670; }
  .deux { display:grid; grid-template-columns:0.8fr 1.3fr 1.1fr; gap:14px; }
  .tuile { background:#FAF8F5; border-radius:12px; padding:16px 18px; }
  .gros { font-weight:800; font-size:22px; margin-top:6px; }  .gros.rouge { color:#C62828; }
  .petit { font-size:11.5px; color:#5F6670; margin-top:2px; }
  /* Couleur du chiffre clé = couleur de l'indice dont il parle (retour du prof) */
  h1 .entite.jaune { color:%(JAUNE_TEXTE)s; }  h1 .entite.orange { color:%(ORANGE_TEXTE)s; }
  .pastille.jaune { background:%(JAUNE)s; color:#1F2328; }  .pastille.orange { background:%(ORANGE)s; }
  /* Onglet 2 : barre du coût, jours avec feu / jours sans feu */
  .cout { display:flex; height:16px; border-radius:999px; overflow:hidden; background:#ECE8E3; margin-top:10px; }
  .cout .avec { background:%(MARINE)s; }  .cout .sans { background:#C9C3BB; }
  .legende-cout { display:flex; gap:14px; flex-wrap:wrap; font-size:11.5px; color:#5F6670; margin-top:6px; }
  .legende-cout span::before { content:''; display:inline-block; width:10px; height:10px; border-radius:3px;
                               margin-right:5px; vertical-align:-1px; }
  .l-avec::before { background:%(MARINE)s; }  .l-sans::before { background:#C9C3BB; }
  /* Onglet 3 : détail de l'été cliqué */
  .detail-ete { font-size:13px; color:#5F6670; background:#FAF8F5; border-radius:10px; padding:10px 14px; margin-top:10px; }
  .detail-ete b { color:#1F2328; }
  /* Onglet 4 : année choisie */
  .annee-choisie { font-weight:800; font-size:34px; color:#C62828; margin-bottom:10px; }
  /* Onglet 5 : barre des causes */
  .causes { display:flex; height:22px; border-radius:999px; overflow:hidden; margin:6px 0 8px; }
  .legende-col { flex-direction:column; gap:6px; }
  .legende span.secteur::before { background:none; border:1.5px dashed %(ENCRE)s; }
  .nom-secteur { background:rgba(255,255,255,.82); border:none; box-shadow:none; border-radius:6px;
    padding:1px 6px; font:600 11px Poppins, sans-serif; color:%(ENCRE)s; }
  .nom-secteur::before { display:none; }
  /* Recommandation : impact, coût, objectif */
  .reco ul { margin:8px 0 0; padding-left:18px; font-size:13px; line-height:1.55; color:#3A3F45; }
  .a-valider { margin-left:10px; background:#FFF3C4; color:#7A5A00; border-radius:999px; padding:1px 9px;
               letter-spacing:0; text-transform:none; font-size:11px; }
  @media (max-width:760px) { .corps, .grille-reco, .deux { grid-template-columns:1fr; }
    .classe { grid-template-columns:1fr; gap:4px; } .panneau { padding:26px 20px; } h1 { font-size:22px; } }
"""
# Les couleurs sont injectées dans le CSS (% avec un dictionnaire) : une seule définition en
# Python. Les vrais signes % du CSS sont doublés automatiquement avant le formatage.
CSS = CSS.replace("%", "%%").replace("%%(", "%(") % dict(
    JAUNE=JAUNE, JAUNE_TEXTE=JAUNE_TEXTE, ORANGE=ORANGE, ORANGE_TEXTE=ORANGE_TEXTE, MARINE=MARINE, ENCRE=ENCRE)

ONGLETS = [  # (clé, icône, libellé)
    ("accueil", "fa-house", "Accueil"),
    ("indice", "fa-temperature-high", "1 L'indice"),
    ("seuil", "fa-gauge-high", "2 Le seuil"),
    ("budget", "fa-calendar-days", "3 Le budget"),
    ("communes", "fa-map-location-dot", "4 Les communes"),
    ("printemps", "fa-seedling", "5 Le printemps"),
]


def page(contenus: dict) -> str:
    """Assemble les onglets. Au changement d'onglet, on redimensionne les graphiques Plotly,
    qui ne connaissent pas leur largeur tant qu'ils sont cachés."""
    boutons = "".join(f'<button data-cle="{c}" onclick="montrer(\'{c}\')"><i class="fa-solid {i}"></i>{l}</button>'
                      for c, i, l in ONGLETS)
    panneaux = "".join(f'<section class="panneau" id="p-{c}">{contenus[c]}</section>' for c, _, _ in ONGLETS)
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>SDIS 21 · Feux de forêt</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<script>{get_plotlyjs()}</script>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>{CSS}</style></head><body>
<div class="app">
  <nav class="onglets">{boutons}</nav>
  {panneaux}
</div>
<script>
  function montrer(cle) {{
    document.querySelectorAll('.panneau').forEach(p => p.classList.toggle('actif', p.id === 'p-' + cle));
    document.querySelectorAll('.onglets button').forEach(b => b.classList.toggle('actif', b.dataset.cle === cle));
    document.querySelectorAll('#p-' + cle + ' .js-plotly-plot').forEach(g => Plotly.Plots.resize(g));
    if (cle === 'communes') (window.CARTES || []).forEach(f => f());
    window.scrollTo(0, 0);
  }}
  montrer(location.hash ? location.hash.slice(1) : 'accueil');
</script>
</body></html>"""


def main() -> None:
    con = duckdb.connect(str(ENTREPOT), read_only=True)
    jours = lire_jours(con)
    classes = calculer_indice(jours)
    seuils = calculer_seuils(jours)
    choisi = next(s for s in seuils if s["seuil"] == SEUIL)
    budget = calculer_budget(jours)
    printemps = calculer_printemps(con, jours)
    annees = calculer_annees_communes(con)
    sec = resume_secteurs(calculer_secteurs(con)["feux"])
    con.close()
    communes = calculer(lire_communes())

    contenus = {
        "accueil": onglet_accueil(classes, choisi, budget, annees, printemps, sec),
        "indice": onglet_indice(classes),
        "seuil": onglet_seuil(seuils, choisi),
        "budget": onglet_budget(budget, html_plotly(figure_budget(budget), "graphe-budget"), choisi),
        "communes": onglet_communes(communes, annees, carte_annees(communes, annees), sec, choisi),
        "printemps": onglet_printemps(printemps, html_plotly(figure_mois(printemps))),
    }
    SORTIE.write_text(page(contenus), encoding="utf-8")

    # Contrôle : les chiffres doivent retrouver ceux du dossier KPI.
    print("Indice :", [(c["libelle"], round(c["taux"], 1)) for c in classes])
    print(f"Seuil 21,3 : {choisi['couverts']:.1f} % couverts (2023-2025 : {choisi['recents']:.1f} %), "
          f"{choisi['jours_an']:.1f} jours par an")
    print(f"Budget : pente {budget['pente']:.2f} jour/an, tendance {BUDGET_ANNEE} {budget['tendance']:.1f}, "
          f"réserve {budget['reserve']:.1f}, budget {budget['budget']}, moyenne {budget['moyenne']:.1f}, 2026 : {budget['ete_2026']}")
    print(f"Communes : {communes['n_fort']} sur {communes['n_communes']}, {communes['feux_fort']} feux sur {communes['feux_total']}")
    print(f"Seuil 21,3, Côte-d'Or : {choisi['avec_feu_an']:.1f} jours avec feu, {choisi['sans_feu_an']:.1f} sans feu par an")
    print(f"Communes : {annees['n_touchees']} touchées, {annees['n_plusieurs']} plus d'une année ; "
          f"feux par année {[(x, d['feux']) for x, d in annees['par_annee'].items()]}")
    print(f"Printemps : {printemps['vert']} feux au vert sur {printemps['total']} ({printemps['part_vert']:.1f} %), "
          f"dont {printemps['vert_printemps']} de mars à mai ; mars {printemps['mars_vert']} au vert sur "
          f"{printemps['mars']} ; causes {printemps['causes']}")
    print(f"Écrit : {SORTIE}")


if __name__ == "__main__":
    main()
