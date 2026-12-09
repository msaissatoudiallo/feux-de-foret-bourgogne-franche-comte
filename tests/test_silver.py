"""Tests qualité de la couche silver (ticket #175).

Vérifie les tables de entrepot.duckdb avant de construire la couche gold,
selon les 4 points du ticket :
  1. clés primaires sans doublon et clés étrangères toutes valides ;
  2. nombres de lignes retrouvés (README, profils qualité, ticket) ;
  3. règles de nettoyage des profils bien appliquées (docs/qualite/profil-*.md) ;
  4. résultats notés dans docs/qualite/ (fait à partir de la sortie de pytest).

Chaque valeur attendue vient d'un document du dépôt, cité dans la docstring
du test : aucune n'est inventée ici. Les tests lisent la base sans jamais la
modifier (connexion en lecture seule).

Utilisation (environnement activé, depuis la racine du dépôt, après
python src/construire_silver.py) :
    pytest tests/ -v
"""

from pathlib import Path

import duckdb
import pytest

RACINE = Path(__file__).resolve().parent.parent
ENTREPOT = RACINE / "entrepot.duckdb"
COTE_D_OR = "21"


# -----------------------------------------------------------------------------
# Outils
# -----------------------------------------------------------------------------

@pytest.fixture(scope="session")
def con():
    """Connexion à l'entrepôt, ouverte une seule fois pour tous les tests.

    En lecture seule : un test ne doit jamais pouvoir modifier la base.
    Si la base n'existe pas, les tests sont ignorés avec la marche à suivre,
    plutôt que d'échouer sur une erreur peu claire.
    """
    if not ENTREPOT.exists():
        pytest.skip("entrepot.duckdb absent : lancer d'abord python src/construire_silver.py")
    connexion = duckdb.connect(str(ENTREPOT), read_only=True)
    yield connexion
    connexion.close()


def valeur(con, requete: str):
    """Renvoie la valeur unique d'une requête (un COUNT, une SUM...).

    fetchall()[0][0] et non fetchone() : fetchone n'existe plus sur les
    relations de DuckDB 2.0 (version du requirements.txt).
    """
    return con.sql(requete).fetchall()[0][0]


# -----------------------------------------------------------------------------
# Point 1 du ticket : clés primaires et clés étrangères
# -----------------------------------------------------------------------------

# Clé primaire de chaque table, d'après src/schema_silver.sql.
CLES_PRIMAIRES = {
    "dim_date": ["date"],
    "dim_departement": ["code_departement"],
    "dim_commune": ["code_insee"],
    "passage_commune": ["code_insee_ancien"],
    "dim_maille": ["id_maille"],
    "dim_station": ["num_poste"],
    "fait_feu": ["id_feu"],
    "fait_ifm_jour": ["id_maille", "date"],
    "fait_mdf_jour": ["code_departement", "date"],
    "fait_meteo_jour": ["num_poste", "date"],
}

# Clés étrangères (table, colonne, table visée, colonne visée), d'après src/schema_silver.sql.
CLES_ETRANGERES = [
    ("dim_commune", "code_departement", "dim_departement", "code_departement"),
    ("passage_commune", "code_insee_actuel", "dim_commune", "code_insee"),
    ("dim_maille", "code_departement", "dim_departement", "code_departement"),
    ("dim_station", "code_departement", "dim_departement", "code_departement"),
    ("dim_station", "code_insee", "dim_commune", "code_insee"),
    ("fait_feu", "date_alerte", "dim_date", "date"),
    ("fait_feu", "code_insee", "dim_commune", "code_insee"),
    ("fait_feu", "code_departement", "dim_departement", "code_departement"),
    ("fait_ifm_jour", "id_maille", "dim_maille", "id_maille"),
    ("fait_ifm_jour", "date", "dim_date", "date"),
    ("fait_mdf_jour", "code_departement", "dim_departement", "code_departement"),
    ("fait_mdf_jour", "date", "dim_date", "date"),
    ("fait_meteo_jour", "num_poste", "dim_station", "num_poste"),
    ("fait_meteo_jour", "date", "dim_date", "date"),
]


