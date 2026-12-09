# Schéma de l'entrepôt v0

Ticket #41 (équipe Modélisation : Audrey, Aissatou). Dernière mise à jour : 2026-12-09 (diagramme de la couche silver, #277).

Ce schéma part des **6 questions retenues** (R1 à R6) et des **6 sources retenues** (D020, `docs/perimetre-retenu.md`). L'entrepôt est une base DuckDB (D018), reconstruite par les scripts de `src/`. Le SQL des tables silver est dans [`src/schema_silver.sql`](../src/schema_silver.sql).

## 1. Les trois couches

| Couche | Contenu | Où | Règle |
|---|---|---|---|
| **Bronze** | Les fichiers des sources, tels qu'ils ont été téléchargés | `data/raw/` (hors de Git) | Jamais modifiés (licence de la BDIFF, D005) |
| **Silver** | Les données nettoyées, au **grain le plus fin** de chaque source, reliées par les clés | Tables DuckDB `dim_*`, `fait_*`, `passage_commune` | Testées sur les six dimensions de qualité (équipe Qualité) |
| **Gold** | Les tables prêtes pour les KPI et le dashboard | Tables DuckDB `gold_*` | Recalculées depuis le silver, avec les réglages des KPI (seuil, période, moyenne ou maximum) |

**Pourquoi le grain le plus fin en silver (D024) :** les KPI dépendent de réglages qu'on doit pouvoir faire varier pour tester la solidité des résultats : seuil d'IFM (21,3 ou 30), moyenne ou maximum des mailles, période (2006, 2015 ou 2020 à 2025). Si le silver ne gardait que des moyennes par département, on ne pourrait plus refaire ces calculs. Les résumés par département et par jour sont donc calculés en gold.

**Périmètre :** France métropolitaine, 96 départements (D022). L'outre-mer (`971` à `976` dans la BDIFF) est écarté dès le silver, car la Météo des forêts ne couvre que la métropole : la « France » de référence est la France métropolitaine.

## 2. Vue d'ensemble

Le diagramme ci-dessous montre les 10 tables de la couche silver, leurs colonnes et les liens entre elles, d'après [`src/schema_silver.sql`](../src/schema_silver.sql). GitHub l'affiche directement.

```mermaid
erDiagram
    dim_departement ||--o{ dim_commune : code_departement
    dim_commune ||--o{ passage_commune : code_insee_actuel
    dim_departement |o--o{ dim_maille : code_departement
    dim_departement ||--o{ dim_station : code_departement
    dim_commune |o--o{ dim_station : code_insee
    dim_date ||--o{ fait_feu : date_alerte
    dim_commune |o--o{ fait_feu : code_insee
    dim_departement ||--o{ fait_feu : code_departement
    dim_maille ||--o{ fait_ifm_jour : id_maille
    dim_date ||--o{ fait_ifm_jour : date
    dim_departement ||--o{ fait_mdf_jour : code_departement
    dim_date ||--o{ fait_mdf_jour : date
    dim_station ||--o{ fait_meteo_jour : num_poste
    dim_date ||--o{ fait_meteo_jour : date
    dim_date {
        DATE date PK
        SMALLINT annee
        TINYINT mois
        TINYINT jour_semaine
        BOOLEAN est_weekend
        BOOLEAN est_ferie
        VARCHAR nom_ferie
        BOOLEAN est_ete
    }
    dim_departement {
        VARCHAR code_departement PK
        VARCHAR nom
        VARCHAR code_region
        BOOLEAN est_bfc
    }
    dim_commune {
        VARCHAR code_insee PK
        VARCHAR nom
        VARCHAR code_departement FK
        INTEGER population
        DOUBLE surface_km2
        DOUBLE surface_foret_km2
        DOUBLE part_foret
    }
    passage_commune {
        VARCHAR code_insee_ancien PK
        VARCHAR code_insee_actuel FK
    }
    dim_maille {
        VARCHAR id_maille PK
        DOUBLE latitude
        DOUBLE longitude
        VARCHAR code_departement FK
    }
    dim_station {
        VARCHAR num_poste PK
        VARCHAR nom
        DOUBLE latitude
        DOUBLE longitude
        INTEGER altitude_m
        VARCHAR code_departement FK
        VARCHAR code_insee FK
    }
    fait_feu {
        VARCHAR id_feu PK
        SMALLINT annee
        INTEGER numero
        DATE date_alerte FK
        TIME heure_alerte
        VARCHAR code_insee_bdiff
        VARCHAR code_insee FK
        VARCHAR code_departement FK
        BIGINT surface_parcourue_m2
        BIGINT surface_foret_m2
        VARCHAR precision_surfaces
        VARCHAR nature
        BOOLEAN ancien_formulaire
        BOOLEAN doublon_possible
    }
    fait_ifm_jour {
        VARCHAR id_maille PK,FK
        DATE date PK,FK
        DOUBLE ifm
    }
    fait_mdf_jour {
        VARCHAR code_departement PK,FK
        DATE date PK,FK
        DATE date_bulletin
        TINYINT niveau
    }
    fait_meteo_jour {
        VARCHAR num_poste PK,FK
        DATE date PK,FK
        DOUBLE rr_mm
        DOUBLE tx_c
        DOUBLE tn_c
        DOUBLE ffm_ms
        DOUBLE un_pct
        TINYINT q_rr
        TINYINT q_tx
        TINYINT q_tn
        TINYINT q_ffm
        TINYINT q_un
    }
```

