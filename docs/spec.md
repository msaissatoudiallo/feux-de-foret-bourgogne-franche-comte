# Spécification du projet – V1

**Projet :** Feux de forêt – Bourgogne-Franche-Comté (Hetic 2026/2027, UE01 – Modélisation et pipeline de données)
**Commanditaire :** direction du SDIS 21 (Côte-d'Or)
**Version :** V1 – 2026-11-20
**Rédaction :** Aissatou Diallo (cheffe de projet), avec Audrey, Jane et Melvyn

Ce document décrit le projet de bout en bout : la demande, le raisonnement, les données, l'architecture, la qualité et l'organisation. Il doit permettre à quelqu'un de refaire le projet sans poser de questions. Il ne recopie pas les autres documents : il les résume et y renvoie. Il est mis à jour à chaque milestone ; tout changement passe par un ticket, une pull request et, si besoin, une décision du journal.

| Document | Contenu |
|---|---|
| `docs/analyse/commande-*.md` | Les quatre analyses individuelles de la commande (questions, termes inconnus, besoins, données idéales, confrontation aux sources) |
| `docs/sources/fiche-*.md` | Une fiche d'identité par source |
| `docs/sources/inventaire.md` | La liste des sources explorées et leur bilan |
| `docs/sources/matrice.md` | La matrice questions × sources |
| `docs/journal-decisions.md` | Toutes les décisions du groupe (D001, D002…) |
| `docs/glossaire.md` | Le sens précis des termes du projet |
| `kpi/indicateurs/fiche-kpi-*.md` | Une fiche indicateur par KPI (calcul, paramètres, source précise, biais, décision éclairée) |

## 1. Contexte et commande

La direction du SDIS 21 prépare l'été 2027, où elle attend autant de feux de forêt que l'été 2026, voire davantage. Elle demande de l'aide pour arbitrer **deux décisions** :

1. **Où concentrer les moyens**, humains et financiers, pour lutter contre les départs de feu.
2. **À partir de quel niveau de la Météo des forêts** déclencher le dispositif renforcé (patrouilles, guet).

**Le problème signalé :** le seuil actuel ne convient pas. L'indice annonce souvent un danger élevé alors qu'aucun feu ne se déclare, et des feux partent des jours où l'indice est au plus bas. Le budget ne permet pas de renforcer partout, tout l'été.

**L'emprise :** la Côte-d'Or, comparée aux autres départements de Bourgogne-Franche-Comté et au reste du territoire national.

**L'échéance :** réponse attendue le **11 décembre 2026**.

## 2. La démarche

Le projet suit une démarche descendante, de la décision à la donnée :

```
Commande → Questions → Données idéales → Sources réelles → Matrice → Décisions
        → Hypothèses → Objectifs SMART → KPI → Entrepôt de données (bronze, silver, gold) → Réponse à la direction
```

1. Chaque membre a analysé la commande et formulé quatre questions qui mènent à une décision, avec la donnée idéale pour y répondre (exercice 1).
2. Le groupe a exploré les sources et rédigé une fiche d'identité par source (exercice 2).
3. Les questions ont été confrontées aux sources, individuellement puis dans la matrice du groupe ; chaque manque a donné lieu à une décision (exercice 3, journal D006 à D014).
4. Les hypothèses sont traduites en objectifs SMART et en KPI (partie 3).
5. Les données retenues sont chargées et transformées dans un entrepôt en trois couches (partie 6).

## 3. Hypothèses, objectifs SMART, données et KPI

Chaque hypothèse est testée par une ou plusieurs questions du groupe (partie 4). Un objectif SMART est **S**pécifique, **M**esurable, **A**tteignable, **R**éaliste et **T**emporellement défini.

Chaque hypothèse répond à l'une des deux parties de la problématique, écrite dans le diagnostic du dossier KPI ([`kpi/diagnostic.md`](../kpi/diagnostic.md), D032) : **P1**, à partir de quel niveau d'indice déclencher le dispositif renforcé ; **P2**, sur quels secteurs et à quelles périodes concentrer les moyens.

| # | Hypothèse | Problématique | Questions | Données | KPI |
|---|---|---|---|---|---|
| H1 | Les feux se concentrent sur quelques communes boisées. | P2 | G1 | BDIFF, BD Forêt V2, Admin Express | Feux par 100 km² de forêt, par commune (communes avec au moins 1 km² de forêt), comparés à la moyenne de la Côte-d'Or (D021) |
| H2 | Plus l'indice est élevé, plus il y a de feux. | P1 | G4, G8 | BDIFF, Copernicus EWDS, Météo des forêts | Taux de jours avec au moins un feu, pour chaque classe de danger, en Côte-d'Or comparé à la région et à la France (H6 intégrée, D020) |
| H3 | L'indice déclenche souvent pour rien. | P1 | G4, G5 | BDIFF, Copernicus EWDS, Météo des forêts | Pour chaque seuil d'indice : part des jours de feu couverts (région) et jours de dispositif par saison (Côte-d'Or) (D021) |
| H4 | Une part importante des feux a lieu hors de la période où la Météo des forêts est publiée. | P2 | G2 | BDIFF | Part des feux hors juin-septembre |
| H5 | Les feux partent par temps chaud et sec, même quand l'indice est bas. | P1 | G7 | BDIFF, Données climatologiques, Copernicus EWDS | Part des feux partis par indice bas (IFM < 11,2), comparée à la part des jours à indice bas (D021) ; en complément, temps chaud et sec des jours de feu (Données climatologiques) |
| H6 | ~~La Côte-d'Or réagit à l'indice comme la région et la France.~~ Intégrée à H2 (D020). | P1 | G8 | BDIFF, Copernicus EWDS, Admin Express | ~~Taux de jours avec feu par classe de danger : Côte-d'Or, région, France~~ Voir H2 |
| H7 | Les feux partent surtout à des moments liés à l'activité humaine : le week-end, les jours fériés et certaines heures de la journée (hypothèse secondaire, D020). | P2 | G3 | BDIFF (date et heure de première alerte) ; jours fériés calculés par règle, sans source externe : 8 dates fixes (1er janvier, 1er mai, 8 mai, 14 juillet, 15 août, 1er novembre, 11 novembre, 25 décembre) et 3 dates liées à Pâques (lundi de Pâques, Ascension, lundi de Pentecôte) | Part des feux partis le week-end ou un jour férié ; part des feux dans le créneau horaire qui en concentre le plus |
| H8 | Les communes où un feu ferait le plus de dégâts, c'est-à-dire à la fois boisées et habitées, sont peu nombreuses. | P2 | G10 | Admin Express (`population`, `code_insee`, contours des communes) ; BD Forêt V2 (`TFV_G11` : forêts fermées et ouvertes, sans les landes ni les formations herbacées ; libellés exacts à relever dans le fichier) ; BDIFF (code INSEE de la commune de chaque feu, relié aux 698 communes actuelles par une table de passage des communes fusionnées) | Part des communes à fort enjeu (à la fois très boisées et habitées) ; part des feux survenus dans ces communes |
| H9 | Le nombre de jours de danger élevé par été augmente en Côte-d'Or. | P1 | G11 | Copernicus EWDS (`fwinx`, `valid_time`, `latitude`, `longitude`) ; Admin Express (contour de la Côte-d'Or, `code_insee_du_departement` = 21) ; Météo des forêts (`niveau_j1`, pour le contrôle sur 2024-2026) | Pente : nombre de jours de danger élevé gagnés ou perdus par été ; nombre moyen de jours de danger élevé des 5 derniers étés |

### Objectifs SMART définis

| Hypothèse | Objectif SMART | KPI et seuil de validation |
|---|---|---|
| H4 | D'ici le 06/12/2026, mesurer sur 2015-2025 (D021) la part des feux de Côte-d'Or survenus hors juin-septembre. Si elle dépasse 25 %, recommander d'étendre la surveillance au printemps. | Part des feux hors juin-septembre ; hypothèse confirmée si elle dépasse 25 % et si le test binomial unilatéral le confirme, seuil de 5 % (avec un peu plus de 100 feux, une part un peu au-dessus de 25 % peut venir du hasard ; voir la fiche de l'indicateur 1). Résultat dans l'export de la BDIFF : 35 feux sur 118, soit 29,7 %. |
| H2 et H3 | D'ici le 09/12/2026, déterminer pour la Bourgogne-Franche-Comté, sur 2015-2025 (D021), le seuil d'IFM qui couvre au moins 70 % des jours de feu tout en déclenchant le dispositif moins de 30 jours par an en Côte-d'Or (l'année entière, car des feux partent au printemps). | H2 confirmée si le taux de jours avec au moins un feu augmente avec la classe d'indice (test de tendance de Cochran-Armitage unilatéral, seuil de 5 %) ; un écart entre la Côte-d'Or et le reste de la région ou de la France n'est retenu que si les intervalles de confiance à 95 % des deux taux (méthode de Wilson) ne se recouvrent pas (fiche de l'indicateur 3). Pour H3 : taux de couverture des jours de feu ; nombre de jours de dispositif par an (le taux de fausses alertes n'est plus un indicateur principal, D021 ; fiche de l'indicateur 6). Le seuil est choisi sur 2015-2022, puis sa couverture est vérifiée sur 2023-2025, des années qui n'ont pas servi à le choisir (fiche de l'indicateur 6). Les valeurs de 70 % et 30 jours sont des propositions, à ajuster quand le coût du dispositif sera connu (D009). |
| H7 | D'ici le 06/12/2026, mesurer sur 2015-2025 (D021) la part des feux de Bourgogne-Franche-Comté (601 feux, D007) et de Côte-d'Or (118 feux) partis un samedi, un dimanche ou un jour férié, et la comparer à la part attendue si les feux étaient répartis au hasard sur la semaine (environ 30 %). Si elle est nettement plus élevée, recommander de renforcer la surveillance ces jours-là, en plus de l'indice. | Part des feux partis le week-end ou un jour férié ; hypothèse confirmée si elle est nettement supérieure à la part attendue (test binomial unilatéral, car on ne cherche qu'une part plus élevée, seuil de 5 %, convention usuelle en statistique) et si l'écart atteint au moins 1 feu par an de plus, en moyenne, que le nombre attendu, car un écart plus petit ne change pas l'organisation des patrouilles (D009 ; fiche indicateur de G3). KPI secondaire : part des feux dans le créneau horaire qui en concentre le plus (durée du créneau : paramètre à tester). Limite : l'heure de la BDIFF est celle de l'alerte, pas celle du départ du feu. |
| H8 | D'ici le 10/12/2026, classer les 698 communes de Côte-d'Or selon deux critères séparés : part de la surface couverte de forêt et population. Une commune est « à fort enjeu » si elle est au-dessus de la médiane pour les deux (le quart des communes les plus boisées et les plus peuplées est testé en complément). Si ces communes sont nettement moins nombreuses que la part attendue si forêt et population n'avaient aucun lien (25 %), recommander d'y concentrer la prévention et la surveillance ; sinon, répartir les moyens selon la fréquence des feux (H1). | Part des communes à fort enjeu ; hypothèse confirmée si elle est nettement inférieure à 25 % (test exact de Fisher unilatéral sur le tableau 2 × 2 « très boisée × habitée », seuil de 5 % ; voir la fiche indicateur de G10). Les deux critères restent séparés pour que les grandes communes ne dominent pas (une multiplication population × forêt donnerait toujours la même réponse) ; la médiane résiste aux valeurs extrêmes. KPI secondaire : part des feux de 2015-2025 survenus dans ces communes (2015-2025, car les feux d'avant 2015 sont mal saisis d'après la fiche BDIFF). Biais : la population est un proxy (D011), elle ne dit pas si les habitations sont proches de la forêt ; les routes ne sont pas prises en compte ; la forêt est dans son état de 2014 (photos aériennes, métadonnées de la BD Forêt V2). |
| H9 | D'ici le 10/12/2026, compter pour chaque été (juin à septembre) de 1996 à 2025 (D025) les jours de danger élevé en Côte-d'Or : jours où l'IFM moyen des mailles du département atteint au moins 21,3 (D008). Si ce nombre augmente nettement, prévoir au budget 2027 le nombre de jours donné par la tendance ; sinon, se baser sur la moyenne des étés passés. | Pente de Sen (nombre de jours de danger élevé gagnés ou perdus par été) ; hypothèse confirmée si la tendance est à la hausse selon le test de Mann-Kendall unilatéral au seuil de 5 % (méthode standard pour les tendances climatiques, qui résiste aux étés exceptionnels) et si la pente représente un écart réel pour le budget. 30 étés, la durée d'une normale climatique (règle de l'Organisation météorologique mondiale), également utilisée par Météo-France pour évaluer ses zones sensibles aux feux (PDF de présentation de la Météo des forêts, data.gouv.fr) ; Copernicus EWDS couvre 1940-2026 (D012), alors que la période 2015-2025 (D021) concerne les questions qui croisent l'indice et les feux. KPI secondaire : nombre moyen de jours de danger élevé des 5 derniers étés (2021-2025). Contrôle : comparer avec les jours où la Météo des forêts était au niveau 3 ou plus sur 2024-2026 (pour un jour J, `niveau_j1` du bulletin de J-1, D008). Écart réel pour le budget : la valeur de la tendance pour 2027 dépasse la moyenne des 30 étés d'au moins 1 jour de dispositif, car le budget se compte en jours (D009 ; voir la fiche indicateur de G11). Paramètres : seuil (21,3 ou 30), moyenne ou maximum des mailles, définition de l'été. Biais : l'IFM n'est pas le niveau officiel (Météo-France y ajoute la sécheresse de la végétation) ; les classes d'EFFIS sont européennes ; les mailles débordent sur les départements voisins. |
| H5 | D'ici le 09/12/2026, mesurer sur 2015-2025 la part des feux partis par indice bas (IFM < 11,2, classe « faible » d'EFFIS, D008) en Côte-d'Or (118 feux) et en Bourgogne-Franche-Comté (601 feux), et comparer, en Côte-d'Or, la température maximale et le nombre de jours sans pluie des jours de feu à indice bas à ceux des jours sans feu à indice bas des mêmes mois. Si au moins 11 feux (1 par an en moyenne) partent par indice bas en Côte-d'Or et que ces jours sont plus chauds et plus secs, recommander de compléter le déclenchement par une règle simple sur la température et les jours sans pluie ; si ces feux ne s'expliquent pas par la météo, privilégier la prévention. | Part des feux partis par indice bas, comparée à la part des jours à indice bas, affichée pour deux seuils (11,2 et 21,3) et trois périodes (année entière, juin à septembre, reste de l'année) ; seuil d'alerte : au moins 11 feux par indice bas en Côte-d'Or sur 2015-2025. H5 confirmée si les jours de feu sont à la fois plus chauds et plus secs : deux tests de Mann-Whitney unilatéraux (température maximale `TX`, jours consécutifs sans pluie), seuil de 5 % (fiche de l'indicateur 4). |
| H1 | D'ici le 10/12/2026, calculer sur 2015-2025 le nombre de feux pour 100 km² de forêt de chaque commune de Côte-d'Or (118 feux dans 84 communes), et le comparer au taux de la Côte-d'Or entière ; le test de priorité se fait par intercommunalité (EPCI, 19 en Côte-d'Or, au moins 5 km² de forêt), car 62 des 84 communes touchées n'ont qu'un seul feu. Si des EPCI ont nettement plus de feux qu'attendu pour leur surface de forêt, recommander d'y concentrer la surveillance et la prévention ; sinon, répartir les moyens selon la surface de forêt de chaque secteur. | Feux pour 100 km² de forêt par commune (carte), comparés au taux global de la Côte-d'Or. H1 confirmée si des EPCI restent prioritaires (test de Poisson unilatéral, seuil de 5 %, avec la correction de Benjamini-Hochberg, car plusieurs EPCI sont testés à la fois) et si leurs communes boisées regroupent au moins 11 feux sur 2015-2025 (fiche de l'indicateur 5). |