@pytest.mark.parametrize("table, colonnes", CLES_PRIMAIRES.items())
def test_cle_primaire_sans_doublon(con, table, colonnes):
    """Ticket, point 1 : chaque valeur de la clé primaire n'apparaît qu'une fois.

    On compte les lignes moins les valeurs distinctes : 0 = aucun doublon.
    DuckDB refuse en principe un doublon au chargement ; le test le vérifie
    au lieu de le supposer.
    """
    cle = ", ".join(colonnes)
    doublons = valeur(con, f"SELECT COUNT(*) - COUNT(DISTINCT ({cle})) FROM {table}")
    assert doublons == 0, f"{table} : {doublons} doublons sur ({cle})"


@pytest.mark.parametrize("table, colonnes", CLES_PRIMAIRES.items())
def test_cle_primaire_sans_vide(con, table, colonnes):
    """Ticket, point 1 : aucune partie de la clé primaire n'est vide."""
    condition = " OR ".join(f"{c} IS NULL" for c in colonnes)
    vides = valeur(con, f"SELECT COUNT(*) FROM {table} WHERE {condition}")
    assert vides == 0, f"{table} : {vides} lignes avec une clé vide"


@pytest.mark.parametrize("table, colonne, cible, colonne_cible", CLES_ETRANGERES,
                         ids=[f"{t}.{c}" for t, c, _, _ in CLES_ETRANGERES])
def test_cle_etrangere_valide(con, table, colonne, cible, colonne_cible):
    """Ticket, point 1 : chaque valeur non vide renvoie à une ligne qui existe.

    Une valeur vide n'est pas une erreur ici : certaines colonnes peuvent
    l'être par décision (code_insee des feux introuvables, D026 ; maille en
    mer sans département). Les vides sont comptés par d'autres tests.
    """
    orphelins = valeur(con, f"""
        SELECT COUNT(*) FROM {table} t
        WHERE t.{colonne} IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM {cible} c WHERE c.{colonne_cible} = t.{colonne})
    """)
    assert orphelins == 0, f"{table}.{colonne} : {orphelins} valeurs absentes de {cible}"


# -----------------------------------------------------------------------------
# Point 2 du ticket : nombres de lignes
# -----------------------------------------------------------------------------

# Valeurs exactes du README (partie « Construire la couche silver ») et des profils.
LIGNES_ATTENDUES = {
    "dim_date": 11323,          # README : 1996-2026
    "dim_departement": 96,      # README ; profil Admin Express, règle 9
    "dim_commune": 34746,       # README ; profil Admin Express, règle 3
    "passage_commune": 552,     # profil Admin Express, règle 8
    "dim_station": 111,         # README ; profil Climatologie, règle 2
    "dim_maille": 2501,         # README : grille complète de la zone France
    "fait_feu": 51433,          # ticket #175 ; README
    "fait_mdf_jour": 35616,     # README ; profil Météo des forêts
    "fait_ifm_jour": 9762255,   # profil Copernicus : toutes les mailles jamais vides
}


@pytest.mark.parametrize("table, attendu", LIGNES_ATTENDUES.items())
def test_nombre_de_lignes(con, table, attendu):
    """Ticket, point 2 : chaque table a le nombre de lignes annoncé par la documentation."""
    assert valeur(con, f"SELECT COUNT(*) FROM {table}") == attendu


def test_feux_cote_d_or_2006_2025(con):
    """Ticket, point 2 : 120 feux en Côte-d'Or sur 2006-2025 (ticket #175, README)."""
    n = valeur(con, f"SELECT COUNT(*) FROM fait_feu WHERE code_departement = '{COTE_D_OR}'")
    assert n == 120


def test_feux_cote_d_or_2015_2025(con):
    """Ticket, point 2 : 118 feux en Côte-d'Or sur 2015-2025 (ticket #175, D021, indicateur 1)."""
    n = valeur(con, f"""SELECT COUNT(*) FROM fait_feu
                        WHERE code_departement = '{COTE_D_OR}' AND annee BETWEEN 2015 AND 2025""")
    assert n == 118


def test_communes_cote_d_or(con):
    """Ticket, point 2 : 698 communes en Côte-d'Or (profil Admin Express, fiche source)."""
    n = valeur(con, f"SELECT COUNT(*) FROM dim_commune WHERE code_departement = '{COTE_D_OR}'")
    assert n == 698


