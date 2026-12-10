"""Outils communs aux pages de l'application SDIS 21 : lecture des données (les petits
fichiers de donnees/, une seule fois grâce au cache) et style de la page.

Principe : l'application ne redessine rien. Elle appelle le code de la maquette validée
(maquette_sdis21.py et visuel_1_carte.py, copiés depuis maquettes-visuels-pompiers) :
mêmes calculs, mêmes graphiques, mêmes encadrés. Seules les interactions passent par des
widgets Streamlit (curseurs, clic sur un graphique).
"""

import csv
from pathlib import Path

import streamlit as st

import maquette_sdis21 as m


DONNEES = Path(__file__).resolve().parent / "donnees"


def lire_csv(nom: str) -> list[dict]:
    """Lit un CSV de donnees/ : une liste de lignes {colonne: texte}."""
    with open(DONNEES / nom, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def nombre(texte: str) -> int | float:
    """Texte du CSV vers nombre : entier si possible (\"52\"), décimal sinon (\"0.5\")."""
    return int(texte) if texte.lstrip("-").isdigit() else float(texte)


@st.cache_data(show_spinner="Lecture des données...")
def donnees() -> dict:
    """Lit les petits fichiers de donnees/ (écrits par exporter_donnees.py) et rebâtit
    exactement les structures que les fonctions de la maquette attendent. L'application ne
    lit plus l'entrepôt : elle marche même quand il est en reconstruction, et en ligne.
    Le cache évite de relire les fichiers à chaque clic (le script de la page est relancé)."""
    chiffres = {l["cle"]: nombre(l["valeur"]) for l in lire_csv("chiffres.csv")}
    groupe = lambda prefixe: {k.split(".", 1)[1]: v for k, v in chiffres.items() if k.startswith(prefixe + ".")}

    # Onglet 1 : la couleur de chaque classe vient du code (m.CLASSES), pas du fichier.
    classes = [{"libelle": l["libelle"], "couleur": couleur, "jours": int(l["jours"]),
                "feux": int(l["feux"]), "taux": float(l["taux"])}
               for l, (_, _, _, couleur) in zip(lire_csv("classes.csv"), m.CLASSES)]
    seuils = [{k: float(v) for k, v in l.items()} for l in lire_csv("seuils.csv")]
    budget = {"histoire": {int(l["annee"]): int(l["jours"]) for l in lire_csv("budget_etes.csv")}} | groupe("budget")

    printemps = groupe("printemps")
    printemps["par_classe"] = [[0] * 12 for _ in m.CLASSES]
    for l in lire_csv("printemps_mois.csv"):
        printemps["par_classe"][int(l["classe"])][int(l["mois"]) - 1] = int(l["feux"])
    printemps["causes"] = groupe("causes")

    # Totaux du département par année (aucune année par commune, D005).
    annees = {"par_annee": {int(l["annee"]): {"feux": int(l["feux"]), "communes": int(l["communes"])}
                            for l in lire_csv("feux_par_annee.csv")}} | groupe("annees")

    infos = lire_csv("communes_infos.csv")
    vide = lambda x, f: f(x) if x != "" else None           # population ou forêt manquante
    communes = {"fort": {l["code_insee"] for l in infos if l["fort_enjeu"] == "1"},
                # Communes avec au moins un feu de 2015 à 2025, années réunies (carte de l'onglet 4).
                "touchees": {l["code_insee"] for l in infos if l["touchee"] == "1"},
                "infos": {l["code_insee"]: (vide(l["population"], int), vide(l["part_foret"], float)) for l in infos}
                } | groupe("communes")

    # Onglet 4, recommandation 3 : feux des 3 secteurs par année, résumés comme dans la maquette.
    feux_secteurs = [(l["siren"], int(l["annee"]), int(l["feux"])) for l in lire_csv("secteurs_annees.csv")]
    secteurs = m.resume_secteurs(feux_secteurs) | {
        "par_annee": {x: sum(n for _, a, n in feux_secteurs if a == x) for x in range(m.DEBUT, m.FIN + 1)}}

    return {"classes": classes, "seuils": seuils,
            "choisi": next(s for s in seuils if s["seuil"] == m.SEUIL),
            "budget": budget, "printemps": printemps, "annees": annees, "communes": communes,
            "secteurs": secteurs}


# Polices et icônes : les @import doivent être en tête de la feuille de style, sinon le
# navigateur les ignore (les icônes avaient disparu).
IMPORTS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
@import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css');
"""

# Réglages propres à Streamlit, ajoutés au CSS de la maquette :
# - la zone de contenu devient la « carte » blanche de la maquette (bord rouge à gauche),
#   car on ne peut pas mettre des widgets Streamlit dans un bloc HTML ; elle commence sous
#   la barre des onglets (sinon le haut passe dessous) ;
# - Poppins sur les textes seulement : un sélecteur trop large remplace aussi la police des
#   icônes de Streamlit, qui affiche alors le nom de l'icône en toutes lettres.
STYLE_APP = """
p, li, label, h1, h2, h3, [data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"],
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"], [data-testid="stThumbValue"] {
  font-family: Poppins, 'Segoe UI', sans-serif; }
[data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded'; }
.block-container { max-width: 960px; background: white; border-radius: 14px; border-left: 6px solid #C62828;
  padding: 38px 46px 26px; margin-top: 64px; margin-bottom: 30px; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
h1 { padding: 0; }
/* Les cartes de l'accueil sont des liens dans l'app (des boutons dans la maquette). */
a.reco-carte { text-decoration: none; }
/* Barre d'onglets comme la maquette : alignée sur la carte (même largeur de 960 px, centrée)
   et des onglets en pastilles blanches, l'onglet ouvert en rouge. Sans cela, Streamlit
   colle les onglets au bord gauche de l'écran, décalés par rapport à la carte. */
header[data-testid="stHeader"] { background: #FAF8F5; }
[data-testid="stToolbar"] { max-width: 960px; margin: 0 auto; padding: 0; }
[data-testid="stTopNav"] { gap: 6px; padding-left: 0; }
a[data-testid="stTopNavLink"] { background: white; border: 1px solid #E9E5E0; border-radius: 999px;
  padding: 6px 14px; }
a[data-testid="stTopNavLink"] p { font-size: 13px; font-weight: 500; color: #5F6670; }
a[data-testid="stTopNavLink"][aria-current="page"] { background: #C62828; border-color: #C62828; }
a[data-testid="stTopNavLink"][aria-current="page"] p,
a[data-testid="stTopNavLink"][aria-current="page"] [data-testid="stIconMaterial"] { color: white; }
"""


def appliquer_style() -> None:
    """Injecte le CSS de la maquette et les réglages propres à Streamlit (à appeler en haut
    de chaque page)."""
    st.html(f"<style>{IMPORTS}{m.CSS}{STYLE_APP}</style>")


def bloc(html: str) -> None:
    """Affiche un fragment HTML de la maquette (en-tête, tuiles, encadrés). st.html garde le
    style mais retire tout script : les interactions sont faites par des widgets."""
    st.html(html)


def svg_en_images(html: str) -> str:
    """Remplace chaque dessin SVG intégré par une image <img src="data:image/svg+xml...">.
    st.html nettoie le HTML et supprime les <svg> (les petits pompiers disparaissaient) ;
    une image garde le même dessin et passe le nettoyage."""
    import base64
    import re

    def image(trouve: re.Match) -> str:
        svg = trouve.group(0).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        largeur = re.search(r'width="(\d+)"', svg).group(1)
        hauteur = re.search(r'height="(\d+)"', svg).group(1)
        code = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        return f'<img src="data:image/svg+xml;base64,{code}" width="{largeur}" height="{hauteur}" style="display:block;max-width:none">'

    return re.sub(r"<svg .*?</svg>", image, html, flags=re.S)
