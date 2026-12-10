"""Parcours guidé par les pompiers (validé par Melvyn sur maquette, 10/12).

En haut de chaque page : une fine route avec les 5 étapes. Le camion arrive depuis la page
d'où l'on vient, puis les deux pompiers font UNE action liée au message de la page (2 à 4 s),
et tout s'arrête :
  1 L'indice      un pompier lit l'indice sur une tablette (vert, jaune, orange) ; à l'orange,
                  l'autre va se placer à l'avant du camion : l'indice annonce, l'équipe se prépare.
  2 Le seuil      gyrophare éteint ; il s'allume (le jaune est atteint), ils remontent et partent.
  3 Le budget     un pompier compte les jours à prévoir sur un tableau : 22 bâtons.
  4 Les communes  patrouille en 3 arrêts ; à chaque arrêt, une épingle rouge = un secteur.
  5 Le printemps  un feu surprise au bout de la route ; ils l'éteignent (fin du parcours).
En bas de chaque page : un lien vers l'étape suivante.

La page précédente est gardée dans la session Streamlit. Les cartes de l'accueil sont des
liens classiques qui rechargent la page (nouvelle session) : elles disent donc d'où l'on vient
dans l'adresse (?depuis=0), mention effacée aussitôt lue. Sans page précédente connue
(rechargement du navigateur) ou sur la même page (un curseur relance la page), aucune
animation : la route montre directement la pose finale.

Le dessin est un SVG servi en image (st.html retire les <svg> intégrés) ; un repère unique
(l'heure) le rend neuf à chaque affichage, sinon le navigateur ressert une animation déjà finie.
"""

import base64
import time

import streamlit as st

from bandeau import camion
from maquette_sdis21 import BANDE, ENCRE, MARINE

# Position de chaque étape sur la route (dessin de 860 de large) ; 0 = départ (l'accueil).
X = [60, 208, 356, 504, 652, 800]
ETAPES = ["Départ", "L'indice", "Le seuil", "Le budget", "Les communes", "Le printemps"]
# Fichier de chaque page (pour les liens « étape suivante », qui gardent la session).
FICHIERS = ["vues/accueil.py", "vues/indice.py", "vues/seuil.py", "vues/budget.py",
            "vues/communes.py", "vues/printemps.py"]

# Pompier debout (même dessin que sur la page du seuil), repère de 24 x 30.
DEBOUT = (f'<path d="M6 8 Q6 2 12 2 Q18 2 18 8 Z" fill="{MARINE}"/>'
          f'<rect x="4.5" y="7.5" width="15" height="2" rx="1" fill="{MARINE}"/>'
          f'<circle cx="12" cy="12.5" r="3" fill="{MARINE}"/>'
          f'<path d="M4 30 V20 Q4 16 9 16 H15 Q20 16 20 20 V30 Z" fill="{MARINE}"/>'
          f'<rect x="4" y="22" width="16" height="1.6" fill="{BANDE}"/>'
          f'<rect x="4" y="25.5" width="16" height="1.6" fill="{BANDE}"/>')
# Camion de l'accueil retourné en miroir : sur la route, il avance vers la droite.
CAMION_DROITE = f'<g transform="scale(-1 1) translate(-422 0)">{camion()}</g>'
# Flamme : même dessin que celle de la page du seuil (orange, cœur jaune).
FLAMME = ('<path d="M12 3 C13 8 19 11 19 19 A7 7 0 0 1 5 19 C5 14 8 12 9 8 C10.5 10 11.5 11 12 11 '
          'C12 8 11.5 5.5 12 3 Z" fill="#E8772E"/>'
          '<path d="M12 14 C13 16.5 15 17.5 15 20.5 A3 3 0 0 1 9 20.5 C9 18.5 11 17.5 12 14 Z" fill="#FFC857"/>')

# Animations communes à toutes les étapes. Les valeurs propres à une étape (durée du trajet,
# départ du gyrophare) sont ajoutées par route_svg().
CSS_COMMUN = """
  @keyframes tourne { to { transform: rotate(360deg); } }
  @keyframes gyro { 0%, 100% { opacity: 0; } 15%, 35% { opacity: 1; } 50% { opacity: 0; } }
  .descend { animation: descend .45s ease-out both; }
  @keyframes descend { from { opacity: 0; transform: translate(-12px, -8px); } to { opacity: 1; transform: none; } }
  @keyframes allume { to { opacity: 1; } }
"""


