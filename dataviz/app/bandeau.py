"""Bandeau animé de la page d'accueil : une lisière de forêt de Côte-d'Or, un camion de feux
de forêt et deux pompiers qui arrivent en courant, sautent dans le camion, puis le camion
démarre et sort de la bande par la droite, vers la route du parcours (parcours.py). Il
annonce le sujet (la sortie des équipes) dès l'arrivée.

Choix validés par Melvyn sur maquette (10/12) :
- style plus réel mais sobre (formes simples, verts adoucis), aligné sur la largeur du texte ;
- séquence jouée une seule fois à l'ouverture (environ 7 s), puis plus rien ne bouge ;
- coupée si l'ordinateur demande moins d'animations (prefers-reduced-motion).

Le dessin est un SVG servi en image (data URI) : st.html retire les <svg> intégrés, pas les
images, et les animations CSS écrites dans le SVG fonctionnent aussi dans une image.
"""

import base64
import random
import time

from maquette_sdis21 import BANDE, MARINE

# Couleurs du paysage : verts pâles pour le fond (profondeur), plus foncés devant, troncs bruns.
FOND_SAPIN, FOND_FEUILLU = "#CFE0D2", "#D8E6D9"
VERTS_SAPIN = ("#4F8A63", "#5E9470", "#6FA07F")   # trois étages, du bas (foncé) au haut (clair)
FEUILLU_OMBRE, FEUILLU_LUMIERE = "#6E9F7C", "#80AE8C"
TRONC, SOL = "#7A6450", "#EAE4DC"


def coureur(tenue: str, bandes: str) -> str:
    """Pompier qui court vers la gauche (vers le camion), corps penché en avant, dans un
    repère de 24 x 30. Deux positions de bras et de jambes (classes .pas-a et .pas-b) :
    en les alternant, on obtient la foulée. Même casque et mêmes couleurs que les pompiers
    de la page du seuil (m.isotype_pompiers)."""
    trait = f'fill="none" stroke="{tenue}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"'
    return (f'<path d="M7 7 Q7 1 13 1 Q19 1 19 7 Z" fill="{tenue}"/>'          # casque
            f'<rect x="5.5" y="6.5" width="15" height="2" rx="1" fill="{tenue}"/>'  # visière
            f'<circle cx="12" cy="11" r="3" fill="{tenue}"/>'                      # tête
            f'<path d="M9 14 H17 L19 24 H10.5 Z" fill="{tenue}"/>'                 # veste penchée
            f'<path d="M9.7 18 H17.8 L18.1 19.4 H10 Z" fill="{bandes}"/>'          # bande jaune
            # Position A : bras et jambes écartés (grande foulée) ; c'est la pose finale.
            f'<g class="pas-a"><polyline points="10,16 5,20" {trait}/><polyline points="17,16 21,12" {trait}/>'
            f'<polyline points="12,23 7,26 4,30" {trait}/><polyline points="17,23 21,27 24,25" {trait}/></g>'
            # Position B : bras et jambes qui se croisent (passage de la foulée).
            f'<g class="pas-b"><polyline points="10,16 7,12" {trait}/><polyline points="17,16 20,21" {trait}/>'
            f'<polyline points="12,23 13,27 11,30" {trait}/><polyline points="17,23 15,27 17,30" {trait}/></g>')


