# Catalogue des données

- **Rédigé par :** Jane, le 2026-12-08
- **Ticket :** #243
- **Relecture :** Aissatou
- **Mis à jour :** le 2026-12-09, après l'intégration de la couche gold et des branches dans `dev` (PR #292, #295 à #297)

Ce catalogue suit chaque donnée **de la source au tableau de bord** : d'où elle vient, pourquoi cette source a été choisie plutôt qu'une autre, comment elle est transformée, et quels indicateurs la lisent. Il ne recopie pas les autres documents, il y renvoie :

- le détail de chaque source (producteur, champs, accès) : [page des sources](sources.md) et fiches de [`docs/sources/`](sources/) ;
- les colonnes de chaque table : [schéma de l'entrepôt](schema-entrepot.md) et [`src/schema_silver.sql`](../src/schema_silver.sql) ;
- les problèmes de qualité et les règles de nettoyage : profils de [`docs/qualite/`](qualite/) ;
- le téléchargement de chaque source : README, partie « Charger les données (couche bronze) » ;
- la raison de chaque choix : [journal des décisions](journal-decisions.md) (Dxxx).

## 1. Le chemin d'une donnée

| Couche | Où | Ce qui s'y passe |
|---|---|---|
| **Bronze** | `data/raw/`, hors de Git | Les fichiers des sources, **tels qu'ils sont publiés** : jamais modifiés ni décompressés (D005). Un script `src/charger_*.py` par source. |
| **Silver** | `entrepot.duckdb`, tables `dim_*` et `fait_*` | Les données nettoyées au grain le plus fin (une maille et un jour, un feu…), pour pouvoir faire varier les paramètres des indicateurs (D024). Construit par `src/construire_silver.py`. |
| **Gold** | `entrepot.duckdb`, tables `gold_*` | Les tables prêtes pour les indicateurs et le tableau de bord. Elles ne figent aucun paramètre (seuil d'IFM, définition de l'été, moyenne ou maximum des mailles…) : chaque script d'indicateur choisit le sien en les lisant (D024). Construites par `src/construire_gold.py` (#269, PR #292 fusionnée). |

## 2. Les tables de l'entrepôt, de la source à la couche gold

| Table silver | Source | Fichiers bruts (`data/raw/`) | Transformation en silver | Table(s) gold qui la lisent |
|---|---|---|---|---|
| `dim_date` | Aucune (calculée) | – | Un jour de 1996 à 2026 ; week-end, 11 jours fériés calculés par règle, été (juin à septembre) | `gold_feu` |
| `dim_departement` | Admin Express | `admin_express/departements_AAAA.geojson` | 96 départements de métropole, outre-mer écarté (D022) ; repère la Bourgogne-Franche-Comté (`est_bfc`) | `gold_departement_jour`, `gold_commune`, `gold_feu` |
| `dim_commune` | Admin Express ; BD Forêt V2 | `admin_express/communes_AAAA_DD.geojson` ; `bd_foret/BDFORET_2-0__SHP_LAMB93_D021_2017-10-04.7z` | Communes de l'édition la plus récente (D023) ; surface calculée en Lambert 93 ; surface de forêt sans les peupleraies, Côte-d'Or seulement (D027) ; EPCI (`code_epci`, pour l'indicateur 5, #269, PR #292 fusionnée) | `gold_commune`, `gold_feu` |
| `passage_commune` | Admin Express | `admin_express/communes_2017_DD.geojson` et édition récente | Ancien code de commune fusionnée → code actuel (D023) | Par `fait_feu` |
| `dim_maille` | Copernicus EWDS ; Admin Express | `copernicus/ifm_*.nc` ; `departements_AAAA.geojson` | Une maille de 0,25°, rattachée au département qui contient son centre ; vide en mer ou à l'étranger | `gold_departement_jour` |
| `dim_station` | Données climatologiques ; Admin Express | `climatologie/Q_21_*.csv.gz` | Stations de Côte-d'Or, rattachées à leur commune | `gold_departement_jour` (panel de 12 stations, #269) |
| `fait_feu` | BDIFF | `bdiff/bdiff_AAAA.zip` (2006-2025, `Incendies.csv`) | Feux de métropole (D022) ; identifiant `AAAA-numéro` ; code de commune actuel par `passage_commune` (vide pour 281 feux, D026) ; ancien formulaire marqué (feux de 2022 et avant) ; doubles saisies possibles marquées, pas retirées (`doublon_possible`, D028) | `gold_departement_jour`, `gold_commune`, `gold_feu` |
| `fait_ifm_jour` | Copernicus EWDS | `copernicus/ifm_region_AAAA.nc` (1996-2026), `ifm_france_AAAA.nc` (2015-2025) | Valeur `fwinx` par maille et par jour ; mailles en mer retirées (pas d'IFM) ; la zone France n'ajoute que les mailles hors de la zone région. La classe de danger n'est **pas** stockée : elle dépend du seuil, calculée hors de la gold (D024) | `gold_departement_jour` |
| `fait_mdf_jour` | Météo des forêts | `meteo_des_forets/mdf_AAAA.csv.gz` (2024-2026) | Séparateurs et codes de département harmonisés ; date du bulletin passée de UTC à l'heure française ; le jour J reçoit le `niveau_j1` du bulletin de J-1 (D008) | Lue directement, pour le contrôle des indicateurs 2 et 6 (pas dans une table gold) |
| `fait_meteo_jour` | Données climatologiques | `climatologie/Q_21_*_RR-T-Vent.csv.gz`, `Q_21_*_autres-parametres.csv.gz` | Pluie, températures, vent, humidité par station et par jour, avec les codes qualité de Météo-France ; une valeur vide avec un code rempli devient vide | `gold_departement_jour` (moyenne du panel, Côte-d'Or) |

Les tables gold sont décrites dans le [schéma de l'entrepôt](schema-entrepot.md), partie 5 : `gold_departement_jour`, `gold_commune`, `gold_feu`, construites par `src/construire_gold.py` (#269, PR #292 fusionnée). Le plan initial prévoyait une table `gold_ete_departement` à la place de `gold_feu` : elle n'a pas été gardée, un été se calculant depuis `gold_departement_jour` sans figer le seuil d'IFM (D024, D036).

## 3. Les sources concurrentes et le choix retenu

| Besoin | Sources possibles | Choix retenu | Pourquoi | Décision |
|---|---|---|---|---|
| Le niveau de danger de chaque jour | Météo des forêts ; IFM de Copernicus EWDS ; EFFIS | **IFM de Copernicus EWDS**, la Météo des forêts en contrôle | La Météo des forêts n'existe que depuis 2024 (trop court pour 2015-2025 et 30 étés) ; EFFIS ne donne l'indice qu'en images ; Copernicus donne le même indice en valeurs, depuis 1940 | D008, D012, D013 |
| Les feux de forêt | BDIFF ; Interventions SDIS ; Statistiques nationales des SDIS | **BDIFF** ; Interventions SDIS en contrôle de complétude | Seule la BDIFF compte les feux de forêt un par un, avec commune, date et heure ; les Interventions SDIS comptent des « feux de végétation » (forêt, champs, broussailles) par département | D020 ; glossaire, « Feu de forêt » |
| La période des feux | BDIFF de 2006, 2015 ou 2020 à 2025 | **2015-2025** pour les indicateurs | Règle commune à tous les indicateurs, assez de feux en Côte-d'Or | D021 |
| Les doubles saisies de la BDIFF | Retirer ou garder | **Gardées et marquées** (`doublon_possible`) | La donnée brute n'est jamais modifiée ; chaque indicateur décide de les filtrer | D005, D028 |
| La météo mesurée (indicateur 4) | Données climatologiques ; SIM2 | **Données climatologiques** | Mesurées aux stations, alors que SIM2 est un modèle sur une grille | D020 |
| La forêt | BD Forêt V2 avec ou sans peupleraies ; définition de l'arrêté préfectoral | **BD Forêt V2 sans les peupleraies** | Suivre la lettre des fiches ; l'écart est faible (0,8 % de la forêt) | D027 ; glossaire, « Forêt » |
| Les communes | Admin Express, édition récente ou 2017 | **Édition la plus récente**, et 2017 pour la table de passage | Les feux anciens portent des codes de communes fusionnées depuis | D023, D026 |
| Les enjeux (indicateur 7) | Population d'Admin Express ; BD TOPO (bâtiments) | **Population des communes** | Disponible tout de suite ; la BD TOPO est reportée | D011 |
| Les 30 étés de l'indicateur 2 | Copernicus EWDS de 1940 à 2026 | **1996-2025** | La durée d'une normale climatique ; 2026 est incomplet en réanalyse consolidée | D025 |
| Le coût du dispositif renforcé | Données internes du SDIS 21 | **Aucune** : le coût est compté en jours de dispositif | Demandé au SDIS, sans réponse | D009 |

## 4. Ce que lit chaque indicateur

Les colonnes sont celles de la couche silver. Les noms des colonnes des fichiers bruts sont dans la ligne « Source précise » de chaque fiche.

| Indicateur | Hypothèse | Tables et colonnes silver (avant la gold) | Table gold lue |
|---|---|---|---|
| [1 : part des feux hors juin-septembre](../kpi/indicateurs/fiche-kpi-h4.md) | H4 (P2) | `fait_feu` (`date_alerte`, `code_departement`, `doublon_possible`) ; `dim_date` (`est_ete`, `mois`) | `gold_feu` (`est_ete`, `mois`) |
| [2 : jours à IFM 21,3 ou plus (plutôt jaune), d'un été à l'autre](../kpi/indicateurs/fiche-kpi-g11.md) | H9 (P1) | `fait_ifm_jour` (`id_maille`, `date`, `ifm`) ; `dim_maille` (`code_departement`) ; `fait_mdf_jour` (`date`, `niveau`) pour le contrôle | `gold_departement_jour` (`ifm_moyen`), été calculé en filtrant juin-septembre |
| [3 : taux de jours avec un feu, par classe d'indice](../kpi/indicateurs/fiche-kpi-h2.md) | H2 (P1) | `fait_feu` (`date_alerte`, `code_departement`) ; `fait_ifm_jour` (`ifm`) ; `dim_maille` (`code_departement`) ; `dim_departement` (`est_bfc`) | `gold_departement_jour` (`ifm_moyen`, `est_jour_de_feu`) |
| [4 : part des feux partis par indice bas](../kpi/indicateurs/fiche-kpi-h5.md) | H5 (P1) | `fait_feu` (`date_alerte`, `code_departement`, `nature`) ; `fait_ifm_jour` (`ifm`) ; `dim_maille` ; `fait_meteo_jour` (`rr_mm`, `tx_c`, `q_rr`, `q_tx`) ; `dim_station` | `gold_feu` (`ifm_jour`) ; `gold_departement_jour` (`tx_moyenne_c`, `rr_moyenne_mm`, panel de 12 stations, Côte-d'Or) |
| [5 : feux pour 100 km² de forêt](../kpi/indicateurs/fiche-kpi-h1.md) | H1 (P2) | `fait_feu` (`code_insee`, `date_alerte`) ; `dim_commune` (`surface_foret_km2`, `code_epci`) | `gold_commune` (`nb_feux_2015_2025`, `surface_foret_km2`, `code_epci`) |
| [6 : jours de feu couverts et jours de dispositif par seuil](../kpi/indicateurs/fiche-kpi-h3.md) | H3 (P1) | `fait_feu` (`date_alerte`, `code_departement`) ; `fait_ifm_jour` (`ifm`) ; `dim_maille` ; `fait_mdf_jour` (`niveau`) | `gold_departement_jour` (`ifm_moyen`, `est_jour_de_feu`) |
| [7 : part des communes à fort enjeu](../kpi/indicateurs/fiche-kpi-g10.md) | H8 (P2) | `dim_commune` (`population`, `surface_foret_km2`, `part_foret`, `code_departement`) | `gold_commune` (`population`, `part_foret`) |
| [H7 : feux du week-end et des jours fériés](../kpi/indicateurs/fiche-kpi-g3.md) (secondaire) | H7 (P2) | `fait_feu` (`date_alerte`, `code_departement`) ; `dim_date` (`est_weekend`, `est_ferie`) | `gold_feu` (`est_weekend_ferie`) |

## 5. Licences et données personnelles

| Source | Licence | Données personnelles | Ce que le groupe fait |
|---|---|---|---|
| BDIFF | Licence Ouverte 2.0 sur data.gouv.fr, mais « sans modification » dans les mentions légales du portail | Aucune donnée nominative ; chaque feu a une commune, une date, une heure et parfois une cause : dans une petite commune, un feu reste repérable, mais pas une personne | Règle la plus stricte : fichiers jamais modifiés ni publiés, source citée, tables présentées comme « calculées à partir de la BDIFF » (D005) |
| Copernicus EWDS | CC-BY 4.0 | Aucune (valeurs sur une grille) | Source citée |
| Météo des forêts | Licence Ouverte 2.0 | Aucune (un niveau par département) | Source citée |
| Admin Express COG | Licence Ouverte 2.0 | Aucune (population totale de chaque commune) | Source citée |
| BD Forêt V2 | Licence Ouverte 2.0 | Aucune (zones de végétation) | Source citée |
| Données climatologiques | Licence Ouverte 2.0 | Aucune (mesures de stations météo) | Source citée |

Aucune source ne contient de donnée personnelle au sens du RGPD. Les fichiers bruts restent hors du dépôt, qui est public (`data/raw/` est exclu de Git) : c'est une condition de la licence de la BDIFF (D005), et chaque membre télécharge les sources avec les scripts de `src/`.

## 6. Écarts relevés en écrivant ce catalogue, et leur suite

- **L'EPCI n'était pas dans la couche silver.** **Résolu** (#269, PR #292) : `dim_commune.code_epci` ajouté, rempli depuis Admin Express.
- **La colonne `doublon_possible`** (D028) était sur la branche `modelisation`, pas encore sur `dev`. **Résolu** : la PR #208 l'a fusionnée dans `modelisation`, et l'intégration de `modelisation` dans `dev` (PR #296) l'y a apportée.
- **Les tables gold n'étaient pas construites.** **Résolu** (#269, PR #292, `src/construire_gold.py`) : les chiffres des fiches, obtenus par des calculs d'exploration sur la couche silver, sont retrouvés à l'identique depuis la gold (vérifié pour les 8 fiches), et les visuels des indicateurs 2 et 3 la lisent directement.
