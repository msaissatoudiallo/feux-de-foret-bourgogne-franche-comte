# Profil qualité – Copernicus EWDS (Indice Forêt Météo)

- **Rédigé par :** Jane, le 2026-12-05
- **Ticket :** #118
- **Fichiers analysés :** les 42 fichiers NetCDF de `data/raw/copernicus/`, téléchargés tels quels par `src/charger_copernicus.py` (#114) :
  - `ifm_region_1996.nc` à `ifm_region_2026.nc` (31 fichiers, Bourgogne-Franche-Comté) ;
  - `ifm_france_2015.nc` à `ifm_france_2025.nc` (11 fichiers, France métropolitaine).
- **Sources de contrôle :** les contours des départements d'Admin Express (`departements_2026.geojson`) et la Météo des forêts 2024-2026 (`mdf_*.csv.gz`).
- **Pour refaire les mesures :** `python src/qualite/profil_copernicus.py` (environnement activé, depuis la racine du dépôt, environ 2 minutes). Tous les chiffres ci-dessous viennent de ce script.
- **Fiche de la source :** `docs/sources/fiche-copernicus-ewds-ifm.md`

L'IFM (variable `fwinx`) remplace le niveau de la Météo des forêts, qui n'existe que l'été et seulement depuis 2024 (D008). Dans l'entrepôt, il devient la table `fait_ifm_jour` (une maille pour un jour) et la dimension `dim_maille` (`docs/schema-entrepot.md`).

## Synthèse

| Dimension | Résultat | Verdict |
|---|---|---|
| Complétude, cellule | Aucune valeur vide sur la terre ; les 445 mailles toujours vides de la zone France sont en mer | ✅ Bonne |
| Complétude, ligne | Toutes les mailles chaque jour ; mais **3 départements (75, 92, 93) n'ont aucune maille** dont le centre est chez eux | ⚠️ Limite à écrire |
| Complétude, période | **0 jour manquant** : région du 1er janvier 1996 au **31 août 2026**, France du 1er janvier 2015 au 31 décembre 2025 | ✅ Bonne, 2026 incomplète |
| Exactitude | L'IFM monte avec le niveau officiel ; l'été 2024 au niveau 1 en Côte-d'Or est confirmé par un IFM bas | ✅ Cohérente avec la Météo des forêts |
| Cohérence | Même grille tous les ans ; région et France donnent presque les mêmes valeurs (écart ≤ 0,002) sur leurs mailles communes | ⚠️ Ne garder qu'une des deux zones par maille |
| Validité | Aucune valeur négative ; maximum 81,5 (région) et 115,4 (France) ; dates à 00:00 UTC | ✅ Bonne |
| Unicité | 0 doublon de date, 0 doublon de maille dans chaque zone ; **doublons si on empile les deux zones** sur 2015-2025 | ⚠️ À traiter en silver |
| Actualité | Dernier jour publié : 31 août 2026 ; mises à jour arrêtées par Copernicus depuis le 16 novembre 2026 | ✅ Suffisante (indicateurs jusqu'à 2025) |

**Conclusion :** les fichiers sont complets et propres. Les points à régler viennent de la **forme des données** (une grille et non des départements, deux zones qui se recouvrent), pas d'erreurs dans les valeurs. Ils se règlent au chargement en silver (partie « Règles de nettoyage ») et dans les limites du projet.

## 1. Complétude

### Cellule

| Zone | Mailles par jour | Mailles toujours vides | Mailles vides certains jours seulement |
|---|---|---|---|
| Région (31 fichiers) | 209 (11 latitudes × 19 longitudes) | 0 | 0 |
| France (11 fichiers) | 2 501 (41 × 61) | 445 | 0 |

Les 445 mailles vides de la zone France sont **vides tous les jours** : ce sont des mailles en mer (l'IFM n'est calculé que sur terre). **Aucune maille dont le centre est en France n'est vide.** Il n'y a donc aucun trou à combler dans les valeurs.

### Ligne : les mailles de chaque département

On rattache chaque maille au département qui contient son **centre**, comme prévu pour `dim_maille`.

| Zone France (2 501 mailles) | Nombre |
|---|---|
| Centre dans un département français | **1 038** |
| Centre hors de France (pays voisins), jamais vide | 1 018 |
| Toujours vides (mer) | 445 |

- **93 départements sur 96 ont au moins une maille.** La médiane est de 12 mailles par département, le maximum de 19.
- **Paris (75), les Hauts-de-Seine (92) et la Seine-Saint-Denis (93) n'en ont aucune :** ils sont plus petits qu'une maille (environ 19 × 28 km). Sur 2024-2025, 720 lignes de la Météo des forêts (3 départements × 240 jours) n'ont donc pas d'IFM à comparer.
- **Le Territoire de Belfort (90) et le Val-de-Marne (94) n'ont qu'une maille**, le Val-d'Oise (95) deux, l'Essonne (91) quatre : leur IFM de département repose sur très peu de points.
- **La Côte-d'Or a 16 mailles.** La fiche de la source parlait d'environ 20 mailles : c'était une estimation, pas un comptage selon la règle du centre.

Zone région (209 mailles) : 90 ont leur centre dans un département de Bourgogne-Franche-Comté, 100 dans un département voisin et 19 hors de France (Suisse). Les 90 mailles de la région sont aussi dans la zone France.

### Période

| Zone | Premier jour | Dernier jour | Jours | Jours manquants | Doublons de date |
|---|---|---|---|---|---|
| Région | 1er janvier 1996 | **31 août 2026** | 11 201 | 0 | 0 |
| France | 1er janvier 2015 | 31 décembre 2025 | 4 018 | 0 | 0 |

Chaque fichier contient bien tous les jours de son année (365, ou 366 en 1996, 2000, 2004, 2008, 2012, 2016, 2020 et 2024), **toute l'année, hiver compris**. C'est ce qui manquait à la Météo des forêts (saison seulement).

**2026 s'arrête au 31 août :** la réanalyse consolidée a quelques mois de retard, et le script ne demande que les mois complets. Or la Météo des forêts 2026 va jusqu'au 6 octobre. Le contrôle de 2026 ne peut donc se faire que **du 29 mai au 31 août** (95 jours ; 36 jours de la Météo des forêts restent sans IFM). C'est sans effet sur les indicateurs : 2026 ne sert qu'au contrôle (D025).

## 2. Exactitude

Il n'existe pas de « vraie valeur » de l'IFM à laquelle comparer. Le contrôle prévu par D008 est de le **comparer au niveau officiel de la Météo des forêts** sur 2024-2026. On calcule, pour chaque département et chaque jour, l'IFM moyen et l'IFM maximal de ses mailles, et on le met en face de `niveau_j1` du bulletin de la veille (règles du profil Météo des forêts, #43).

**a. L'IFM monte avec le niveau officiel** (2024-2025, France, 22 320 couples département × jour) :

| Niveau officiel | Couples | IFM moyen du département : moyenne | médiane | min | max | IFM maximal : médiane |
|---|---|---|---|---|---|---|
| 1 (faible) | 18 129 | 6,6 | 4,9 | 0,0 | 35,1 | 7,8 |
| 2 (modéré) | 3 468 | 23,8 | 23,9 | 0,6 | 51,4 | 32,5 |
| 3 (élevé) | 693 | 36,6 | 37,4 | 3,9 | 70,0 | 48,5 |
| 4 (très élevé) | 30 | 61,3 | 59,1 | 26,5 | 83,6 | 81,4 |

La médiane de l'IFM augmente nettement à chaque niveau. La corrélation de rang (Spearman) entre le niveau et l'IFM est de **0,61** (IFM moyen) et **0,63** (IFM maximal). Elle n'est pas parfaite : les classes se chevauchent (un département au niveau 1 peut avoir un IFM de 35). Le niveau officiel n'est pas une simple traduction de l'IFM, c'est la limite déjà écrite dans D008.

**b. Les seuils d'IFM du projet séparent bien les niveaux** (part des couples dont l'IFM moyen dépasse le seuil) :

| Seuil | Niveau 1 | Niveau 2 | Niveau 3 | Niveau 4 |
|---|---|---|---|---|
| IFM ≥ 11,2 | 22 % | 93 % | 98 % | 100 % |
| IFM ≥ 21,3 | 3 % | 62 % | 93 % | 100 % |
| IFM ≥ 30 | 0 % | 23 % | 80 % | 97 % |

Au seuil de 21,3, seulement 3 % des jours au niveau 1 sont au-dessus, contre 93 % des jours au niveau 3. Ces chiffres peuvent appuyer le choix du seuil (D008).

**c. La date de l'IFM est bien le jour visé.** En décalant l'IFM d'un jour, l'accord avec la Météo des forêts baisse (corrélation 0,54 avec l'IFM de la veille, 0,61 le jour même, 0,58 avec celui du lendemain). La date du fichier correspond donc au jour du niveau officiel, sans décalage.

**d. Le point à vérifier du profil Météo des forêts est confirmé.** En 2024, la Côte-d'Or est au niveau 1 pendant les 120 jours de la saison. L'IFM le confirme : il reste bas tout l'été.

| Année | Niveau officiel | Jours | IFM moyen de la Côte-d'Or : moyenne | min | max |
|---|---|---|---|---|---|
| 2024 | 1 | 120 | 4,8 | 0,0 | 24,1 |
| 2025 | 1 | 106 | 7,3 | 0,0 | 26,3 |
| 2025 | 2 | 14 | 27,9 | 21,9 | 31,3 |
| 2026 (jusqu'au 31/08) | 1 | 40 | 11,3 | 1,2 | 34,3 |
| 2026 (jusqu'au 31/08) | 2 | 39 | 28,8 | 15,0 | 46,0 |
| 2026 (jusqu'au 31/08) | 3 | 16 | 43,4 | 26,2 | 53,5 |

L'exemple de la fiche de la source se retrouve aussi : le **30 juillet 2025**, jour d'un feu en Côte-d'Or au niveau 1, l'IFM des 16 mailles de Côte-d'Or est en moyenne de 4,2 (7,2 au plus).

## 3. Cohérence

**Ce qui est cohérent :**
- la **même grille** (mêmes latitudes et longitudes, pas de 0,25°) dans les 31 fichiers région, et la même dans les 11 fichiers France ;
- les mailles de la zone région tombent exactement sur des mailles de la zone France (mêmes centres) ;
- la même variable et la même unité (« Numeric », indice sans unité) dans tous les fichiers, tous demandés en réanalyse consolidée par le même script.

**Ce qui diffère :** sur 2015-2025, les deux zones se recouvrent (209 mailles × 4 018 jours). Elles devraient donner les mêmes valeurs, mais environ **90 % des valeurs diffèrent légèrement**, d'au plus **0,0016**. C'est très probablement un écart d'arrondi du format GRIB d'origine (chaque fichier est compressé avec sa propre précision). Il est sans effet sur les indicateurs (les seuils sont à 0,1 près). Mais si l'on empile les deux zones, une même maille aura **deux valeurs différentes le même jour** (règle 5).

| Année | Valeurs comparées | Valeurs différentes | Écart maximal |
|---|---|---|---|
| 2015 | 76 285 | 69 731 (91 %) | 0,0014 |
| 2020 | 76 494 | 68 757 (90 %) | 0,0015 |
| 2022 | 76 285 | 71 282 (93 %) | 0,0016 |
| 2025 | 76 285 | 68 575 (90 %) | 0,0014 |

(les 11 années sont dans la sortie du script)

## 4. Validité

- **Valeurs :** aucune valeur négative. L'IFM n'a pas de maximum théorique ; les plus hautes valeurs sont **81,5** dans la région (2026) et **115,4** dans la zone France (2019). Aucune valeur n'est isolée : chaque année a son maximum entre 38 et 82 dans la région, entre 102 et 116 dans la zone France.
- **Valeurs quasi nulles :** le minimum est de 0,0000000017, et 12,8 % des valeurs de la région sont sous 0,01. Ce sont très probablement des IFM nuls écrits avec l'arrondi du format : ils ne gênent aucun seuil.
- **Répartition (région, 1996-2026, 2,3 millions de valeurs) :** médiane 0,63 ; 75 % des valeurs sous 4,9 ; 90 % sous 13,0 ; 99 % sous 32,9. L'IFM est bas la plus grande partie de l'année et ne monte qu'en période sèche.
- **Dates :** toutes à **00:00 UTC** (attribut « initial time of forecast »). Le jour est déjà le bon jour (partie 2c) : il n'y a **pas de conversion d'heure** à faire, contrairement à la Météo des forêts.
- **Coordonnées :** latitudes de 46,0 à 48,5 et longitudes de 2,75 à 7,25 (région) ; latitudes de 41,25 à 51,25 et longitudes de -5,25 à 9,75 (France, Corse comprise). Ce sont les **centres** des mailles.

## 5. Unicité

- Aucun doublon de date dans un fichier, ni entre les fichiers d'une même zone.
- Aucun doublon de maille : chaque couple (latitude, longitude) n'apparaît qu'une fois par jour dans chaque zone.
- **Mais** les zones région et France se recouvrent sur 2015-2025 : empilées, elles feraient 209 × 4 018 = **839 762 doublons** du couple (maille, jour), avec des valeurs légèrement différentes (partie 3). La clé de `fait_ifm_jour`, (`id_maille`, `date`), ne sera unique qu'avec la règle 5.

## 6. Actualité

- **Dernier jour publié :** 31 août 2026 (zone région). La zone France s'arrête au 31 décembre 2025, comme demandé (D021).
- Copernicus a **arrêté les mises à jour du jeu depuis le 16 novembre 2026**, jusqu'à nouvel ordre (fiche de la source). Septembre à novembre 2026 ne seront peut-être jamais publiés en réanalyse consolidée.
- Pour le projet, c'est **suffisant** : les indicateurs s'arrêtent à 2025 (D021, D025). 2026 ne sert qu'au contrôle avec la Météo des forêts.
- Fichiers téléchargés du 28 novembre au 5 décembre 2026 ; 25,8 Mo au total.

## Règles de nettoyage pour la couche silver (`dim_maille`, `fait_ifm_jour`)

1. **Ouvrir chaque fichier depuis la mémoire** avec `ouvrir_netcdf` de `src/charger_copernicus.py` : sous Windows, la bibliothèque netCDF4 ne trouve pas un fichier dont le chemin contient un accent.
2. **`date` = le jour de `valid_time`**, tel quel, **sans conversion d'heure ni décalage** (partie 2c).
3. **`id_maille` = latitude et longitude du centre**, écrites avec 2 décimales (`47.25_4.75`), pour qu'une même maille ait toujours le même identifiant d'un fichier à l'autre.
4. **Ne pas charger les 445 mailles en mer**, toujours vides.
5. **Une seule zone par maille, pour éviter les doublons :** les 209 mailles de la zone région viennent **toujours des fichiers région** (1996-2026) ; les fichiers France ne servent **que pour les autres mailles** (2015-2025). Ainsi, la série des 30 étés de la région (indicateur 2) vient d'une seule source, du début à la fin.
6. **`dim_maille.code_departement` = le département qui contient le centre**, d'après les contours d'Admin Express (jointure « point dans polygone »). Vide si le centre est hors de France.
7. **`fwinx` gardé tel quel**, en nombre décimal, sans arrondi. La classe de danger n'est pas stockée en silver : elle dépend du seuil, elle est calculée en gold (D024).
8. **2026 incomplète** (jusqu'au 31 août) : la charger, mais elle ne sert qu'au contrôle avec la Météo des forêts.

**Point à trancher avec l'équipe Modélisation :** garder ou non les mailles **hors de France** (1 018 dans la zone France, 19 dans la zone région). Le schéma prévoit de les garder avec un département vide. Aucun indicateur ne les utilise, et les écarter fait passer `fait_ifm_jour` d'environ **9,8 à 5,5 millions de lignes**. Ma proposition : ne garder que les mailles dont le centre est en France.

| Mailles gardées | Calcul | Lignes de `fait_ifm_jour` |
|---|---|---|
| Seulement les mailles françaises | 190 × 11 201 jours (région) + 848 × 4 018 jours (reste de la France) | 5 535 454 |
| Toutes les mailles jamais vides | 209 × 11 201 + 1 847 × 4 018 | 9 762 255 |

## Tests de qualité proposés

À écrire avec pytest sur `dim_maille` et `fait_ifm_jour`, une fois chargées :

| Test | Dimension | Attendu |
|---|---|---|
| Aucune valeur vide dans `id_maille`, `date`, `fwinx` | Complétude, cellule | 0 |
| Chaque maille de la zone région a tous les jours du 01/01/1996 au 31/08/2026 | Complétude, période | 11 201 jours par maille |
| Chaque autre maille a tous les jours du 01/01/2015 au 31/12/2025 | Complétude, période | 4 018 jours par maille |
| `fwinx` ≥ 0 | Validité | 0 valeur négative |
| Couple (`id_maille`, `date`) unique | Unicité | 0 doublon |
| Chaque `id_maille` du fait existe dans `dim_maille` | Cohérence | 0 erreur |
| Chaque `code_departement` non vide de `dim_maille` existe dans `dim_departement` | Cohérence | 0 erreur |
| Nombre de mailles en Côte-d'Or | Complétude, ligne | 16 |
| Nombre de départements avec au moins une maille | Complétude, ligne | 93 (tous sauf 75, 92, 93) |
| Nombre de lignes de `fait_ifm_jour` | Complétude | 5 535 454 (ou 9 762 255 selon le choix ci-dessus) |

## Limites

- **Une maille compte pour le département de son centre**, même si elle déborde sur un voisin (limite déjà écrite dans le schéma).
- **Paris, les Hauts-de-Seine et la Seine-Saint-Denis n'ont pas d'IFM** avec cette règle. Ce sont des départements très urbains, utilisés seulement dans la moyenne de la France (indicateur 3) et le contrôle avec la Météo des forêts : on les écarte de ces calculs, et on le signale. Le Territoire de Belfort et le Val-de-Marne n'ont qu'une maille.
- **L'IFM n'est pas le niveau officiel** (D008) : l'accord avec la Météo des forêts est net mais pas parfait (corrélation de 0,61).
- **2026 s'arrête au 31 août**, et Copernicus a suspendu ses mises à jour.
- **Mailles d'environ 19 × 28 km :** l'IFM décrit la météo d'une zone, pas d'un massif forestier précis.

## Mesures

Sortie de `python src/qualite/profil_copernicus.py`, reprise telle quelle.

Contours : departements_2026.geojson

### Fichiers : complétude, validité, unicité

| Fichier | Jours | Premier jour | Dernier jour | Jours manquants | Doublons de date | Heures (UTC) | Mailles | Mailles toujours vides | Mailles vides certains jours | IFM < 0 | IFM min | IFM max | Même grille |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ifm_region_1996.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 55.2 | oui |
| ifm_region_1997.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 49.8 | oui |
| ifm_region_1998.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 63.0 | oui |
| ifm_region_1999.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 44.3 | oui |
| ifm_region_2000.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 49.3 | oui |
| ifm_region_2001.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 41.3 | oui |
| ifm_region_2002.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 43.3 | oui |
| ifm_region_2003.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 78.2 | oui |
| ifm_region_2004.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 52.1 | oui |
| ifm_region_2005.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 54.2 | oui |
| ifm_region_2006.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 52.0 | oui |
| ifm_region_2007.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 37.9 | oui |
| ifm_region_2008.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 41.5 | oui |
| ifm_region_2009.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 61.6 | oui |
| ifm_region_2010.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 79.4 | oui |
| ifm_region_2011.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 60.9 | oui |
| ifm_region_2012.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 56.1 | oui |
| ifm_region_2013.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 63.0 | oui |
| ifm_region_2014.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 58.9 | oui |
| ifm_region_2015.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 67.9 | oui |
| ifm_region_2016.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 51.5 | oui |
| ifm_region_2017.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 62.8 | oui |
| ifm_region_2018.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 53.6 | oui |
| ifm_region_2019.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 65.0 | oui |
| ifm_region_2020.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 61.6 | oui |
| ifm_region_2021.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 38.9 | oui |
| ifm_region_2022.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 78.9 | oui |
| ifm_region_2023.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 69.0 | oui |
| ifm_region_2024.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 61.3 | oui |
| ifm_region_2025.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 53.3 | oui |
| ifm_region_2026.nc | 243 | 01/01 | 31/08 | 0 | 0 | 00:00 | 209 | 0 | 0 | 0 | 1.7e-09 | 81.5 | oui |

Zone region : du 01/01/1996 au 31/08/2026, 11201 jours, 0 jour(s) manquant(s), 0 doublon(s) ; grille de 11 latitudes (48.5 à 46.0) × 19 longitudes (2.75 à 7.25), pas de 0.25°.
| ifm_france_2015.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 115.0 | oui |
| ifm_france_2016.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 113.7 | oui |
| ifm_france_2017.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 105.0 | oui |
| ifm_france_2018.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 102.5 | oui |
| ifm_france_2019.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 115.4 | oui |
| ifm_france_2020.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 111.0 | oui |
| ifm_france_2021.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 104.7 | oui |
| ifm_france_2022.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 109.7 | oui |
| ifm_france_2023.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 107.7 | oui |
| ifm_france_2024.nc | 366 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 104.2 | oui |
| ifm_france_2025.nc | 365 | 01/01 | 31/12 | 0 | 0 | 00:00 | 2501 | 445 | 0 | 0 | 1.7e-09 | 110.6 | oui |

Zone france : du 01/01/2015 au 31/12/2025, 4018 jours, 0 jour(s) manquant(s), 0 doublon(s) ; grille de 41 latitudes (51.25 à 41.25) × 61 longitudes (-5.25 à 9.75), pas de 0.25°.

### Validité : répartition des valeurs (zone région, 1996-2026)

2341009 valeurs ; minimum 1.7e-09 ; maximum 81.5
centiles 1, 25, 50, 75, 90, 99 : 0.00 ; 0.10 ; 0.63 ; 4.91 ; 13.01 ; 32.87
valeurs < 0,01 : 12.8% ; valeurs < 0,1 : 24.8%

### Cohérence : zone région et zone France sur 2015-2025 (mailles communes)

| Année | Valeurs comparées | Valeurs différentes | Écart maximal |
|---|---|---|---|
| 2015 | 76285 | 69731 (91%) | 0.0014 |
| 2016 | 76494 | 67080 (88%) | 0.0014 |
| 2017 | 76285 | 68781 (90%) | 0.0014 |
| 2018 | 76285 | 66672 (87%) | 0.0014 |
| 2019 | 76285 | 68825 (90%) | 0.0014 |
| 2020 | 76494 | 68757 (90%) | 0.0015 |
| 2021 | 76285 | 66887 (88%) | 0.0012 |
| 2022 | 76285 | 71282 (93%) | 0.0016 |
| 2023 | 76285 | 69636 (91%) | 0.0014 |
| 2024 | 76494 | 70451 (92%) | 0.0014 |
| 2025 | 76285 | 68575 (90%) | 0.0014 |

### Rattachement des mailles aux départements (centre de la maille)

Zone France : 2501 mailles ; centre dans un département : 1038 (dont toujours vides : 0) ; centre hors de France et jamais vide : 1018 ; toujours vides (mer) : 445
Départements sans aucune maille : 3 : 92 Hauts-de-Seine, 93 Seine-Saint-Denis, 75 Paris
Mailles par département : minimum 1, médiane 12, maximum 19
Départements avec moins de 5 mailles : 90 (1), 94 (1), 95 (2), 91 (4)
Côte-d'Or : 16 mailles
Zone région : 209 mailles ; centre dans un département de Bourgogne-Franche-Comté : 90 ; dans un autre département : 100 ; hors de France : 19
Mailles de Bourgogne-Franche-Comté dans la zone France : 90, toutes aussi dans la zone région : 90

### Exactitude : IFM du département selon le niveau de la Météo des forêts

2024-2025, France : 22320 couples (département, jour) comparés ; lignes de la Météo des forêts 2024-2025 sans IFM : 720 (départements : 75, 92, 93)

| Niveau | Couples | IFM moyen du département : moyenne | médiane | min | max | IFM maximal : médiane |
|---|---|---|---|---|---|---|
| 1 | 18129 | 6.6 | 4.9 | 0.0 | 35.1 | 7.8 |
| 2 | 3468 | 23.8 | 23.9 | 0.6 | 51.4 | 32.5 |
| 3 | 693 | 36.6 | 37.4 | 3.9 | 70.0 | 48.5 |
| 4 | 30 | 61.3 | 59.1 | 26.5 | 83.6 | 81.4 |

corrélation de rang (Spearman) entre le niveau et l'IFM moyen : 0.61

corrélation de rang (Spearman) entre le niveau et l'IFM maximal : 0.63

### Exactitude : part de chaque niveau au-dessus des seuils d'IFM (2024-2025, IFM moyen)

| Seuil | Niveau 1 | Niveau 2 | Niveau 3 | Niveau 4 |
|---|---|---|---|---|
| IFM ≥ 11.2 | 22% | 93% | 98% | 100% |
| IFM ≥ 21.3 | 3% | 62% | 93% | 100% |
| IFM ≥ 30.0 | 0% | 23% | 80% | 97% |

### Exactitude : la date de l'IFM est-elle bien le jour visé ? (décalage d'un jour)

IFM du jour -1 : corrélation de rang 0.540
IFM du jour +0 : corrélation de rang 0.613
IFM du jour +1 : corrélation de rang 0.575

### Exactitude : Côte-d'Or, par année et par niveau

| Année | Niveau | Jours | IFM moyen : moyenne | min | max |
|---|---|---|---|---|---|
| 2024 | 1 | 120 | 4.8 | 0.0 | 24.1 |
| 2025 | 1 | 106 | 7.3 | 0.0 | 26.3 |
| 2025 | 2 | 14 | 27.9 | 21.9 | 31.3 |
| 2026 | 1 | 40 | 11.3 | 1.2 | 34.3 |
| 2026 | 2 | 39 | 28.8 | 15.0 | 46.0 |
| 2026 | 3 | 16 | 43.4 | 26.2 | 53.5 |

30/07/2025 (exemple de la fiche de la source) : niveau 1, IFM moyen 4.2, IFM maximal 7.2
2026 : Météo des forêts jusqu'au 06/10/2026, IFM jusqu'au 31/08/2026 ; jours de la Météo des forêts 2026 sans IFM (départements de la zone région) : 864 lignes

### Volume prévisible de fait_ifm_jour

mailles de la zone région (209) × 11201 jours = 2341009 lignes
mailles dont le centre est en France : zone France 1038, dont zone région 190
si on ne garde que les mailles françaises : 190 × 11201 (région, 1996-2026) + 848 × 4018 (reste de la France, 2015-2025) = 5535454 lignes
si on garde toutes les mailles jamais vides : 209 × 11201 (région) + 1847 × 4018 (reste de la zone France) = 9762255 lignes

### Actualité

zone region : dernier jour 31/08/2026
zone france : dernier jour 31/12/2025
origine du fichier (attribut history) : 2026-12-05T03:13 GRIB to CDM+CF via cfgrib-0.9.15.1/ecCodes-…
sens de la date (attribut long_name de valid_time) : initial time of forecast
taille des fichiers : 25.8 Mo
