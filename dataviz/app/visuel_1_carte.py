"""Maquette du visuel 1 (série SDIS 21) : où surveiller ?

Question du SDIS : où concentrer ses moyens ?
Message : près de la moitié des feux de Côte-d'Or partent dans 2 communes sur 10,
celles qui sont à la fois boisées et habitées.

Produit visuel_1_carte.html : une page HTML autonome (police, icônes, fond de carte et
Leaflet chargés en ligne). La carte est interactive (zoom, déplacement, survol d'une
commune) sur un fond OpenStreetMap clair, proche des cartes opérationnelles que les
pompiers connaissent. Elle est construite par carte_leaflet(), que l'app Streamlit
pourra réutiliser avec st.components.v1.html.

Données : couche silver (entrepot.duckdb, lecture seule) en attendant la couche gold
(PR #292) ; contours : Admin Express 2026 déjà téléchargé (data/raw/admin_express).
Règle D005 : aucun nombre de feux par commune n'est affiché, ni sur la carte ni au
survol, seulement des totaux par groupe.

Utilisation : python visuel_1_carte.py (depuis n'importe quel dossier).
"""

from pathlib import Path

import duckdb
import geopandas as gpd

# --- Chemins -------------------------------------------------------------------
# Ce fichier est dans dataviz/app/ : la racine du dépôt est deux dossiers plus haut.
# .resolve() évite qu'un chemin relatif soit mal compris quand Streamlit lance l'app.
DEPOT = Path(__file__).resolve().parents[2]
ENTREPOT = DEPOT / "entrepot.duckdb"
CONTOURS = DEPOT / "data" / "raw" / "admin_express" / "communes_2026_21.geojson"
SORTIE = Path(__file__).resolve().parent / "visuel_1_carte.html"

# --- Paramètres de l'indicateur 7 (mêmes valeurs que sa fiche et son visuel) ----
DEPARTEMENT = "21"
DEBUT, FIN = 2015, 2025

# --- Identité « SDIS » (rouge validé, police Poppins de la charte) --------------
ROUGE = "#C62828"         # couleur principale : les communes à fort enjeu
ROUGE_PALE = "#F3D4D1"    # même teinte, pâle : le reste (isolation pré-attentive)
ROUGE_MOYEN = "#E59A93"   # teinte intermédiaire : les maisons, pour ne pas rivaliser avec les flammes
ENCRE, GRIS = "#1F2328", "#5F6670"
FOND, PISTE = "#FAF8F5", "#E9E5E0"


def fr(x: float, decimales: int = 0) -> str:
    """Nombre à la française : virgule décimale, espace fine insécable pour les milliers."""
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def lire_communes() -> list[tuple]:
    """Lit, pour chaque commune de Côte-d'Or, sa population, sa part de forêt et
    son nombre de feux sur 2015-2025 (les feux ne servent qu'aux totaux par groupe)."""
    con = duckdb.connect(str(ENTREPOT), read_only=True)
    lignes = con.execute(
        f"""
        SELECT c.code_insee, c.population, c.part_foret, count(f.id_feu) AS feux
        FROM dim_commune c
        LEFT JOIN fait_feu f ON f.code_insee = c.code_insee AND f.annee BETWEEN {DEBUT} AND {FIN}
        WHERE c.code_departement = '{DEPARTEMENT}'
        GROUP BY ALL
        """
    ).fetchall()
    con.close()
    return lignes


def mediane(valeurs: list[float]) -> float:
    """Médiane simple, sans bibliothèque, pour pouvoir l'expliquer à l'oral."""
    v = sorted(valeurs)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def calculer(lignes: list[tuple]) -> dict:
    """Classe les communes (fort enjeu = plus boisée ET plus peuplée que la médiane,
    au sens strict, comme la fiche de l'indicateur 7) et calcule les totaux par groupe."""
    med_pop = mediane([l[1] for l in lignes if l[1] is not None])
    med_foret = mediane([l[2] for l in lignes if l[2] is not None])
    fort = {l[0] for l in lignes
            if l[1] is not None and l[2] is not None and l[1] > med_pop and l[2] > med_foret}
    feux_total = sum(l[3] for l in lignes)
    feux_fort = sum(l[3] for l in lignes if l[0] in fort)
    return {
        "fort": fort,
        # Population et part de forêt par commune : données publiques, montrées au survol.
        "infos": {l[0]: (l[1], l[2]) for l in lignes},
        "n_communes": len(lignes),
        "n_fort": len(fort),
        "part_communes": 100 * len(fort) / len(lignes),
        "feux_total": feux_total,
        "feux_fort": feux_fort,
        "part_feux": 100 * feux_fort / feux_total,
    }