def pompier(x: float, retard: float, action: str = "", objet: str = "") -> str:
    """Un pompier debout à l'abscisse x. Trois groupes imbriqués : l'action propre à la page
    (classe `action`), la descente du camion (décalée de `retard` secondes), puis le dessin.
    `objet` : ce qu'il tient (la tablette de l'étape 1)."""
    return (f'<g class="{action}"><g class="descend" style="animation-delay:{retard}s">'
            f'<g transform="translate({x} 24) scale(.88)">{DEBOUT}</g>{objet}</g></g>')


def route_svg(de: int, a: int) -> str:
    """La route de l'étape `a`, le camion venant de l'étape `de` (de = a : pose finale)."""
    x, ecart, roule = X[a], X[de] - X[a], de != a
    fin, patrouille = a == 5, a == 4
    # Au printemps, le camion s'arrête avant l'étape pour laisser la place au feu.
    avant, places = (-62, (-56, -32)) if fin else (-8, (4, 27))
    T = 3.4 if patrouille else 1.6          # durée de l'arrivée (la patrouille fait 3 arrêts)
    trajet = f"from {{ transform: translateX({ecart}px); }} to {{ transform: translateX(0); }}"
    css, dessin, gyro_debut = "", "", 0
    p1, p2 = pompier(x + places[0], T), pompier(x + places[1], T + .2)

    if a == 1:
        # Tablette tenue par le pompier de droite : écran vert, puis jaune, puis orange.
        ecrans = "".join(f'<rect x="{x + 44}" y="37" width="6" height="7" fill="{coul}"'
                         + (f' class="ecran" style="animation-delay:{T + t}s"' if t else "") + "/>"
                         for coul, t in (("#3E9B5B", 0), ("#E6BF5C", .9), ("#E8772E", 1.8)))
        tablette = f'<rect x="{x + 43}" y="36" width="8" height="9" rx="1.2" fill="#3A3A3A"/>{ecrans}'
        p1 = pompier(x + places[0], T, "au-camion")          # va à l'avant du camion, à l'orange
        p2 = pompier(x + places[1], T + .2, "", tablette)
        css = (f".ecran {{ opacity: 0; animation: allume .3s both; }}"
               f".au-camion {{ animation: au-camion .8s ease-in-out {T + 2.3}s both; }}"
               "@keyframes au-camion { to { transform: translateX(-20px); } }")
    elif a == 2:
        # Le gyrophare s'allume (le jaune est atteint), les pompiers remontent, le camion repart.
        gyro_debut = T + 1.2
        p1 = pompier(x + places[0], T, "remonte r1")
        p2 = pompier(x + places[1], T + .2, "remonte r2")
        css = (f".remonte {{ animation: remonte .5s ease-in both; }} .r1 {{ animation-delay: {T + 1.7}s; }}"
               f".r2 {{ animation-delay: {T + 1.85}s; }}"
               "@keyframes remonte { to { transform: translate(-26px, -4px); opacity: 0; } }"
               f".depart {{ animation: depart 1.1s ease-in {T + 2.5}s both; }}"
               "@keyframes depart { to { transform: translateX(26px); } }")
    elif a == 3:
        # Tableau sur un piquet ; les 22 jours s'écrivent en bâtons groupés par cinq.
        traits = []
        for i in range(22):
            gx = x + 58 + (i // 5) * 12
            k = i % 5
            coord = (f'x1="{gx + k * 2.4}" y1="33" x2="{gx + k * 2.4}" y2="43"' if k < 4
                     else f'x1="{gx - 1.5}" y1="41.5" x2="{gx + 8.7}" y2="34.5"')   # 5e bâton en travers
            traits.append(f'<line {coord} stroke="{ENCRE}" stroke-width="1.3" stroke-linecap="round" '
                          f'class="trait" style="animation-delay:{T + .6 + i * .09:.2f}s"/>')
        dessin = (f'<line x1="{x + 84}" y1="46" x2="{x + 84}" y2="51" stroke="#8A847D" stroke-width="1.5"/>'
                  f'<rect x="{x + 53}" y="30" width="62" height="16" rx="2" fill="white" stroke="#C9C3BB"/>'
                  + "".join(traits))
        css = ".trait { opacity: 0; animation: allume .05s both; }"
    elif a == 4:
        # Patrouille : arrêts à -100, -50 puis 0 ; une épingle rouge à chaque arrêt (un secteur).
        trajet = (f"0% {{ transform: translateX({ecart}px); }} 35%, 50% {{ transform: translateX(-100px); }}"
                  "68%, 82% { transform: translateX(-50px); } 100% { transform: translateX(0); }")
        dessin = "".join(
            f'<g class="pose" style="animation-delay:{t}s"><path transform="translate({x + dx} 22)" '
            f'd="M0 0 C-3 -4 -5 -6 -5 -9 A5 5 0 0 1 5 -9 C5 -6 3 -4 0 0 Z" fill="#C62828"/>'
            f'<circle cx="{x + dx}" cy="13" r="1.8" fill="white"/></g>'
            for dx, t in ((-136, 1.2), (-86, 2.3), (-36, 3.4)))
        css = (".pose { opacity: 0; transform-box: fill-box; transform-origin: 50% 100%; animation: pose .35s ease-out both; }"
               "@keyframes pose { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: none; } }")
    elif roule:
        # Printemps : le feu n'est dessiné que pendant l'arrivée ; ensuite il est éteint.
        dessin = (f'<g class="eteint"><g class="vacille"><g transform="translate(822 25) scale(.95) translate(-4 -2)">'
                  f'{FLAMME}</g></g></g>'
                  '<path class="eau" d="M787 39 Q806 20 827 40" stroke="#4FA3FF" stroke-width="2.4" fill="none" '
                  'stroke-linecap="round" stroke-dasharray="3 4"/>'
                  '<circle class="fumee" cx="829" cy="42" r="3.5" fill="#B9B2AA" style="animation-delay:3.9s"/>'
                  '<circle class="fumee" cx="833" cy="40" r="3" fill="#CFC9C1" style="animation-delay:4.25s"/>')
        css = (".vacille { transform-box: fill-box; transform-origin: 50% 100%; animation: vacille .45s ease-in-out infinite alternate; }"
               "@keyframes vacille { to { transform: scale(.92, 1.06); } }"
               ".eteint { transform-box: fill-box; transform-origin: 50% 100%; animation: eteint 1.6s ease-in 2.6s both; }"
               "@keyframes eteint { to { transform: scale(0); opacity: 0; } }"
               ".eau { animation: eau 2s linear 2.3s both; }"
               "@keyframes eau { 0% { opacity: 0; stroke-dashoffset: 0; } 8%, 85% { opacity: 1; } "
               "100% { opacity: 0; stroke-dashoffset: -42; } }"
               ".fumee { opacity: 0; transform-box: fill-box; transform-origin: center; animation: fumee 1.4s ease-out both; }"
               "@keyframes fumee { 0% { opacity: .6; transform: scale(.4); } "
               "100% { opacity: 0; transform: translate(4px, -14px) scale(2.4); } }")

    # Les étapes : déjà vues en bleu marine, actuelle en rouge, à venir en blanc.
    etapes = "".join(
        f'<circle cx="{xi}" cy="52" r="5" fill="{MARINE}"/>' if i < a else
        f'<circle cx="{xi}" cy="52" r="7" fill="#C62828" stroke="white" stroke-width="2.5"/>' if i == a else
        f'<circle cx="{xi}" cy="52" r="5" fill="white" stroke="#C9C3BB" stroke-width="1.5"/>'
        for i, xi in enumerate(X))
    # Sans trajet (rechargement, même page) ou si l'ordinateur demande moins d'animations :
    # toutes les animations sautent à leur fin (délai négatif) = pose finale, sans mouvement.
    fige = "" if roule else "* { animation-delay: -60s !important; }"
    style = (CSS_COMMUN + css + fige
             + f".trajet {{ animation: trajet {T}s cubic-bezier(.45,0,.25,1) both; }} @keyframes trajet {{ {trajet} }}"
             + f".roue {{ transform-box: fill-box; transform-origin: center; animation: tourne .4s linear {round(T / .4)}; }}"
             + f".gyro {{ animation: gyro 2.4s ease-in-out {gyro_debut}s infinite both; }}"
             + "@media (prefers-reduced-motion: reduce) { * { animation-delay: -60s !important; } }")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 64"><style>{style}</style>'
            f'<rect x="20" y="50" width="820" height="5" rx="2.5" fill="#E3DFD9"/>'
            f'<rect x="20" y="50" width="{x - 20}" height="5" rx="2.5" fill="{MARINE}" opacity=".35"/>'
            f'{etapes}{dessin}'
            f'<g class="depart"><g class="trajet"><g transform="translate({x + avant} 50) scale(.44) translate(-276 -104)">'
            f'{CAMION_DROITE}</g></g></g>{p1}{p2}'
            f'<!-- {time.time()} --></svg>')   # repère unique : image neuve à chaque affichage