def test_mailles_rattachees(con):
    """Ticket, point 2 : 1 038 mailles rattachées à un département (README, profil Copernicus)."""
    assert valeur(con, "SELECT COUNT(code_departement) FROM dim_maille") == 1038


def test_mailles_cote_d_or(con):
    """Ticket, point 2 : 16 mailles en Côte-d'Or (profil Copernicus, tests proposés)."""
    n = valeur(con, f"SELECT COUNT(*) FROM dim_maille WHERE code_departement = '{COTE_D_OR}'")
    assert n == 16


def test_departements_avec_maille(con):
    """Ticket, point 2 : 93 départements ont au moins une maille, tous sauf 75, 92 et 93,
    trop petits pour contenir un centre de maille (profil Copernicus, tests proposés)."""
    n = valeur(con, "SELECT COUNT(DISTINCT code_departement) FROM dim_maille")
    assert n == 93


# -----------------------------------------------------------------------------
# Point 3 du ticket : règles de nettoyage, profil par profil
# -----------------------------------------------------------------------------

# --- BDIFF (docs/qualite/profil-bdiff.md, table fait_feu) ---------------------

def test_bdiff_aucun_feu_outre_mer(con):
    """Profil BDIFF, règle 1 : l'outre-mer est écarté (D022), aucun département en 97."""
    assert valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE code_departement LIKE '97%'") == 0


def test_bdiff_id_feu_annee_numero(con):
    """Profil BDIFF, règle 2 : id_feu = « AAAA-numéro »."""
    erreurs = valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE id_feu <> annee || '-' || numero")
    assert erreurs == 0


def test_bdiff_date_alerte_dans_l_annee(con):
    """Profil BDIFF, règle 3 : la date d'alerte est lue correctement, donc dans l'année du feu."""
    erreurs = valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE year(date_alerte) <> annee")
    assert erreurs == 0


def test_bdiff_heure_minuit_gardee(con):
    """Profil BDIFF, règle 4 : les heures à 00:00 sont gardées, pas supprimées.

    56 feux de métropole sur 2006-2025 (profil BDIFF, partie Exactitude).
    """
    n = valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE heure_alerte = TIME '00:00:00'")
    assert n == 56


def test_bdiff_ancien_formulaire(con):
    """Profil BDIFF, règle 6 : ancien_formulaire vrai pour les feux de 2022 et avant, faux ensuite."""
    erreurs = valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE ancien_formulaire <> (annee <= 2022)")
    assert erreurs == 0


def test_bdiff_ancien_formulaire_nombre(con):
    """Profil BDIFF, règle 6 : 44 896 feux de métropole avec l'ancien formulaire."""
    assert valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE ancien_formulaire") == 44896


@pytest.mark.parametrize("colonne", ["precision_surfaces", "nature"])
def test_bdiff_vide_devient_null(con, colonne):
    """Profil BDIFF, règles 7 et 8 : une valeur vide devient NULL, jamais un texte vide
    ni une valeur inventée."""
    vides = valeur(con, f"SELECT COUNT(*) FROM fait_feu WHERE trim({colonne}) = ''")
    assert vides == 0


def test_bdiff_feux_sans_commune(con):
    """Profil BDIFF, règle 10, et D026 : 281 feux de métropole (2006-2025) n'ont pas de
    commune actuelle (commune fusionnée avant 2017) ; ils gardent leur département.

    Source du chiffre : commentaire de fait_feu dans src/schema_silver.sql (#168).
    """
    assert valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE code_insee IS NULL") == 281


def test_bdiff_ancien_code_remplace_par_code_actuel(con):
    """Profil BDIFF, règle 10 : un code de commune disparu (fusion) est remplacé par le
    code actuel de passage_commune ; un code encore valide est gardé tel quel."""
    erreurs = valeur(con, """
        SELECT COUNT(*) FROM fait_feu f
        LEFT JOIN passage_commune p ON p.code_insee_ancien = f.code_insee_bdiff
        WHERE (p.code_insee_ancien IS NOT NULL AND f.code_insee IS DISTINCT FROM p.code_insee_actuel)
           OR (f.code_insee_bdiff IN (SELECT code_insee FROM dim_commune) AND f.code_insee <> f.code_insee_bdiff)
    """)
    assert erreurs == 0