**Comment le lire :**
- chaque boîte est une table : `dim_*` pour les dimensions (ce qui décrit : dates, lieux, stations), `fait_*` pour les faits (ce qui est mesuré : feux, IFM, niveaux de la Météo des forêts, météo) ;
- **PK** (clé primaire) : la ou les colonnes qui identifient une ligne ; **FK** (clé étrangère) : une colonne qui renvoie à la clé primaire d'une autre table ;
- un trait relie la table qui porte la clé étrangère à la table qu'elle désigne ; le nom écrit sur le trait est la colonne de jointure ;
- `||--o{` : une ligne de la table de gauche correspond à zéro, une ou plusieurs lignes de la table de droite (un département a plusieurs communes) ; `|o--o{` : la clé étrangère peut être vide (une maille en mer n'a pas de département, D029 ; un feu dont la commune est introuvable n'a pas de `code_insee`, D026).

Les tables gold, calculées à partir de ces tables, sont décrites dans la partie 5.

## 3. Les dimensions (silver)

| Table | Une ligne = | Clé primaire | Clés étrangères | Source | Questions |
|---|---|---|---|---|---|
| `dim_date` | un jour, du 1996-01-01 au 2026-12-31 | `date` | — | Calculée (sans source externe) | Toutes |
| `dim_departement` | un département de métropole | `code_departement` | — | Admin Express | R3, R5, R6 |
| `dim_commune` | une commune de métropole (édition la plus récente) | `code_insee` | `code_departement` | Admin Express, BD Forêt V2 | R1 |
| `passage_commune` | un ancien code de commune disparu après une fusion | `code_insee_ancien` | `code_insee_actuel` → `dim_commune` | Admin Express 2017 et édition récente | R1 |
| `dim_maille` | une maille de 0,25° de l'IFM | `id_maille` | `code_departement` | Copernicus EWDS, Admin Express | R3 à R6 |
| `dim_station` | une station météo | `num_poste` | `code_departement`, `code_insee` | Données climatologiques, Admin Express | R4 |

**Détails :**
- **`dim_date`** : année, mois, jour de la semaine (1 = lundi), week-end, jour férié et son nom (11 jours calculés par règle, H7), été de juin à septembre (H4, H9). De 1996 pour les 30 étés de H9 (1996-2025, D025), à 2026.
- **`dim_departement`** : nom, code région, `est_bfc` (région 27). Le code est du texte de 2 caractères : `01`, `21`, `2A`.
- **`dim_commune`** : nom, `code_epci` (intercommunalité, Admin Express), population, surface calculée depuis le contour (en Lambert 93, car l'unité de la superficie cadastrale n'est pas vérifiée), surface de forêt et part de forêt. **Toutes les communes de métropole (D023)**, pour que chaque feu de la BDIFF ait sa commune ; la surface de forêt n'est remplie que pour la Côte-d'Or (la BD Forêt V2 est téléchargée par département). `code_epci` sert au regroupement de l'indicateur 5, qui teste par intercommunalité plutôt que par commune (trop peu de feux par commune, RACER de la fiche de l'indicateur 5).
- **`passage_commune`** : construite par la carte. Chaque commune de 2017 qui n'existe plus est rattachée à la commune actuelle qui contient un point de son ancien contour. En Côte-d'Or, 6 codes ont disparu, mais **aucun feu de Côte-d'Or n'en porte** (vérifié sur 2006-2025) ; la table sert pour la région et la France.
- **`dim_maille`** : latitude et longitude du centre, et département qui contient le centre (vide si le centre est en mer ou hors de France). Une maille qui déborde sur un département voisin compte pour le département de son centre : c'est une limite à écrire.
- **`dim_station`** : nom, coordonnées, altitude, département (les 2 premiers chiffres de `NUM_POSTE`) et commune qui contient la station.