Toutes les hypothèses principales ont maintenant un objectif SMART (H6 est intégrée à H2, D020). Les critères de confirmation reprennent ceux des fiches indicateur (`kpi/indicateurs/`).

## 4. Les questions retenues et leurs décisions

Le 20/11, les 11 questions du groupe ont été réduites à 6 questions retenues par une analyse SWOT (`docs/perimetre-retenu.md`, D020) :

| # | Question retenue | Regroupe | Décision éclairée |
|---|---|---|---|
| R1 | Où partent les feux, et où feraient-ils le plus de dégâts ? | G1, G10 | Où concentrer les moyens et la prévention |
| R2 | Quand partent les feux (mois, jours, heures) ? | G2, G3 | Quand renforcer |
| R3 | Comment l'indice se comporte-t-il face aux feux, en Côte-d'Or comparée à la région et à la France ? | G4, G6, G8 | À quel seuil déclencher |
| R4 | Pourquoi des feux partent-ils quand l'indice est bas ? | G7 | Baisser le seuil ou faire de la prévention |
| R5 | Quel seuil, pour combien de jours de dispositif par saison ? | G5 | À quel seuil déclencher, dans le budget |
| R6 | Les jours de danger élevé augmentent-ils d'un été à l'autre ? | G11 | Combien de jours prévoir au budget |