def test_bdiff_precision_vide_gardee(con):
    """Profil BDIFF, règle 7 : la précision des surfaces vide reste vide, sans valeur par
    défaut : 15 930 feux de métropole sur 2015-2025."""
    n = valeur(con, "SELECT COUNT(*) FROM fait_feu WHERE precision_surfaces IS NULL AND annee BETWEEN 2015 AND 2025")
    assert n == 15930


def test_bdiff_aucun_feu_sans_commune_en_cote_d_or(con):
    """D026 : aucun feu de Côte-d'Or n'est sans commune (recomptage de la PR #191)."""
    n = valeur(con, f"""SELECT COUNT(*) FROM fait_feu
                        WHERE code_insee IS NULL AND code_departement = '{COTE_D_OR}'""")
    assert n == 0


# --- Admin Express (docs/qualite/profil-admin-express.md) ----------------------

def test_admin_express_codes_en_texte(con):
    """Profil Admin Express, règle 2 : codes gardés en texte, zéro de tête compris (01001)."""
    assert valeur(con, "SELECT COUNT(*) FROM dim_commune WHERE code_insee = '01001'") == 1


def test_admin_express_corse(con):
    """Profil Admin Express, règle 2 : la Corse garde ses codes 2A et 2B."""
    n = valeur(con, "SELECT COUNT(*) FROM dim_departement WHERE code_departement IN ('2A', '2B')")
    assert n == 2


def test_admin_express_populations_nulles_gardees(con):
    """Profil Admin Express, règle 5 : les 6 communes sans habitant (Meuse) sont gardées à 0."""
    assert valeur(con, "SELECT COUNT(*) FROM dim_commune WHERE population = 0") == 6


def test_admin_express_surface_positive(con):
    """Profil Admin Express, règle 7 : surface_km2 calculée sur le contour, donc positive."""
    assert valeur(con, "SELECT COUNT(*) FROM dim_commune WHERE surface_km2 <= 0") == 0


def test_admin_express_codes_disparus_cote_d_or(con):
    """Profil Admin Express, règle 8 : les 6 codes disparus de Côte-d'Or (fiche source)
    sont tous rattachés à une commune actuelle."""
    n = valeur(con, """SELECT COUNT(*) FROM passage_commune WHERE code_insee_ancien IN
                       ('21073', '21213', '21486', '21507', '21513', '21621')""")
    assert n == 6


def test_admin_express_codes_rattaches_departement_voisin(con):
    """Profil Admin Express, règle 8 : 2 codes disparus sont rattachés à une commune d'un
    autre département (recherche étendue au département voisin)."""
    n = valeur(con, """
        SELECT COUNT(*) FROM passage_commune p JOIN dim_commune c ON c.code_insee = p.code_insee_actuel
        WHERE left(p.code_insee_ancien, 2) <> c.code_departement
    """)
    assert n == 2


def test_admin_express_bfc(con):
    """Profil Admin Express, règle 9 : 8 départements en Bourgogne-Franche-Comté (région 27)."""
    assert valeur(con, "SELECT COUNT(*) FROM dim_departement WHERE est_bfc") == 8


# --- BD Forêt V2 (docs/qualite/profil-bd-foret.md, tests proposés) -------------

def test_bd_foret_toutes_communes_cote_d_or(con):
    """Profil BD Forêt, tests proposés : les 698 communes de Côte-d'Or ont une surface de forêt."""
    n = valeur(con, f"""SELECT COUNT(*) FROM dim_commune
                        WHERE code_departement = '{COTE_D_OR}' AND surface_foret_km2 IS NULL""")
    assert n == 0


def test_bd_foret_vide_hors_cote_d_or(con):
    """D023 : la forêt n'est calculée que pour la Côte-d'Or, vide ailleurs."""
    n = valeur(con, f"""SELECT COUNT(*) FROM dim_commune
                        WHERE code_departement <> '{COTE_D_OR}' AND surface_foret_km2 IS NOT NULL""")
    assert n == 0


