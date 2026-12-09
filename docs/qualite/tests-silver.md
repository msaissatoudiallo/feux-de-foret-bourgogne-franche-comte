# Tests qualité de la couche silver

- **Rédigé par :** Melvyn, le 2026-12-07
- **Ticket :** #175
- **Tests :** `tests/test_silver.py` (pytest)
- **Résultat :** **99 tests passés sur 99**, en moins de 2 secondes

## En bref

La couche silver (`entrepot.duckdb`, construite par `src/construire_silver.py`) est vérifiée avant de construire la couche gold, où seront calculés les indicateurs. Les tests répondent aux trois questions du ticket : les liens entre les tables tiennent-ils, a-t-on le bon nombre de lignes, et les règles de nettoyage des profils qualité ont-elles été appliquées ?

Les tests ont trouvé **deux écarts dans le script silver**. Les deux sont corrigés dans la PR #206 : avant ces corrections, 2 tests échouaient.

## Lancer les tests

Environnement activé, depuis la racine du dépôt :

```
python src/construire_silver.py
pytest tests/ -v
```

- La base se construit une fois (environ 1 min 30). Les tests la lisent ensuite **en lecture seule**, autant de fois que nécessaire : ils ne peuvent pas la modifier.
- Si la base n'existe pas, les tests sont ignorés avec la marche à suivre.
- **Tant que la PR #206 n'est pas fusionnée**, la base construite depuis `modelisation` fait échouer 2 tests (format de `id_maille`, lignes météo vides). Sous Windows, avec un accent dans le chemin du dépôt, la construction s'arrête même avant la fin (voir la PR #206).

## Ce qui est vérifié

```mermaid
flowchart LR
    A["Fichiers bruts<br/>data/raw/"] --> B["src/construire_silver.py"]
    B --> C["entrepot.duckdb<br/>10 tables silver"]
    C --> D["tests/test_silver.py<br/>99 tests, lecture seule"]
    D --> E["Couche gold<br/>indicateurs"]
```

| Point du ticket | Ce qui est vérifié | Tests | Résultat |
|---|---|---|---|
| 1. Clés | Aucune clé primaire en double ni vide (10 tables) ; chaque clé étrangère renvoie à une ligne qui existe (14 liens) | 34 | 34 passés |
| 2. Nombres de lignes | Chaque table a le nombre de lignes du README et des profils ; feux et communes de Côte-d'Or ; mailles rattachées | 15 | 15 passés |
| 3. Règles de nettoyage | Les règles des 6 profils qualité (`docs/qualite/profil-*.md`) sont appliquées | 50 | 50 passés |

Chaque test cite dans sa docstring le document d'où vient sa valeur attendue (README, profil qualité, schéma, journal des décisions, ticket). Aucune valeur n'a été fixée sans source.

### Point 2 : les nombres retrouvés

| Table ou contrôle | Attendu | Source |
|---|---|---|
| `dim_date` | 11 323 jours (1996-2026) | README |
| `dim_departement` | 96 | README ; profil Admin Express |
| `dim_commune` | 34 746, dont 698 en Côte-d'Or | README ; profil Admin Express |
| `passage_commune` | 552 codes disparus, tous rattachés | Profil Admin Express |
| `dim_station` | 111 | README ; profil Climatologie |
| `dim_maille` | 2 501, dont 1 038 rattachées à un département et 16 en Côte-d'Or | README ; profil Copernicus |
| `fait_feu` | 51 433 feux de métropole (2006-2025) ; 120 en Côte-d'Or ; 118 sur 2015-2025 | Ticket #175 ; README |
| `fait_mdf_jour` | 35 616 (11 520 en 2024 et en 2025, 12 576 en 2026) | README ; profil Météo des forêts |
| `fait_ifm_jour` | 9 762 255 | Profil Copernicus |

`fait_meteo_jour` n'a pas de test de nombre exact : le README annonce « environ 575 000 ». Après la correction de la PR #206, la table compte 574 986 lignes.

### Point 3 : les règles par profil