### Détail des 11 questions du groupe

Les 16 questions des analyses ont été regroupées en 11 questions du groupe (détail et auteurs : `docs/sources/matrice.md`).

| # | Question | Décision de la direction éclairée | Traitement décidé |
|---|---|---|---|
| G1 | Où se concentrent les feux et les surfaces brûlées ? | Où concentrer les moyens | Approximer : la commune comme zone, rapportée à la surface de forêt (D006) |
| G2 | À quels mois partent les feux ? | Quand renforcer | Source complète : BDIFF |
| G3 | À quelles heures et quels jours de la semaine ? | Sur quels créneaux renforcer | Approximer : élargir à la région (D007) |
| G4 | Quelle part des jours a un feu, pour chaque niveau ? | Quel seuil | Approximer : IFM de Copernicus EWDS traduit en classes EFFIS (D008) |
| G5 | Combien de jours de dispositif et quelle part des feux couverts, pour chaque seuil ? | Quel seuil, dans le budget | Collecter le coût auprès du SDIS 21, sinon raisonner en nombre de jours (D009) ; indice comme en D008 |
| G6 | À partir de quel niveau les feux deviennent-ils gros ? | Quel seuil | Approximer (D008) |
| G7 | Les feux par indice bas ont-ils des points communs ? | Baisser le seuil ou faire de la prévention | Approximer (D008) |
| G8 | L'indice se comporte-t-il de la même façon en Côte-d'Or, dans la région et en France ? | Seuil propre ou seuil de référence | Approximer (D008) |
| G9 | Les gros feux sont-ils ceux où les secours arrivent le plus tard ? | Où prépositionner des moyens | Écartée (D020) : heure d'arrivée des secours non disponible (D010) |
| G10 | Où un feu ferait-il le plus de dégâts ? | Où concentrer la prévention | Approximer par la population des communes ; BD TOPO reportée à V1 (D011) |
| G11 | Les jours de danger élevé augmentent-ils d'un été à l'autre ? | Combien de jours prévoir au budget | Source complète : Copernicus EWDS (D012) |

