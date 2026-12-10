"""Page Accueil : la question du SDIS, le verdict et les 4 recommandations (avec leur gain et
leur coût). Reprend onglet_accueil() de la maquette tel quel, avec le bandeau animé
(bandeau.py) glissé sous le grand titre."""

import re

import commun as c
import maquette_sdis21 as m
from bandeau import bandeau_accueil

c.appliquer_style()
d = c.donnees()

html = m.onglet_accueil(d["classes"], d["choisi"], d["budget"], d["annees"], d["printemps"], d["secteurs"])
# Dans la maquette, chaque carte est un bouton qui change d'onglet par JavaScript. Streamlit
# retire les scripts : la carte devient un lien vers la page (adresse = url_path de app.py).
html = re.sub(r'<button class="reco-carte" onclick="montrer\(\'(\w+)\'\)">', r'<a class="reco-carte" href="\1" target="_self">', html)
html = html.replace("</button>", "</a>")
# Bandeau animé (pompiers, camion) juste sous le titre : il annonce le sujet dès l'arrivée.
html = html.replace("</h1>", "</h1>" + bandeau_accueil(), 1)
c.bloc(html)
