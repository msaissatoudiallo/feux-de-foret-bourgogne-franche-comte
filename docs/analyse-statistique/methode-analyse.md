# Méthode d'analyse : le cheminement de la question à la recommandation

- **Rédigé par :** Melvyn, à partir du 2026-12-07
- **Statut :** en cours ; chaque section est remplie quand l'étape correspondante est faite
- **Pour qui :** l'équipe et les professeurs. Le SDIS 21 n'en voit que le résultat (tableau de bord et présentation orale).

Ce document retrace **comment** l'analyse arrive à ses conclusions : ce qu'on a regardé, ce qu'on a constaté, la méthode choisie et pourquoi. Il doit permettre à quelqu'un d'autre de **refaire l'analyse** et de retrouver les mêmes chiffres (section 3). Les formules sont écrites avec des symboles mathématiques, et chaque terme est expliqué en une phrase.

**Règle :** rien n'est arrêté avant d'avoir été constaté dans les données. Le modèle, la variable à expliquer, les variables explicatives et les seuils sont choisis **après** l'exploration des 6 sources et leurs croisements, et chaque choix renvoie au constat qui le justifie (notebook et chiffre).

## 1. La question

La direction du SDIS 21 doit décider, pour l'été 2027 (spec, partie 1) :

1. **où concentrer les moyens** contre les départs de feu ;
2. **à partir de quel niveau de danger** déclencher le dispositif renforcé (patrouilles, guet).

Le problème signalé : l'indice annonce souvent « un danger élevé » (mots du SDIS) sans qu'aucun feu ne parte, et des feux partent des jours où l'indice est au plus bas.

Les 6 questions analytiques retenues (`docs/perimetre-retenu.md`, D020) :

| # | Question | Décision éclairée |
|---|---|---|
| R1 | Où partent les feux, et où feraient-ils le plus de dégâts ? | Où concentrer les moyens et la prévention |
| R2 | Quand partent les feux (mois, jours, heures) ? | Quand renforcer |
| R3 | Comment l'indice se comporte-t-il face aux feux, en Côte-d'Or comparée à la région et à la France ? | À quel seuil déclencher |
| R4 | Pourquoi des feux partent-ils quand l'indice est bas ? | Baisser le seuil ou faire de la prévention |
| R5 | Quel seuil, pour combien de jours de dispositif ? | À quel seuil déclencher, dans le budget |
| R6 | Les jours de danger élevé augmentent-ils d'un été à l'autre ? | Combien de jours prévoir au budget |

## 2. Le parcours

```mermaid
flowchart TD
    A["1. La question<br/>commande du SDIS, R1 à R6"] --> B["2. Explorer chaque source<br/>un notebook par source, couche silver"]
    B --> C["3. Décomposer les séries dans le temps<br/>tendance, saisonnalité, résidu"]
    C --> D["4. Lire le résidu<br/>vrai événement ou artefact ?"]
    D --> E["5. Croiser les sources<br/>même grain, même période, bon jour"]
    E --> F["6. Chercher la variable qui explique le résidu<br/>IFM, sécheresse, calendrier"]
    F -->|écart encore inexpliqué| G["Source extérieure<br/>fiche d'identité, décision au journal"]
    G --> F
    F --> H["7. Choisir et estimer le modèle<br/>d'après les constats"]
    H --> I["8. Valider<br/>sur des années non utilisées"]
    I --> J["9. Recommander<br/>tableau de bord et oral, avec les limites"]
```

Chaque étape s'appuie sur les constats chiffrés de la précédente : on ne passe à la suivante qu'avec un résultat écrit ci-dessous.

| Étape | Où | Ce qu'on garde |
|---|---|---|
| Explorer, décomposer, croiser, modéliser | `notebooks/`, en lisant la couche silver (`entrepot.duckdb`, en lecture seule) | Les constats, recopiés dans ce document |
| Conclure | Ce document (`docs/analyse-statistique/`) | Le cheminement, les formules, les choix et leurs raisons |
| Calculer ce qui est retenu | Script de la couche gold (`src/`) | Les tables des indicateurs |
| Montrer | Tableau de bord (Streamlit, `dataviz/`), qui lit le gold | Les graphiques et les recommandations |

## 3. Refaire l'analyse

### 3.1 Prérequis

Depuis la racine du dépôt, environnement Python 3.13 activé :

```
pip install -r requirements.txt
python src/construire_silver.py
pytest tests/ -q
```

1. **Environnement :** `requirements.txt` fixe les versions exactes (dont `duckdb`, `pandas`, `plotly`, `nbformat`, `ipykernel`).
2. **Couche silver :** `construire_silver.py` construit `entrepot.duckdb` à partir des fichiers bruts de `data/raw/` (environ 1 min 30). Il faut la version qui contient les corrections de la PR #206 (format de `id_maille`, lignes météo vides).
3. **Contrôle :** les 99 tests de `tests/test_silver.py` doivent passer (`docs/qualite/tests-silver.md`). Ils garantissent, par exemple, les 51 433 feux de métropole et les 9 762 255 lignes d'IFM.
4. **Notebooks :** dans VS Code ou Jupyter, noyau `.venv`, puis « Run All », dans cet ordre : `exploration_bdiff.ipynb`, `exploration_copernicus.ipynb`, puis les autres sources. Ils ouvrent la base **en lecture seule** : ils ne peuvent rien modifier.

### 3.2 Définitions communes

Ces définitions sont utilisées par tous les calculs ; elles reprennent les fiches indicateur et le journal des décisions.

| Terme | Définition exacte | Source |
|---|---|---|
| Période d'étude des feux | Du 2015-01-01 au 2025-12-31 (`fait_feu.annee` de 2015 à 2025) | D021 ; constat B1 |
| Période d'étude de l'IFM | 1996-2025 pour la Côte-d'Or (30 années complètes) ; 2015-2025 pour comparer à la région et à la France | D025 |
| France | Les 96 départements de métropole (outre-mer exclu dès la couche silver) | D022 |
| Région | Les 8 départements où `dim_departement.est_bfc = true` (21, 25, 39, 58, 70, 71, 89, 90) | D007 |
| Côte-d'Or | `code_departement = '21'` | |
| Date d'un feu | `fait_feu.date_alerte` : date de la **première alerte**, pas du départ du feu | Fiche BDIFF |
| Jour de feu | Jour avec au moins un feu dans le territoire ; un jour à 3 feux compte pour 1 | Glossaire |
| Jours sans feu | Comptés à 0 : on part de **`dim_date`** (tous les jours) et on joint `fait_feu` par `LEFT JOIN`, sinon les jours et les mois sans feu disparaîtraient des calculs | |
| IFM d'un département un jour donné | **Moyenne** de `fait_ifm_jour.ifm` sur les mailles dont `dim_maille.code_departement` est ce département (16 mailles pour la Côte-d'Or) | Fiches G11, H2 ; constat I1 |
| Classes d'EFFIS | Faible < 11,2 ; modéré 11,2 à 21,3 ; **élevé ≥ 21,3** ; très élevé ≥ 38 ; extrême ≥ 50 | D008 ; fiche H2 |
| Saison des feux | Mars à septembre, pour les comparaisons de calendrier (B5) | Constat B4 |

