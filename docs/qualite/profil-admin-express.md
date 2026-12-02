# Profil qualité - Admin Express COG (IGN)

- **Rédigé par :** Melvyn, le 2026-11-30
- **Ticket :** #119
- **Statut :** mesures calculées sur les fichiers bruts téléchargés le 2026-11-30 (éditions 2026 et 2017, 96 départements) ; règles de nettoyage proposées, à valider par l'équipe Modélisation (couche silver).

## En bref

- **Le référentiel est complet et propre** : 34 746 communes en 2026 et 35 287 en 2017, sans code INSEE vide, mal formé ou en double, sans contour vide ou invalide, et sans population manquante.
- **Toutes les communes disparues depuis 2017 retrouvent leur commune actuelle** : 552 codes disparus, dont 550 rattachés à une commune du même département et 2 à une commune d'un autre département. En Côte-d'Or, ce sont les 6 codes de la fiche source.
- **Trois points demandent une règle** : les noms de colonnes changent entre les éditions, la population mélange deux années de recensement (2022 et 2023), et la superficie cadastrale est en hectares, ce que les fichiers ne disent pas.

## Source et méthode

- **Fichiers :** `communes_2026_DD.geojson` et `communes_2017_DD.geojson` pour les 96 départements de métropole, et `departements_2026.geojson`, téléchargés le 2026-11-30 avec `src/charger_admin_express.py` (service WFS de l'IGN). Ils sont lus sans être modifiés.
- **Script :** `src/qualite/profil_admin_express.py`. Tous les chiffres de ce document sortent de ce script (partie « Mesures »).
- **Territoires :** France métropolitaine (D022), Bourgogne-Franche-Comté et Côte-d'Or.
- **Dimensions :** les six de la spec (partie 7) : complétude (cellule, ligne, période), exactitude, cohérence, validité, unicité, actualité.
- **Colonne `id` :** c'est l'identifiant de chaque objet du GeoJSON (ex. `commune.1269`), ajouté à la lecture ; ce n'est pas un attribut de l'IGN.
- **Recoupements :** pour les 192 fichiers de communes, le nombre de communes lues est égal au nombre annoncé par l'IGN. Les totaux (34 746 et 35 287 communes) sont ceux de la PR #160 ; les chiffres de la fiche source pour la Côte-d'Or (698 communes en 2026, 704 en 2017, les 6 codes disparus, les noms de colonnes, le système de coordonnées) sont retrouvés.

## Ce que montrent les mesures

| Dimension | Constat | Conséquence |
|---|---|---|
| Complétude : cellule | Aucune colonne vide, sauf `code_postal` pour 3 communes en 2026. | Toutes les colonnes utiles à `dim_commune` sont remplies. |
| Complétude : ligne | Aucune commune sans code INSEE ni contour ; aucune commune de 2026 sans population. L'édition 2017 n'a pas de colonne population. | 2017 ne sert qu'à la table de passage, pas à la population. |
| Complétude : période | Les 96 départements sont présents dans les deux éditions. La population de 2026 vient du recensement 2023 pour 32 138 communes et de 2022 pour 2 608 (en Côte-d'Or : 604 et 94). | La population n'a pas une seule date : à dire quand elle sert de proxy (D011). |
| Exactitude | La superficie cadastrale est égale à la surface du contour en hectares (rapport médian 0,995 en métropole, 0,998 en Côte-d'Or). 303 communes de métropole ont un écart de plus de 10 %, aucune en Côte-d'Or. 6 communes de la Meuse ont 0 habitant. | L'unité de la superficie, « non vérifiée » dans la fiche source, est l'hectare. Une population nulle est une vraie valeur. |
| Cohérence | Chaque code INSEE commence par son département et chaque commune est dans le bon fichier, dans les deux éditions. Tous les départements des communes ont un contour. 552 codes de 2017 ont disparu en 2026 : 550 tombent dans une seule commune de 2026 du même département, 2 dans une commune d'un autre département (14513 → 50592, 49144 → 44180). 11 codes sont apparus. | La table `passage_commune` peut se construire par la carte, sans code sans réponse. |
| Validité | 0 code hors format (2 caractères de département, chiffres ou 2A/2B, puis 3 chiffres), 0 contour invalide, 0 population négative ou non entière. Tous les fichiers sont en EPSG:4326 (degrés). | Les contours doivent être projetés pour mesurer des surfaces ou croiser la BD Forêt V2 (Lambert 93, fiche source). |
| Unicité | 0 code INSEE et 0 identifiant de l'IGN en double, dans chaque édition. | `code_insee` peut être la clé de `dim_commune`. |
| Actualité | Édition 2026, la plus récente du service WFS au téléchargement. Mise à jour mensuelle (fiche source). | Une nouvelle édition change de nom de fichier (année dans le nom, script de chargement) : rien n'est mélangé. |

## Données personnelles et conformité

- **Aucune donnée personnelle** : des limites administratives, des codes et des populations totales par commune, publiées par l'INSEE.
- **Licence :** Licence Ouverte 2.0 (Etalab), d'après data.gouv.fr (fiche source) : réutilisation libre avec mention de la source (IGN).
- **Dépôt :** les fichiers bruts restent hors de Git (`data/raw/` est exclu par `.gitignore`).

## Règles de nettoyage proposées pour la couche silver (`dim_commune`, `dim_departement`, `passage_commune`)

| # | Règle | Pourquoi | Communes concernées |
|---|---|---|---|
| 1 | Renommer les colonnes selon l'édition : `insee_com` → `code_insee`, `insee_dep` → `code_insee_du_departement`, `nom_com` → `nom_officiel` (2017) | Les noms changent entre 2017 et 2026 (fiche source, ticket) | 35 287 (édition 2017) |
| 2 | Garder les codes INSEE et de département en texte | Zéro de tête (`01001`) et Corse (`2A`, `2B`) | 34 746 |
| 3 | `dim_commune` : une ligne par commune de l'édition 2026, clé `code_insee` | Aucun doublon ni code vide (D023) | 34 746 |
| 4 | Garder la population telle quelle ; `dim_commune` n'a pas de colonne pour la date de recensement : l'équipe Modélisation décide s'il faut l'ajouter, sinon le mélange 2022-2023 est écrit dans les limites des indicateurs qui utilisent la population (H8) | Deux années de recensement selon les communes | 2 608 en 2022, 32 138 en 2023 |
| 5 | Garder les populations nulles, et ne jamais diviser par la population sans test | Valeurs réelles (communes de la Meuse sans habitant) | 6 |
| 6 | Projeter les contours en Lambert 93 (EPSG:2154) avant tout calcul de surface ou croisement avec la BD Forêt V2 | Les fichiers sont en degrés (EPSG:4326) | Toutes |
| 7 | Calculer `surface_km2` sur le contour projeté, comme le prévoit le schéma, et non avec `superficie_cadastrale` (en hectares, unité absente des fichiers) | Même méthode que la surface de forêt ; 303 communes avec un écart de plus de 10 % entre les deux | 303 en métropole, 0 en Côte-d'Or |
| 8 | `passage_commune` : chaque code de 2017 absent de 2026 est rattaché à la commune de 2026 qui contient son point, en cherchant aussi dans le département voisin | Les 6 codes disparus de la Côte-d'Or sont ceux de la fiche source et tombent chacun dans une seule commune ; les 552 codes trouvent une commune | 552 (dont 2 dans un autre département) |
| 9 | `dim_departement` : les 96 départements du fichier des départements (`code_insee` → `code_departement`, `nom_officiel` → `nom`, `code_insee_de_la_region` → `code_region`) | Tous les départements des communes y sont | 96 |
| 10 | `code_postal` vide → NULL | Colonne non utilisée par les indicateurs | 3 |

## Limites

- La table de passage ne couvre que les fusions faites **après** 2017, première édition d'Admin Express COG. Un feu de 2015 ou 2016 porté par une commune fusionnée avant 2017 ne serait pas retrouvé : à vérifier avec les codes de la BDIFF (hors de ce ticket).
- Les 303 communes dont la superficie cadastrale s'écarte de plus de 10 % du contour ne sont pas expliquées : elles n'ont aucun effet sur la Côte-d'Or.
- Les 11 codes apparus depuis 2017 ne sont pas expliqués (communes rétablies ou renumérotées ?) : un feu situé dans l'une d'elles mais saisi avec l'ancien code serait rattaché à l'ancienne commune. À vérifier avec la table officielle des évolutions de communes de l'INSEE.
- La position des stations météo et les codes INSEE de la BDIFF ne sont pas encore comparés à ce référentiel (hors de ce ticket).

## Reproduire

Environnement activé, depuis la racine du dépôt :

```
python src/charger_admin_express.py            # télécharge les 193 fichiers (une fois, environ 1 Go ; script de la branche modelisation)
python src/qualite/profil_admin_express.py     # recalcule toutes les mesures (environ 1 min 30)
```

## Mesures

Sortie de `python src/qualite/profil_admin_express.py`, reprise telle quelle.

### Volume

| Édition | Fichiers (départements) | Communes : métropole | région | Côte-d'Or |
|---|---|---|---|---|
| 2026 | 96 | 34746 | 3685 | 698 |
| 2017 | 96 | 35287 | 3739 | 704 |

Contrôle de lecture : pour les 192 fichiers de communes, le nombre de communes lues est égal au nombre annoncé par l'IGN.

Système de coordonnées de tous les fichiers : EPSG:4326.

Contours des départements : 96 départements.

Colonnes de l'édition 2026 (17) : `id`, `cleabs`, `nom_officiel`, `nom_officiel_en_majuscules`, `statut`, `code_insee`, `population`, `date_du_recensement`, `organisme_recenseur`, `code_insee_du_canton`, `code_insee_de_l_arrondissement`, `code_insee_du_departement`, `code_insee_de_la_region`, `code_siren`, `codes_siren_des_epci`, `code_postal`, `superficie_cadastrale`.

Colonnes de l'édition 2017 (11) : `id`, `statut`, `insee_com`, `nom_com`, `insee_arr`, `nom_dep`, `insee_dep`, `nom_reg`, `insee_reg`, `code_epci`, `nom_com_m`.

### Complétude : cellule

| Colonne (édition 2026, métropole) | Cellules vides |
|---|---|
| `id` | 0 (0,0 %) |
| `cleabs` | 0 (0,0 %) |
| `nom_officiel` | 0 (0,0 %) |
| `nom_officiel_en_majuscules` | 0 (0,0 %) |
| `statut` | 0 (0,0 %) |
| `code_insee` | 0 (0,0 %) |
| `population` | 0 (0,0 %) |
| `date_du_recensement` | 0 (0,0 %) |
| `organisme_recenseur` | 0 (0,0 %) |
| `code_insee_du_canton` | 0 (0,0 %) |
| `code_insee_de_l_arrondissement` | 0 (0,0 %) |
| `code_insee_du_departement` | 0 (0,0 %) |
| `code_insee_de_la_region` | 0 (0,0 %) |
| `code_siren` | 0 (0,0 %) |
| `codes_siren_des_epci` | 0 (0,0 %) |
| `code_postal` | 3 (0,0 %) |
| `superficie_cadastrale` | 0 (0,0 %) |

| Colonne (édition 2017, métropole) | Cellules vides |
|---|---|
| `id` | 0 (0,0 %) |
| `statut` | 0 (0,0 %) |
| `insee_com` | 0 (0,0 %) |
| `nom_com` | 0 (0,0 %) |
| `insee_arr` | 0 (0,0 %) |
| `nom_dep` | 0 (0,0 %) |
| `insee_dep` | 0 (0,0 %) |
| `nom_reg` | 0 (0,0 %) |
| `insee_reg` | 0 (0,0 %) |
| `code_epci` | 0 (0,0 %) |
| `nom_com_m` | 0 (0,0 %) |


### Complétude : ligne

| Édition (métropole) | Sans code INSEE | Sans contour | Sans population |
|---|---|---|---|
| 2026 | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| 2017 | 0 (0,0 %) | 0 (0,0 %) | colonne absente de l'édition |

### Complétude : période

| Édition | Départements | Départements manquants |
|---|---|---|
| 2026 | 96 | aucun |
| 2017 | 96 | aucun |

| Année de recensement de la population (édition 2026) | Communes |
|---|---|
| France métropolitaine | 2022 : 2608, 2023 : 32138 |
| Bourgogne-Franche-Comté | 2022 : 386, 2023 : 3299 |
| Côte-d'Or | 2022 : 94, 2023 : 604 |

### Exactitude

| Superficie cadastrale / surface du contour en hectares | Médiane | 1 % le plus bas | 1 % le plus haut | Écart de plus de 10 % |
|---|---|---|---|---|
| France métropolitaine | 0,995 | 0,930 | 1,033 | 303 (0,9 %) |
| Bourgogne-Franche-Comté | 0,997 | 0,956 | 1,033 | 18 (0,5 %) |
| Côte-d'Or | 0,998 | 0,975 | 1,024 | 0 (0,0 %) |

| Commune (édition 2026, métropole) | Nom | Code INSEE | Population |
|---|---|---|---|
| plus peuplée | Paris | 75056 | 2103778 |
| moins peuplée | Beaumont-en-Verdunois | 55039 | 0 |

Communes à 0 habitant (6) : Beaumont-en-Verdunois (55039), Bezonvaux (55050), Cumières-le-Mort-Homme (55139), Fleury-devant-Douaumont (55189), Haumont-près-Samogneux (55239), Louvemont-Côte-du-Poivre (55307).

### Cohérence

| Contrôle (métropole) | Résultat |
|---|---|
| Édition 2026 : code INSEE qui ne commence pas par son département | 0 |
| Édition 2026 : commune rangée dans le fichier d'un autre département | 0 |
| Édition 2017 : code INSEE qui ne commence pas par son département | 0 |
| Édition 2017 : commune rangée dans le fichier d'un autre département | 0 |
| Départements des communes 2026 absents des contours des départements | 0 |
| Codes de 2017 disparus en 2026 | 552 |
| dont rattachés à une seule commune de 2026 du même département (point dans le contour) | 550 |
| dont rattachés à une commune d'un autre département | 2 |
| dont sans commune trouvée | 0 |
| Codes apparus en 2026 (absents de 2017) | 11 |

Codes disparus rattachés à un autre département : 14513 → 50592, 49144 → 44180.

Codes apparus : 12218, 14581, 14666, 15031, 15035, 15047, 15171, 49126, 69114, 85165, 85212.

Codes disparus en Côte-d'Or (6) : 21073 → 21272, 21213 → 21452, 21486 → 21352, 21507 → 21183, 21513 → 21178, 21621 → 21623.

### Validité

| Contrôle (métropole) | Communes concernées |
|---|---|
| Édition 2026 : code INSEE hors du format (2 caractères de département + 3 chiffres) | 0 |
| Édition 2026 : contour invalide (géométrie qui se recoupe) | 0 |
| Édition 2017 : code INSEE hors du format (2 caractères de département + 3 chiffres) | 0 |
| Édition 2017 : contour invalide (géométrie qui se recoupe) | 0 |
| Édition 2026 : population négative ou non entière | 0 |

### Unicité

| Contrôle (métropole) | Doublons |
|---|---|
| Édition 2026 : code INSEE en double | 0 |
| Édition 2026 : identifiant IGN (`cleabs`) en double | 0 |
| Édition 2017 : code INSEE en double | 0 |
| Édition 2017 : identifiant IGN (`id`) en double | 0 |

### Actualité

Éditions présentes : 2026, 2017. Édition la plus récente : 2026 (la plus récente du service WFS de l'IGN au téléchargement). Fichiers téléchargés le 2026-11-30.
