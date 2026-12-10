"""Page 2 Le seuil : le SDIS choisit un niveau d'indice et voit le gain (jours de feu où ses
équipes sont déjà en place) et le coût (jours de dispositif par an, dont ceux sans aucun
feu). Mêmes blocs que onglet_seuil() de la maquette ; le curseur JavaScript de la maquette
devient un curseur Streamlit, qui recalcule les tuiles à chaque déplacement."""

import streamlit as st

import commun as c
import parcours
import maquette_sdis21 as m
from visuel_1_carte import fr

c.appliquer_style()
parcours.route(2)   # route des étapes, camion et pompiers
d = c.donnees()
seuils, choisi = d["seuils"], d["choisi"]

# En-tête : le titre décrit le niveau proposé (21,3), quel que soit le curseur.
c.bloc(m.entete("2/5", "Le seuil", "fa-gauge-high", "à partir de quel niveau lancer le dispositif renforcé ?",
                f"Au jaune, vos équipes sont prêtes <span class='entite jaune'>{round(choisi['couverts'] / 10)} jours "
                f"de feu sur 10</span>,<br>mais mobilisées {fr(choisi['sans_feu_an'])} jours par an sans aucun feu "
                f"<span class='pastille jaune'>{fr(choisi['jours_an'])} jours par an</span>"))


def couleur(s: float) -> str:
    """Couleur la plus fréquente pour ce niveau (D031 : on dit « plutôt jaune »). N'est plus
    écrite sous le chiffre (demande de Melvyn, 10/12) : elle reste en bulle au survol."""
    return ("plutôt vert" if s < 11.2 else "entre vert et jaune" if s < 21.3
            else "plutôt jaune" if s < 38 else "plutôt orange ou plus")


def niveau(s: float, texte: str) -> str:
    """Le chiffre du niveau dans une pastille de la couleur atteinte (demande de Melvyn, 10/12 :
    la couleur montre le niveau, au lieu de l'écrire). Mêmes couleurs que les classes de
    l'onglet 1 (m.CLASSES). Texte foncé sur jaune et orange (un texte blanc s'y lit mal),
    blanc sur le vert foncé."""
    fond = next(coul for bas, haut, _, coul in m.CLASSES if bas <= s < haut)
    encre = "white" if s < 11.2 else m.ENCRE
    return (f'<span title="{couleur(s)}" style="background:{fond};color:{encre};border-radius:999px;'
            f'padding:0 .45em;white-space:nowrap">{texte}</span>')


# Curseur sur les seuils calculés (de 5 en 5 dixièmes et les limites de classes), placé sur 21,3.
valeur = st.select_slider("Faites varier le niveau de déclenchement (indice IFM)",
                          options=[s["seuil"] for s in seuils], value=m.SEUIL,
                          format_func=lambda s: f"IFM {fr(s, 1)}")
s = next(x for x in seuils if x["seuil"] == valeur)
avec, sans = s["avec_feu_an"], s["sans_feu_an"]


def calendrier_ete(avec: float, sans: float) -> str:
    """Retour de la prof (09/12, « Jean-Jacques, 58 ans, pompier ») : montrer combien de fois
    on fait venir l'équipe pour rien, et ce que ça coûte. Une case = un jour de dispositif
    dans une année moyenne (comptée sur l'année entière, comme le titre) : bleu marine si un feu est parti (même couleur que le gain), gris
    hachuré si l'équipe est sortie pour rien. Le calendrier suit le curseur : on voit le
    compromis sans lire de chiffres. Les jours sont arrondis à l'unité (une case = un jour)."""
    n_avec = round(avec)
    n_sans = round(avec + sans) - n_avec          # total arrondi d'abord : 25,9 jours -> 26 cases
    if n_avec + n_sans == 0:
        return ('<div class="noter" style="margin-top:14px"><b>À ce niveau,</b> le dispositif ne serait '
                "presque jamais lancé : moins d'un jour par an.</div>")
    case = 'display:inline-block;width:15px;height:15px;border-radius:3px;margin:0 3px 3px 0;'
    pleine = f'<span style="{case}background:{m.MARINE}"></span>'
    vide = (f'<span style="{case}background:repeating-linear-gradient(45deg,#ECE8E3 0 3px,#D6D0C8 3px 5px);'
            'box-shadow:inset 0 0 0 1px #C9C3BB"></span>')
    # La phrase reprend la question de la prof : pour un jour utile, combien de sorties pour rien ?
    if avec >= 0.5:
        rapport = (f"Pour <b>1 jour utile</b>, vos équipes sortent <b>{fr(sans / avec, 1)} jour{'s' if sans / avec >= 2 else ''} pour rien</b> : "
                   f"environ {m.euros(sans * m.PRIX_JOUR)} par an (à {fr(m.PRIX_JOUR)} € la journée, prix supposé), "
                   "et des équipes fatiguées le jour où le feu arrive.")
    else:
        rapport = "Presque aucun de ces jours ne connaît de feu : vos équipes sortent pour rien."
    return f"""
<div class="tuile" style="margin-top:14px">
  <div class="etiquette">Quand vos équipes sortent, y a-t-il un feu ? Vos <b>{n_avec + n_sans} jours de sortie</b> d'une année
    moyenne (Côte-d'Or), une case par jour</div>
  <div style="margin-top:8px;line-height:0">{pleine * n_avec}{vide * n_sans}</div>
  <div class="legende-cout"><span class="l-avec">{n_avec} jour{'s' if n_avec > 1 else ''} avec un feu : l'équipe a servi</span>
    <span class="l-sans">{n_sans} jour{'s' if n_sans > 1 else ''} sans aucun feu : mobilisée pour rien</span></div>
  <div style="font-size:13.5px;margin-top:10px;line-height:1.5">{rapport}</div>
</div>"""