## 4. Exploration des 6 sources

Chaque constat est une **fiche** : pourquoi on regarde, les données exactes, le calcul pas à pas, le résultat, sa lecture, la décision, et l'endroit du code. Le code n'est pas recopié : il est dans le notebook indiqué.

| Source | Notebook | Statut |
|---|---|---|
| BDIFF | `notebooks/exploration_bdiff.ipynb` | Fait, relu |
| Copernicus EWDS (IFM) | `notebooks/exploration_copernicus.ipynb` | Fait, relu |
| Météo des forêts | `notebooks/exploration_meteo_des_forets.ipynb` | Fait, à relire |
| Données climatologiques | `notebooks/exploration_climatologie.ipynb` | Fait, à relire |
| Admin Express | `notebooks/exploration_admin_express.ipynb` | Fait, à relire |
| BD Forêt V2 | `notebooks/exploration_bd_foret.ipynb` | Fait, à relire |

### 4.1 BDIFF (`fait_feu`)

**Tableau des jours** utilisé par B5 à B8 : une ligne par jour du 2015-01-01 au 2025-12-31 (4 018 jours), construite à partir de `dim_date` (colonnes `date`, `mois`, `jour_semaine`, `est_weekend`, `est_ferie`), avec le nombre de feux du jour en région et en Côte-d'Or (`LEFT JOIN fait_feu ON date_alerte = date`). Notebook BDIFF, étape 5.

#### B1 : sur quelles années la saisie est-elle comparable ?

- **Pourquoi :** la fiche BDIFF signale une saisie faible avant 2015 hors de la zone méditerranéenne. Un saut de saisie serait pris pour une tendance par la décomposition (section 5) : il faut connaître la période fiable avant de décomposer.
- **Données :** `fait_feu` joint à `dim_departement` (par `code_departement`), toutes les années (2006-2025).
- **Calcul :**
  1. compter les feux par `annee`, pour la France (tous), la région (`est_bfc`) et la Côte-d'Or (`'21'`) ;
  2. comparer les moyennes par an de 2006-2014 et de 2015-2025.
- **Résultat :** en Côte-d'Or, 2 feux de 2006 à 2014 (1 en 2012, 1 en 2014) ; en région, 16,8 par an ; en France, 2 439 par an, contre 2 680 sur 2015-2025.
- **Lecture :** la France est stable, la Côte-d'Or quasi vide : c'est une absence de saisie, pas une absence de feux.
- **Décision :** période **2015-2025** (confirme D021).
- **Code :** notebook BDIFF, étape 1.

#### B2 : la hausse des feux est-elle une tendance ?

- **Pourquoi :** la moyenne par an double entre 2015-2019 et 2020-2025. Trois explications possibles : quelques années exceptionnelles, une meilleure saisie à partir de 2020 (une marche), ou une vraie hausse (une pente).
- **Données :** le comptage par année de B1, sur 2015-2025.
- **Calcul :**
  1. moyenne par an sur 2015-2019, sur 2020-2025, et sur 2020-2025 **sans 2020 ni 2022** (les deux années les plus hautes) ;
  2. part de la région dans les feux de France, chaque année : feux de la région ÷ feux de France × 100.
- **Résultat :**

| Période | Région, feux par an | Côte-d'Or, feux par an |
|---|---|---|
| 2015-2019 | 32,0 | 5,6 |
| 2020-2025 | 73,5 | 15,0 |
| 2020-2025 sans 2020 ni 2022 | 29,2 | 4,0 |

  2020 : 170 feux en région (42 en Côte-d'Or), France −6 % par rapport à 2019, part de la région 6,2 % (moyenne 2015-2025 : 2,0 %). 2022 : 154 feux en région (32 en Côte-d'Or), France 4 378 feux (+88 %, maximum de la base).
- **Lecture :** sans les deux années exceptionnelles, 2020-2025 revient au niveau de 2015-2019 : ni marche ni pente. 2022 est exceptionnelle partout ; 2020 seulement dans la région.
- **Décision :** pas de conclusion de tendance sur les feux. La tendance (R6) se traite sur l'IFM, disponible sur 30 ans (I6).
- **Code :** notebook BDIFF, étape 1.

#### B3 : la saisie est-elle régulière dans chaque département ?

- **Pourquoi :** D007 additionne les 8 départements en une « région » pour avoir assez de feux. Cette somme n'a de sens que si chaque département saisit ses feux chaque année.
- **Données :** `fait_feu` joint à `dim_departement`, `est_bfc = true`, `annee` de 2015 à 2025.
- **Calcul :**
  1. compter les feux par département et par année ;
  2. présenter en tableau (départements en lignes, années en colonnes, cases vides à 0) ;
  3. repérer les années à 0 entourées d'années chargées, et les années où un seul département fait le total.
- **Résultat :** Doubs : 0 de 2017 à 2023, puis 24 en 2024. Haute-Saône : 44 en 2020, 0 à 4 les autres années. Yonne : 0 de 2016 à 2019, puis 35 en 2020. Côte-d'Or, Jura et Saône-et-Loire ont des feux presque chaque année. En 2020, la Haute-Saône et l'Yonne font 79 des 170 feux de la région.
- **Lecture :** ces trous ressemblent à des années non saisies plutôt qu'à des années sans feu. **Non vérifié** : question au producteur de la BDIFF ou au SDIS.
- **Décision :** le **département devient une variable** de l'analyse ; pas de comparaison de totaux régionaux d'une année à l'autre sans regarder les départements.
- **Code :** notebook BDIFF, étape 2.

#### B4 : quand partent les feux dans l'année ?

- **Pourquoi :** la saisonnalité est ce que le calendrier explique seul ; c'est aussi R2 (quand renforcer).
- **Données :** `fait_feu`, 2015-2025, région et Côte-d'Or.
- **Calcul :** compter les feux par mois de `date_alerte` (1 à 12), toutes années confondues.
- **Résultat :**

