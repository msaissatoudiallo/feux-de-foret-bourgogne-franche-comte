-- Schéma de l'entrepôt : couche gold (ticket #269)
--
-- Trois tables, construites par src/construire_gold.py en lecture de la couche
-- silver (entrepot.duckdb), reconstruites entièrement à chaque exécution.
--
-- Choix du groupe (#269) : remplace le plan v0 (gold_departement_jour,
-- gold_commune, gold_ete_departement, docs/schema-entrepot.md) par ces 3 tables,
-- qui couvrent les 8 fiches indicateur sans préagréger un paramètre qu'une fiche
-- fait varier (seuil d'IFM, définition de l'été, moyenne ou maximum des
-- mailles...) : chaque script d'indicateur choisit son paramètre en le lisant
-- depuis la gold, comme le prévoit D024 pour le grain le plus fin.
--
-- - gold_ete_departement n'existe plus : un été se calcule depuis
--   gold_departement_jour (GROUP BY année, filtre juin-septembre), ce qui
--   garde le choix du seuil d'IFM pour l'indicateur 2 (21,3 ou 30).
-- - gold_feu est nouveau : plusieurs fiches (1, 4, 5, H7) repartent d'un feu
--   et refont les mêmes jointures (mois, jour férié, IFM du département ce
--   jour-là). Les regrouper ici évite que chaque script les refasse à sa façon.

-- ---------------------------------------------------------------------------

-- Relancer construire_gold.py ne crée pas de doublons : les 3 tables sont
-- supprimées puis reconstruites, sans toucher aux tables silver.
DROP TABLE IF EXISTS gold_feu;
DROP TABLE IF EXISTS gold_commune;
DROP TABLE IF EXISTS gold_departement_jour;

-- Un département et un jour : IFM, jour de feu, météo mesurée de Côte-d'Or.
-- Couverture : celle de fait_ifm_jour (région 1996-2026, France 2015-2025, #114).
-- Sert aux indicateurs 2, 3, 4 et 6, et au contrôle de l'indicateur 2 avec la
-- Météo des forêts.
CREATE TABLE gold_departement_jour (
    code_departement VARCHAR NOT NULL REFERENCES dim_departement (code_departement),
    date             DATE    NOT NULL REFERENCES dim_date (date),
    ifm_moyen        DOUBLE,                     -- moyenne des mailles dont le centre est dans le département
    ifm_max          DOUBLE,                     -- maximum des mailles (paramètre testé par plusieurs fiches)
    -- vide hors de 2006-2025 (la BDIFF n'est chargée que sur ces années, #39) : un jour sans
    -- donnée de feu n'est pas un jour sans feu (relevé par Melvyn, PR #292)
    est_jour_de_feu  BOOLEAN,                    -- au moins un feu de forêt ce jour dans ce département (glossaire)
    nb_feux          INTEGER,                    -- nombre de feux ce jour (doublons possibles compris, D028)
    tx_moyenne_c     DOUBLE,                     -- Côte-d'Or seulement : moyenne du panel de stations (indicateur 4)
    rr_moyenne_mm    DOUBLE,                     -- Côte-d'Or seulement : idem, pluie de 6 h à 6 h UTC (indicateur 4)
    PRIMARY KEY (code_departement, date)
);

-- Une commune de métropole : feux, forêt, population, EPCI (D023).
-- Sert aux indicateurs 5 (avant regroupement par EPCI) et 7.
CREATE TABLE gold_commune (
    code_insee        VARCHAR PRIMARY KEY REFERENCES dim_commune (code_insee),
    code_departement  VARCHAR NOT NULL REFERENCES dim_departement (code_departement),
    code_epci         VARCHAR NOT NULL,
    population        INTEGER,
    surface_km2       DOUBLE  NOT NULL,
    surface_foret_km2 DOUBLE,                    -- Côte-d'Or seulement, vide ailleurs (D023)
    part_foret        DOUBLE,
    nb_feux_2015_2025 INTEGER NOT NULL           -- feux de cette commune sur 2015-2025 (D021), doublons compris (D028)
);

-- Un feu, enrichi des champs que plusieurs fiches recalculent (mois, jour de la
-- semaine, IFM du département ce jour-là...), pour que chaque script
-- d'indicateur n'ait pas à refaire les mêmes jointures.
-- Sert aux indicateurs 1, 4, 5 (avant regroupement par EPCI) et à la fiche G3 (H7).
CREATE TABLE gold_feu (
    id_feu            VARCHAR PRIMARY KEY REFERENCES fait_feu (id_feu),
    annee             SMALLINT NOT NULL,
    mois              TINYINT  NOT NULL,
    est_ete            BOOLEAN NOT NULL,          -- juin à septembre (indicateur 1, H4)
    jour_semaine      TINYINT  NOT NULL,
    est_weekend_ferie BOOLEAN NOT NULL,          -- samedi, dimanche ou jour férié (G3, H7)
    heure_alerte      TIME     NOT NULL,
    code_departement  VARCHAR NOT NULL REFERENCES dim_departement (code_departement),
    code_insee        VARCHAR REFERENCES dim_commune (code_insee),  -- vide si introuvable (#168, D026)
    code_epci         VARCHAR,                    -- vide si code_insee est vide
    ifm_jour          DOUBLE,                      -- IFM moyen du département le jour de l'alerte (indicateur 4)
    doublon_possible  BOOLEAN NOT NULL            -- repris de fait_feu (D028)
);
