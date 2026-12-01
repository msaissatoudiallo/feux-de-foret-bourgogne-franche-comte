# Profil qualité - Données climatologiques quotidiennes (Météo-France)

- **Rédigé par :** Melvyn, le 2026-11-30
- **Ticket :** #121
- **Statut :** mesures calculées sur les fichiers bruts de la Côte-d'Or téléchargés le 2026-11-30 ; règles de nettoyage proposées, à valider par l'équipe Modélisation (couche silver).

## En bref

- **Les valeurs sont fiables** : sur 2015-2025, aucune valeur n'est marquée « douteuse » (code 2), aucune date ni valeur n'est invalide, aucune station n'a de mesure en double.
- **Chaque jour de feu est couvert** : pour les 118 feux de Côte-d'Or de 2015-2025, au moins 16 stations mesurent la température maximale et 25 la pluie ce jour-là.
- **Le vent et l'humidité restent rares** (6 et 7 stations sur 56), et le réseau de pluie a diminué de moitié (54 stations en 2015, 25 en 2025).

## Source et méthode

- **Fichiers :** les 4 fichiers de mesures de la Côte-d'Or (`Q_21_previous-1950-2024_*` et `Q_21_latest-2025-2026_*`, groupes « RR-T-Vent » et « autres paramètres ») et les 2 descriptifs des champs, téléchargés le 2026-11-30 avec `src/charger_climatologie.py`. Ils sont lus sans être modifiés.
- **Script :** `src/qualite/profil_climatologie.py`. Tous les chiffres de ce document sortent de ce script (partie « Mesures »).
- **Paramètres :** les cinq de `fait_meteo_jour` (`src/schema_silver.sql`) : pluie `RR`, températures `TX` et `TN`, vent moyen `FFM`, humidité minimale `UN`, avec leurs codes qualité.
- **Territoire et période :** la Côte-d'Or, seul département chargé (#117) ; 2015-2025, la période de l'indicateur 4 (D021) ; le fichier complet (1950-2026) sert aux contrôles de structure.
- **Dimensions :** les six de la spec (partie 7) : complétude (cellule, ligne, période), exactitude, cohérence, validité, unicité, actualité.
- **Recoupements :** pour les 4 fichiers, le nombre de lignes lues est égal au nombre de lignes du fichier, et toutes les colonnes figurent dans le descriptif de Météo-France. Les chiffres de la fiche source (nombre de lignes, 111 stations, stations par paramètre depuis 2006, codes qualité de la pluie, aucun doublon) sont retrouvés.

## Ce que montrent les mesures

| Dimension | Constat | Conséquence |
|---|---|---|
| Complétude : cellule | Sur 56 stations, toutes mesurent la pluie, 27 les températures, 6 le vent et 7 l'humidité. Pendant la période de mesure de chaque station, il manque 1,0 % des jours pour la pluie et 0,5 % pour les températures. | La station la plus proche d'un feu n'aura souvent ni vent ni humidité (fiche source). |
| Complétude : ligne | 60,2 % des lignes ont la température et la pluie ; 39,6 % viennent de postes qui ne mesurent que la pluie. | L'indicateur 4 (H5), qui croise `TX` et `RR`, repose sur les 27 stations de température. |
| Complétude : période | Aucun jour de 2015-2025 sans station pour la pluie, la température, le vent ou l'humidité. Les stations de température passent de 17 à 25, celles de pluie de 54 à 25. Chaque jour de feu a au moins 25 stations de pluie, 16 de température, 5 de vent et 6 d'humidité. | Toutes les dates de feu peuvent être décrites par la météo mesurée. |
| Exactitude | Presque toutes les valeurs sont « validées » (code 1) ; 499 pluies sont seulement « filtrées » (code 9) ; aucune « douteuse » (code 2). Les extrêmes sont plausibles : 42,1 °C à Châtillon-sur-Seine le 25/07/2019, 103,8 mm de pluie à La Rochepot le 02/10/2020. | La règle de l'indicateur 4 qui retire les valeurs douteuses ne retire rien sur 2015-2025. |
| Cohérence | Aucun jour où `TN` dépasse `TX`. Aucune station ne change de position. 40 valeurs sont vides alors que leur code qualité est rempli sur 2015-2025, dont 36 pour le vent (276 sur 1950-2026). | Un code qualité sans valeur doit être ignoré. |
| Validité | 0 date impossible, 0 numéro de station mal formé, 0 valeur non numérique, 0 code qualité inconnu, 0 valeur hors des contraintes de `fait_meteo_jour`. | Les fichiers se chargent sans rejet. |
| Unicité | Aucun doublon station + date, ni dans un fichier, ni entre le fichier ancien et le fichier récent. | Les deux fichiers s'ajoutent sans dédoublonnage. |
| Actualité | Mesures jusqu'au 27/11/2026. Le fichier récent (2025-2026) est mis à jour chaque jour, le fichier ancien chaque mois (fiche source). | Les chiffres de 2025 peuvent changer légèrement d'un téléchargement à l'autre. |