def route(a: int) -> None:
    """Affiche la route en haut de la page `a` (1 à 5) et retient cette page comme la dernière
    vue. Sans page précédente connue, pas de trajet : pose finale."""
    de = st.session_state.get("etape", a)
    # Arrivée par une carte de l'accueil : l'adresse dit d'où l'on vient. On l'efface tout de
    # suite, sinon un rechargement de la page relancerait le trajet.
    if "depuis" in st.query_params:
        de = int(st.query_params["depuis"])
        del st.query_params["depuis"]
    st.session_state["etape"] = a
    code = base64.b64encode(route_svg(de, a).encode("utf-8")).decode("ascii")
    # Noms des étapes sous la route, placés sous chaque point (en % de la largeur).
    noms = "".join(
        f'<span style="position:absolute;left:{xi / 8.6:.2f}%;transform:translateX(-50%);white-space:nowrap;'
        f'font-size:11px;{"color:#C62828;font-weight:700" if i == a else "color:#5E5A56" if i < a else "color:#9A9591"}">'
        f'{nom}</span>'
        for i, (xi, nom) in enumerate(zip(X, ETAPES)))
    st.html(f'<div style="margin:-6px 0 18px"><img src="data:image/svg+xml;base64,{code}" '
            f'alt="Route du parcours : étape {a} sur 5, {ETAPES[a]}" style="display:block;width:100%;height:auto">'
            f'<div style="position:relative;height:18px">{noms}</div></div>')