def arbres() -> str:
    """La lisière en deux plans. Fond : rangée continue de sapins et de feuillus pâles.
    Devant : quelques arbres plus foncés, à droite seulement, pour laisser le camion dégagé."""
    alea = random.Random(21)   # graine fixe : le même paysage à chaque affichage
    formes = []
    x = -10
    while x < 870:             # le fond couvre toute la largeur (860), un peu au-delà des bords
        h = alea.uniform(34, 56)
        if alea.random() < 0.6:   # 60 % de sapins : triangle simple
            formes.append(f'<path d="M{x:.0f} 100 L{x + h * .22:.0f} {100 - h:.0f} L{x + h * .44:.0f} 100 Z" fill="{FOND_SAPIN}"/>')
            x += h * .3
        else:                     # feuillu : une touffe ronde sur un tronc fin
            r = h * .28
            formes.append(f'<circle cx="{x + r:.0f}" cy="{100 - h + r:.0f}" r="{r:.0f}" fill="{FOND_FEUILLU}"/>'
                          f'<rect x="{x + r - 1:.0f}" y="{100 - h + 2 * r - 2:.0f}" width="2" height="{h - 2 * r + 2:.0f}" fill="{FOND_FEUILLU}"/>')
            x += r * 1.6
    for x in [470, 505, 560, 600, 640, 700, 735, 790, 830]:
        h = alea.uniform(48, 72)
        if alea.random() < 0.55:
            # Sapin à trois étages (plus naturel qu'un seul triangle).
            bas = 100 - h * .12
            etages = "".join(
                f'<path d="M{x} {bas - h * (.38 + .27 * k):.0f} L{x + h * (.22 - .05 * k):.1f} {bas - h * .3 * k:.0f} '
                f'L{x - h * (.22 - .05 * k):.1f} {bas - h * .3 * k:.0f} Z" fill="{VERTS_SAPIN[k]}"/>'
                for k in range(3))
            formes.append(f'<rect x="{x - 1.5:.0f}" y="{bas:.0f}" width="3" height="{h * .12:.0f}" fill="{TRONC}"/>{etages}')
        else:
            # Feuillu (chêne, hêtre) : trois touffes qui se chevauchent, deux tons de vert.
            r = h * .2
            haut = 100 - h
            formes.append(f'<rect x="{x - 1.5:.0f}" y="{haut + 2.6 * r:.0f}" width="3" height="{h - 2.6 * r:.0f}" fill="{TRONC}"/>'
                          f'<circle cx="{x - r * .7:.0f}" cy="{haut + 1.7 * r:.0f}" r="{r:.0f}" fill="{FEUILLU_OMBRE}"/>'
                          f'<circle cx="{x + r * .7:.0f}" cy="{haut + 1.8 * r:.0f}" r="{r * .95:.0f}" fill="{FEUILLU_OMBRE}"/>'
                          f'<circle cx="{x:.0f}" cy="{haut + r:.0f}" r="{r * 1.05:.0f}" fill="{FEUILLU_LUMIERE}"/>')
    return "".join(formes)


def camion() -> str:
    """Camion de feux de forêt vu de côté, tourné vers la gauche (vers où il part). Roues à
    deux rayons (classe .roue) pour qu'on les voie tourner ; gyrophare bleu (classe .gyro)."""
    roues = "".join(f'<circle cx="{x}" cy="96" r="8" fill="#2B2B2B"/>'
                    f'<g class="roue"><circle cx="{x}" cy="96" r="3.4" fill="#9A9591"/>'
                    f'<line x1="{x - 6}" y1="96" x2="{x + 6}" y2="96" stroke="#9A9591" stroke-width="1.2"/>'
                    f'<line x1="{x}" y1="90" x2="{x}" y2="102" stroke="#9A9591" stroke-width="1.2"/></g>'
                    for x in (170, 250))
    volets = "".join(f'<line x1="{x}" y1="58" x2="{x}" y2="78" stroke="#9E1A1A" stroke-width="1"/>' for x in range(197, 270, 12))
    return ('<path d="M150 92 V70 Q150 62 158 62 H185 V92 Z" fill="#C62828"/>'                 # cabine
            '<path d="M156 66 H178 V76 H153 Z" fill="#DCE8F2"/>'                                # vitre
            '<rect x="185" y="54" width="88" height="38" rx="3" fill="#B71C1C"/>'               # caisse
            + volets +
            '<rect x="150" y="81" width="123" height="3" fill="white" opacity=".9"/>'           # bande blanche
            '<rect x="146" y="91" width="130" height="4" rx="2" fill="#3A3A3A"/>'               # bas de caisse
            + roues +
            '<rect x="162" y="58" width="12" height="4" rx="1.5" fill="#1E4FA8"/>'              # gyrophare éteint
            '<rect class="gyro" x="162" y="58" width="12" height="4" rx="1.5" fill="#4FA3FF"/>' # gyrophare allumé
            '<ellipse class="gyro" cx="168" cy="59" rx="16" ry="6" fill="#4FA3FF" opacity=".18"/>')  # halo