def test_bd_foret_surface_coherente(con):
    """Profil BD Forêt, tests proposés : 0 ≤ surface de forêt ≤ surface de la commune."""
    n = valeur(con, """SELECT COUNT(*) FROM dim_commune
                       WHERE surface_foret_km2 < 0 OR surface_foret_km2 > surface_km2""")
    assert n == 0


def test_bd_foret_part_foret(con):
    """Profil BD Forêt, tests proposés : part_foret = surface de forêt / surface de la commune."""
    n = valeur(con, """SELECT COUNT(*) FROM dim_commune WHERE surface_foret_km2 IS NOT NULL
                       AND abs(part_foret - surface_foret_km2 / surface_km2) > 1e-9""")
    assert n == 0


def test_bd_foret_total_cote_d_or(con):
    """Profil BD Forêt, tests proposés, et règle 4 (8 libellés TFV_G11, sans les peupleraies, D027) :
    3 377,6 km² de forêt dans le contour de la Côte-d'Or, à moins de 0,1 % près
    (tolérance fixée par le profil)."""
    total = valeur(con, f"SELECT SUM(surface_foret_km2) FROM dim_commune WHERE code_departement = '{COTE_D_OR}'")
    assert abs(total - 3377.6) / 3377.6 < 0.001, f"total = {total:.1f} km²"


# --- Données climatologiques (docs/qualite/profil-climatologie.md) -------------

def test_climatologie_stations_cote_d_or(con):
    """Profil Climatologie, règle 2 : code_departement = 2 premiers chiffres du numéro de poste
    (fichiers Q_21 : toutes les stations sont en Côte-d'Or)."""
    erreurs = valeur(con, "SELECT COUNT(*) FROM dim_station WHERE code_departement <> left(num_poste, 2)")
    assert erreurs == 0


def test_climatologie_stations_rattachees(con):
    """Profil Climatologie, règle 3 : les 111 stations sont rattachées à une commune."""
    assert valeur(con, "SELECT COUNT(*) FROM dim_station WHERE code_insee IS NULL") == 0


def test_climatologie_valeurs_non_divisees_par_10(con):
    """Profil Climatologie, règle 5 : valeurs déjà en °C, pas en dixièmes.

    Si elles avaient été divisées par 10, la température maximale la plus
    haute serait de l'ordre de 4 °C ; on vérifie qu'elle dépasse 30 °C.
    """
    assert valeur(con, "SELECT MAX(tx_c) FROM fait_meteo_jour") > 30


@pytest.mark.parametrize("mesure, code", [("rr_mm", "q_rr"), ("tx_c", "q_tx"), ("tn_c", "q_tn"),
                                          ("ffm_ms", "q_ffm"), ("un_pct", "q_un")])
def test_climatologie_code_sans_valeur(con, mesure, code):
    """Profil Climatologie, règle 7 : une valeur vide avec un code qualité rempli
    devient une valeur et un code vides (un code sans valeur ne qualifie rien)."""
    n = valeur(con, f"SELECT COUNT(*) FROM fait_meteo_jour WHERE {mesure} IS NULL AND {code} IS NOT NULL")
    assert n == 0


@pytest.mark.parametrize("code", ["q_rr", "q_tx", "q_tn", "q_ffm", "q_un"])
def test_climatologie_codes_qualite_autorises(con, code):
    """Profil Climatologie, règle 8 : les codes qualité de Météo-France sont gardés,
    et ne valent que 0, 1, 2 (douteuse) ou 9 (filtrée), d'après le descriptif de Météo-France."""
    n = valeur(con, f"SELECT COUNT(*) FROM fait_meteo_jour WHERE {code} IS NOT NULL AND {code} NOT IN (0, 1, 2, 9)")
    assert n == 0


def test_climatologie_aucun_jour_invente(con):
    """Profil Climatologie, règle 9 : pas de ligne pour un jour sans mesure, donc aucune
    ligne dont les 5 mesures sont toutes vides."""
    n = valeur(con, """SELECT COUNT(*) FROM fait_meteo_jour
                       WHERE rr_mm IS NULL AND tx_c IS NULL AND tn_c IS NULL AND ffm_ms IS NULL AND un_pct IS NULL""")
    assert n == 0


