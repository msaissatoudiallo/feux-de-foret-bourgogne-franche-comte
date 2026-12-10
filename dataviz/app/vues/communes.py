"""Page 4 Les communes : les communes où au moins un feu est parti, pour la ou les années choisies,
et les 3 secteurs à surveiller (recommandation 3, version 2 de Jane, D037).
Reprend l'en-tête, la note et la recommandation de onglet_communes() et la carte
carte_annees() de la maquette. Les années se choisissent dans une barre à choix multiples
(demande de l'équipe, 10/12 : glisser un curseur faisait passer par des années non
voulues), avec une case pour voir toutes les années. La carte Leaflet a
besoin de JavaScript, elle est donc affichée dans un cadre (st.iframe ; notre HTML, jamais
un contenu venu de l'extérieur)."""

import re

import streamlit as st

import commun as c
import parcours
import maquette_sdis21 as m

c.appliquer_style()
parcours.route(4)   # route des étapes, camion et pompiers
d = c.donnees()
r, a, sec = d["communes"], d["annees"], d["secteurs"]

html = m.onglet_communes(r, a, "@@CARTE@@", sec, d["choisi"])
entete = html[:html.index('<div class="curseur">')]
note = re.search(r'<div class="noter">.*?</div>', html, flags=re.S).group(0)
reco = html[html.index('<div class="reco">'):]

c.bloc(entete)
# Filtre des années, comme un segment Excel mais en liste déroulante (demande de Melvyn, 10/12) :
# - par défaut, choisir une année la REMPLACE : on voit 2020, puis 2022 seule ;
# - case « Plusieurs années » cochée : chaque choix s'AJOUTE (2020 et 2022), croix pour retirer ;
# - case « Toutes les années » : les 11 années (elle coche aussi « Plusieurs années »).
# Deux widgets pour la même liste : une liste simple (se referme seule, remplace) quand une
# seule année est voulue, une liste à choix multiples sinon. Les rappels (callbacks) gardent
# les deux cases et la liste d'accord.
TOUTES = list(range(m.DEBUT, m.FIN + 1))
for cle, valeur in {"annee": m.FIN, "annees": [m.FIN], "plusieurs": False, "toutes": False}.items():
    st.session_state.setdefault(cle, valeur)          # valeurs de départ ici, pas dans les widgets


def choisir_une() -> None:
    """Liste simple : l'année choisie remplace la précédente ; « Toutes » se décoche."""
    st.session_state["toutes"] = False


def choisir_plusieurs() -> None:
    """Liste multiple : « Toutes » est cochée seulement si les 11 années y sont."""
    st.session_state["toutes"] = sorted(st.session_state["annees"]) == TOUTES


def basculer_plusieurs() -> None:
    """On coche « Plusieurs années » : on part de l'année affichée. On la décoche : on garde la
    dernière année ajoutée (ou 2025 si toutes étaient affichées)."""
    if st.session_state["plusieurs"]:
        st.session_state["annees"] = [st.session_state["annee"]]
    else:
        annees = st.session_state["annees"]
        st.session_state["annee"] = m.FIN if st.session_state["toutes"] or not annees else annees[-1]
        st.session_state["toutes"] = False


def basculer_toutes() -> None:
    """On coche « Toutes » : les 11 années, en mode plusieurs. On la décoche : retour à 2025."""
    if st.session_state["toutes"]:
        st.session_state["plusieurs"] = True
        st.session_state["annees"] = TOUTES[:]
    else:
        st.session_state["annees"] = [m.FIN]
        st.session_state["annee"] = m.FIN


if st.session_state["plusieurs"]:
    choisies = sorted(st.multiselect("Années affichées", options=TOUTES, key="annees",
                                     on_change=choisir_plusieurs, placeholder="Choisir une ou plusieurs années",
                                     select_all=False))   # nos cases remplacent le « Select all » anglais
else:
    choisies = [st.selectbox("Année affichée", options=TOUTES, key="annee", on_change=choisir_une,
                             placeholder="Choisir une année")]   # sinon « Choose an option » en anglais
case_1, case_2, _ = st.columns([1, 1.4, 2])
case_1.checkbox("Plusieurs années", key="plusieurs", on_change=basculer_plusieurs)
case_2.checkbox(f"Toutes les années ({m.DEBUT} à {m.FIN})", key="toutes", on_change=basculer_toutes)
if not choisies:                     # jamais une carte vide sans explication
    st.info("Choisissez au moins une année pour afficher la carte.")
    c.bloc(reco)
    st.stop()