# Animations (CSS dans le SVG). Le dessin est ensuite retourné en miroir (bandeau_accueil) :
# à l'écran, « gauche » devient « droite ». Séquence jouée une seule fois :
#   0 à 2,5 s : les deux pompiers arrivent en courant (le second 0,35 s après) ;
#   2,5 à 3,6 s : ils sautent vers la cabine ; dessinés derrière le camion, ils « montent dedans » ;
#   3,6 s : fumée d'échappement ; 3,8 s : le camion démarre, accélère et sort par la gauche.
# Les déplacements sont en unités du dessin (largeur totale 860).
ANIMATIONS = """
  .gyro { animation: gyro 2.4s ease-in-out infinite; }
  @keyframes gyro { 0%, 100% { opacity: 0; } 15%, 35% { opacity: 1; } 50% { opacity: 0; } }
  .p1 { animation: saut1 3.3s both; } .p2 { animation: saut2 3.3s .35s both; }
  .p2 .pas-a, .p2 .pas-b { animation-delay: .35s; }
  @keyframes saut1 { 0% { transform: translate(160px, 0); animation-timing-function: ease-out; }
                     76% { transform: translate(0, 0); opacity: 1; } 88% { transform: translate(-70px, -16px); opacity: 1; }
                     100% { transform: translate(-118px, -4px); opacity: 0; } }
  @keyframes saut2 { 0% { transform: translate(160px, 0); animation-timing-function: ease-out; }
                     76% { transform: translate(0, 0); opacity: 1; } 88% { transform: translate(-95px, -18px); opacity: 1; }
                     100% { transform: translate(-162px, -4px); opacity: 0; } }
  .camion { animation: roule 3.2s cubic-bezier(.55, 0, .9, .6) 3.8s both; }
  @keyframes roule { 0% { transform: translateX(0); } 4% { transform: translateX(2px); } 100% { transform: translateX(-320px); } }
  .roue { transform-box: fill-box; transform-origin: center; animation: tourne .45s linear 3.9s 8; }
  @keyframes tourne { to { transform: rotate(-360deg); } }
  .fumee { opacity: 0; transform-box: fill-box; transform-origin: center; animation: fumee 1.3s ease-out both; }
  @keyframes fumee { 0% { opacity: .7; transform: scale(.4); } 100% { opacity: 0; transform: translate(16px, -10px) scale(2.2); } }
  .pas-a { animation: pas-a .36s steps(1) 7; } .pas-b { animation: pas-b .36s steps(1) 7; opacity: 0; }
  @keyframes pas-a { 0% { opacity: 1; } 50% { opacity: 0; } }
  @keyframes pas-b { 0% { opacity: 0; } 50% { opacity: 1; } }
  @media (prefers-reduced-motion: reduce) {
    .gyro, .p1, .p2, .pas-a, .pas-b, .camion, .roue, .fumee { animation: none; }
    .gyro { opacity: .6; } }
"""


def bandeau_accueil() -> str:
    """Le bandeau complet, en image pleine largeur (s'adapte à la largeur du texte).
    Ordre de dessin : forêt, sol, fumée, pompiers, puis camion par-dessus (les pompiers
    passent derrière lui en sautant)."""
    # Miroir (translate + scale -1) : les pompiers arrivent de la gauche et le camion part vers
    # la droite, dans le sens de la route des étapes affichée sur les pages suivantes.
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 24 860 84"><style>{ANIMATIONS}</style>'
           f'<g transform="translate(860 0) scale(-1 1)">'
           f'{arbres()}<rect x="0" y="100" width="860" height="8" fill="{SOL}"/>'
           '<circle class="fumee" cx="281" cy="92" r="3" fill="#B9B2AA" style="animation-delay:3.6s"/>'
           '<circle class="fumee" cx="283" cy="90" r="3" fill="#CFC9C1" style="animation-delay:3.95s"/>'
           f'<g class="p1"><g transform="translate(288 59) scale(1.36)">{coureur(MARINE, BANDE)}</g></g>'
           f'<g class="p2"><g transform="translate(332 59) scale(1.36)">{coureur(MARINE, BANDE)}</g></g>'
           f'<g class="camion">{camion()}</g></g>'
           f'<!-- {time.time()} --></svg>')   # repère unique : animation neuve à chaque affichage
    code = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    # Marges verticales : le bandeau respire entre le titre et les deux phrases du verdict.
    return (f'<div style="margin:18px 0 20px"><img src="data:image/svg+xml;base64,{code}" '
            f'alt="Deux pompiers courent vers un camion de feux de forêt qui part" '
            f'style="display:block;width:100%;height:auto"></div>')