# Style du bouton « suivant » (comme la maquette) : pilule rouge, texte blanc, à droite.
# Limité au conteneur clé « suivant » (classe st-key-suivant) pour ne toucher aucun autre lien.
STYLE_BOUTON = """<style>
.st-key-suivant { align-items: flex-end !important; margin-top: 8px; }   /* conteneur en colonne : enfant à droite */
.st-key-suivant [data-testid="stPageLink"] a { background: #C62828; border-radius: 999px; padding: 9px 20px; }
.st-key-suivant [data-testid="stPageLink"] a:hover { background: #A61F1F; }
.st-key-suivant [data-testid="stPageLink"] a p { color: white; font-weight: 600; font-size: 14px; }
</style>"""


def bouton(fichier: str, texte: str) -> None:
    """Bouton rouge aligné à droite vers une page. st.page_link (et non un lien HTML) : la
    session est gardée, donc le camion sait d'où il vient. La flèche est dans le texte pour
    être placée après lui, comme sur la maquette."""
    st.html(STYLE_BOUTON)
    with st.container(key="suivant"):
        st.page_link(fichier, label=f"{texte} →")


def suivante(a: int) -> None:
    """Bouton vers l'étape suivante en bas de la page `a` ; sur la dernière, retour à l'accueil."""
    if a < 5:
        bouton(FICHIERS[a + 1], f"Étape suivante : {ETAPES[a + 1]}")
    else:
        bouton(FICHIERS[0], "Fin du parcours : retour à l'accueil")