# Totaux sur les années choisies. Une commune touchée deux années n'est comptée qu'une fois.
# Aucun nombre de feux par commune n'est montré (D005) : seulement rouge ou gris.
n_feux = sum(a["par_annee"][x]["feux"] for x in choisies)
n_communes = sum(1 for annees in a["par_commune"].values() if set(annees) & set(choisies))
n_secteurs = sum(sec["par_annee"][x] for x in choisies)      # feux des 3 secteurs (pas par commune, D005)
une = len(choisies) == 1
toutes = choisies == TOUTES
libelle = f"{m.DEBUT} à {m.FIN}" if toutes else ", ".join(map(str, choisies))


@st.cache_data(show_spinner=False)
def carte(annees: tuple[int, ...]) -> str:
    """Page HTML complète de la carte pour les années choisies : Leaflet (fond, CSS) chargé
    dans le cadre, puis la carte de la maquette. Mise en cache par sélection d'années."""
    return (f'<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">'
            f'<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>'
            f'<style>body{{margin:0}} .bulle{{font-family:Poppins,sans-serif;font-size:12px;line-height:1.45}}'
            # Nom des 3 secteurs sur la carte : le cadre n'a pas le CSS de la page, on le redonne ici.
            f'.nom-secteur{{background:rgba(255,255,255,.82);border:none;box-shadow:none;border-radius:6px;'
            f'padding:1px 6px;font:600 11px Poppins,sans-serif;color:{m.ENCRE}}} .nom-secteur::before{{display:none}}</style>'
            + m.carte_annees(r, a, annee=list(annees), contours=c.DONNEES / "communes_21.geojson",
                             departement=c.DONNEES / "departement_21.geojson",
                             secteurs=c.DONNEES / "secteurs_21.geojson"))


col_g, col_d = st.columns([1.35, 1], gap="large")
with col_g:
    st.iframe(carte(tuple(choisies)), height=472)
    # Légende courte : elle tient sur une ligne quelle que soit la sélection.
    quand = "cette année-là" if une else "sur ces années"
    c.bloc(f'<div class="legende"><span style="--c:{m.ROUGE}">Au moins un feu de forêt {quand}</span>'
           f'<span style="--c:#ECE8E3">Aucun feu</span><span class="secteur">Les 3 secteurs à surveiller</span></div>')
with col_d:
    # Une seule année : affichée en grand comme avant ; plusieurs : plus petit (la liste peut être longue).
    taille = "" if une or toutes else ' style="font-size:22px;line-height:1.3"'
    feux = f"{n_feux} feu{'x' if n_feux > 1 else ''}" if n_feux else ("Aucun feu de forêt cette année" if une else "Aucun feu de forêt ces années")
    periode = "cette année-là" if une else "sur ces années"
    communes = f"{n_communes} commune{'s' if n_communes > 1 else ''}" if n_communes else "-"
    c.bloc(f'<div class="annee-choisie"{taille}>{libelle}</div>'
           f'<div class="ligne"><div class="etiquette">Feux de forêt en Côte-d\'Or {periode}</div>'
           f'<div class="chiffre">{feux}</div>'
           # Part des 3 secteurs pour les années choisies : relie la carte à la recommandation 3.
           + (f'<div class="petit">dont {n_secteurs} dans les 3 secteurs</div>' if n_feux else '')
           + '</div>'
           f'<div class="ligne"><div class="etiquette">Communes touchées</div><div class="chiffre">{communes}</div></div>'
           + note)
c.bloc(reco)

# La liste de la barre à choix multiples reste ouverte après un choix (Streamlit n'a pas de
# réglage pour ça) et cache la carte. Ce petit script (le nôtre, rien venu de l'extérieur) la
# referme : après un clic sur une année de la liste, on retire le curseur de la barre.
# Placé en bas de page, car l'élément prend un peu de hauteur. Installé une seule fois
# (window.fermerListeAnnees), même si la page est relancée.
st.html("""<script>
if (!window.fermerListeAnnees) {
  window.fermerListeAnnees = true;
  document.addEventListener('click', e => {
    if (e.target.closest('[role=option]')) setTimeout(() => document.activeElement && document.activeElement.blur(), 100);
  }, true);
}
</script>""", unsafe_allow_javascript=True)

# Lien vers l'étape suivante du parcours.
parcours.suivante(4)