def test_climatologie_depuis_1996(con):
    """Profil Climatologie, règle 6 : seules les dates de dim_date sont chargées (1996 et après)."""
    assert valeur(con, "SELECT MIN(date) FROM fait_meteo_jour").year >= 1996


# --- Copernicus EWDS (docs/qualite/profil-copernicus.md, tests proposés) -------

def test_copernicus_format_id_maille(con):
    """Profil Copernicus, règle 3 : id_maille = latitude_longitude avec 2 décimales (47.25_4.75)."""
    n = valeur(con, r"""SELECT COUNT(*) FROM dim_maille
                        WHERE NOT regexp_full_match(id_maille, '-?\d+\.\d{2}_-?\d+\.\d{2}')""")
    assert n == 0


def test_copernicus_mailles_en_mer_ecartees(con):
    """Profil Copernicus, règle 4 : les 445 mailles en mer, toujours vides, n'ont aucune ligne
    d'IFM : 2 501 - 445 = 2 056 mailles dans fait_ifm_jour (209 région + 1 847 autres)."""
    assert valeur(con, "SELECT COUNT(DISTINCT id_maille) FROM fait_ifm_jour") == 2056


def test_copernicus_jours_par_maille(con):
    """Profil Copernicus, règle 5, et tests proposés : chaque maille de la zone région a
    11 201 jours (01/01/1996 au 31/08/2026), chaque autre maille 4 018 (2015-2025)."""
    repartition = dict(con.sql("""
        SELECT jours, COUNT(*) FROM (SELECT id_maille, COUNT(*) AS jours FROM fait_ifm_jour GROUP BY id_maille)
        GROUP BY jours
    """).fetchall())
    assert repartition == {11201: 209, 4018: 1847}


def test_copernicus_periode(con):
    """Profil Copernicus, règle 8 : l'IFM va du 01/01/1996 au 31/08/2026 (2026 incomplète)."""
    debut, fin = con.sql("SELECT MIN(date), MAX(date) FROM fait_ifm_jour").fetchall()[0]
    assert (str(debut), str(fin)) == ("1996-01-01", "2026-08-31")


# --- Météo des forêts (docs/qualite/profil-meteo-des-forets.md, tests proposés)

def test_mdf_96_departements_par_jour(con):
    """Profil Météo des forêts, tests proposés : 96 départements pour chaque jour visé."""
    n = valeur(con, """SELECT COUNT(*) FROM (SELECT date, COUNT(*) AS n FROM fait_mdf_jour GROUP BY date)
                       WHERE n <> 96""")
    assert n == 0


def test_mdf_aucun_jour_manquant(con):
    """Profil Météo des forêts, tests proposés : aucun jour manquant entre le premier et le
    dernier jour visé de chaque année de bulletin."""
    n = valeur(con, """
        SELECT COUNT(*) FROM (
            SELECT year(date_bulletin) AS annee,
                   COUNT(DISTINCT date) AS jours, max(date) - min(date) + 1 AS attendus
            FROM fait_mdf_jour GROUP BY annee)
        WHERE jours <> attendus
    """)
    assert n == 0


def test_mdf_jour_vise_lendemain(con):
    """Profil Météo des forêts, règle 5 (D008) : jour visé = jour du bulletin + 1."""
    n = valeur(con, "SELECT COUNT(*) FROM fait_mdf_jour WHERE date <> date_bulletin + 1")
    assert n == 0


def test_mdf_code_departement_deux_caracteres(con):
    """Profil Météo des forêts, règle 3 : num_dep complété d'un zéro (« 1 » → « 01 »)."""
    assert valeur(con, "SELECT COUNT(*) FROM fait_mdf_jour WHERE code_departement = '01'") > 0


@pytest.mark.parametrize("annee, attendu", [(2024, 11520), (2025, 11520), (2026, 12576)])
def test_mdf_lignes_par_annee(con, annee, attendu):
    """Profil Météo des forêts, tests proposés : autant de lignes que les fichiers bruts,
    par année de bulletin."""
    assert valeur(con, f"SELECT COUNT(*) FROM fait_mdf_jour WHERE year(date_bulletin) = {annee}") == attendu