| Profil | Tests | Exemples de règles vérifiées |
|---|---|---|
| BDIFF | 12 | Pas d'outre-mer (D022) ; `id_feu` = année et numéro ; heures à 00:00 gardées (56) ; ancien formulaire jusqu'en 2022 ; cases vides laissées vides ; ancien code de commune remplacé par le code actuel ; 281 feux sans commune gardés pour leur département (D026), aucun en Côte-d'Or |
| Admin Express | 7 | Codes gardés en texte (`01001`, `2A`, `2B`) ; 6 communes sans habitant gardées ; 6 codes disparus de Côte-d'Or rattachés ; 2 codes rattachés à un département voisin ; 8 départements en Bourgogne-Franche-Comté |
| BD Forêt V2 | 5 | Forêt calculée pour les 698 communes de Côte-d'Or et vide ailleurs (D023) ; forêt ≤ surface de la commune ; 3 377,6 km² de forêt sans les peupleraies (D027), à moins de 0,1 % |
| Climatologie | 15 | Stations de Côte-d'Or, toutes rattachées à une commune ; valeurs non divisées par 10 ; code qualité vidé si la valeur est vide ; codes limités à 0, 1, 2, 9 ; aucun jour sans mesure |
| Copernicus | 4 | `id_maille` avec 2 décimales ; 445 mailles en mer écartées ; 11 201 jours par maille de la région et 4 018 pour les autres ; période du 01/01/1996 au 31/08/2026 |
| Météo des forêts | 7 | 96 départements chaque jour ; aucun jour manquant ; jour visé = bulletin + 1 jour (D008) ; code de département sur 2 caractères ; lignes par année égales aux fichiers bruts |

Une dizaine de règles sont vérifiées **indirectement**, par leur résultat. Par exemple, l'encodage, la projection en Lambert 93 et la réparation des contours de la BD Forêt sont prouvés par le total de 3 377,6 km² : une erreur sur l'une d'elles changerait ce total.

## Les écarts trouvés et corrigés

| Écart | Ce que le test a montré | Correction (PR #206) |
|---|---|---|
| Format de `id_maille` | 1 850 mailles sur 2 501 avaient une seule décimale (`51.25_-5.0`) au lieu de deux (`51.25_-5.00`), contrairement à la règle 3 du profil Copernicus et au schéma. Sans effet aujourd'hui, mais une jointure faite en gold avec le bon format aurait raté ces mailles sans erreur visible. | Une fonction `identifiant_maille`, utilisée pour `dim_maille` et `fait_ifm_jour` |
| Lignes météo vides | 199 lignes de `fait_meteo_jour` sans aucune des 5 mesures retenues : des jours présents seulement dans le fichier « autres paramètres » (neige, orage…), contrairement à la règle 9 du profil Climatologie. | Ces lignes sont retirées après la jointure des deux fichiers (575 185 → 574 986 lignes) |

## Écarts à trancher par l'équipe Modélisation

Trois règles des profils ne peuvent pas être testées, car la décision n'a pas été prise :

1. **Doubles saisies de la BDIFF** (profil BDIFF, règle 9) : le profil demandait une colonne pour marquer les 75 groupes de feux peut-être saisis deux fois en métropole. Le schéma n'a pas cette colonne : ces feux ne sont pas repérables. Aucun n'est en Côte-d'Or.
2. **Année de recensement** (profil Admin Express, règle 4) : les populations mélangent 2022 et 2023, et aucune colonne ne le dit. À écrire dans les limites de l'indicateur 7 (H8).
3. **Mailles hors de France** (profil Copernicus, « point à trancher ») : le profil proposait de ne garder que les mailles françaises (5 535 454 lignes) ; la base les garde toutes (9 762 255 lignes), comme le prévoit le schéma. Ce n'est pas une erreur, mais la décision n'est notée nulle part dans le journal.

## Limites

- **Valeurs figées :** les tests décrivent l'état des données au moment du rendu. Si un fichier brut est retéléchargé, par exemple la Météo des forêts 2026, qui s'allonge chaque jour pendant la saison, ou la climatologie récente, mise à jour chaque jour, certains tests de nombre de lignes échoueront sans que la base soit fausse. Il faudra alors mettre à jour la valeur attendue, avec sa nouvelle source.
- **Ce que les tests ne disent pas :** ils vérifient que les règles décidées sont appliquées, pas que ces règles sont les bonnes. Ce sont les profils qualité et le journal des décisions qui justifient les règles.
- **Codes qualité de la climatologie :** le profil donne « 499 codes 9 sur 2015-2025 » sans préciser la mesure concernée. Le test vérifie seulement que les codes ont une valeur autorisée.

## Sortie de pytest

Lancement du 2026-12-07, sur la base construite avec les corrections de la PR #206 :

```
pytest tests/ -q
99 passed in 0.99s
```