def carte_leaflet(r: dict, ident: str = "carte-communes", vive: str = ROUGE, pale: str = ROUGE_PALE) -> str:
    """Carte interactive des communes avec Leaflet : fort enjeu en rouge, les autres en rouge
    pâle, sur un fond de carte gris clair (Esri, sans clé).
    Pourquoi Leaflet et pas Plotly : le fond de carte de Plotly (MapLibre) a besoin de WebGL et
    d'un script d'arrière-plan que le navigateur bloque quand la page est ouverte comme fichier ;
    Leaflet dessine les communes en SVG et le fond en images, il marche partout.
    Au survol : nom, groupe, population, part de forêt ; jamais de nombre de feux (D005).
    Renvoie un fragment HTML ; dans Streamlit : st.components.v1.html(page, height=...)."""
    g = gpd.read_file(CONTOURS)
    # Simplification légère (environ 50 m) : invisible à l'écran, allège la page.
    g["geometry"] = g.geometry.simplify(0.0005)
    g["fort"] = g["code_insee"].isin(r["fort"])

    def survol(c) -> str:
        pop, foret = r["infos"].get(c["code_insee"], (None, None))
        groupe = (f"<b style='color:{vive}'>Boisée et habitée</b>" if c["fort"]
                  else "Moins boisée ou moins habitée")
        return (f"<b>{c['nom_officiel']}</b><br>{groupe}<br>"
                f"{fr(pop) if pop is not None else '?'} habitants · "
                f"forêt : {fr(100 * foret) if foret is not None else '?'} % de la surface")

    g["survol"] = g.apply(survol, axis=1)
    communes = g[["fort", "survol", "geometry"]].to_json()
    contour = gpd.GeoSeries([g.geometry.union_all()], crs=g.crs).to_json()
    return f"""
    <div id="{ident}" class="leaflet-cadre" style="height:470px"></div>
    <script>
    (function () {{
      const carte = L.map('{ident}', {{scrollWheelZoom: true, zoomSnap: 0.25}});
      // Fond gris clair d'Esri : sans clé, et accepté même quand la page est ouverte comme
      // fichier (le fond CARTO affiche alors « API KEY REQUIRED »).
      L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
        attribution: 'Fond &copy; Esri, HERE, Garmin, &copy; OpenStreetMap', maxZoom: 16 }}).addTo(carte);
      // Style d'une commune : rouge vif si fort enjeu, rouge pâle sinon, bord blanc fin.
      // Couleurs passées en paramètre (vive et pâle) : la maquette choisit sa palette.
      const style = f => ({{ fillColor: f.properties.fort ? '{vive}' : '{pale}',
                             fillOpacity: f.properties.fort ? 0.78 : 0.55, color: 'white', weight: 0.6 }});
      const couche = L.geoJSON({communes}, {{
        style: style,
        onEachFeature: (f, couche) => {{
          couche.bindTooltip(f.properties.survol, {{sticky: true, className: 'bulle'}});
          // Au survol, la commune est soulignée d'un trait foncé.
          couche.on('mouseover', () => couche.setStyle({{weight: 2, color: '{ENCRE}'}}));
          couche.on('mouseout', () => couche.setStyle(style(f)));
        }}
      }}).addTo(carte);
      L.geoJSON({contour}, {{style: {{fill: false, color: '{ENCRE}', weight: 1.2, opacity: 0.55}},
                            interactive: false}}).addTo(carte);
      carte.fitBounds(couche.getBounds(), {{padding: [8, 8]}});
      // Carte dans un onglet caché : elle doit recalculer sa taille quand l'onglet s'affiche.
      (window.CARTES = window.CARTES || []).push(() => {{ carte.invalidateSize(); carte.fitBounds(couche.getBounds(), {{padding: [8, 8]}}); }});
    }})();
    </script>"""