## 5. Les sources retenues

Toute source utilisée dans l'entrepôt ou l'analyse a une fiche d'identité dans `docs/sources/`.

| Source | Producteur | Rôle dans le projet | Statut |
|---|---|---|---|
| BDIFF | Ministère de l'Agriculture (portail IGN) | Les feux de forêt (date, commune, surface) : source centrale | Retenue. Licence : règle la plus stricte (D005) |
| Météo des forêts | Météo-France | Le niveau officiel de danger (1 à 4), depuis juin 2024 | Retenue, pour vérifier la traduction de l'IFM (D008) |
| Copernicus EWDS | Copernicus Emergency Management Service | L'IFM chaque jour depuis 1940 | Retenue (D008, D012) |
| Admin Express | IGN | Contours et codes des communes et des départements : référentiel des jointures | Retenue |
| BD Forêt V2 | IGN | Localisation et type des forêts (état 2014, édition 2017) | Retenue (D006, D011) |
| Données climatologiques quotidiennes | Météo-France | Météo mesurée par station, chaque jour depuis 1950 | Retenue (D020) : météo mesurée des jours de feu (H5) |
| SIM2 | Météo-France | Météo modélisée sur une grille de 8 km, chaque jour depuis 1958 | Écartée (D020) : redondante avec les Données climatologiques |
| Interventions SDIS | Ministère de l'Intérieur | Feux de végétation par département et par an | Contrôle de la complétude de la BDIFF seulement (D020) |
| Statistiques nationales des SDIS | DGSCGC | Effectifs et budgets de chaque SDIS | Écartée (D020) : aucune question retenue |
| EFFIS | JRC (Copernicus) | Même indice que Copernicus EWDS, en images | Écartée pour l'indice (D013) |

