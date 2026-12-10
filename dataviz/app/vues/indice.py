"""Page 1 L'indice : part des jours avec un feu selon la classe de l'indice. Pas
d'interaction : reprend onglet_indice() de la maquette tel quel."""

import commun as c
import maquette_sdis21 as m

c.appliquer_style()
c.bloc(m.onglet_indice(c.donnees()["classes"]))
