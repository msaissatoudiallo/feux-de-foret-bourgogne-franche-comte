# Profil qualité - BDIFF

- **Rédigé par :** Melvyn, le 2026-11-30
- **Ticket :** #42
- **Statut :** mesures calculées sur les exports bruts ; règles de nettoyage proposées, à valider par l'équipe Modélisation (couche silver).

## En bref

- **Les colonnes dont la couche silver a besoin sont fiables** : sur les 52 811 feux, aucune colonne obligatoire de `fait_feu` n'est vide, aucun format n'est illisible, aucune clé n'est en double.
- **Les faiblesses sont dans les colonnes qui expliquent les feux** : la cause (`Nature`) est vide pour 98 feux sur 118 en Côte-d'Or sur 2015-2025, et les surfaces sont estimées, et non mesurées, pour 83,5 % des feux de la région.
- **Trois points demandent une règle** : les feux d'outre-mer (D022), 75 groupes de doubles saisies possibles (aucun en Côte-d'Or), et les Pyrénées-Atlantiques absentes en 2010 et 2011 (sans effet sur 2015-2025).

## Source et méthode

- **Fichiers :** `data/raw/bdiff/bdiff_2006.zip` à `bdiff_2025.zip`, téléchargés le 2026-11-30 avec `src/charger_bdiff.py` (France entière, filtre « Type de feu : F »). Ils sont lus sans être modifiés (D005).
- **Script :** `src/qualite/profil_bdiff.py`. Tous les chiffres de ce document sortent de ce script (partie « Mesures »).
- **Territoires :** France métropolitaine (D022), Bourgogne-Franche-Comté (D007) et Côte-d'Or. **Période :** 2015-2025 (D021) ; 2006-2025 sert de comparaison.
- **Dimensions :** les six de la spec (partie 7) : complétude (cellule, ligne, période), exactitude, cohérence, validité, unicité, actualité.
- **Recoupements :** pour les 20 fichiers, le nombre de feux lus est égal au nombre annoncé par le portail. Les chiffres de la Côte-d'Or et de la région sur 2006-2025 (120 et 752 feux, détail par année, causes vides, surfaces) sont identiques à ceux de la fiche BDIFF, comptés sur des exports faits à la main.

## Ce que montrent les mesures

| Dimension | Constat | Conséquence |
|---|---|---|
| Complétude : cellule | Les colonnes de `fait_feu` n'ont aucun vide. `Nature` est vide pour 50,9 % des feux en métropole, 76,7 % en région et 83,1 % en Côte-d'Or (2015-2025). En Côte-d'Or, 6 colonnes sont vides à 100 % : maquis, type de peuplement, décès, bâtiments (2 colonnes), précision de la donnée. | La cause ne peut expliquer qu'une petite partie des feux (H5). |
| Complétude : ligne | Aucune ligne sans colonne obligatoire. En Côte-d'Or, 20 feux sur 118 ont aussi la cause et la précision des surfaces. | Tous les feux peuvent être chargés ; peu peuvent être expliqués. |
| Complétude : période | Très peu de feux avant 2015 en région et en Côte-d'Or. Le producteur signale les Pyrénées-Atlantiques (64) sans données en 2010 et 2011. La Côte-d'Or n'a aucun feu en 2024. | Confirme la période 2015-2025 de D021 ; le trou de 2010-2011 ne touche pas cette période. |
| Exactitude | Surfaces estimées : 83,5 % en région, 51,7 % en Côte-d'Or ; précision vide pour 54 % des feux de métropole. Heure à 00:00 pile : 40 feux en métropole, 3 en région, 0 en Côte-d'Or (2015-2025). Les plus grands feux (Landiras 2022, 12 552 ha) sont plausibles. | Les surfaces sont des ordres de grandeur, pas des mesures. |
| Cohérence | 0 écart entre l'année et la date, entre le code INSEE et le département, entre surface forêt et surface parcourue. Depuis 2023, les sous-surfaces redonnent exactement la surface parcourue. 87,3 % des feux viennent de l'ancien formulaire (2022 et avant). | Les surfaces détaillées ne se comparent pas avant et après 2023 (fiche BDIFF). |
| Validité | 0 date illisible, 0 code INSEE mal formé, 0 surface nulle. 1 378 feux d'outre-mer ont un département de 3 caractères. | L'outre-mer doit être écarté (D022). |
| Unicité | 0 doublon sur la clé année + numéro. 473 groupes de feux à la même commune et à la même minute (1 054 feux), dont 75 identiques sauf le numéro ; 2 feux en région, 0 en Côte-d'Or. | Doubles saisies possibles, à traiter par une règle (n° 9). |
| Actualité | 2006 à 2025, aucune année manquante. 2026 est en cours de saisie et n'est pas diffusée. | La dernière année disponible est 2025. |