| | Mars | Avril | Juillet | Août | Novembre à février |
|---|---|---|---|---|---|
| Région (601 feux) | 48 | 92 | 163 | 143 | 32 au total |
| Côte-d'Or (118 feux) | 12 | 19 | 31 | 33 | 0 |

  Mars-avril : 23 % des feux de la région (26 % en Côte-d'Or). Juillet-août : 51 % (54 %).
- **Lecture :** **deux saisons** de feux, pas une seule.
- **Décision :** la saison est représentée **par le mois** (12 valeurs), pas par « été oui / non », qui raterait le printemps. Question transmise à l'IFM : est-il aussi élevé au printemps ? (I2)
- **Code :** notebook BDIFF, étape 3.

#### B5 : le calendrier humain joue-t-il ?

- **Pourquoi :** R2 et H7 (activité humaine). On compare des **taux** (feux par jour de chaque catégorie), car il y a 5 jours de semaine pour 2 de week-end.
- **Données :** le tableau des jours, limité à mars-septembre (saison des feux, B4), pour ne pas comparer un week-end d'été à un mardi d'hiver ; `hour(heure_alerte)` pour l'heure.
- **Calcul :**
  1. moyenne du nombre de feux par jour en région, selon `est_weekend`, puis selon `est_ferie`, puis selon `jour_semaine` (1 = lundi) ;
  2. nombre de feux par heure d'alerte (0 à 23), région, 2015-2025.
- **Résultat :** 0,201 feu par jour le week-end contre 0,255 en semaine ; 0,169 les fériés (77 jours) contre 0,242 ; jeudi 120 feux, autres jours 69 à 89 (sur l'année entière) ; 290 feux sur 601 alertés entre 14 h et 17 h inclus.
- **Lecture :** moins de feux le week-end et les fériés, contrairement à l'idée « plus de promeneurs, plus de feux » ; les travaux (cause connue la plus fréquente, B9) sont une activité de semaine : **piste, pas preuve**. Le pic du jeudi peut être le hasard. L'heure est celle de l'alerte, pas du départ.
- **Décision :** week-end et fériés gardés comme **variables candidates** du modèle ; le jeudi n'est pas retenu sans autre indice ; le renfort de l'après-midi est un constat pour R2.
- **Code :** notebook BDIFF, étape 5.

#### B6 : la variance du nombre de feux par jour est-elle égale à sa moyenne ?

- **Pourquoi :** le modèle de Poisson suppose **Var(y) = μ** (la variance égale la moyenne). Si Var(y) > μ (surdispersion), il sous-estime l'incertitude.
- **Données :** le tableau des jours, année entière, puis juillet-août seulement (pour vérifier que l'écart ne vient pas seulement du mélange été / hiver).
- **Calcul :** moyenne μ et variance du nombre de feux par jour, en région et en Côte-d'Or.
- **Résultat :**

| | Région | Côte-d'Or |
|---|---|---|
| Année entière : μ et variance | 0,150 et 0,297 | 0,029 et 0,041 |
| Juillet-août : μ et variance | 0,449 et 0,935 | 0,094 et 0,126 |

- **Lecture :** en région, la variance vaut **2 fois la moyenne**, même en juillet-août.
- **Décision :** **Poisson simple exclu** pour compter les feux régionaux. Restent possibles : la binomiale négative, qui accepte **Var(y) = μ + α × μ²** (α > 0 mesure la surdispersion), ou un modèle « jour de feu oui / non ». Choix après les croisements.
- **Code :** notebook BDIFF, étape 6.

#### B7 : les jours de feu sont-ils indépendants ?

- **Pourquoi :** les tests statistiques supposent souvent des jours indépendants. Si les feux arrivent par épisodes, ces tests sont trop optimistes.
- **Données :** le tableau des jours, année entière.
- **Calcul :**
  1. P(jour de feu) = nombre de jours de feu ÷ nombre de jours ;
  2. P(jour de feu | veille = jour de feu) = parmi les jours dont la veille était un jour de feu, la part qui sont aussi des jours de feu.
- **Résultat :** région 0,099 et **0,424** ; Côte-d'Or 0,024 et **0,196**.
- **Lecture :** un jour de feu est 4 fois plus probable en région (8 fois en Côte-d'Or) quand la veille en était un : les feux arrivent **par épisodes**.
- **Décision :** les tests du modèle ne traiteront pas les jours comme indépendants. Question transmise aux croisements : ces épisodes viennent-ils des épisodes d'IFM (I5) ?
- **Code :** notebook BDIFF, étape 6.

#### B8 : combien de feux par jour de feu ?

- **Pourquoi :** si presque tous les jours de feu n'ont qu'un feu, compter les feux ou dire « jour de feu oui / non » revient au même.
- **Données :** le tableau des jours.
- **Calcul :** nombre de jours avec 0, 1, 2, 3 feux ou plus.
- **Résultat :** région : 3 619 / 271 / 84 / 44 ; Côte-d'Or : 3 921 / 80 / 14 / 3. Jours de feu : 399 en région (9,9 %), 97 en Côte-d'Or (2,4 %).
- **Lecture :** en Côte-d'Or, 80 jours de feu sur 97 n'ont qu'un feu.
- **Décision :** « jour de feu oui / non » perd peu d'information en Côte-d'Or. Avec 2,4 % de jours de feu, un modèle se juge sur les **jours de feu détectés et les fausses alertes**, jamais sur le taux de bonnes réponses (97,6 % pour un modèle qui ne prédit jamais de feu).
- **Code :** notebook BDIFF, étape 6.

#### B9 : que sait-on des causes ?

- **Pourquoi :** R4 demande pourquoi des feux partent quand l'indice est bas ; la cause est la variable la plus directe.
- **Données :** `fait_feu.nature`, région, 2015-2025.
- **Calcul :** compter les feux par cause, une cause vide (`NULL`) comptée « Inconnue ».
- **Résultat :** inconnue 461 sur 601 (77 %) ; travaux 43 ; particuliers 35 ; accidentelle 30 ; malveillance 25 ; naturelle 7. En Côte-d'Or : 98 inconnues sur 118.
- **Décision :** la cause **ne peut pas être une variable du modèle** ; elle est citée comme limite (section 10).
- **Code :** notebook BDIFF, étape 7.

### 4.2 IFM, Copernicus EWDS (`fait_ifm_jour`, `dim_maille`)

**Série de départ** utilisée par I1 à I6 : l'IFM de la Côte-d'Or chaque jour du 1996-01-01 au 2025-12-31 (10 958 jours, aucune valeur manquante) = moyenne (et maximum pour I1) de `ifm` sur les 16 mailles de `dim_maille` avec `code_departement = '21'`. Notebook IFM, cellule de connexion.

#### I1 : moyenne ou maximum des mailles ?

- **Pourquoi :** la fiche G11 laisse le choix ; la moyenne peut « noyer » une maille très sèche.
- **Calcul :** corrélation entre les deux séries journalières ; nombre de jours ≥ 21,3 par an avec chacune (total ÷ 30).
- **Résultat :** corrélation 0,977 ; 14,3 jours élevés par an avec la moyenne, **27,4** avec le maximum.
- **Lecture :** les deux séries classent les jours presque pareil, mais le maximum double presque le nombre de jours au-dessus du seuil.
- **Décision :** **moyenne** retenue (règle des fiches) ; le maximum reste un paramètre testé pour le seuil (R5), car il change le nombre de jours de dispositif.
- **Code :** notebook IFM, étape 1.

#### I2 : quand l'IFM est-il élevé dans l'année ?

- **Pourquoi :** les feux ont deux saisons (B4) ; si l'IFM n'en a qu'une, les feux de printemps partent par indice bas (R4).
- **Calcul :** pour chaque mois de l'année (1996-2025) : IFM moyen, part des jours < 11,2, part des jours ≥ 21,3.
- **Résultat :**

| | Mars | Avril | Juillet | Août |
|---|---|---|---|---|
| IFM moyen | 1,8 | 4,4 | 10,6 | 10,5 |
| Jours faibles (< 11,2) | 100 % (arrondi) | 87 % | 62 % | 63 % |
| Jours élevés (≥ 21,3) | 0 % | 1 % | 15 % | 14 % |

- **Lecture :** un seul pic, l'été. En mars-avril, quand partent 23 % des feux, l'IFM est presque toujours faible : ces feux sont des **feux par indice bas**. Hypothèse **non vérifiée** : la végétation sèche de fin d'hiver, que l'IFM (calculé sur la météo) ne mesure pas.
- **Décision :** séparer **printemps et été** dans l'analyse : un seuil d'IFM ne peut pas couvrir les feux de mars. À trancher aux croisements (seuil d'été et prévention au printemps, ou effet de l'IFM qui varie selon la saison).
- **Code :** notebook IFM, étape 2.

#### I3 : l'IFM était-il exceptionnel les mois de feux exceptionnels ?

- **Pourquoi :** les plus gros résidus des feux (section 6) sont avril 2020, juillet 2022 et août 2022 ; si l'IFM l'était aussi, la météo explique au moins une partie.
- **Calcul :** décomposition de l'IFM mensuel (moyenne des jours du mois) de 1996 à 2025, avec la méthode de la section 5 ; résidu de ces trois mois, divisé par σ_R (écart-type des résidus).
- **Résultat :** σ_R = 3,0 ; avril 2020 +6,0 (2,0 σ_R) ; juillet 2022 +6,7 (2,2 σ_R) ; août 2022 +11,0 (3,6 σ_R). Plus gros résidus sur 30 ans : juillet 2015, juillet 2019, août 2003, août 2022.
- **Décision :** pas de source extérieure pour l'instant ; la relation doit être mesurée **sur tous les mois** (croisements).
- **Code :** notebook IFM, étape 3.

#### I4 : l'IFM varie-t-il à l'intérieur d'un même mois ?

- **Pourquoi :** le modèle doit mesurer l'effet de l'IFM **à saison égale**. Si l'IFM suivait seulement le calendrier, le modèle ne pourrait pas séparer l'IFM du mois.
- **Calcul :**
  1. pour chaque jour, écart à la moyenne de son mois (même mois de la même année) ;
  2. part de la variation à l'intérieur du mois = variance de ces écarts ÷ variance de l'IFM journalier ;
  3. écart-type de ces écarts, par mois de l'année.
- **Résultat :** **46 %** de la variation se joue à l'intérieur du mois ; écart-type de 7 à 8 points en été, de 0,3 à 1 en hiver.
- **Décision :** le test « à saison égale » est **possible** en saison ; en hiver, il n'y a presque rien à expliquer.
- **Code :** notebook IFM, étape 4.

**Pourquoi la moyenne du mois, et pas la médiane.** La variance se coupe exactement en deux parts qui s'additionnent seulement autour de la moyenne :

**Var(y) = Var(moyenne du mois) + Var(y − moyenne du mois)**

- **Var(y)** : la variance de l'IFM journalier (moyenne des écarts au carré) ;
- **Var(moyenne du mois)** : la variation d'un mois à l'autre (54 %) ;
- **Var(y − moyenne du mois)** : la variation des jours autour de la moyenne de leur mois (46 %).

Autour de la médiane, les deux parts font 54,9 % + 47,9 % = 102,8 % et ne s'additionnent plus. Chaque centre va avec sa dispersion : moyenne et variance, médiane et écart absolu médian. La médiane reste le meilleur choix pour décrire un jour ordinaire, car l'IFM est asymétrique (juillet : moyenne 10,6, médiane 7,9). Les deux centrages donnent la même conclusion (46 % ou 48 %).

#### I5 : les jours d'IFM se suivent-ils ?

- **Pourquoi :** les feux arrivent par épisodes (B7) ; l'IFM a-t-il la même mémoire ?
- **Calcul :** autocorrélation **ρ(h) = corr(yₜ, yₜ₋ₕ)**, la corrélation entre l'IFM d'un jour et celui de h jours avant (1 = identique, 0 = aucun lien), pour h = 1 et h = 7 ; puis la même chose sur les écarts au mois de I4, pour retirer la saison.
- **Résultat :** ρ(1) = 0,83 ; ρ(7) = 0,52 ; sans la saison, ρ(1) = 0,62.
- **Lecture :** un jour sec est très souvent suivi d'un autre, ce qui est attendu : l'IFM cumule la sécheresse des jours précédents.
- **Décision :** relier les épisodes d'IFM aux épisodes de feux aux croisements ; pas de tests supposant des jours indépendants.
- **Code :** notebook IFM, étape 5.

#### I6 : les jours de danger élevé augmentent-ils d'un été à l'autre ? (R6)

- **Pourquoi :** la tendance des feux n'est pas interprétable (B2) ; l'IFM couvre 30 étés (D025). Calcul de l'indicateur G11.
- **Calcul :**
  1. pour chaque été de 1996 à 2025 (juin à septembre), compter les jours d'IFM ≥ 21,3 : nᵢ pour l'année i ;
  2. **pente de Sen** = médiane, sur toutes les paires d'étés i < j (435 paires), de (nⱼ − nᵢ) ÷ (j − i). La médiane rend la pente peu sensible à un été extrême.
- **Résultat :** **+0,5 jour de danger élevé par été** ; série très irrégulière : 2019 (59 jours), 2020 (48), 2018 (37), 2015 (36), 2003 (29) ; 0 à 2 jours en 2007, 2008, 2021, 2024.
- **Lecture :** une hausse possible, mais pas encore testée.
- **Décision :** test de **Mann-Kendall** (fiche G11) avec l'indicateur. Pour le budget, la variation d'un été à l'autre (0 à 59 jours) compte plus que la tendance.
- **Code :** notebook IFM, étape 6.

#### I7 : la Côte-d'Or ressemble-t-elle à la région et à la France ? (R3)

- **Pourquoi :** D007 et la fiche H2 comparent les trois territoires.
- **Données :** IFM par département et par jour (moyenne des mailles de chaque département), 2015-2025, pour les 93 départements qui ont au moins une maille (période où la France entière est chargée).
- **Calcul :**
  1. IFM moyen par mois de l'année : Côte-d'Or, région (moyenne des départements-jours de la région), France (moyenne de tous les départements-jours) ;
  2. jours ≥ 21,3 par an pour chaque département de la région (total ÷ 11).
- **Résultat :** même forme de profil ; juillet : Côte-d'Or 14,1, région 13,2, France 15,3. Jours élevés par an : de 7,5 (Territoire de Belfort) à 31,5 (Saône-et-Loire) ; Côte-d'Or 25,9.
- **Décision :** la comparaison des taux de feu par classe (H2) est **possible** ; le département reste une variable, car les départements n'ont pas le même nombre de jours élevés.
- **Code :** notebook IFM, étape 7.

### 4.3 Météo des forêts (`fait_mdf_jour`)

Niveaux officiels 1 (vert) à 4 (rouge). `date` est le **jour visé** (bulletin de la veille + 1 jour, D008). Ne sert pas au modèle (2024-2026 seulement), mais à deux vérifications.

#### M1 : quand le niveau est-il publié ?

- **Pourquoi :** savoir s'il peut dire quelque chose du printemps (I2), puisque Météo-France y ajoute l'état de la végétation.
- **Calcul :** première et dernière date, nombre de jours et de départements, par année.
- **Résultat :** du 4 juin au 1er octobre en 2024 et en 2025 (120 jours), du 29 mai au 6 octobre en 2026 (131 jours) ; 96 départements.
- **Décision :** la Météo des forêts **ne répond pas à la question du printemps** ; la piste de la végétation reste une hypothèse à appuyer par des études.
- **Code :** notebook Météo des forêts, étape 1.

#### M2 : à quel niveau correspond un IFM de 21,3 ? (vérification de D008)

- **Pourquoi :** D008 traduit l'IFM en classes d'EFFIS (« élevé » à partir de 21,3) et prévoit de vérifier cette traduction. Un seuil exprimé en IFM doit avoir le sens que le SDIS lui donnera.
- **Données :** `fait_mdf_jour` joint à l'IFM du département le **même jour visé** (moyenne des mailles), 2024 à août 2026, 93 départements (24 600 départements-jours), puis Côte-d'Or seule (335).
- **Calcul :** ranger l'IFM en classes (< 11,2 ; 11,2 à 21,3 ; 21,3 à 30 ; 30 à 38 ; ≥ 38) et, pour chaque classe, calculer la part des départements-jours au niveau 2 ou plus, et au niveau 3 ou plus.
- **Résultat (France ; Côte-d'Or entre parenthèses) :**

| Classe d'IFM | Niveau jaune ou plus | Niveau orange ou plus |
|---|---|---|
| < 11,2 | 2 % (0 %) | 0 % (0 %) |
| 11,2 à 21,3 | 25 % (11 %) | 1 % (0 %) |
| 21,3 à 30 | 76 % (73 %) | 4 % (2 %) |
| 30 à 38 | 98 % (94 %) | 21 % (6 %) |
| ≥ 38 | 100 % (100 %) | 66 % (78 %) |

- **Lecture :** un IFM de 21,3, « élevé » pour EFFIS, correspond au **jaune** de la Météo des forêts ; l'**orange** (« élevé » officiel) n'est majoritaire qu'à partir de 38. Correspondance moyenne : le niveau officiel ajoute la végétation, la forêt et l'avis des prévisionnistes.
- **Décision :** tout seuil d'IFM sera **traduit en niveau officiel** dans les recommandations ; le choix du seuil (R5) teste au moins **21,3, 30 et 38**. Vérification écrite dans la décision D031 (« IFM 21,3 (plutôt jaune) », « IFM 38 (plutôt orange) »).
- **Code :** notebook Météo des forêts, étape 3.

#### M3 : le niveau correspond-il à l'IFM du jour visé ?

- **Calcul :** corrélation entre le niveau et l'IFM du jour visé, puis l'IFM de la veille.
- **Résultat :** 0,79 et 0,72.
- **Décision :** l'alignement des dates de D008 est cohérent.
- **Code :** notebook Météo des forêts, étape 4.

### 4.4 Données climatologiques (`fait_meteo_jour`, `dim_station`)

Toutes les stations sont en Côte-d'Or : ces mesures ne servent qu'à la Côte-d'Or.

#### C1 : combien de stations mesurent chaque année ?

- **Pourquoi :** une moyenne de « toutes les stations du jour » change de composition quand des stations ferment : elle peut faire des sauts sans que le temps change.
- **Calcul :** nombre de stations distinctes avec une valeur, par année et par mesure.
- **Résultat :** pluie : 67 stations en 1996, 25 en 2024 ; température maximale : 16 à 27 ; vent : 6 à 8 ; humidité : 6 à 14.
- **Décision :** **panel fixe** = les stations avec au moins 4 000 valeurs de `tx_c` **et** de `rr_mm` sur les 4 018 jours de 2015-2025 : **12 stations**. Vent et humidité écartés (trop peu de stations).
- **Code :** notebook climatologie, étapes 1 et 2.

#### C2 : la météo de la Côte-d'Or, jour par jour

- **Pourquoi :** la fiche H5 compare les jours de feu par indice bas aux autres jours sur la chaleur et la sécheresse ; il faut une série quotidienne fiable de la Côte-d'Or, et savoir quelle mesure de la pluie distingue les saisons.
- **Calcul :**
  1. pour chaque jour de 2015-2025, moyenne de `tx_c` (température maximale) et de `rr_mm` (pluie) des 12 stations du panel ;
  2. **jour sans pluie** : moins de 1 mm en moyenne sur le panel (1 mm plutôt que 0, car une seule averse locale rend la moyenne non nulle ; la fiche H5 prévoit les deux valeurs) ;
  3. **jours consécutifs sans pluie**, en comptant le jour lui-même (le compteur repart à 0 à chaque jour de pluie) ;
  4. **pluie des 30 derniers jours** (somme glissante, jour compris).
- **Résultat :** température maximale de 5,8 °C (janvier) à 26,6 °C (juillet-août) ; pluie de 49 à 83 mm par mois.
- **Décision :** la pluie du mois varie peu et ne distingue pas les saisons de feu ; pour H5, on garde des mesures de **sécheresse récente** (jours consécutifs sans pluie, pluie des 30 derniers jours) plutôt que la pluie du mois.
- **Code :** notebook climatologie, étape 2.

#### C3 : les mois de feux exceptionnels étaient-ils hors norme ?

- **Pourquoi :** préciser ce qu'avait d'exceptionnel la météo des mois hors de la bande ± 2 σ_R (section 6).
- **Calcul :** température maximale moyenne du mois, pluie totale, plus longue série de jours sans pluie atteinte dans le mois, comparées à la moyenne du même mois sur 2015-2025 (« normale » de la période).
- **Résultat :**

| Mois | Température max | Pluie | Plus longue série sans pluie |
|---|---|---|---|
| Avril 2020 | 20,1 °C (normale 15,8) | 18 mm (56) | 37 jours (14,3) |
| Juillet 2022 | 28,5 °C (26,6) | 5 mm (51) | 19 jours (12,0) |
| Août 2022 | 28,5 °C (26,6) | 58 mm (59) | 14 jours (9,5) |

- **Lecture :** avril 2020 est très hors norme (chaleur, un tiers de la pluie, 37 jours secs) : le pic de feux a une explication météorologique mesurée. Juillet 2022, presque sans pluie, n'a pas eu de feux en plus en Côte-d'Or : la sécheresse ne suffit pas toujours.
- **Décision :** pas de source extérieure pour ces mois ; la **sécheresse accumulée** devient une variable candidate.
- **Code :** notebook climatologie, étape 3.

#### C4 : les mesures disent-elles la même chose que l'IFM ?

- **Pourquoi :** deux variables trop liées ne peuvent pas être séparées par un modèle (colinéarité).
- **Calcul :** corrélation de chaque mesure avec l'IFM de la Côte-d'Or, sur les valeurs brutes puis sur les écarts au mois de l'année (pour retirer la saison commune).
- **Résultat :** température max 0,69 (0,51 sans la saison) ; pluie du jour −0,15 (−0,17) ; jours sans pluie 0,39 (0,44) ; pluie sur 30 jours −0,39 (−0,41).
- **Décision :** pas de redondance (toutes les corrélations ≤ 0,69) : température et sécheresse accumulée peuvent entrer **à côté** de l'IFM dans un modèle de la Côte-d'Or (R4, H5), avec un contrôle de colinéarité au moment du modèle.
- **Code :** notebook climatologie, étape 4.

### 4.5 Admin Express (`dim_commune`)

#### A1 : comment se répartit la population des 698 communes ?

- **Pourquoi :** l'indicateur 7 (G10) coupe les communes à la médiane de la population.
- **Calcul :** statistiques de `population` (Côte-d'Or) ; nombre de communes par classe de taille (moins de 100, 100 à 199, 200 à 499, 500 à 999, 1 000 à 4 999, 5 000 habitants et plus).
- **Résultat :** 540 100 habitants ; médiane 197, moyenne 774 ; 356 communes de moins de 200 habitants ; Dijon 161 830 ; aucune commune sans habitant en Côte-d'Or. Surface médiane 10,3 km², totale 8 788 km².
- **Décision :** répartition très asymétrique : la **médiane** décrit la commune typique et coupe les communes en deux moitiés, comme le demande le test de Fisher (G10) ; la population se montre par classes de taille, sinon Dijon écrase toutes les autres communes.
- **Code :** notebook Admin Express.

### 4.6 BD Forêt V2 (colonnes de forêt de `dim_commune`)

#### F1 : comment se répartit la forêt ?

- **Pourquoi :** l'indicateur 5 (H1) rapporte les feux aux km² de forêt et ne garde que les communes ayant au moins 1 km² de forêt : il faut savoir combien de communes ce seuil écarte.
- **Calcul :** somme de `surface_foret_km2`, médiane de `part_foret`, communes avec au moins 1 km² de forêt (seuil de H1).
- **Résultat :** 3 377,6 km² (38 % du département) ; part médiane 31 % ; 566 communes sur 698 au-dessus de 1 km².
- **Décision :** le seuil de H1 est peu sélectif ; attention aux communes avec peu de forêt et un feu (taux par km² très élevé sur un petit nombre).
- **Code :** notebook BD Forêt, étape 1.

#### F2 : la forêt et les habitants sont-ils aux mêmes endroits ? (R1, G10)

- **Pourquoi :** un feu fait plus de dégâts là où la forêt touche des habitants ; l'indicateur 7 (G10) compte les communes à la fois très boisées et habitées.
- **Calcul :** communes rangées par part de forêt (0-10 %, 10-25 %, 25-50 %, 50 % et plus) avec leur forêt et leurs habitants ; nombre de communes au-dessus des deux médianes (part de forêt et population), comparé aux 175 attendues (25 % de 698) si les deux étaient indépendantes ; nuage de points avec les deux médianes tracées.
- **Résultat :** les 173 communes boisées à plus de 50 % ont 53 % de la forêt et 11 % des habitants ; les 89 boisées à moins de 10 % ont 45 % des habitants. **157 communes** au-dessus des deux médianes, contre 175 attendues.
- **Décision :** forêt et habitants plutôt séparés, avec un écart au hasard faible : le test de Fisher de G10 dira s'il est réel. Le croisement avec les lieux des feux se fera à la section 7.
- **Code :** notebook BD Forêt, étape 2.


## 5. Décomposition des séries dans le temps

**yₜ = Tₜ + Sₜ + Rₜ**

- **yₜ** : la valeur du mois t (nombre de feux du mois, ou IFM moyen du mois) ;
- **Tₜ** : la **tendance** ;
- **Sₜ** : la **saisonnalité** ;
- **Rₜ** : le **résidu**, ce que le calendrier n'explique pas.

**Séries décomposées :**
- feux par mois, région et Côte-d'Or, de janvier 2015 à décembre 2025 (132 mois ; les mois sans feu valent 0, grâce à `dim_date`) ;
- IFM moyen par mois, Côte-d'Or, de janvier 1996 à décembre 2025 (360 mois).

**Calcul pas à pas** (décomposition additive classique, notebook BDIFF étape 4 et notebook IFM étape 3) :

1. **Tendance :** moyenne mobile « 2 × 12 », centrée sur le mois t :

   **Tₜ = (½ yₜ₋₆ + yₜ₋₅ + … + yₜ₊₅ + ½ yₜ₊₆) ÷ 12**

   Elle couvre exactement 12 mois (les deux mois du bord comptent pour moitié chacun), donc chaque mois de l'année y pèse autant : la saison s'annule. Les 6 premiers et les 6 derniers mois n'ont pas de tendance, faute de voisins. Dans le code : `y.rolling(12, center=True).mean().rolling(2).mean().shift(-1)`.
2. **Saisonnalité :** pour chaque mois de l'année m (janvier à décembre), moyenne de (yₜ − Tₜ) sur toutes les années où ce mois a une tendance ; on retire ensuite la moyenne de ces 12 valeurs, pour que la saisonnalité soit nulle en moyenne sur l'année. Sₜ est la valeur du mois de l'année de t.
3. **Résidu :** Rₜ = yₜ − Tₜ − Sₜ.

**Pourquoi cette méthode :** c'est la plus simple à expliquer, et elle s'écrit en 4 lignes de pandas sans librairie supplémentaire. `statsmodels.tsa.seasonal.seasonal_decompose` (modèle additif, période 12) fait le même calcul.

**Limites :**
- elle suppose une saison de même ampleur chaque année, ce qui est faux les années exceptionnelles ;
- sur des comptages rares, la saisonnalité peut être négative (−4 feux en janvier en région) : on la lit comme une description, pas comme un modèle.

**Part de la variation portée par chaque morceau** = variance de la composante ÷ variance de la série observée, chaque composante étant prise sur les mois où elle existe (sans les 12 mois sans tendance) :

| | Feux, région (2015-2025) | Feux, Côte-d'Or | IFM, Côte-d'Or (1996-2025) |
|---|---|---|---|
| Saisonnalité Sₜ | 28 % | 21 % | 54 % |
| Tendance Tₜ | 21 % | 19 % | 10 % |
| Résidu Rₜ | **50 %** | **65 %** | 36 % |

Les parts ne font pas exactement 100 % (99 % et 105 % pour les feux) : les trois morceaux ne sont pas parfaitement indépendants, et la tendance manque sur 12 mois. Ce sont des ordres de grandeur.

**Lecture :** l'IFM est d'abord saisonnier ; les feux sont d'abord résiduels. Le calendrier ne suffit pas à expliquer les feux : une large part reste à expliquer par une autre variable. La « tendance » des feux n'est pas une pente : elle monte en 2020 et en 2022 puis redescend (B2).

## 6. Lecture du résidu

**Le principe** (le même que la droite d'une régression) :
1. on trace une **référence**, ce qu'on attend. Pour une régression, c'est la droite ; ici, c'est ce que le calendrier prévoit : **attendu = Tₜ + Sₜ** ;
2. le **résidu** est l'écart vertical entre ce qu'on observe et la référence : **Rₜ = yₜ − (Tₜ + Sₜ)** ;
3. un résidu proche de 0 : le mois s'est passé comme prévu ; un résidu très positif : bien plus que prévu. C'est là qu'on cherche une explication.

**Quand un résidu est-il « grand » ?** On le compare à la taille habituelle des résidus, leur écart-type σ_R. Repère : au-delà de **± 2 σ_R**, le mois sort nettement de l'ordinaire (pour des écarts proches d'une loi normale, environ 95 % des mois restent dans cette bande). Ce n'est pas un test : c'est un repère pour choisir les mois à expliquer.

**Les graphiques des notebooks** (BDIFF étape 4, IFM étape 3) : le premier superpose l'observé et l'attendu (le résidu est l'écart entre les deux) ; le second montre le résidu seul avec la bande ± 2 σ_R en pointillés.

**Mois hors de la bande :**

| Mois | Feux, région (σ_R = 6,5) | Feux, Côte-d'Or (σ_R = 2,0) | IFM, Côte-d'Or (σ_R = 3,0) |
|---|---|---|---|
| Juillet 2015 | **+16,4** | +3,3 | **+13,5 (4,4 σ_R)**, le plus gros résidu d'IFM sur 30 ans |
| Avril 2020 | **+23** | **+6,5** | **+6,0 (2,0 σ_R)** |
| Juillet 2020 | +11,6 (dans la bande) | **+4,5** | **+9,4 (3,1 σ_R)** |
| Juillet 2022 | **+18** | −0,7 (dans la bande) | **+6,7 (2,2 σ_R)** |
| Août 2022 | **+39 (6 σ_R)** | **+14 (7 σ_R)** | **+11,0 (3,6 σ_R)** |

En gras : hors de la bande ± 2 σ_R. **Tous les mois de feux exceptionnels ont aussi un IFM hors de sa bande.**

En juillet 2022, la Côte-d'Or n'a **pas** de résidu de feux, alors que son IFM était exceptionnel et qu'il n'a presque pas plu (C3) : un IFM exceptionnel n'est pas toujours suivi de feux. C'est la plainte du SDIS (« l'indice annonce un danger sans feu »), et un cas à garder pour les croisements.

**Vrai événement ou artefact ?** Avant d'expliquer un résidu, on vérifie qu'il ne vient pas de la saisie :
- le pic régional de 2020 vient pour près de moitié de la Haute-Saône et de l'Yonne, qui ne saisissent presque rien les autres années (B3) : une partie pourrait être un **artefact de saisie** (à confirmer) ;
- les mois hors bande ont aussi un IFM exceptionnel (I3) et, pour avril 2020 et juillet 2022, une météo mesurée hors norme (C3) : une partie au moins est un **vrai événement météorologique**.

**Décision :** pas de source extérieure pour l'instant : les mois exceptionnels s'expliquent au moins en partie par la météo. La question des croisements est : **le résidu de l'IFM (et la sécheresse accumulée) explique-t-il le résidu des feux, sur tous les mois ?**

## 7. Croisements entre sources

Notebook : `notebooks/croisements.ipynb`. **Grain commun** : le département-jour (un jour de feu = au moins un feu alerté ce jour-là dans le département ; IFM = moyenne des mailles du département). **Période commune** : 2015-2025. **Alignement** : date d'alerte du feu = date de l'IFM.

| Étape | Question | Constat | A-t-on le droit de conclure ? |
|---|---|---|---|
| X1 | Le taux de jours de feu monte-t-il avec l'IFM ? | Oui, à chaque classe : Côte-d'Or 0,8 % (IFM < 11,2), 5,2 % (11,2 à 21,3), 15,1 % (21,3 à 38, plutôt jaune) | Pas seul : la saison est une variable confondante (X2) |
| X2 | Et à saison égale ? | Dans chaque mois de février à septembre, les jours au-dessus de l'IFM médian du mois ont 5 à 40 fois plus de feux. À IFM presque égal, le printemps a 2 à 4 fois plus de jours de feu que l'été | Oui : l'IFM apporte une information que la saison n'a pas. **Corrigé par le modèle (partie 8)** : la saison change le **niveau** de jours de feu (plus au printemps à IFM égal), pas la force du lien avec l'IFM (pentes du printemps et de l'été égales, p = 0,43) |
| X3 | Le résidu de l'IFM explique-t-il le résidu des feux ? | r = 0,71, R² = 0,51 (région, 120 mois) ; r = 0,68 sans les 4 mois exceptionnels | Oui pour la moitié ; l'autre moitié reste inexpliquée |
| X4 | Les épisodes viennent-ils de l'IFM ? | Non : à classe égale, un jour de feu reste bien plus probable après un jour de feu | Les jours ne sont pas indépendants |
| X5 | Quel seuil ? (R5) | 70 % de couverture demande environ 72 jours par an ; ce seuil ne couvre plus que 50 % en 2023-2025 ; à 21,3, l'été est couvert à 62,5 %, le reste de l'année à 6,5 % | Oui, avec la prudence de la validation |
| X6 | Feux par indice bas (R4) | Plus secs (3 jours sans pluie avant, contre 1) et plus chauds (22,1 °C contre 18,6) | Pas avant le test de Mann-Whitney (25 jours) |
| X7 | Où ? (R1) | 84 communes sur 698 touchées, 5 feux au plus ; communes à fort enjeu : 47 % des feux pour 22,5 % des communes, mais 4,1 contre 3,1 feux pour 100 km² de forêt | Par types de communes seulement |
| X8 | Tendance ? (R6) | Mann-Kendall : S = 112, z = 1,99, p = 0,024 | Oui, hausse significative mais petite |
| X9 | Week-end, département, année à IFM égal ? | Week-end 2,4 % contre 2,8 % ; Doubs 1,9 % à IFM de 21,3 à 38 (plutôt jaune) contre 6 à 15 % ailleurs ; années de 1,5 % à 27 % | Oui : les trois jouent à IFM égal (département et année surtout par la saisie). **Corrigé par le modèle (parties 8 et 9)** : une fois l'IFM, le mois, le département et l'année pris ensemble, le week-end ne joue plus (rapport de cotes 0,84, entre 0,68 et 1,05) ; l'écart des départements se retourne entre 2015-2022 et 2023-2025, ce qui confirme une cause de saisie |

**Taux standardisé (X9)** : taux du week-end recalculé comme si ses jours avaient la même répartition de classes d'IFM que les jours ordinaires : Σ (taux du week-end dans la classe k × part de la classe k parmi les jours ordinaires).

**Mann-Kendall (X8)** : S = Σ signe(nⱼ − nᵢ) sur toutes les paires d'étés i < j ; z = (S − 1) ÷ √Var(S), avec Var(S) = [N(N − 1)(2N + 5) − Σ t(t − 1)(2t + 5)] ÷ 18, où N = 30 étés et t le nombre d'étés ex æquo dans chaque groupe.

## 8. Modèle

Notebook : `notebooks/modele.ipynb` (ticket #264). Le modèle ne sert pas à prévoir pour le SDIS (il décide avec un seuil d'IFM, indicateur 6) : il tranche la condition 2 du verdict (`kpi/diagnostic.md`), « l'IFM annonce-t-il les jours de feu à saison égale ? ».

- **Variable à expliquer :** jour de feu (1) ou non (0), par département et par jour, dans les 8 départements de la région (croisements, dernière section).
- **Formule du modèle retenu (B) :** logit(p) = ln(p ÷ (1 − p)) = β₀ + β_saison × ln(IFM + 1) + β_mois + β_week-end × weekend_ferie + β_département + β_année, où p est la probabilité d'un jour de feu.
- **Modèle de comparaison (A) :** le même sans l'IFM (le calendrier seul).
- **Pourquoi ln(IFM + 1) :** le logit du taux de jours de feu monte vite entre IFM 0 et 5, puis plus lentement ; ln(IFM + 1) le rend presque droit (AIC 3 324 contre 3 403 pour l'IFM tel quel).
- **Erreurs robustes**, regroupées par département et par mois (épisodes, croisements étape 4).
- **Règle de décision, écrite avant le calcul :** l'IFM est utile si le test robuste de ses termes donne p < 0,05 sur 2015-2022, **et** si B fait mieux que A sur 2023-2025 (AUC et couverture à budget égal).

**Lecture des coefficients (2015-2022) :**

| Terme | Rapport de cotes | Intervalle robuste à 95 % | Lecture |
|---|---|---|---|
| ln(IFM + 1), été | 2,71 | 2,19 à 3,35 | Quand IFM + 1 double, la cote de feu est multipliée par 2,7 |
| ln(IFM + 1), printemps | 2,43 | 2,00 à 2,94 | Même lecture ; pente égale à celle de l'été (p = 0,43) |
| ln(IFM + 1), reste de l'année | 4,61 | 2,32 à 9,14 | Imprécis : peu de jours de feu |
| Week-end ou jour férié | 0,84 | 0,68 à 1,05 | Pas d'effet confirmé à IFM, mois, département et année égaux |

**Résultat :** les termes de l'IFM sont très nets (Wald robuste : khi-deux = 172,8, p < 0,001 ; rapport de vraisemblance : 372,5) ; le pseudo-R² passe de 0,24 (A) à 0,32 (B). **La condition 2 du verdict est remplie.**

**Ce que le modèle corrige dans les croisements :** (1) l'effet propre au printemps (2 à 4 fois plus de jours de feu à IFM égal, X2) est un **niveau**, porté par le mois, et non une pente de l'IFM différente : une seule pente suffirait ; (2) l'écart du week-end (X9) n'est plus significatif une fois l'IFM, le mois, le département et l'année pris en compte.

**Vérification à la main :** sur juin-septembre 2015-2022, avec « IFM ≥ 21,3 ou non » et le mois seul, la régression donne un rapport de cotes de 8,2 ; le rapport de Mantel-Haenszel calculé sur les quatre tableaux 2 × 2 mensuels donne 8,14.

**Note sur le chemin suivi :** la régression logistique était une piste **envisagée avant** les croisements (discussion « Poisson ou logistique » au début de l'analyse). Les croisements ne l'ont pas fait naître : ils l'ont mise à l'épreuve. La dernière section du notebook des croisements distingue, pour chaque élément du modèle, ce qu'un croisement a **démontré** de ce qui reste **à vérifier** par le modèle.

## 9. Validation

- **Années :** estimation sur 2015-2022 (444 jours de feu), vérification sur 2023-2025 (86 jours de feu, des années que les modèles n'ont pas vues).
- **L'année est retirée des modèles validés :** l'effet d'une année future n'est pas connaissable à l'avance.
- **Mesures :** l'AUC (probabilité qu'un jour de feu reçoive une note plus haute qu'un jour sans feu ; 0,5 = le hasard) et la **couverture à budget égal** (chaque modèle déclenche ses 26 jours les plus risqués par an en Côte-d'Or, le budget du seuil IFM 21,3 ; part des jours de feu de la région couverts). Le taux de bonnes réponses n'est pas utilisé : avec 1 % de jours de feu, « jamais de feu » aurait 99 % de bonnes réponses.

| Modèle (sans l'année) | AUC 2023-2025 | Couverture à 26 jours par an |
|---|---|---|
| A : calendrier seul (mois, week-end, département) | 0,654 | 8,1 % |
| **B : calendrier et IFM** | **0,725** | **30,2 %** |
| IFM et département | 0,700 | 22,1 % |
| IFM et mois | 0,777 | 40,7 % |
| IFM seul (comme un seuil d'IFM) | 0,774 | 38,4 % |

**Résultat :** B fait nettement mieux que A : la règle de décision retient **B**. Mais l'IFM seul, ou l'IFM et le mois, font mieux que B : c'est le **département** qui fait perdre des points, car ses écarts s'inversent d'une période à l'autre (Doubs : 0,17 % de jours de feu sur 2015-2022, 1,92 % sur 2023-2025 ; Côte-d'Or : 3,05 % puis 0,73 %), ce qui évoque une saisie irrégulière (B3) plutôt qu'un risque propre au département. **Conséquence pour le SDIS :** un seuil d'IFM seul suffit à classer les jours (indicateur 6). Avec 86 jours de feu, ces pourcentages sont des ordres de grandeur.

## 10. Limites

*Complété au fil de l'analyse.*

- **Saisie inégale selon le département** (B3) : une partie des écarts entre départements et entre années peut venir de la saisie, pas des feux. Non vérifié auprès du producteur.
- **Causes inconnues** pour 77 % des feux (B9) : les causes humaines restent une variable cachée ; le modèle mesure des liens, pas des causes.
- **Petits nombres** en Côte-d'Or (97 jours de feu en 11 ans) : les résultats propres à la Côte-d'Or seront moins sûrs que ceux de la région.
- **Jours dépendants** (B7, I5) : les tests qui supposent des jours indépendants seraient trop optimistes.
- **L'IFM ne mesure pas la végétation** : les feux de printemps (I2) peuvent dépendre de l'état de la végétation, absent de l'IFM (hypothèse à vérifier).
- **Heure d'alerte, pas de départ** (B5) : le feu est parti avant l'alerte.
- **IFM ≥ 21,3 n'est pas l'orange officiel** (M2) : il correspond plutôt au jaune ; tout seuil doit être traduit.
- **Météo mesurée en Côte-d'Or seulement** (C1) : le modèle régional ne peut pas l'utiliser ; panel de 12 stations.
- **Dates des sources fixes** : forêt de 2014, populations de 2022-2023, comparées à des feux de 2015-2025.