calendrier = calendrier_ete(avec, sans)

# Lisibilité pour un pompier sans bagage technique (Melvyn, 10/12) : la page pose deux
# questions simples au lieu de « jours de feu couverts » :
#  1. quand un feu part, vos équipes sont-elles déjà dehors ? (les petits pompiers, gardés :
#     les équipes sont le sujet) ; les autres fois, le feu les surprend ;
#  2. quand vos équipes sortent, y a-t-il un feu ? (le calendrier).
# Les deux réponses bougent en sens inverse avec le curseur : c'est le compromis.
# La tuile « coût » est retirée : son chiffre (jours de sortie) est dans le titre du calendrier.
# Le curseur est une RÈGLE (« on sort dès que l'indice atteint... »), pas le danger d'un jour :
# c'est écrit dans la tuile, sinon la pastille verte d'un niveau bas se lit « calme ».
dehors = round(s["couverts"] / 10)
c.bloc(f"""
<div class="graduation"><span>barre basse : on sort même les jours calmes</span>
  <span>barre haute : on sort seulement les jours les plus dangereux</span></div>
<div class="deux" style="margin-top:14px;grid-template-columns:0.8fr 2fr">
  <div class="tuile"><div class="etiquette">Votre règle : on sort les équipes dès que l'indice atteint</div>
    <div class="gros">IFM {niveau(valeur, fr(valeur, 1))}</div></div>
  <div class="tuile">
    <div class="etiquette">Quand un feu part, vos équipes sont-elles déjà dehors ?</div>
    <div class="equipes">{c.svg_en_images(m.isotype_pompiers(s['couverts']))}</div>
    <div class="gros" style="color:{m.MARINE}">{dehors} fois sur 10</div>
    <div class="petit">les {10 - dehors} autres fois, le feu vous surprend · ces 3 dernières années :
      {round(s['recents'] / 10)} fois sur 10 · compté sur toute la région</div></div>
</div>
{calendrier}
<div class="noter"><b>À noter :</b> c'est un compromis. Plus le niveau est bas, plus vos équipes sont prêtes,
  mais plus elles sont mobilisées des jours où rien ne se passe, au risque d'être fatiguées le jour où il y
  a vraiment un feu. Les jours de feu sont comptés dans toute la région, car la Côte-d'Or seule en a trop peu.</div>
""")

annees = m.FIN - m.DEBUT + 1
# « Plus de 4 sur 5 » (Jane) seulement si les données le disent encore, sinon « N sur 10 ».
part = choisi["sans_feu_an"] / choisi["jours_an"]
part_sans_feu = "plus de 4 sur 5" if part > 0.8 else f"{round(part * 10)} sur 10"
c.bloc(m.recommandation(
    1, f"Lancer le dispositif renforcé dès que l'indice atteint <b>{niveau(m.SEUIL, fr(m.SEUIL, 1))}</b>, comme un "
    "élément de votre décision et non comme une règle automatique.",
    [("Impact", f"vos équipes déjà en place environ {round(choisi['couverts'] / 10)} jours de feu sur 10 "
                f"({fr(choisi['couverts'])} %), {round(choisi['recents'] / 10)} sur 10 ces 3 dernières années"),
     # Version 2 (Jane, #301) : le coût en euros au prix supposé d'une journée, et la part
     # des jours sans feu dite simplement (235 sur 285 en 11 ans : plus de 4 sur 5).
     ("Coût", f"environ {fr(choisi['jours_an'])} jours par an, soit {m.euros(choisi['jours_an'] * m.PRIX_JOUR)} par an "
              f"({fr(m.PRIX_JOUR)} € la journée, prix supposé) ; {part_sans_feu} sans aucun feu "
              f"({round(choisi['sans_feu_an'] * annees)} jours sur {round(choisi['jours_an'] * annees)} en {annees} ans)"),
     # Objectif O1 du dossier (kpi/objectifs.md), proposition de l'équipe (D009).
     ("Objectif 2027-2029", "au moins 45 % des jours de feu couverts, avec au plus 30 jours de dispositif par an "
                            "(un plafond fixé par l'équipe, à remplacer par celui que vous fixerez)"),
     ("Limite", f"ces 3 dernières années, seulement {fr(choisi['recents'], 0)} % des jours de feu couverts : "
                "l'objectif de 45 % peut ne pas être atteint")],
    "fa-gauge-high"))

# Lien vers l'étape suivante du parcours.
parcours.suivante(2)