## Données personnelles et conformité

- **Aucune donnée personnelle** : ce sont des mesures physiques. Le nom d'une station est un nom de lieu (ex. « CHATILLON/SEINE »).
- **Licence :** Licence Ouverte 2.0 (Etalab), d'après data.gouv.fr (fiche source) : réutilisation libre avec mention de la source (Météo-France).
- **Dépôt :** les fichiers bruts restent hors de Git (`data/raw/` et `*.csv.gz` sont exclus par `.gitignore`).

## Règles de nettoyage proposées pour la couche silver (`dim_station`, `fait_meteo_jour`)

| # | Règle | Pourquoi | Lignes concernées |
|---|---|---|---|
| 1 | Ajouter le fichier ancien et le fichier récent l'un à la suite de l'autre, sans dédoublonnage | Aucun chevauchement entre les deux | 0 doublon |
| 2 | `dim_station` : une ligne par `NUM_POSTE` avec nom, latitude, longitude, altitude ; `code_departement` = les 2 premiers chiffres du numéro | Numéros tous valides, position constante | 111 stations |
| 3 | `dim_station.code_insee` : commune dont le contour contient la station, calculée avec Admin Express | Pas de code commune dans la source (fiche source) | À faire avec Admin Express (#119) |
| 4 | Ne garder que `RR`, `TX`, `TN`, `FFM`, `UN` et leurs codes qualité | Colonnes de `fait_meteo_jour` | - |
| 5 | Ne pas convertir les valeurs : elles sont déjà en °C, mm, m/s et %. « en mm et 1/10 » dans le descriptif veut dire « au dixième près », pas « en dixièmes » | Valeurs écrites avec un point décimal (ex. 42.1) ; commentaire de `fait_meteo_jour` | - |
| 6 | Ne charger que les dates présentes dans `dim_date` | Clé étrangère de `fait_meteo_jour` ; `dim_date` va de 1997 à 2026 dans le schéma actuel, et doit commencer en 1996 (D025, #158) | Lignes d'avant 1997 (avant 1996 après #158) |
| 7 | Une valeur vide avec un code qualité rempli devient une valeur et un code NULL | Un code sans valeur ne qualifie rien | 40 sur 2015-2025 |
| 8 | Garder les codes qualité ; exclure le code 2 (douteuse) des analyses et compter à part le code 9 (filtrée) | Fiche de l'indicateur 4 ; descriptif de Météo-France | 0 code 2 et 499 codes 9 sur 2015-2025 |
| 9 | Ne pas créer de ligne pour un jour sans mesure, ni remplacer une valeur manquante | Une valeur inventée fausserait la comparaison des jours de feu | 1,0 % des jours pour la pluie |
| 10 | Garder la date de la pluie telle que Météo-France la donne (pluie de J 6 h à J+1 6 h UTC) ; le décalage se fait dans les analyses | Le compte des jours sans pluie part de la veille (fiche de l'indicateur 4) | - |

## Limites

- La couverture des jours de feu compte les stations de tout le département, et non la station la plus proche du feu : ce choix est un paramètre de l'indicateur 4.
- La position des stations n'est pas encore comparée au contour de la Côte-d'Or : il faut Admin Express (#119).
- Les extrêmes sont plausibles, mais ils n'ont pas été vérifiés dans une autre source.
- La fiche source annonce 62 et 96 colonnes ; les fichiers téléchargés le 2026-11-30 en ont 60 et 88. Écart à confirmer (fichiers modifiés depuis, ou autre façon de compter).
- Le fichier récent change chaque jour : relancer le script plus tard peut donner quelques chiffres différents pour 2025.

## Reproduire

Environnement activé, depuis la racine du dépôt :

```
python src/charger_climatologie.py              # télécharge les fichiers de la Côte-d'Or (une fois ; script de la branche dev)
python src/charger_bdiff.py                     # facultatif : pour la couverture des jours de feu
python src/qualite/profil_climatologie.py       # recalcule toutes les mesures
```

## Mesures

Sortie de `python src/qualite/profil_climatologie.py`, reprise telle quelle.

### Volume

| Fichier | Lignes (station × jour) | Stations | Dates | Colonnes |
|---|---|---|---|---|
| `Q_21_latest-2025-2026_RR-T-Vent.csv.gz` | 17069 | 25 | 20250101 au 20261127 | 60 |
| `Q_21_previous-1950-2024_RR-T-Vent.csv.gz` | 1530067 | 111 | 19500101 au 20241231 | 60 |
| `Q_21_latest-2025-2026_autres-parametres.csv.gz` | 17069 | 25 | 20250101 au 20261127 | 88 |
| `Q_21_previous-1950-2024_autres-parametres.csv.gz` | 741575 | 110 | 19500101 au 20241231 | 88 |

Contrôle de lecture : pour les 4 fichiers, le nombre de lignes lues est égal au nombre de lignes du fichier.

`RR-T-Vent` : 60 colonnes, dont 0 absentes du descriptif des champs.

`autres-parametres` : 88 colonnes, dont 0 absentes du descriptif des champs.

### Complétude : cellule

| Paramètre (2015-2025) | Stations qui le mesurent | Jours sans valeur, entre le premier et le dernier jour de mesure de chaque station |
|---|---|---|
| `RR` (pluie, mm) | 56 sur 56 | 1389 (1,0 %) |
| `TX` (température maximale, °C) | 27 sur 56 | 428 (0,5 %) |
| `TN` (température minimale, °C) | 27 sur 56 | 428 (0,5 %) |
| `FFM` (vent moyen, m/s) | 6 sur 56 | 132 (0,5 %) |
| `UN` (humidité minimale, %) | 7 sur 56 | 178 (0,7 %) |

### Complétude : ligne

| Lignes (RR-T-Vent) | Nombre |
|---|---|
| Station-jours de 2015-2025 | 144809 |
| avec TX et RR | 87218 (60,2 %) |
| avec RR seulement (poste pluviométrique) | 57377 (39,6 %) |
| sans aucun des paramètres RR, TX, TN, FFM | 0 (0,0 %) |

### Complétude : période

| Année | Stations RR | Stations TX | Stations FFM | Stations UN |
|---|---|---|---|---|
| 2015 | 54 | 17 | 6 | 7 |
| 2016 | 54 | 18 | 6 | 7 |
| 2017 | 48 | 18 | 6 | 7 |
| 2018 | 42 | 20 | 6 | 7 |
| 2019 | 39 | 22 | 6 | 7 |
| 2020 | 38 | 25 | 6 | 7 |
| 2021 | 32 | 27 | 6 | 7 |
| 2022 | 26 | 26 | 6 | 7 |
| 2023 | 26 | 26 | 6 | 7 |
| 2024 | 25 | 25 | 6 | 6 |
| 2025 | 25 | 25 | 6 | 6 |

Jours de 2015-2025 (4018 jours) sans aucune station qui mesure : RR : 0, TX : 0, FFM : 0, UN : 0.

| Jours de feu en Côte-d'Or (2015-2025, 118 feux) | Stations au minimum | Stations en médiane | Feux sans aucune station |
|---|---|---|---|
| RR | 25 | 37 | 0 |
| TX | 16 | 23 | 0 |
| FFM | 5 | 6 | 0 |
| UN | 6 | 7 | 0 |

### Exactitude

| Valeurs de 2015-2025 | Code 0 (protégée) | Code 1 (validée) | Code 9 (filtrée) | Code 2 (douteuse) | Sans code |
|---|---|---|---|---|---|
| `RR` | 1 (0,0 %) | 144095 (99,7 %) | 499 (0,3 %) | 0 (0,0 %) | 0 (0,0 %) |
| `TX` | 3 (0,0 %) | 87429 (100,0 %) | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `TN` | 0 (0,0 %) | 87428 (100,0 %) | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `FFM` | 0 (0,0 %) | 23976 (100,0 %) | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `UN` | 0 (0,0 %) | 26854 (100,0 %) | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |

| Valeur extrême (2015-2025) | Valeur | Station | Date |
|---|---|---|---|
| `RR` min | 0 | BEIRE LE CHATEL (21056001) | 20250103 |
| `RR` max | 103,8 | LA ROCHEPOT (21527001) | 20201002 |
| `TX` min | -6,9 | BESSEY (21065001) | 20170125 |
| `TX` max | 42,1 | CHATILLON/SEINE (21154001) | 20190725 |
| `TN` min | -14,5 | CHATILLON/SEINE (21154001) | 20180228 |
| `TN` max | 26,4 | MASSINGY-LES-VITTEAUX_SAPC (21395001) | 20190725 |
| `FFM` min | 0,1 | PAGNY-LE-CHATEAU (21131001) | 20161205 |
| `FFM` max | 12,9 | BESSEY (21065001) | 20200210 |
| `UN` min | 9 | BESSEY (21065001) | 20161201 |
| `UN` max | 100 | BESSEY (21065001) | 20251129 |

### Cohérence

| Contrôle | Lignes ou stations concernées |
|---|---|
| TN plus grande que TX le même jour (2015-2025) | 0 (0,0 %) |
| `RR` vide alors que son code qualité est rempli | 70 sur 1950-2026, dont 0 sur 2015-2025 |
| `TX` vide alors que son code qualité est rempli | 33 sur 1950-2026, dont 2 sur 2015-2025 |
| `TN` vide alors que son code qualité est rempli | 80 sur 1950-2026, dont 1 sur 2015-2025 |
| `FFM` vide alors que son code qualité est rempli | 86 sur 1950-2026, dont 36 sur 2015-2025 |
| `UN` vide alors que son code qualité est rempli | 7 sur 1950-2026, dont 1 sur 2015-2025 |
| Stations dont la position change dans `RR-T-Vent` | 0 |
| Stations dont la position change dans `autres-parametres` | 0 |

### Validité

| Contrôle (1950-2026) | Lignes concernées |
|---|---|
| `RR-T-Vent` : date AAAAMMJJ impossible | 0 |
| `RR-T-Vent` : NUM_POSTE qui n'a pas 8 chiffres ou ne commence pas par 21 | 0 |
| `autres-parametres` : date AAAAMMJJ impossible | 0 |
| `autres-parametres` : NUM_POSTE qui n'a pas 8 chiffres ou ne commence pas par 21 | 0 |
| `RR` rempli mais pas un nombre | 0 |
| `QRR` hors des codes 0, 1, 2, 9 (vide exclu) | 0 |
| `TX` rempli mais pas un nombre | 0 |
| `QTX` hors des codes 0, 1, 2, 9 (vide exclu) | 0 |
| `TN` rempli mais pas un nombre | 0 |
| `QTN` hors des codes 0, 1, 2, 9 (vide exclu) | 0 |
| `FFM` rempli mais pas un nombre | 0 |
| `QFFM` hors des codes 0, 1, 2, 9 (vide exclu) | 0 |
| `UN` rempli mais pas un nombre | 0 |
| `QUN` hors des codes 0, 1, 2, 9 (vide exclu) | 0 |
| `RR` négative (CHECK rr_mm >= 0) | 0 |
| `FFM` négatif (CHECK ffm_ms >= 0) | 0 |
| `UN` hors de 0 à 100 (CHECK) | 0 |

Position des stations : latitude de 46,9317 à 47,9878, longitude de 4,13367 à 5,41767 (à comparer au contour de la Côte-d'Or d'Admin Express).

### Unicité

| Contrôle (1950-2026) | Résultat |
|---|---|
| `RR-T-Vent` : station + date en double | 0 |
| `RR-T-Vent` : station + date présente dans les deux fichiers (ancien et récent) | 0 |
| `autres-parametres` : station + date en double | 0 |
| `autres-parametres` : station + date présente dans les deux fichiers (ancien et récent) | 0 |

### Actualité

| Fichier | Première date | Dernière date | Téléchargé le |
|---|---|---|---|
| `Q_21_latest-2025-2026_RR-T-Vent.csv.gz` | 20250101 | 20261127 | 2026-11-30 |
| `Q_21_previous-1950-2024_RR-T-Vent.csv.gz` | 19500101 | 20241231 | 2026-11-30 |
| `Q_21_latest-2025-2026_autres-parametres.csv.gz` | 20250101 | 20261127 | 2026-11-30 |
| `Q_21_previous-1950-2024_autres-parametres.csv.gz` | 19500101 | 20241231 | 2026-11-30 |
