# Profil qualité – Météo des forêts

- **Rédigé par :** Jane, le 2026-11-27
- **Ticket :** #43
- **Fichiers analysés :** `mdf_2024.csv.gz`, `mdf_2025.csv.gz` et `mdf_2026.csv.gz`, téléchargés tels quels dans `data/raw/meteo_des_forets/` par `src/charger_meteo_des_forets.py` (#40)
- **Pour refaire les mesures :** `python src/qualite/profil_meteo_des_forets.py` (environnement activé, depuis la racine du dépôt). Tous les chiffres ci-dessous viennent de ce script.
- **Fiche de la source :** `docs/sources/fiche-meteo-des-forets.md`

La Météo des forêts sert à **contrôler** la traduction de l'IFM de Copernicus EWDS en niveaux de danger (D008), sur 2024-2026. Dans l'entrepôt, elle devient la table `fait_mdf_jour` : un département pour le jour visé, avec le niveau `niveau_j1` du bulletin de la veille (`docs/schema-entrepot.md`).

## Synthèse

| Dimension | Résultat | Verdict |
|---|---|---|
| Complétude, cellule | Aucune case vide dans les 35 616 lignes | ✅ Bonne |
| Complétude, ligne | Les 96 départements chaque jour, sans exception | ✅ Bonne |
| Complétude, période | Aucun jour manquant dans la saison publiée ; **rien de début octobre à fin mai ou début juin** | ⚠️ Limitée par construction |
| Exactitude | Pas de référence pour la vérifier directement ; niveaux souvent revus à la hausse le lendemain | ⚠️ À contrôler avec l'IFM |
| Cohérence | Mêmes 96 départements et mêmes noms les 3 années ; **séparateur, nom de colonne et écriture du département différents selon l'année** | ⚠️ À harmoniser en silver |
| Validité | Toutes les dates sont lisibles, tous les niveaux sont entre 1 et 4 ; dates en **UTC** | ✅ Bonne, avec conversion |
| Unicité | 0 doublon du couple (jour, département) | ✅ Bonne |
| Actualité | Dernier bulletin le 5 octobre 2026 ; prochain fichier attendu fin mai 2027 | ✅ À jour pour le projet |

**Conclusion :** les fichiers sont propres. Les problèmes viennent des **différences d'écriture entre les années** et de la **saison limitée**, pas d'erreurs dans les valeurs. Ils se règlent au chargement en silver (partie « Règles de nettoyage »).

## 1. Complétude

### Cellule

Aucune case vide, dans aucune colonne, pour les 3 années.

| Année | Lignes | Cases vides |
|---|---|---|
| 2024 | 11 520 | 0 |
| 2025 | 11 520 | 0 |
| 2026 | 12 576 | 0 |

### Ligne

Chaque jour de bulletin contient exactement **96 lignes**, une par département de France métropolitaine (Corse comprise : `2A` et `2B`). Aucun département ne manque un jour donné.

### Période

| Année | Premier bulletin | Dernier bulletin | Jours présents | Jours manquants | Jours visés par `niveau_j1` |
|---|---|---|---|---|---|
| 2024 | 3 juin | 30 septembre | 120 | 0 | 4 juin – 1er octobre |
| 2025 | 3 juin | 30 septembre | 120 | 0 | 4 juin – 1er octobre |
| 2026 | 28 mai | 5 octobre | 131 | 0 | 29 mai – 6 octobre |

Il ne manque **aucun jour** dans la saison publiée. Mais la Météo des forêts **n'est pas publiée hors saison** : il n'y a aucun niveau officiel de début octobre à fin mai ou début juin. Conséquences pour le projet :

- les **feux de printemps** (31 des 118 feux de Côte-d'Or sur 2015-2025 ont eu lieu en mars-avril, indicateur 1) n'ont **pas de niveau officiel** : c'est l'une des raisons de D008 (IFM de Copernicus EWDS, disponible toute l'année) ;
- la BDIFF n'est pas publiée pour 2026 : la Météo des forêts et les feux ne se recouvrent que **de juin à septembre 2024 et 2025** (2 feux en Côte-d'Or, fiche BDIFF). Le contrôle de D008 se fait donc sur les niveaux, pas sur les feux.

## 2. Exactitude

Il n'existe pas de « vraie valeur » à laquelle comparer un niveau de danger : l'exactitude ne peut pas être vérifiée directement. Deux contrôles indirects :

**a. Le niveau revu le lendemain.** Un même jour visé reçoit deux niveaux : `niveau_j2` dans le bulletin de J-2, puis `niveau_j1` dans le bulletin de J-1. On les compare :

| Année | Paires comparées | Niveau identique | Revu à la hausse | Revu à la baisse | Écart de plus d'un niveau |
|---|---|---|---|---|---|
| 2024 | 11 424 | 97,3 % | 257 | 54 | 3 |
| 2025 | 11 424 | 94,6 % | 494 | 128 | 5 |
| 2026 | 12 480 | 88,4 % | 1 305 | 144 | 0 |

Le niveau est le plus souvent confirmé. Quand il change, il est **surtout revu à la hausse** : la prévision à deux jours sous-estime le danger. Cela confirme le choix de `niveau_j1`, la prévision la plus récente (D008). `niveau_j2` n'est pas utilisé.

**b. Le contrôle avec l'IFM.** La comparaison avec l'IFM de Copernicus EWDS sur 2024-2026 (D008, fiches des indicateurs 2 et 3) servira aussi de contrôle d'exactitude, dans les deux sens. À faire quand l'IFM sera chargé (#114) et profilé (#118). Point à regarder en priorité : en **2024, la Côte-d'Or est au niveau 1 pendant les 120 jours** (2025 : 106 jours au niveau 1 et 14 au niveau 2 ; 2026 : 62 au niveau 1, 53 au niveau 2, 16 au niveau 3). Un été entier au niveau le plus bas est plausible, mais il faut vérifier que l'IFM le confirme.

## 3. Cohérence

**Ce qui est cohérent :** les 3 années contiennent les mêmes 96 départements, avec exactement les mêmes noms (après ajout du zéro devant les numéros de 2024 et 2025). Chaque département n'a qu'un seul nom dans chaque fichier.

**Ce qui change d'une année à l'autre :**

| Élément | 2024 | 2025 | 2026 |
|---|---|---|---|
| Séparateur | `,` | `,` | `;` |
| Nom de la dernière colonne | `nom_dep` | `dep_nom` | `nom_dep` |
| Numéro de département | sans zéro (`1` à `9`, 1 080 lignes) | sans zéro (`1` à `9`, 1 080 lignes) | avec zéro (`01` à `09`) |
| Heure du bulletin (UTC) | toujours `16:00:00` | `14:50` et quelques secondes | `14:50` et quelques secondes |

L'heure fixe de 2024 (18 h en heure française) ressemble à une heure arrondie, alors que 2025 et 2026 donnent l'heure réelle de publication (16 h 50 en heure française). Cela ne change pas le jour du bulletin.

## 4. Validité

- **Dates :** toutes lisibles, au format `AAAA-MM-JJTHH:MM:SSZ`. Le `Z` indique l'**heure UTC** : il faut la convertir en heure française avant de garder le jour (règle 4). Avec les heures de publication actuelles, le jour reste le même, mais la règle doit valoir dans tous les cas.
- **Niveaux :** `niveau_j1` et `niveau_j2` ne contiennent que les valeurs 1 à 4 (aucune valeur hors domaine).

| Année | `niveau_j1` = 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 2024 | 10 332 | 1 022 | 165 | 1 |
| 2025 | 8 487 | 2 476 | 528 | 29 |
| 2026 | 5 364 | 5 265 | 1 848 | 99 |

- **Numéros de département :** valides, mais pas au même format selon l'année (partie 3). La Corse est toujours écrite `2A` et `2B`, en majuscules.

## 5. Unicité

Aucun doublon du couple (jour du bulletin, département), pour les 3 années. La clé prévue pour `fait_mdf_jour`, (`code_departement`, `date`), sera donc bien unique, à condition d'appliquer les règles 3 et 4.

## 6. Actualité

- Dernier bulletin : **5 octobre 2026** (14 h 50 UTC). Les fichiers 2024 et 2025 ne changent plus.
- Le fichier de l'année en cours est complété chaque jour pendant la saison. Hors saison, data.gouv.fr affiche « Fréquence de mise à jour non respectée » (fiche de la source) : c'est normal, il n'y a pas de bulletin.
- Pour le projet, les données sont à jour : la saison 2026 est complète. Le prochain fichier est attendu fin mai 2027, après le rendu.

## Règles de nettoyage pour la couche silver (`fait_mdf_jour`)

1. **Lire chaque fichier avec son propre séparateur**, repéré sur la ligne d'en-tête (`,` en 2024 et 2025, `;` en 2026), en texte, sans modifier le fichier brut.
2. **Renommer `dep_nom` en `nom_dep`** dans le fichier 2025.
3. **`code_departement` = `num_dep` sur 2 caractères** : ajouter le zéro devant `1` à `9` (2024 et 2025) ; garder `2A` et `2B` en majuscules. C'est le format de la clé `code_departement` du schéma.
4. **`date_bulletin` = `date` convertie de UTC en heure française** (`Europe/Paris`), dont on garde le jour.
5. **`date` (jour visé) = `date_bulletin` + 1 jour**, et **`niveau` = `niveau_j1`**, comme prévu dans le schéma (D008). `niveau_j2` n'est pas gardé.
6. **`niveau` en nombre entier**.
7. **Le nom du département n'est pas recopié dans le fait** : il est déjà dans `dim_departement`. On vérifie seulement que chaque `code_departement` existe dans `dim_departement`.

## Tests de qualité proposés

À écrire avec pytest sur la table `fait_mdf_jour`, une fois chargée :

| Test | Dimension | Attendu |
|---|---|---|
| Aucune valeur vide dans `code_departement`, `date`, `niveau` | Complétude, cellule | 0 |
| 96 départements pour chaque `date` | Complétude, ligne | 96 |
| Aucun jour manquant entre le premier et le dernier jour visé de chaque année | Complétude, période | 0 jour manquant |
| `niveau` entre 1 et 4 | Validité | 0 valeur hors domaine |
| `code_departement` sur 2 caractères et présent dans `dim_departement` | Validité, cohérence | 0 erreur |
| `date` = `date_bulletin` + 1 jour | Cohérence | 0 erreur |
| Couple (`code_departement`, `date`) unique | Unicité | 0 doublon |
| Nombre de lignes par année : 11 520, 11 520, 12 576 | Complétude | égalité avec les fichiers bruts |

## Limites

- **Saison seulement** (fin mai ou début juin à fin septembre ou début octobre) : pas de niveau officiel pour les feux de printemps.
- **3 saisons** (2024-2026), dont 2 seulement recouvrent les feux de la BDIFF.
- **Exactitude non vérifiable directement** : à croiser avec l'IFM (#118).
- **Correction à reporter dans la spec (partie 7) :** la spec indique « département écrit sans zéro (`1`) dans le fichier 2025 ». C'est le cas en **2024 et en 2025**, pas seulement en 2025.