## 6. Architecture des données

### Principes

- **Trois couches** :
  - **bronze** : les fichiers des sources, tels quels, jamais modifiés ;
  - **silver** : les données nettoyées, testées sur les six dimensions de qualité et reliées par les clés ;
  - **gold** : les tables prêtes pour calculer les KPI et construire les visualisations.
- **Reconstruction automatique** : un script reconstruit toutes les couches depuis la couche bronze, sans intervention manuelle.
- **Idempotence** : relancer un chargement ne crée pas de doublons.
- **Données brutes hors du dépôt** : le dossier `data/raw/` est exclu de Git (dépôt public, licence de la BDIFF, D005).

### Les clés de jointure

| Clé | Format retenu | Sources concernées |
|---|---|---|
| Code INSEE de la commune | Texte, 5 caractères (`21329`) | BDIFF, Admin Express |
| Code du département | Texte, 2 caractères (`01`, `21`, `2A`) | BDIFF, Météo des forêts, Admin Express, Données climatologiques |
| Date | Date du jour (AAAA-MM-JJ), en heure française | Toutes les sources quotidiennes |
| Coordonnées | Mailles ou stations à rattacher aux communes ou aux départements par la carte | Copernicus EWDS, Données climatologiques, BD Forêt V2 |

Points d'attention : codes de communes disparus après les fusions (6 en Côte-d'Or depuis 2017, 552 en métropole ; 114 fusionnées avant 2017, hors de portée d'Admin Express COG, gardées sans commune, D026) ; département écrit sans zéro (`1`) dans les fichiers 2024 et 2025 de la Météo des forêts, et `2a` / `2b` dans les Statistiques des SDIS ; dates en UTC dans la Météo des forêts ; pour un feu du jour J, le niveau de la Météo des forêts se lit dans `niveau_j1` du bulletin de J-1.

