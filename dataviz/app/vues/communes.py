"""Page 4 Les communes : les communes où au moins un feu est parti, pour la ou les années choisies.
Reprend l'en-tête, la note et la recommandation de onglet_communes() et la carte
carte_annees() de la maquette. Les années se choisissent dans une barre à choix multiples
(demande de l'équipe, 10/12 : glisser un curseur faisait passer par des années non
voulues), avec une case pour voir toutes les années. La carte Leaflet a
besoin de JavaScript, elle est donc affichée dans un cadre (st.iframe ; notre HTML, jamais
un contenu venu de l'extérieur)."""

import re

import streamlit as st

import commun as c
import maquette_sdis21 as m

c.appliquer_style()
d = c.donnees()
r, a = d["communes"], d["annees"]

html = m.onglet_communes(r, a, "@@CARTE@@")
entete = html[:html.index('<div class="curseur">')]
note = re.search(r'<div class="noter">.*?</div>', html, flags=re.S).group(0)
reco = html[html.index('<div class="reco">'):]

c.bloc(entete)
# Barre à choix multiples : on choisit une année ou plusieurs (demande de Melvyn, 10/12).
# À l'ouverture, 2025 est affichée ; le premier choix la REMPLACE (on n'a pas choisi 2025,
# elle ne doit pas rester), les choix suivants s'ajoutent. Chaque année se retire par sa croix.
# Case « Toutes les années » en dessous : cochée, les 11 années ; décochée, retour à 2025.
# Les deux restent d'accord : 11 années choisies à la main cochent la case, en retirer une la décoche.
TOUTES = list(range(m.DEBUT, m.FIN + 1))
st.session_state.setdefault("annees", [m.FIN])       # valeurs de départ ici, pas dans les widgets
st.session_state.setdefault("toutes", False)         # (sinon Streamlit affiche un avertissement)
st.session_state.setdefault("par_defaut", True)      # 2025 est-elle encore l'année mise d'office ?


def choisir() -> None:
    """La barre vient de changer. Premier choix : il remplace 2025 mise d'office."""
    annees = st.session_state["annees"]
    if st.session_state["par_defaut"] and len(annees) > 1:
        annees = [x for x in annees if x != m.FIN]
        st.session_state["annees"] = annees
    st.session_state["par_defaut"] = False
    st.session_state["toutes"] = sorted(annees) == TOUTES


def cocher() -> None:
    """La case vient de changer : les 11 années, ou retour à l'ouverture (2025 seule)."""
    st.session_state["annees"] = TOUTES[:] if st.session_state["toutes"] else [m.FIN]
    st.session_state["par_defaut"] = not st.session_state["toutes"]


choisies = sorted(st.multiselect("Années affichées", options=TOUTES, key="annees", on_change=choisir,
                                 placeholder="Choisir une ou plusieurs années",
                                 select_all=False))   # notre case remplace le « Select all » anglais
st.checkbox(f"Toutes les années ({m.DEBUT} à {m.FIN})", key="toutes", on_change=cocher)
if not choisies:                     # jamais une carte vide sans explication
    st.info("Choisissez au moins une année pour afficher la carte.")
    c.bloc(reco)
    st.stop()

# Totaux sur les années choisies. Une commune touchée deux années n'est comptée qu'une fois.
# Aucun nombre de feux par commune n'est montré (D005) : seulement rouge ou gris.
n_feux = sum(a["par_annee"][x]["feux"] for x in choisies)
n_communes = sum(1 for annees in a["par_commune"].values() if set(annees) & set(choisies))
une = len(choisies) == 1
toutes = choisies == TOUTES
libelle = f"{m.DEBUT} à {m.FIN}" if toutes else ", ".join(map(str, choisies))


@st.cache_data(show_spinner=False)
def carte(annees: tuple[int, ...]) -> str:
    """Page HTML complète de la carte pour les années choisies : Leaflet (fond, CSS) chargé
    dans le cadre, puis la carte de la maquette. Mise en cache par sélection d'années."""
    return (f'<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">'
            f'<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>'
            f'<style>body{{margin:0}} .bulle{{font-family:Poppins,sans-serif;font-size:12px;line-height:1.45}}</style>'
            + m.carte_annees(r, a, annee=list(annees), contours=c.DONNEES / "communes_21.geojson",
                             departement=c.DONNEES / "departement_21.geojson"))


col_g, col_d = st.columns([1.35, 1], gap="large")
with col_g:
    st.iframe(carte(tuple(choisies)), height=472)
    # Légende courte : elle tient sur une ligne quelle que soit la sélection.
    quand = "cette année-là" if une else "sur ces années"
    c.bloc(f'<div class="legende"><span style="--c:{m.ROUGE}">Au moins un feu de forêt {quand}</span>'
           f'<span style="--c:#ECE8E3">Aucun feu</span></div>')
with col_d:
    # Une seule année : affichée en grand comme avant ; plusieurs : plus petit (la liste peut être longue).
    taille = "" if une or toutes else ' style="font-size:22px;line-height:1.3"'
    feux = f"{n_feux} feu{'x' if n_feux > 1 else ''}" if n_feux else ("Aucun feu de forêt cette année" if une else "Aucun feu de forêt ces années")
    periode = "cette année-là" if une else "sur ces années"
    communes = f"{n_communes} commune{'s' if n_communes > 1 else ''}" if n_communes else "-"
    c.bloc(f'<div class="annee-choisie"{taille}>{libelle}</div>'
           f'<div class="ligne"><div class="etiquette">Feux de forêt en Côte-d\'Or {periode}</div>'
           f'<div class="chiffre">{feux}</div></div>'
           f'<div class="ligne"><div class="etiquette">Communes touchées</div><div class="chiffre">{communes}</div></div>'
           + note)
c.bloc(reco)

# La liste de la barre à choix multiples reste ouverte après un choix (Streamlit n'a pas de
# réglage pour ça) et cache la carte. Ce petit script (le nôtre, rien venu de l'extérieur) la
# referme : après un clic sur une année de la liste, on retire le curseur de la barre.
# Placé en bas de page, car l'élément prend un peu de hauteur. Installé une seule fois
# (window.fermerListeAnnees), même si la page est relancée.
st.html("""<script>
if (!window.fermerListeAnnees) {
  window.fermerListeAnnees = true;
  document.addEventListener('click', e => {
    if (e.target.closest('[role=option]')) setTimeout(() => document.activeElement && document.activeElement.blur(), 100);
  }, true);
}
</script>""", unsafe_allow_javascript=True)
