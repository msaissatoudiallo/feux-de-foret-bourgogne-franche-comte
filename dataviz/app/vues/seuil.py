"""Page 2 Le seuil : le SDIS choisit un niveau d'indice et voit le gain (jours de feu où ses
équipes sont déjà en place) et le coût (jours de dispositif par an, dont ceux sans aucun
feu). Mêmes blocs que onglet_seuil() de la maquette ; le curseur JavaScript de la maquette
devient un curseur Streamlit, qui recalcule les tuiles à chaque déplacement."""

import streamlit as st

import commun as c
import maquette_sdis21 as m
from visuel_1_carte import fr

c.appliquer_style()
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
part_avec = 100 * avec / s["jours_an"] if s["jours_an"] else 0

# Les trois tuiles de la maquette, remplies pour le niveau choisi.
c.bloc(f"""
<div class="graduation"><span>bas : on sort souvent</span><span>haut : on sort rarement</span></div>
<div class="deux" style="margin-top:14px">
  <div class="tuile"><div class="etiquette">Niveau choisi</div>
    <div class="gros">IFM {niveau(valeur, fr(valeur, 1))}</div></div>
  <div class="tuile">
    <div class="etiquette">Ce que vous gagnez : jours de feu où vos équipes sont déjà en place (région)</div>
    <div class="equipes">{c.svg_en_images(m.isotype_pompiers(s['couverts']))}</div>
    <div class="gros" style="color:{m.MARINE}">{round(s['couverts'] / 10)} sur 10 ({fr(s['couverts'], 1)} %)</div>
    <div class="petit">sur les 3 dernières années : {round(s['recents'] / 10)} sur 10</div></div>
  <div class="tuile">
    <div class="etiquette">Ce que ça coûte : jours de dispositif par an (Côte-d'Or)</div>
    <div class="gros">{fr(s['jours_an'], 1)} jours</div>
    <div class="cout"><div class="avec" style="width:{part_avec:.1f}%"></div>
      <div class="sans" style="width:{100 - part_avec:.1f}%"></div></div>
    <div class="legende-cout"><span class="l-avec">{fr(avec, 1)} avec un feu</span>
      <span class="l-sans">{fr(sans, 1)} sans aucun feu</span></div></div>
</div>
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
     ("Coût", f"environ {fr(choisi['jours_an'])} jours par an, soit {m.euros(choisi['jours_an'] * m.PRIX_JOUR)} par été "
              f"({fr(m.PRIX_JOUR)} € la journée, prix supposé) ; {part_sans_feu} sans aucun feu "
              f"({round(choisi['sans_feu_an'] * annees)} jours sur {round(choisi['jours_an'] * annees)} en {annees} ans)"),
     # Objectif O1 du dossier (kpi/objectifs.md), proposition de l'équipe (D009).
     ("Objectif 2027-2029", "au moins 45 % des jours de feu couverts, avec au plus 30 jours de dispositif par an "
                            "(un plafond fixé par l'équipe, à remplacer par celui que vous fixerez)"),
     ("Limite", f"ces 3 dernières années, seulement {fr(choisi['recents'], 0)} % des jours de feu couverts : "
                "l'objectif de 45 % peut ne pas être atteint")],
    "fa-gauge-high"))
