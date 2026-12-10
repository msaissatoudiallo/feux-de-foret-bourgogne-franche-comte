"""Application Streamlit SDIS 21 : feux de forêt en Côte-d'Or (D019, dossier dataviz/).

Version Streamlit de la maquette validée (maquettes-visuels-pompiers/maquette_sdis21.html,
avec les retours du prof du 09/12/2026) : un onglet par question du SDIS, en haut de page,
comme dans la maquette.

Lancement, depuis la racine du dépôt :
    cd dataviz/app
    streamlit run app.py
(lancer depuis dataviz/app pour que le thème .streamlit/config.toml soit lu)

Données : couche silver (entrepot.duckdb, lecture seule) en attendant la couche gold (PR #292).
"""

import streamlit as st

# Page large : la zone de contenu est ensuite limitée à 960 px par le CSS (largeur de la
# maquette validée), ce qui laisse la carte et les graphiques respirer.
st.set_page_config(page_title="SDIS 21 · Feux de forêt", page_icon="🚒", layout="wide")

# Une page = un onglet de la maquette. Les titres peuvent changer sans casser les liens :
# l'adresse de chaque page vient de url_path (utilisée par les cartes de l'accueil).
# L'accueil, page par défaut, est servi à la racine : il ne peut pas avoir de url_path.
PAGES = [
    st.Page("vues/accueil.py", title="Accueil", icon=":material/home:", default=True),
    st.Page("vues/indice.py", title="1 L'indice", icon=":material/thermostat:", url_path="indice"),
    st.Page("vues/seuil.py", title="2 Le seuil", icon=":material/speed:", url_path="seuil"),
    st.Page("vues/budget.py", title="3 Le budget", icon=":material/calendar_month:", url_path="budget"),
    st.Page("vues/communes.py", title="4 Les communes", icon=":material/map:", url_path="communes"),
    st.Page("vues/printemps.py", title="5 Le printemps", icon=":material/eco:", url_path="printemps"),
]

# Onglets en haut, comme la maquette (et non dans une barre latérale).
st.navigation(PAGES, position="top").run()
