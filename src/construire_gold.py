"""Couche gold : remplit les 3 tables depuis la couche silver (ticket #269).

Reconstruit gold_departement_jour, gold_commune et gold_feu dans entrepot.duckdb,
en lecture de la couche silver (jamais modifiée par ce script). Chaque table est
supprimée puis recréée à chaque exécution (src/schema_gold.sql) : relancer le
script ne crée donc jamais de doublons.

Ce que couvrent les 3 tables, et pourquoi (voir aussi src/schema_gold.sql) :
- gold_departement_jour : indicateurs 2, 3, 4, 6 (IFM, jour de feu, météo de Côte-d'Or) ;
- gold_commune : indicateurs 5 (avant regroupement par EPCI) et 7 (forêt, population) ;
- gold_feu : indicateurs 1, 4, 5 et la fiche G3/H7 (un feu, enrichi des champs
  que plusieurs fiches recalculent : mois, jour férié, IFM du département ce jour-là).

Ce script ne choisit aucun paramètre à la place d'une fiche (seuil d'IFM,
définition de l'été, moyenne ou maximum des mailles...) : chaque script
d'indicateur lit la gold et applique son propre paramètre.

Utilisation (environnement activé, depuis la racine du dépôt, après
python src/construire_silver.py) :
    python src/construire_gold.py
"""

from pathlib import Path

import duckdb

RACINE = Path(__file__).resolve().parent.parent
ENTREPOT = RACINE / "entrepot.duckdb"
SCHEMA = Path(__file__).resolve().parent / "schema_gold.sql"

COTE_D_OR = "21"
# Années couvertes par la BDIFF chargée (src/charger_bdiff.py, #39) : hors de cette période,
# l'absence de feu dans fait_feu ne veut rien dire (pas de donnée, pas « aucun feu ») ; est_jour_de_feu
# et nb_feux restent vides (relevé par Melvyn, PR #292).
PREMIERE_ANNEE_BDIFF, DERNIERE_ANNEE_BDIFF = 2006, 2025
# Panel de stations utilisé pour la météo moyenne de Côte-d'Or (indicateur 4) : stations dont
# la température et la pluie sont connues au moins ce nombre de jours sur les 4 018 de 2015-2025
# (quelques stations manquent 1 jour isolé ; le seuil, sous 4 018, les garde sans admettre les
# stations à l'historique nettement plus court). Mesuré : exactement 12 stations à ce seuil.
SEUIL_COMPLETUDE_PANEL = 4000