def isotype(icone: str, part: float, couleur: str) -> str:
    """Rangée de 10 pictogrammes : chacun vaut 10 % ; le dernier est rempli en
    partie (part = 46,6 % remplit 4 icônes et 66 % de la cinquième)."""
    cases = []
    for i in range(10):
        remplissage = max(0.0, min(1.0, part / 10 - i)) * 100
        cases.append(
            f'<span class="picto"><i class="fa-solid {icone} fantome"></i>'
            f'<span class="plein" style="width:{remplissage:.0f}%">'
            f'<i class="fa-solid {icone}" style="color:{couleur}"></i></span></span>'
        )
    return "".join(cases)


def page(r: dict, carte: str) -> str:
    """Assemble la page : question, titre-message, carte, comparaison, recommandation."""
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>SDIS 21 · Où surveiller</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  body {{ margin:0; background:{FOND}; font-family:Poppins,'Segoe UI',sans-serif; color:{ENCRE}; }}
  .carte-visuel {{ max-width:900px; margin:32px auto; background:white; border-radius:14px;
                  border-left:6px solid {ROUGE}; padding:40px 48px 28px; box-shadow:0 1px 3px rgba(0,0,0,.06); }}
  .kicker {{ font-size:11px; font-weight:600; letter-spacing:.12em; text-transform:uppercase; color:{ROUGE}; }}
  .kicker i {{ margin-right:6px; }}
  .question {{ margin-top:14px; font-size:13.5px; color:{GRIS}; }}
  .question b {{ color:{ENCRE}; font-weight:600; }}
  h1 {{ font-weight:800; font-size:27px; line-height:1.25; letter-spacing:-.01em; margin:6px 0 24px; }}
  h1 .entite {{ color:{ROUGE}; }}
  .pastille {{ display:inline-block; background:{ROUGE}; color:white; border-radius:999px;
               padding:0 13px; font-size:21px; line-height:1.45; vertical-align:2px; margin-left:8px; }}
  .corps {{ display:grid; grid-template-columns:1.35fr 1fr; gap:34px; align-items:center; }}
  .cadre-carte {{ border-radius:10px; overflow:hidden; border:1px solid {PISTE}; }}
  .bulle {{ font-family:Poppins,sans-serif; font-size:12px; line-height:1.45; }}
  .aide {{ font-size:11px; color:{GRIS}; margin-top:8px; }}
  .aide i {{ margin-right:5px; }}
  .legende {{ font-size:12px; color:{GRIS}; margin-top:6px; display:flex; gap:18px; flex-wrap:wrap; }}
  .legende span::before {{ content:''; display:inline-block; width:11px; height:11px; border-radius:3px;
                          margin-right:6px; vertical-align:-1px; background:var(--c); }}
  .ligne {{ margin-bottom:24px; }}
  .etiquette {{ font-size:12px; color:{GRIS}; margin-bottom:6px; }}
  .chiffre {{ font-weight:700; font-size:18px; color:{ROUGE}; margin-top:4px; }}
  .chiffre.pale {{ color:{GRIS}; }}
  .picto {{ position:relative; display:inline-block; width:24px; font-size:20px; text-align:center; margin-right:2px; }}
  .picto .fantome {{ color:{PISTE}; }}
  .picto .plein {{ position:absolute; left:0; top:0; overflow:hidden; white-space:nowrap; }}
  .picto .plein i {{ width:24px; text-align:center; }}
  .noter {{ font-size:12px; color:{GRIS}; border-top:1px solid {PISTE}; padding-top:10px; margin-top:4px; }}
  .noter b {{ color:{ENCRE}; font-weight:600; }}
  .reco {{ margin-top:26px; background:#FBEDEC; border-radius:12px; padding:18px 22px;
           display:flex; gap:16px; align-items:flex-start; }}
  .badge {{ flex:none; width:38px; height:38px; border-radius:50%; background:{ROUGE}; color:white;
            display:flex; align-items:center; justify-content:center; font-size:17px; }}
  .reco .titre {{ font-size:11px; font-weight:600; letter-spacing:.12em; text-transform:uppercase; color:{ROUGE}; }}
  .reco p {{ margin:4px 0 0; font-size:14px; line-height:1.5; }}
  .source {{ font-size:10.5px; color:#9A9591; margin-top:18px; }}
  @media (max-width:760px) {{ .corps {{ grid-template-columns:1fr; }} .carte-visuel {{ padding:28px 22px; }}
                             h1 {{ font-size:22px; }} }}
</style></head><body>
<div class="carte-visuel">
  <div class="kicker"><i class="fa-solid fa-helmet-safety"></i>SDIS 21 · Feux de forêt · 1/5 · Où surveiller</div>
  <div class="question">Votre question : <b>où concentrer vos moyens ?</b></div>
  <h1>Près de la moitié des feux partent dans<br>
      <span class="entite">{r['n_fort']}&nbsp;communes</span> boisées et habitées
      <span class="pastille">{fr(r['part_feux'])}&nbsp;%</span></h1>

  <div class="corps">
    <div>
      <div class="cadre-carte">{carte}</div>
      <div class="aide"><i class="fa-solid fa-hand-pointer"></i>Survolez une commune ; molette pour zoomer, glisser pour se déplacer.</div>
      <div class="legende">
        <span style="--c:{ROUGE}">Plus boisée <b>et</b> plus peuplée que la moitié des communes</span>
        <span style="--c:{ROUGE_PALE}">Les autres communes</span>
      </div>
    </div>
    <div>
      <div class="ligne">
        <div class="etiquette">Ces communes, parmi les {fr(r['n_communes'])} du département</div>
        <div>{isotype('fa-house-chimney', r['part_communes'], ROUGE_MOYEN)}</div>
        <div class="chiffre pale">{r['n_fort']} communes, soit 2 sur 10</div>
      </div>
      <div class="ligne">
        <div class="etiquette">Les feux de forêt qui y sont partis (2015-2025)</div>
        <div>{isotype('fa-fire', r['part_feux'], ROUGE)}</div>
        <div class="chiffre">{r['feux_fort']} feux sur {r['feux_total']}, près de 5 sur 10</div>
      </div>
      <div class="noter"><b>À noter :</b> ces communes ont plus de forêt et plus d'habitants que les autres :
        qu'il y parte plus de feux est attendu. C'est justement pour cela qu'il faut y être présent.</div>
    </div>
  </div>

  <div class="reco">
    <div class="badge"><i class="fa-solid fa-truck-droplet"></i></div>
    <div>
      <div class="titre">Notre recommandation</div>
      <p>Les jours où l'indice atteint <b>21,3 (plutôt jaune)</b>, faites passer les patrouilles par ces
         <b>{r['n_fort']}&nbsp;communes</b>. Presque rien en plus : les patrouilles ont lieu de toute façon.
         On ne sait pas encore combien de feux elles éviteront.</p>
    </div>
  </div>

  <div class="source">Côte-d'Or, feux de forêt de 2015 à 2025 (base nationale BDIFF) · contours des communes : IGN Admin Express 2026 ·
    forêt : IGN BD Forêt V2 · fond de carte : © Esri, © OpenStreetMap · aucun nombre de feux par commune n'est affiché.</div>
</div>
</body></html>"""


def main() -> None:
    r = calculer(lire_communes())
    carte = carte_leaflet(r)
    SORTIE.write_text(page(r, carte), encoding="utf-8")
    print(f"{r['n_fort']} communes à fort enjeu sur {r['n_communes']} ({r['part_communes']:.1f} %), "
          f"{r['feux_fort']} feux sur {r['feux_total']} ({r['part_feux']:.1f} %)")
    print(f"Écrit : {SORTIE}")


if __name__ == "__main__":
    main()
