# Profil qualité - BD Forêt V2 (IGN)

- **Rédigé par :** Jane, le 2026-11-30
- **Ticket :** #120
- **Statut :** mesures calculées sur l'archive brute de la Côte-d'Or (édition V2 diffusée le 2017-10-04), téléchargée le 2026-11-30 ; règles de nettoyage proposées, à valider par l'équipe Modélisation (couche silver, `dim_commune`).

## En bref

- **La carte est complète et propre** : 25 831 zones, sans case vide, sans doublon, sans chevauchement entre zones, et chaque code de type a toujours le même libellé.
- **Les surfaces sont fiables** : elles sont égales à la synthèse publiée par l'IGN dans l'archive, à moins de 1 ha près, pour 21 types sur 26 (écart total de -0,3 %).
- **Quatre points demandent une règle** : la carte **déborde de la Côte-d'Or** (3 694 ha hors du département), **16 contours sont invalides**, un libellé contient une **apostrophe mal codée**, et la **définition de la forêt** doit être fixée (peupleraies ou non).
- **Correction à faire dans la fiche de la source et dans le schéma :** les photos aériennes datent de **2014**, pas de 2017. 2017 est l'année de diffusion.

## Source et méthode

- **Fichier :** `BDFORET_2-0__SHP_LAMB93_D021_2017-10-04.7z`, téléchargé avec `src/charger_bd_foret.py` (#115). L'archive est lue dans un dossier temporaire, sans être modifiée.
- **Script :** `src/qualite/profil_bd_foret.py`. Tous les chiffres de ce document sortent de ce script (partie « Mesures »).
- **Références utilisées pour les contrôles :**
  - la **synthèse de l'IGN** pour la Côte-d'Or (`BDF_2_Synthese_21.pdf`, dans l'archive) : surface de chaque type de forêt ;
  - les **métadonnées de l'IGN** (`IGNF_BDF_2-0_SHP_LAMB93_D021.xml`, dans l'archive) : dates des photos ;
  - le **contour de la Côte-d'Or** d'Admin Express (`departements_2026.geojson`, `src/charger_admin_express.py`, #116) : couverture du territoire.
- **Territoire :** Côte-d'Or seulement (D023).
- **Dimensions :** les six de la spec (partie 7). Pour une carte, la « période » de la complétude devient la **couverture du territoire**.

## Ce que montrent les mesures

| Dimension | Constat | Conséquence |
|---|---|---|
| Complétude : cellule | Aucune case vide, dans aucune colonne. `ESSENCE` vaut `NR` pour 1 587 zones et `NC` pour 580 zones. | Toutes les zones ont un type de forêt. `NR` et `NC` ne sont pas des vides (voir Cohérence). |
| Complétude : ligne | Aucune zone sans contour ni sans type. | Aucune zone à écarter. |
| Complétude : couverture | 98,9 % de la surface des zones est dans le contour de la Côte-d'Or. La carte **déborde** : 3 694 ha (1,1 %) sont hors du département, dont 347 zones entièrement dehors. | Ne jamais additionner les surfaces du fichier pour la Côte-d'Or : toujours découper par le contour des communes (règle 5). |
| Exactitude | Les surfaces calculées sont égales à la synthèse de l'IGN, à moins de 1 ha près, pour 21 types sur 26. Écart total : -1 149 ha (-0,3 %), surtout sur les « feuillus purs en îlots » (-414 ha) et le « mélange de feuillus » (-579 ha). | Les surfaces sont fiables. L'écart, faible, n'est pas expliqué (Limites). |
| Cohérence | Chaque `CODE_TFV` a un seul `TFV`, un seul `TFV_G11` et une seule `ESSENCE`. `NR` = exactement les zones sans arbre (`FF0`, `FO0` : coupes rases, jeunes plantations) ; `NC` = exactement les landes et l'herbe (`LA4`, `LA6`). Aucune zone n'en chevauche une autre. | `TFV_G11` peut servir seul à choisir les forêts. Aucune surface n'est comptée deux fois. |
| Validité | Lambert 93 (EPSG:2154). 16 contours invalides (2 555 ha), réparés sans perte de surface. 136 zones de moins de 0,5 ha (le seuil de l'IGN), **toutes au bord du département**. Libellé `TFV` : apostrophe mal codée (U+0092) dans 284 zones, espace en fin de libellé dans 25. | Réparer les contours avant de les découper (règle 3). Les petites zones sont des morceaux coupés à la limite : on les garde. |
| Unicité | 0 `ID` en double, 0 contour en double. | `ID` peut identifier une zone. |
| Actualité | Photos aériennes de **2014** (métadonnées : `PVA_2014` ; synthèse de l'IGN : « Année de référence 2014 »). Cartographie du département du 2014-10-17 au 2015-11-26, édition diffusée le 2017-10-04. La date du 2022-09-14 est celle du traitement de la livraison téléchargée, pas des données. | La carte a **13 ans** à la saison 2027 : des coupes et des plantations ont pu changer la forêt (Limites). |

## Définition de la forêt (fiches H1 et G10)

Les fiches H1 et G10 disent : « forêts fermées et ouvertes, sans les landes ni les formations herbacées ; libellés exacts à relever dans le fichier ». Voici les libellés exacts de `TFV_G11` :

| Gardés (8) | Exclus (2) | À décider (1) |
|---|---|---|
| `Forêt fermée feuillus`, `Forêt fermée mixte`, `Forêt fermée conifères`, `Forêt fermée sans couvert arboré`, `Forêt ouverte feuillus`, `Forêt ouverte mixte`, `Forêt ouverte conifères`, `Forêt ouverte sans couvert arboré` | `Lande`, `Formation herbacée` | `Peupleraie` |

- **Surface de forêt dans la Côte-d'Or :** 337 762 ha sans les peupleraies (38,4 % du département), 340 407 ha avec (38,7 %). L'IGN annonce un taux de boisement de 39 %.
- **Peupleraies :** l'IGN les compte à part, ni « forêt fermée » ni « forêt ouverte ». À la lettre, les fiches les excluent. L'effet est faible (2 645 ha, 0,8 % de la forêt). **Proposition :** les exclure, comme le disent les fiches, et le noter dans le journal des décisions.
- **`Forêt fermée sans couvert arboré`** (coupes rases, jeunes plantations, 6 195 ha) est bien gardé : l'IGN le compte dans la forêt fermée, car ce sont des zones de forêt où les arbres ont été coupés ou sont encore jeunes.

## Données personnelles et conformité

- **Aucune donnée personnelle** : les colonnes décrivent seulement la végétation.
- **Licence :** Licence Ouverte 2.0 (Etalab), d'après la fiche de la source : réutilisation libre avec mention de la source (IGN).
- **Dépôt :** l'archive reste hors de Git (`data/raw/` est exclu par `.gitignore`).

## Règles de nettoyage proposées pour la couche silver (`dim_commune`)

| # | Règle | Pourquoi | Zones concernées |
|---|---|---|---|
| 1 | Lire le fichier avec l'encodage annoncé par le `.cpg` (UTF-8), sans en forcer un autre | Un autre encodage abîme les accents (« ForÃªt ») | 25 831 |
| 2 | Garder le Lambert 93 (EPSG:2154) ; projeter les communes d'Admin Express en Lambert 93 avant de les croiser | Les deux cartes doivent avoir le même système pour calculer des surfaces en m² | Toutes |
| 3 | Réparer les contours invalides avec `make_valid` avant tout découpage | Un contour qui se recoupe peut faire échouer le découpage ou fausser la surface | 16 |
| 4 | Garder seulement les 8 libellés de `TFV_G11` « Forêt fermée … » et « Forêt ouverte … » (partie « Définition de la forêt ») ; peupleraies selon la décision de l'équipe | Définition des fiches H1 et G10 | 24 492 zones gardées (+ 759 peupleraies) |
| 5 | Surface de forêt d'une commune = surface de l'intersection entre les zones de forêt et le contour de la commune ; ne jamais additionner les surfaces brutes du fichier | La carte déborde de la Côte-d'Or de 3 694 ha | 1 218 zones au bord |
| 6 | Garder les zones de moins de 0,5 ha | Ce sont des morceaux de vraies zones, coupés à la limite du département | 136 |
| 7 | Choisir les forêts avec `TFV_G11` (ou `CODE_TFV`), jamais avec `TFV` ; si `TFV` est affiché, remplacer U+0092 par une apostrophe et enlever l'espace de fin | `TFV` contient des caractères mal codés ; `TFV_G11` est propre | 284 |
| 8 | Garder `NR` et `NC` dans `ESSENCE` tels quels | Ce ne sont pas des vides : `NR` = zone sans arbre, `NC` = lande ou herbe (déduit des mesures) | 2 167 |

## Tests de qualité proposés

À écrire avec pytest sur `dim_commune` (`src/schema_silver.sql`), une fois chargée :

| Test | Dimension | Attendu |
|---|---|---|
| `surface_foret_km2` ≥ 0 pour les 698 communes de Côte-d'Or | Validité | 0 erreur |
| `surface_foret_km2` ≤ `surface_km2` | Cohérence | 0 erreur |
| `part_foret` = `surface_foret_km2` / `surface_km2` (déjà limitée entre 0 et 1 par le schéma) | Cohérence | 0 erreur |
| Somme de `surface_foret_km2` des 698 communes = surface de forêt dans le contour : 3 377,6 km² (337 762 ha, sans les peupleraies) ; 3 404,1 km² avec | Exactitude, complétude | écart de moins de 0,1 % |
| `surface_foret_km2` vide seulement hors de la Côte-d'Or (D023) | Complétude | 0 commune de Côte-d'Or sans valeur |

## Limites

- **Carte ancienne :** photos de 2014. Les forêts coupées ou plantées depuis ne sont pas à jour. La BD Forêt V2 est mise à jour de façon irrégulière (fiche de la source).
- **Exactitude contrôlée seulement avec l'IGN lui-même :** la synthèse vient du même producteur. On vérifie que le fichier est entier, pas qu'il est juste sur le terrain. L'écart de -0,3 % n'est pas expliqué (peut-être une autre limite du département pour la synthèse).
- **Sens de `NR` et `NC` déduit des mesures :** le LISEZ-MOI de l'archive est général et ne les définit pas. À confirmer dans le descriptif de contenu de la BD Forêt V2 (site géoservices de l'IGN).
- **Côte-d'Or seulement** (D023) : les autres départements de la région n'ont pas de surface de forêt.
- **Corrections à reporter** : « photos de 2017 » ou « état de 2017 » → « photos de 2014, diffusion en 2017 », dans la fiche de la source (`docs/sources/fiche-bd-foret-v2.md`, ligne « Période réellement couverte »), dans le schéma (`docs/schema-entrepot.md`, partie des limites : « La forêt est dans son état de 2017 »), dans les fiches indicateur `fiche-kpi-h1.md` (lignes 14 et 16) et `fiche-kpi-g10.md` (lignes 14 et 16), et dans la fiche de cadrage (`fiche-cadrage.md`, ligne 49). Ces corrections sont dans le ticket #171 (sauf le schéma, sur `modelisation`).

## Reproduire

Environnement activé, depuis la racine du dépôt :

```
python src/charger_bd_foret.py               # archive de la Côte-d'Or (une fois, 32 Mo)
python src/charger_admin_express.py          # contour des départements et communes (une fois, environ 1 Go)
python src/qualite/profil_bd_foret.py        # recalcule toutes les mesures (environ 1 min 15)
```

Sans le contour d'Admin Express, le script fonctionne mais saute la partie « couverture du territoire ».

## Mesures

Sortie de `python src/qualite/profil_bd_foret.py`, reprise telle quelle.

Archive : `BDFORET_2-0__SHP_LAMB93_D021_2017-10-04.7z` ; encodage annoncé par le fichier `.cpg` : `UTF-8`.

### Volume

| Mesure | Valeur |
|---|---|
| Zones (lignes) | 25 831 |
| Colonnes | `ID`, `CODE_TFV`, `TFV`, `TFV_G11`, `ESSENCE` et le contour |
| Système de coordonnées | EPSG:2154 |
| Type des contours | Polygon : 25 831 |
| Surface totale | 345 572 ha |

### Complétude : cellule

| Colonne | Cellules vides |
|---|---|
| `ID` | 0 |
| `CODE_TFV` | 0 |
| `TFV` | 0 |
| `TFV_G11` | 0 |
| `ESSENCE` | 0 |
| contour | 0 |

| Valeur de `ESSENCE` | Zones | Surface | Types de forêt (`CODE_TFV`) de ces zones |
|---|---|---|---|
| `NR` | 1 587 | 6 204 ha | FF0, FO0 |
| `NC` | 580 | 1 484 ha | LA4, LA6 |

Zones sans arbre (`FF0`, `FO0`) : 1 587 ; zones de lande ou d'herbe (`LA4`, `LA6`) : 580.

### Complétude : couverture du territoire

Contour de la Côte-d'Or : `departements_2026.geojson` (Admin Express), projeté en Lambert 93.

| Mesure | Valeur |
|---|---|
| Surface de la Côte-d'Or (contour Admin Express) | 878 772 ha |
| Surface de la Côte-d'Or (synthèse de l'IGN) | 878 755 ha |
| Surface des zones dans le contour | 341 879 ha (98,9 %) |
| Surface des zones hors du contour | 3 694 ha |
| Zones entièrement hors du contour | 347 |
| Zones qui touchent la limite du département (à moins de 1 m) | 1 218 |

### Exactitude : surfaces comparées à la synthèse de l'IGN

| Code | Type (libellé de l'IGN) | Synthèse IGN (ha) | Calculé (ha) | Écart (ha) | Écart |
|---|---|---|---|---|---|
| `FF0` | Jeune peuplement ou coupe rase ou incident | 6 195 | 6 195 | 0 | 0,0 % |
| `FF1-00` | Feuillus purs en îlots | 5 451 | 5 037 | -414 | -7,6 % |
| `FF1G01-01` | Chênes décidus purs | 63 111 | 63 111 | -0 | -0,0 % |
| `FF1-09-09` | Hêtre pur | 21 830 | 21 830 | 0 | 0,0 % |
| `FF1-14-14` | Robinier pur | 1 046 | 1 046 | 0 | 0,0 % |
| `FF1-49-49` | Autre feuillu pur | 1 028 | 1 028 | 0 | 0,0 % |
| `FF1-00-00` | Mélange de feuillus | 184 488 | 183 909 | -579 | -0,3 % |
| `FP` | Peupleraie | 2 685 | 2 685 | 0 | 0,0 % |
| `FF2-00` | Conifères purs en îlots | 196 | 192 | -4 | -1,9 % |
| `FF2-52-52` | Pin sylvestre pur | 4 729 | 4 729 | 0 | 0,0 % |
| `FF2G53-53` | Pin laricio ou pin noir pur | 5 315 | 5 315 | 0 | 0,0 % |
| `FF2-80-80` | Mélange de pins purs | 1 591 | 1 591 | 0 | 0,0 % |
| `FF2G61-61` | Sapin ou épicéa | 2 941 | 2 941 | -0 | -0,0 % |
| `FF2-63-63` | Mélèze pur | 487 | 487 | -0 | -0,0 % |
| `FF2-64-64` | Douglas pur | 6 803 | 6 803 | -0 | -0,0 % |
| `FF2-91-91` | Autre conifère pur | 131 | 131 | -0 | -0,3 % |
| `FF2-90-90` | Mélange d'autres conifères | 1 337 | 1 337 | -0 | -0,0 % |
| `FF2-00-00` | Mélange de conifères | 1 265 | 1 257 | -8 | -0,6 % |
| `FF31` | Mélange de feuillus prépondérants et conifères | 17 736 | 17 589 | -147 | -0,8 % |
| `FF32` | Mélange de conifères prépondérants et feuillus | 13 113 | 13 113 | -0 | -0,0 % |
| `FO0` | Forêt ouverte avec coupe rase ou incident | 9 | 9 | -0 | -4,1 % |
| `FO1` | Forêt ouverte de feuillus purs | 2 706 | 2 706 | 0 | 0,0 % |
| `FO2` | Forêt ouverte de conifères purs | 141 | 141 | -0 | -0,3 % |
| `FO3` | Forêt ouverte à mélange de feuillus et conifères | 906 | 906 | -0 | -0,0 % |
| `LA4` | Lande ligneuse | 1 079 | 1 079 | 0 | 0,0 % |
| `LA6` | Formation herbacée | 404 | 404 | 0 | 0,1 % |
| **Total** | Surface cartographiée | 346 721 | 345 572 | -1 149 | -0,3 % |

Types dont la surface est égale à la synthèse à moins de 1 ha près : 21 sur 26.

Codes du fichier absents de la synthèse : aucun.

### Cohérence

| Contrôle | Résultat |
|---|---|
| `CODE_TFV` avec plusieurs valeurs de `TFV` | 0 |
| `CODE_TFV` avec plusieurs valeurs de `TFV_G11` | 0 |
| `CODE_TFV` avec plusieurs valeurs de `ESSENCE` | 0 |
| Zones `NR` qui ne sont pas des zones sans arbre (`FF0`, `FO0`) | 0 |
| Zones sans arbre qui ne sont pas `NR` | 0 |
| Zones `NC` qui ne sont pas des landes ou de l'herbe (`LA4`, `LA6`) | 0 |
| Landes ou herbe qui ne sont pas `NC` | 0 |
| Paires de zones qui se chevauchent (plus de 1 m² en commun) | 0 |
| Surface en double à cause des chevauchements | 0,00 ha |

Correspondance des types (une ligne par `TFV_G11`) :

| `TFV_G11` | Codes `CODE_TFV` | Zones | Surface (ha) |
|---|---|---|---|
| `Forêt fermée feuillus` | FF1-00, FF1-00-00, FF1-09-09, FF1-14-14, FF1-49-49, FF1G01-01 | 14 559 | 275 962 |
| `Forêt fermée mixte` | FF31, FF32 | 4 642 | 30 702 |
| `Forêt fermée conifères` | FF2-00, FF2-00-00, FF2-52-52, FF2-63-63, FF2-64-64, FF2-80-80, FF2-90-90, FF2-91-91, FF2G53-53, FF2G61-61 | 2 738 | 24 783 |
| `Forêt fermée sans couvert arboré` | FF0 | 1 583 | 6 195 |
| `Forêt ouverte feuillus` | FO1 | 738 | 2 706 |
| `Peupleraie` | FP | 759 | 2 685 |
| `Lande` | LA4 | 422 | 1 079 |
| `Forêt ouverte mixte` | FO3 | 185 | 906 |
| `Formation herbacée` | LA6 | 158 | 404 |
| `Forêt ouverte conifères` | FO2 | 43 | 141 |
| `Forêt ouverte sans couvert arboré` | FO0 | 4 | 9 |

### Validité

| Contrôle | Résultat |
|---|---|
| Système de coordonnées différent de Lambert 93 (EPSG:2154) | non |
| Contours invalides (qui se recoupent) | 16 |
| Surface de ces contours avant / après réparation (`make_valid`) | 2 555,2 ha / 2 555,2 ha |
| Zones de moins de 0,5 ha (seuil de l'IGN) | 136 (30,0 ha) |
| Plus petite zone | 0,01 ha |
| Identifiant `ID` hors du format `FORESTIE` + 16 chiffres | 0 |
| dont zones de moins de 0,5 ha qui touchent la limite du département | 136 |

| Colonne | Caractère anormal | Zones | Libellés concernés |
|---|---|---|---|
| `TFV` | U+0092 (apostrophe mal codée) | 284 | Forêt fermée d\x92un autre conifère pur autre que pin\xa0 ; Forêt fermée d\x92un autre feuillu pur ; Forêt fermée à mélange d\x92autres conifères |
| `TFV` | espace insécable | 25 | Forêt fermée d\x92un autre conifère pur autre que pin\xa0 |
| `TFV` | espace en début ou en fin | 25 |  |

### Unicité

| Contrôle | Doublons |
|---|---|
| `ID` en double | 0 |
| Contour identique en double | 0 |

### Actualité

| Information des métadonnées de l'IGN | Libellé dans les métadonnées | Valeur |
|---|---|---|
| Année des prises de vues aériennes | `PVA_…` (généalogie) | 2014 |
| Début et fin de la cartographie du département | Dates de démarrage et de fin de la cartographie du département | 2014-10-17 → 2015-11-26 |
| Date de l'édition (diffusion) | `editionDate` | 2017-10-04 |
| Date du traitement de la livraison téléchargée | BDFORET_2-0 traitement du 2022-09-14 | 2022-09-14 |

### Définition de la forêt pour les indicateurs (H1, G10)

| Définition | Libellés `TFV_G11` gardés | Surface, tout le fichier (ha) | Surface dans le contour de la Côte-d'Or (ha) | Part de la Côte-d'Or |
|---|---|---|---|---|
| Forêts fermées et ouvertes (fiches H1 et G10) | `Forêt fermée conifères`, `Forêt fermée feuillus`, `Forêt fermée mixte`, `Forêt fermée sans couvert arboré`, `Forêt ouverte conifères`, `Forêt ouverte feuillus`, `Forêt ouverte mixte`, `Forêt ouverte sans couvert arboré` | 341 403 | 337 762 | 38,4 % |
| Idem + peupleraies | les mêmes + `Peupleraie` | 344 089 | 340 407 | 38,7 % |
| Exclus dans les deux cas | `Formation herbacée`, `Lande` | 1 484 | 1 472 |  |