def construire_gold_departement_jour(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(
        """
        INSERT INTO gold_departement_jour
        WITH ifm AS (
            SELECT m.code_departement, i.date, avg(i.ifm) AS ifm_moyen, max(i.ifm) AS ifm_max
            FROM fait_ifm_jour i JOIN dim_maille m USING (id_maille)
            WHERE m.code_departement IS NOT NULL
            GROUP BY ALL
        ),
        feux AS (
            SELECT code_departement, date_alerte AS date, count(*) AS nb_feux
            FROM fait_feu
            GROUP BY ALL
        ),
        panel AS (
            SELECT num_poste
            FROM fait_meteo_jour
            WHERE date BETWEEN '2015-01-01' AND '2025-12-31'
            GROUP BY num_poste
            HAVING count(tx_c) >= ? AND count(rr_mm) >= ?
        ),
        meteo AS (
            SELECT date, avg(tx_c) AS tx_moyenne_c, avg(rr_mm) AS rr_moyenne_mm
            FROM fait_meteo_jour
            WHERE num_poste IN (SELECT num_poste FROM panel)
            GROUP BY date
        )
        SELECT
            ifm.code_departement, ifm.date, ifm.ifm_moyen, ifm.ifm_max,
            CASE WHEN ifm.date BETWEEN ? AND ? THEN coalesce(feux.nb_feux, 0) > 0 END,
            CASE WHEN ifm.date BETWEEN ? AND ? THEN coalesce(feux.nb_feux, 0) END,
            CASE WHEN ifm.code_departement = ? THEN meteo.tx_moyenne_c END,
            CASE WHEN ifm.code_departement = ? THEN meteo.rr_moyenne_mm END
        FROM ifm
        LEFT JOIN feux USING (code_departement, date)
        LEFT JOIN meteo USING (date)
        """,
        [
            SEUIL_COMPLETUDE_PANEL, SEUIL_COMPLETUDE_PANEL,
            f"{PREMIERE_ANNEE_BDIFF}-01-01", f"{DERNIERE_ANNEE_BDIFF}-12-31",
            f"{PREMIERE_ANNEE_BDIFF}-01-01", f"{DERNIERE_ANNEE_BDIFF}-12-31",
            COTE_D_OR, COTE_D_OR,
        ],
    )
    n_panel = con.execute(
        "SELECT count(*) FROM (SELECT num_poste FROM fait_meteo_jour "
        "WHERE date BETWEEN '2015-01-01' AND '2025-12-31' "
        "GROUP BY num_poste HAVING count(tx_c) >= ? AND count(rr_mm) >= ?)",
        [SEUIL_COMPLETUDE_PANEL, SEUIL_COMPLETUDE_PANEL],
    ).fetchone()[0]
    n, nb_feux, n_dep, n_vide = con.execute(
        "SELECT count(*), sum(nb_feux), count(DISTINCT code_departement), "
        "sum((nb_feux IS NULL)::INT) FROM gold_departement_jour"
    ).fetchone()
    print(f"gold_departement_jour : {n} lignes (département × jour) sur {n_dep} départements, "
          f"{nb_feux} feux au total, panel météo de Côte-d'Or : {n_panel} stations, "
          f"{n_vide} lignes hors de {PREMIERE_ANNEE_BDIFF}-{DERNIERE_ANNEE_BDIFF} "
          f"(est_jour_de_feu et nb_feux laissés vides, pas de donnée de feu)")


def construire_gold_commune(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(
        """
        INSERT INTO gold_commune
        SELECT
            c.code_insee, c.code_departement, c.code_epci, c.population, c.surface_km2,
            c.surface_foret_km2, c.part_foret, coalesce(f.nb_feux, 0)
        FROM dim_commune c
        LEFT JOIN (
            SELECT code_insee, count(*) AS nb_feux
            FROM fait_feu
            WHERE annee BETWEEN 2015 AND 2025 AND code_insee IS NOT NULL
            GROUP BY code_insee
        ) f USING (code_insee)
        """
    )
    n, nb_feux = con.execute("SELECT count(*), sum(nb_feux_2015_2025) FROM gold_commune").fetchone()
    print(f"gold_commune : {n} communes, {nb_feux} feux de 2015-2025 répartis")


def construire_gold_feu(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(
        """
        INSERT INTO gold_feu
        SELECT
            f.id_feu, f.annee, d.mois, d.est_ete, d.jour_semaine,
            (d.est_weekend OR d.est_ferie), f.heure_alerte, f.code_departement,
            f.code_insee, c.code_epci, g.ifm_moyen, f.doublon_possible
        FROM fait_feu f
        JOIN dim_date d ON d.date = f.date_alerte
        LEFT JOIN dim_commune c ON c.code_insee = f.code_insee
        LEFT JOIN gold_departement_jour g
            ON g.code_departement = f.code_departement AND g.date = f.date_alerte
        """
    )
    n, sans_ifm, sans_commune = con.execute(
        "SELECT count(*), sum((ifm_jour IS NULL)::INT), sum((code_insee IS NULL)::INT) FROM gold_feu"
    ).fetchone()
    print(f"gold_feu : {n} feux, {sans_ifm} sans IFM ce jour (hors de la couverture de Copernicus EWDS), "
          f"{sans_commune} sans commune (#168, D026)")


def main() -> None:
    con = duckdb.connect(str(ENTREPOT))
    con.execute(SCHEMA.read_text(encoding="utf-8"))

    construire_gold_departement_jour(con)
    construire_gold_commune(con)
    construire_gold_feu(con)  # après gold_departement_jour, dont elle lit l'IFM

    con.close()
    print(f"Terminé : {ENTREPOT}")


if __name__ == "__main__":
    main()