## Données personnelles et conformité

- **Aucune donnée directement identifiante** : ni nom, ni adresse, ni coordonnées. La localisation s'arrête à la commune.
- **Colonnes sensibles :** `Nature` (cause du feu, par exemple « Malveillance ») et les colonnes de décès et de bâtiments détruits. `Nombre de décès` est renseigné pour 19 feux sur 601 en région et pour aucun en Côte-d'Or (2015-2025). Ces colonnes ne sont pas reprises dans `fait_feu`.
- **Règle proposée :** la cause n'est montrée qu'en nombre de feux par cause, jamais feu par feu avec la commune et la date, pour qu'un feu de « malveillance » dans une petite commune ne désigne personne.
- **Licence (D005) :** les fichiers bruts ne sont jamais modifiés, les transformations se font dans des tables dérivées, la source est citée, et `data/raw/` est exclu de Git.

## Règles de nettoyage proposées pour la couche silver (`fait_feu`)

| # | Règle | Pourquoi | Feux concernés |
|---|---|---|---|
| 1 | Écarter les départements de 3 caractères (outre-mer) | D022 | 1 378 |
| 2 | Construire `id_feu` = « AAAA-numéro » | Le numéro seul n'est pas unique ; le couple n'a aucun doublon | 0 doublon |
| 3 | Tirer `date_alerte` et `heure_alerte` de `Date de première alerte` (format `AAAA-MM-JJ HH:MM:SS`) | Format identique sur les 20 fichiers | 0 illisible |
| 4 | Garder l'heure 00:00:00, mais ne pas l'utiliser pour le créneau horaire (H7) | Heure peut-être non saisie (commentaire de `fait_feu`) | 40 en métropole sur 2015-2025 |
| 5 | Convertir les surfaces en entiers (m²) et vérifier `surface_parcourue_m2` > 0 | Contrainte de `fait_feu` | 0 |
| 6 | `ancien_formulaire` = vrai pour les feux de 2022 et avant | Définitions des surfaces changées en 2023 | 44 896 en métropole |
| 7 | `precision_surfaces` vide → NULL, sans valeur par défaut | Une valeur inventée ferait croire à une mesure | 15 930 en métropole sur 2015-2025, 0 en région |
| 8 | `nature` vide → NULL, sans imputation | Une cause devinée fausserait l'analyse des causes | 24 358 en métropole sur 2006-2025 |
| 9 | Doubles saisies possibles : ne pas les supprimer, les marquer (colonne à ajouter, à valider par l'équipe Modélisation) et calculer les indicateurs avec et sans | On ne sait pas si ce sont deux feux ou un seul ; la donnée brute ne se corrige pas (D005) | 75 groupes en métropole, 0 en Côte-d'Or |
| 10 | Passer chaque code INSEE au code actuel par `passage_commune` | Les communes fusionnent (D023) | À mesurer avec Admin Express (#119) |
| 11 | Ne pas reprendre maquis, type de peuplement, décès, bâtiments, précision de la donnée | Vides ou sensibles, et utilisées par aucun indicateur | - |

## Limites

- Les codes INSEE ne sont pas encore comparés au référentiel des communes : il faut Admin Express (#119).
- Le fuseau horaire de la date d'alerte n'est pas vérifié (glossaire, « Jour de feu »).
- Les plus grands feux sont plausibles, mais leurs surfaces n'ont pas été vérifiées dans une autre source.
- Les doubles saisies possibles restent une hypothèse : seul le producteur peut dire s'il s'agit d'un ou de deux feux.

## Reproduire

Environnement activé, depuis la racine du dépôt :

```
python src/charger_bdiff.py                                              # télécharge les 20 années (une fois)
python src/qualite/profil_bdiff.py                                       # recalcule toutes les mesures
```

## Mesures

Sortie de `python src/qualite/profil_bdiff.py`, reprise telle quelle.

### Volume

| Territoire | Feux 2015-2025 | Feux 2006-2025 |
|---|---|---|
| France métropolitaine | 29479 | 51433 |
| Bourgogne-Franche-Comté | 601 | 752 |
| Côte-d'Or | 118 | 120 |

Fichiers bruts : 52811 feux, dont 1378 en outre-mer (971 : 1, 972 : 84, 974 : 1097, 976 : 196), écartés en silver (D022).

Contrôle de lecture : pour les 20 fichiers, le nombre de feux lus est égal au nombre annoncé par le portail.

### Complétude : cellule

| Colonne (cellules vides, 2015-2025) | France métropolitaine | Bourgogne-Franche-Comté | Côte-d'Or |
|---|---|---|---|
| `Année` | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Numéro` | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Département` | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Code INSEE` | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Nom de la commune` | 28 (0,1 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Date de première alerte` | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Surface parcourue (m2)` | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Surface forêt (m2)` | 3977 (13,5 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Surface maquis garrigues (m2)` | 15980 (54,2 %) | 601 (100,0 %) | 118 (100,0 %) |
| `Autres surfaces naturelles hors forêt (m2)` | 9954 (33,8 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Surfaces agricoles (m2)` | 22939 (77,8 %) | 508 (84,5 %) | 109 (92,4 %) |
| `Autres surfaces (m2)` | 22955 (77,9 %) | 508 (84,5 %) | 109 (92,4 %) |
| `Surface autres terres boisées (m2)` | 20381 (69,1 %) | 93 (15,5 %) | 9 (7,6 %) |
| `Surfaces non boisées naturelles (m2)` | 22901 (77,7 %) | 93 (15,5 %) | 9 (7,6 %) |
| `Surfaces non boisées artificialisées (m2)` | 23099 (78,4 %) | 93 (15,5 %) | 9 (7,6 %) |
| `Surfaces non boisées (m2)` | 15529 (52,7 %) | 93 (15,5 %) | 9 (7,6 %) |
| `Précision des surfaces` | 15930 (54,0 %) | 0 (0,0 %) | 0 (0,0 %) |
| `Type de peuplement` | 18666 (63,3 %) | 601 (100,0 %) | 118 (100,0 %) |
| `Nature` | 15014 (50,9 %) | 461 (76,7 %) | 98 (83,1 %) |
| `Décès ou bâtiments touchés` | 22141 (75,1 %) | 508 (84,5 %) | 109 (92,4 %) |
| `Nombre de décès` | 28275 (95,9 %) | 582 (96,8 %) | 118 (100,0 %) |
| `Nombre de bâtiments totalement détruits` | 28274 (95,9 %) | 582 (96,8 %) | 118 (100,0 %) |
| `Nombre de bâtiments partiellement détruits` | 28276 (95,9 %) | 582 (96,8 %) | 118 (100,0 %) |
| `Précision de la donnée` | 28593 (97,0 %) | 597 (99,3 %) | 118 (100,0 %) |

### Complétude : ligne

| Territoire (2015-2025) | Feux | Lignes avec une colonne obligatoire vide | Lignes complètes, nature et précision comprises |
|---|---|---|---|
| France métropolitaine | 29479 | 0 (0,0 %) | 5251 (17,8 %) |
| Bourgogne-Franche-Comté | 601 | 0 (0,0 %) | 140 (23,3 %) |
| Côte-d'Or | 118 | 0 (0,0 %) | 20 (16,9 %) |

### Complétude : période

Notes du producteur dans les fichiers : 2010, département 64 : « Données perdues suite à un incident technique » ; 2011, département 64 : « Aucune donnée disponible ».

| Année | France métropolitaine | Bourgogne-Franche-Comté | Côte-d'Or |
|---|---|---|---|
| 2006 | 3231 | 5 | 0 |
| 2007 | 2690 | 6 | 0 |
| 2008 | 1801 | 1 | 0 |
| 2009 | 3012 | 9 | 0 |
| 2010 | 2443 | 8 | 0 |
| 2011 | 2774 | 67 | 0 |
| 2012 | 2763 | 37 | 1 |
| 2013 | 1510 | 5 | 0 |
| 2014 | 1730 | 13 | 1 |
| 2015 | 2898 | 51 | 8 |
| 2016 | 2775 | 11 | 0 |
| 2017 | 3216 | 20 | 2 |
| 2018 | 1634 | 7 | 3 |
| 2019 | 2949 | 71 | 15 |
| 2020 | 2760 | 170 | 42 |
| 2021 | 2332 | 24 | 7 |
| 2022 | 4378 | 154 | 32 |
| 2023 | 2673 | 23 | 7 |
| 2024 | 1350 | 27 | 0 |
| 2025 | 2514 | 43 | 2 |

| Mois (2015-2025) | France métropolitaine | Bourgogne-Franche-Comté | Côte-d'Or |
|---|---|---|---|
| 1 | 813 | 7 | 0 |
| 2 | 1489 | 19 | 0 |
| 3 | 2449 | 48 | 12 |
| 4 | 2835 | 92 | 19 |
| 5 | 1493 | 31 | 2 |
| 6 | 2584 | 37 | 10 |
| 7 | 6268 | 163 | 31 |
| 8 | 6378 | 143 | 33 |
| 9 | 2847 | 50 | 9 |
| 10 | 1378 | 5 | 2 |
| 11 | 581 | 2 | 0 |
| 12 | 364 | 4 | 0 |

### Exactitude

| Territoire (2015-2025) | Surfaces estimées | Surfaces mesurées | Précision vide | Heure à 00:00 | Donnée signalée partielle ou non valide | Feux de moins de 1 ha |
|---|---|---|---|---|---|---|
| France métropolitaine | 10402 (35,3 %) | 3147 (10,7 %) | 15930 (54,0 %) | 40 (0,1 %) | 886 (3,0 %) | 22121 (75,0 %) |
| Bourgogne-Franche-Comté | 502 (83,5 %) | 99 (16,5 %) | 0 (0,0 %) | 3 (0,5 %) | 4 (0,7 %) | 385 (64,1 %) |
| Côte-d'Or | 61 (51,7 %) | 57 (48,3 %) | 0 (0,0 %) | 0 (0,0 %) | 0 (0,0 %) | 70 (59,3 %) |

| Plus grands feux (2006-2025) | Année | Commune | Surface (ha) |
|---|---|---|---|
| France métropolitaine | 2022 | Landiras (33) | 12 552,0 |
| France métropolitaine | 2025 | Ribaute (11) | 11 133,0 |
| France métropolitaine | 2021 | Gonfaron (83) | 6 832,0 |
| France métropolitaine | 2022 | Landiras (33) | 6 742,7 |
| France métropolitaine | 2022 | La Teste-de-Buch (33) | 5 709,0 |
| Bourgogne-Franche-Comté | 2022 | Vescles (39) | 700,0 |
| Bourgogne-Franche-Comté | 2022 | Montrevel (39) | 200,0 |
| Bourgogne-Franche-Comté | 2022 | Cornod (39) | 160,0 |
| Côte-d'Or | 2015 | Chenôve (21) | 106,2 |
| Côte-d'Or | 2022 | Selongey (21) | 50,0 |
| Côte-d'Or | 2020 | Velars-sur-Ouche (21) | 36,0 |

Feux de plus de 1 000 ha en France métropolitaine (2006-2025) : 31.

Heure à 00:00 : 134 feux en France entière (2006-2025, outre-mer compris), 56 en France métropolitaine (2006-2025), 40 en France métropolitaine (2015-2025).

### Cohérence

| Contrôle (France métropolitaine, 2006-2025) | Feux concernés |
|---|---|
| `Année` différente de l'année de la date d'alerte | 0 (0,0 %) |
| Code INSEE qui ne commence pas par le département | 0 (0,0 %) |
| Surface forêt plus grande que la surface parcourue | 0 (0,0 %) |
| Feux de 2023 et après : somme des 5 sous-surfaces différente de la surface parcourue | 0 (0,0 %) |
| Feux saisis dans l'ancien formulaire (2006-2022) | 44896 (87,3 %) |

### Validité

| Contrôle (France métropolitaine, 2006-2025) | Feux concernés |
|---|---|
| Date d'alerte au format AAAA-MM-JJ HH:MM:SS illisible | 0 (0,0 %) |
| Code INSEE qui n'a pas 5 caractères | 0 (0,0 %) |
| Code département de 3 caractères (outre-mer, D022) | 1378 (2,6 %) |
| Surface parcourue absente, non entière ou nulle (CHECK > 0) | 0 (0,0 %) |
| Précision des surfaces hors de « Estimées » et « Mesurées » (vide exclu) | 0 (0,0 %) |

Valeurs de `Nature` : (vide) 24358, Malveillance 8761, Involontaire (particulier) 7233, Involontaire (travaux) 4533, Accidentelle 3606, Naturelle 2942.

### Unicité

| Contrôle (France métropolitaine, 2006-2025) | Résultat |
|---|---|
| Clé `Année` + `Numéro` en double | 0 |
| Lignes entièrement identiques | 0 |
| Groupes de feux à la même commune et à la même minute | 473 groupes, 1054 feux |
| dont groupes identiques sauf le numéro (double saisie possible) | 75 |

Même commune et même minute, sur 2006-2025 : Bourgogne-Franche-Comté : 2 feux, Côte-d'Or : 0 feux.

### Actualité

Années présentes : 2006 à 2025 (20 fichiers), années manquantes : aucune. Dernière année publiée : 2025 (2541 feux, outre-mer compris). 2026 est en cours de saisie et n'est pas diffusée (fiche BDIFF).
