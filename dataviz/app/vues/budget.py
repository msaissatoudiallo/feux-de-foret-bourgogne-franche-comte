"""Page 3 Le budget : les étés de 1996 à 2025, la tendance et le budget 2027. Reprend
onglet_budget() de la maquette ; seul le graphique change de support : st.plotly_chart, qui
renvoie l'été cliqué à Python (le clic JavaScript de la maquette ne passe pas dans Streamlit)."""

import re

import streamlit as st

import commun as c
import parcours
import maquette_sdis21 as m

c.appliquer_style()
parcours.route(3)   # route des étapes, camion et pompiers
d = c.donnees()
b = d["budget"]

# Le HTML de la maquette, avec une marque à la place du graphique, coupé en deux autour d'elle.
MARQUE = "@@GRAPHE@@"
avant, apres = m.onglet_budget(b, MARQUE, d["choisi"]).split(f'<div class="cadre-graphe">{MARQUE}</div>')
c.bloc(avant)

# Même figure que la maquette (axes figés, pas de zoom) ; un clic sélectionne un été.
choix = st.plotly_chart(m.figure_budget(b), on_select="rerun", selection_mode="points", key="ete",
                        config={"displayModeBar": False, "scrollZoom": False})
points = [p for p in choix.selection.points if p.get("curve_number") == 0] if choix else []

# Détail de l'été cliqué, à la place du texte d'attente de la maquette.
if points:
    annee, jours = int(points[0]["x"]), int(points[0]["y"])
    ecart = jours - b["budget"]
    detail = (f"<b>Été {annee} : {jours} jours</b> au jaune ou plus, "
              + (f"<b>{ecart} jours de plus</b> que le budget de {b['budget']} jours : la rallonge aurait servi."
                 if ecart > 0 else f"dans le budget de {b['budget']} jours."))
else:
    detail = "Cliquez sur une barre : le détail de l'été s'affiche ici."
apres = re.sub(r'<div class="detail-ete" id="detail-ete">.*?</div>', f'<div class="detail-ete">{detail}</div>',
               apres, count=1, flags=re.S)
c.bloc(apres)

# Lien vers l'étape suivante du parcours.
parcours.suivante(3)