### Schéma de l'entrepôt v0

Le schéma complet est dans [`docs/schema-entrepot.md`](schema-entrepot.md) (ticket #41), et le SQL des tables silver dans [`src/schema_silver.sql`](../src/schema_silver.sql). Périmètre : France métropolitaine (D022). Le silver garde le grain le plus fin de chaque source, pour pouvoir faire varier les réglages des KPI (D024).

| Table | Couche | Une ligne = | Clé primaire | Clés étrangères |
|---|---|---|---|---|
| `dim_date` | silver | un jour (1996-2026) | `date` | — |
| `dim_departement` | silver | un département de métropole | `code_departement` | — |
| `dim_commune` | silver | une commune de métropole, édition récente (D023) | `code_insee` | `code_departement` |
| `passage_commune` | silver | un ancien code de commune | `code_insee_ancien` | `code_insee_actuel` |
| `dim_maille` | silver | une maille de l'IFM | `id_maille` | `code_departement` |
| `dim_station` | silver | une station météo | `num_poste` | `code_departement`, `code_insee` |
| `fait_feu` | silver | un feu de forêt (BDIFF) | `id_feu` (année-numéro) | `date_alerte`, `code_insee`, `code_departement` |
| `fait_ifm_jour` | silver | une maille pour un jour | (`id_maille`, `date`) | `id_maille`, `date` |
| `fait_mdf_jour` | silver | un département pour le jour visé (`niveau_j1` du bulletin de la veille) | (`code_departement`, `date`) | `code_departement`, `date` |
| `fait_meteo_jour` | silver | une station pour un jour | (`num_poste`, `date`) | `num_poste`, `date` |
| `gold_departement_jour` | gold | un département pour un jour | (`code_departement`, `date`) | — |
| `gold_commune` | gold | une commune de Côte-d'Or | `code_insee` | — |
| `gold_ete_departement` | gold | un département pour un été | (`code_departement`, `annee`) | — |

## 7. Qualité des données

Chaque source est évaluée selon les **six dimensions** du cours : complétude (au niveau de la cellule, de la ligne et de la période), exactitude, cohérence, validité, unicité et actualité. Les profils détaillés sont en cours (tickets #42 pour la BDIFF, #43 pour la Météo des forêts). Problèmes déjà repérés dans les fiches :

| Source | Dimension | Problème repéré |
|---|---|---|
| BDIFF | Complétude | Cause du feu vide pour 100 feux sur 120 en Côte-d'Or ; très peu de feux avant 2015 (saisie incomplète d'après le producteur) |
| BDIFF | Exactitude | 63 surfaces sur 120 estimées ; définitions des surfaces changées en 2023 |
| Météo des forêts | Complétude (période) | Aucune donnée de début octobre à fin mai ou début juin |
| Météo des forêts | Validité | Séparateur et format du département différents selon les années ; dates en UTC |
| Interventions SDIS | Validité | « ? » à la place du séparateur des milliers dans le fichier 2024 |
| Interventions SDIS | Cohérence | Structure différente selon les années (pas de détail des feux en 2011 et 2013) |
| Admin Express | Cohérence | Noms de colonnes différents selon l'édition ; codes disparus après les fusions de communes |

Les règles de qualité (tests automatiques et seuils de décision) seront définies par l'équipe Qualité pour le milestone V1.

## 8. Organisation du projet

**Rôles :** Aissatou Diallo, cheffe de projet (milestones, tickets, suivi, journal) ; Jane, responsable sources (inventaire, fiches, matrice, validation des nouvelles sources, D017) ; Melvyn, responsable qualité et conformité (règles de qualité, tests, données personnelles) ; Audrey, responsable pipeline et modèle (D002, D004).

**Équipes :** Modélisation (Audrey, Aissatou) et Qualité (Melvyn, Jane) (D004), chacune avec sa branche (D016).

**Branches :**

```
main ← dev ← documentation   (documentation)
           ← modelisation    (équipe Modélisation)
           ← qualite         (équipe Qualité)
```

Une branche par ticket, créée depuis la branche de domaine concernée (D016) : `documentation` pour les documents (journal, README, glossaire, fiches de sources, fiches indicateur, inventaire, matrice, et la spec sauf ses parties 6 et 7) ; `modelisation` pour le schéma de l'entrepôt, le chargement de la BDIFF, de Copernicus EWDS, de la BD Forêt V2, des Données climatologiques et d'Admin Express, et la partie 6 de la spec ; `qualite` pour les profils qualité, le chargement de la Météo des forêts et la partie 7 de la spec. Le travail remonte par pull request, relue et validée par le ou la responsable du domaine concerné, jamais par son auteur (D015, D017). `documentation`, `modelisation` et `qualite` remontent vers `dev`, puis `dev` vers `main` aux checkpoints.

**Tickets :** un ticket par tâche, rattaché à un ticket parent et à un milestone (V0 : #35 Modélisation, #36 Qualité, #37 Commun ; V1 : #111 Schéma et architecture, #112 Qualité des données, #113 Documentation et gestion de projet), suivi dans le tableau du projet GitHub (Backlog, In progress, In review, Done).

**Traçabilité :** chaque décision est consignée dans le journal ; chaque terme dans le glossaire ; chaque source dans une fiche d'identité ; chaque KPI dans une fiche indicateur.

## 9. Planning

| Milestone | Échéance | Contenu |
|---|---|---|
| V0 – Socle | 20/11/2026 | Spec V1, journal, glossaire v0, matrice v0, schéma v0, couche bronze |
| V1 – Version enrichie | 02/12/2026 | Couche bronze complète (6 sources), profils qualité, objectifs SMART de toutes les hypothèses, spec mise à jour |
| V2 – Version finale | 11/12/2026 | Couche silver et ses tests de qualité (prévus en V1, décalés le 02/12), couche gold, KPI, réponse à la direction, visualisations, soutenance |

Le 02/12, le groupe a décalé la couche silver et ses tests de V1 à V2, et les dates des objectifs SMART : 06/12 pour H4 et H7, 08/12 pour les autres hypothèses (#188). Le 08/12, ces dernières sont redécalées, car elles attendent le modèle de l'analyse ou la couche gold : 09/12 pour H2, H3 et H5, 10/12 pour H1, H8 et H9 (D030).

Autres échéances annoncées par la professeure : rendu modélisation et pipeline à la fin de la semaine ; rendu KPI la semaine suivante (à confirmer) ; un à deux exemples complets « hypothèse → objectif SMART → KPI » avant décembre.

## 10. Points ouverts et risques

| Point | Conséquence | Suite prévue |
|---|---|---|
| Coût du dispositif et heure d'arrivée des secours : données internes du SDIS 21 | G5 sans coût en euros ; G9 peut être abandonnée | Demande à la direction (D009, D010) |
| Pas de table officielle entre l'IFM et les niveaux de la Météo des forêts | Niveaux approchés pour 2015-2023 | Classes EFFIS vérifiées sur 2024-2026 (D008) |
| Licence de la BDIFF | Données brutes non partagées dans le dépôt ; chaque membre télécharge lui-même le fichier | Règle la plus stricte appliquée (D005) |
| Export de la BDIFF par formulaire | Le chargement automatique n'est peut-être pas possible | À vérifier dans le ticket #39 ; sinon, étape manuelle documentée et consignée dans le journal |
| SIM2 et Données climatologiques en partie redondantes | Double travail | Données climatologiques retenues, SIM2 écartée (D020) |
| Peu de feux en Côte-d'Or (120 en vingt ans) | Résultats fragiles à l'échelle du département | Comparaison avec la région et la France (D007, D008) |