## 4. Les faits (silver)

| Table | Une ligne = | Clé primaire | Clés étrangères | Source | Questions |
|---|---|---|---|---|---|
| `fait_feu` | un feu de forêt | `id_feu` | `date_alerte`, `code_insee`, `code_departement` | BDIFF | Toutes |
| `fait_ifm_jour` | une maille pour un jour | (`id_maille`, `date`) | `id_maille`, `date` | Copernicus EWDS | R3 à R6 |
| `fait_mdf_jour` | un département pour le jour visé | (`code_departement`, `date`) | `code_departement`, `date` | Météo des forêts | R3, R6 (contrôle de l'IFM) |
| `fait_meteo_jour` | une station pour un jour | (`num_poste`, `date`) | `num_poste`, `date` | Données climatologiques | R4 |

**Détails et pièges traités au chargement :**

- **`fait_feu`**
  - `id_feu` = `année-numéro` (ex. `2022-13845`). Vérifié sur les 52 811 feux de 2006-2025 : **0 doublon** pour le couple année + numéro, mais **12 916 numéros en double** d'une année à l'autre. Le numéro seul ne peut pas servir de clé.
  - `code_insee_bdiff` garde le code écrit dans la BDIFF ; `code_insee` est le code actuel, après passage par `passage_commune`. Vide pour 281 feux de métropole (0 en Côte-d'Or) dont la commune a fusionné **avant** 2017, hors de portée d'Admin Express COG : le feu est gardé pour les indicateurs par département, absent de ceux par commune (#168, D026).
  - `heure_alerte` : 135 feux ont l'heure `00:00`, peut-être une heure non saisie (à vérifier par l'équipe Qualité pour H7).
  - `nature` (cause) peut être vide : 100 feux sur 120 en Côte-d'Or.
  - `ancien_formulaire` vaut vrai pour les feux de 2022 et avant : les définitions des surfaces ont changé en 2023.
  - `doublon_possible` vaut vrai pour un groupe de feux à la même commune et à la même minute, dont toutes les colonnes sont identiques sauf le numéro (profil #42). **75 groupes** en métropole (155 feux), **2 feux en région**, **0 en Côte-d'Or**. Le feu est gardé tel quel (donnée brute, D005) ; à filtrer au cas par cas selon l'indicateur (D028).
- **`fait_ifm_jour`** : la valeur `fwinx` de chaque maille, chaque jour. La classe de danger (faible, modéré, élevé…) n'est **pas** stockée ici : elle dépend du seuil choisi, elle est calculée en gold.
- **`fait_mdf_jour`** : `date` est le **jour visé**, c'est-à-dire la date du bulletin convertie de UTC en heure française, plus un jour ; `niveau` est `niveau_j1` de ce bulletin (D008). Le décalage est fait **une seule fois, au chargement**, et une contrainte vérifie que `date = date_bulletin + 1`. Ainsi, pour un feu du jour J, il suffit de joindre sur `date = J`, sans risque d'erreur plus tard. Le chargement gère aussi les formats différents selon l'année (séparateur, zéro devant le département, colonne `dep_nom`), ticket #40.
- **`fait_meteo_jour`** : pluie (`RR`), températures maximale et minimale (`TX`, `TN`), vent moyen (`FFM`), humidité minimale (`UN`), avec leur code qualité. Vérifié dans le fichier : les valeurs sont **déjà en °C, mm, m/s et %**, avec une décimale ; il ne faut pas les diviser par 10. La pluie du jour J est mesurée de J 6 h à J+1 6 h (UTC) : à prendre en compte pour compter les jours sans pluie avant un feu (H5).

## 5. Les tables gold (pour les KPI)

Construites par `src/construire_gold.py` (ticket #269), en lecture de la couche silver, jamais modifiée. **3 tables**, qui remplacent le plan v0 ci-dessous : `gold_ete_departement` n'existe plus (un été se calcule depuis `gold_departement_jour`, pour garder le choix du seuil d'IFM, D024) ; `gold_feu` est nouveau (plusieurs fiches indicateur repartent d'un feu enrichi des mêmes champs : mois, jour férié, IFM du département ce jour-là). Choix du groupe, journal.

| Table | Une ligne = | Clé primaire | Construite depuis | Indicateurs |
|---|---|---|---|---|
| `gold_departement_jour` | un département pour un jour (couverture de `fait_ifm_jour`) | (`code_departement`, `date`) | `fait_ifm_jour`, `dim_maille`, `fait_feu`, `fait_meteo_jour` | 2, 3, 4, 6 |
| `gold_commune` | une commune de métropole | `code_insee` | `dim_commune`, `fait_feu` | 5, 7 |
| `gold_feu` | un feu de forêt | `id_feu` | `fait_feu`, `dim_date`, `dim_commune`, `gold_departement_jour` | 1, 4, 5, G3 (H7) |

- **`gold_departement_jour`** : IFM moyen et maximal des mailles du département, nombre de feux et jour de feu ou non, et, pour la Côte-d'Or seulement, la météo moyenne d'un panel de 12 stations (température maximale, pluie), utile à l'indicateur 4. La classe de danger et un seuil d'IFM ne sont **pas** stockés ici : chaque fiche choisit son seuil en lisant `ifm_moyen` (ou `ifm_max`). `nb_feux` et `est_jour_de_feu` restent **vides hors de 2006-2025** (la BDIFF n'est chargée que sur ces années) : un jour sans donnée de feu n'est pas compté comme un jour sans feu.
- **`gold_commune`** : surface de forêt, population, EPCI (D023, règle de regroupement de l'indicateur 5) et nombre de feux de 2015-2025.
- **`gold_feu`** : un feu enrichi du mois, du jour de la semaine, de l'été ou non, du week-end ou jour férié ou non, de l'EPCI de sa commune (si connue, #168, D026) et de l'IFM du département ce jour-là. `doublon_possible` (D028) est repris tel quel : aucun feu n'est retiré en gold.

Les classements par communes à fort enjeu (H8) ou par EPCI (H1) se calculent depuis `gold_commune`, pas en gold : la médiane et le seuil de surface minimale sont des paramètres que chaque fiche fait varier.

**Hors schéma :** les Interventions SDIS servent seulement au contrôle de la complétude de la BDIFF (#42). Elles restent en bronze.

## 6. Les clés de jointure

| Clé | Format | Tables |
|---|---|---|
| `date` | `DATE` (AAAA-MM-JJ), en heure française | Tous les faits, `dim_date` |
| `code_departement` | Texte, 2 caractères (`01`, `21`, `2A`) | `dim_departement`, `dim_commune`, `dim_maille`, `dim_station`, `fait_feu`, `fait_mdf_jour` |
| `code_insee` | Texte, 5 caractères (`21231`) | `dim_commune`, `passage_commune`, `dim_station`, `fait_feu` |
| `id_maille` | Texte `latitude_longitude` du centre | `dim_maille`, `fait_ifm_jour` |
| `num_poste` | Texte, 8 caractères (`21056001`) | `dim_station`, `fait_meteo_jour` |

Les sources sans code (mailles de l'IFM, stations, zones de forêt) sont rattachées aux communes et aux départements **par la carte** (geopandas), une seule fois, dans les dimensions. Les faits n'ont ensuite que des jointures par clé.

## 7. Limites du schéma

- **L'IFM n'est pas le niveau officiel** de la Météo des forêts (proxy, D008).
- **Une maille compte pour le département de son centre**, même si elle déborde sur un voisin.
- **La forêt est dans son état de 2014** (photos aériennes, métadonnées de la BD Forêt V2 ; 2017 est la date de publication de cette édition, pas celle des photos), et seulement pour la Côte-d'Or.
- **La station météo la plus proche d'un feu ne mesure pas toujours le vent et l'humidité** (9 et 14 stations en Côte-d'Or).
- **Volume de l'IFM pour la France entière :** environ 1 000 mailles sur la France métropolitaine (550 000 km² pour des mailles d'environ 530 km²) × 4 000 jours (2015-2025, D021), soit environ 4 millions de lignes. C'est supportable par DuckDB, mais le téléchargement depuis Copernicus (compte, file d'attente) est à prévoir.
