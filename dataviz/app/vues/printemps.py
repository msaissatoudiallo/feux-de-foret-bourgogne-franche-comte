"""Page 5 Le printemps : feux par mois selon la couleur de l'indice, et cause des feux partis
un jour vert. Reprend onglet_printemps() de la maquette ; le graphique passe par
st.plotly_chart, placé dans la colonne de gauche à la place du graphique de la maquette."""

import re

import streamlit as st

import commun as c
import parcours
import maquette_sdis21 as m

c.appliquer_style()
parcours.route(5)   # route des étapes, camion et pompiers
p = c.donnees()["printemps"]

html = m.onglet_printemps(p, "@@GRAPHE@@")
# Découpage du HTML de la maquette : en-tête, colonne de gauche (titre du graphique),
# colonne de droite (causes et note), recommandation.
entete, reste = html.split('<div class="corps corps-egal">', 1)
gauche = re.search(r'<div class="etiquette">.*?</div>', reste, flags=re.S).group(0)
droite = re.search(r'(<div class="ligne">.*?)</div>\s*</div>\s*<div class="reco">', reste, flags=re.S).group(1)
reco = reste[reste.index('<div class="reco">'):]

c.bloc(entete)
col_g, col_d = st.columns([1.2, 1], gap="large")
with col_g:
    c.bloc(gauche)
    st.plotly_chart(m.figure_mois(p), config={"displayModeBar": False, "scrollZoom": False})
with col_d:
    c.bloc(droite)
c.bloc(reco)

# Lien vers l'étape suivante du parcours.
parcours.suivante(5)
