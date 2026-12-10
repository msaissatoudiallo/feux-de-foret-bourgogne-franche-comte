"""Page 1 L'indice : part des jours avec un feu selon la classe de l'indice. Pas
d'interaction : reprend onglet_indice() de la maquette tel quel."""

import commun as c
import parcours
import maquette_sdis21 as m

c.appliquer_style()
parcours.route(1)   # route des étapes, camion et pompiers
c.bloc(m.onglet_indice(c.donnees()["classes"]))

# Lien vers l'étape suivante du parcours.
parcours.suivante(1)
