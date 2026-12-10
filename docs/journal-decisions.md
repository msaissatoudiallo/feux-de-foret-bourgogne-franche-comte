# Journal des décisions

Chaque décision du groupe est consignée ici : date, contexte, décision, personnes concernées.

---

## D001 – Création du dépôt par la responsable pipeline et modèle

- **Date :** 2026-11-16
- **Contexte :** le sujet prévoit que la cheffe de projet (Audrey) crée le dépôt. Elle était absente lors de la séance de création.
- **Décision :** Aissatou (responsable pipeline et modèle) crée et initialise le dépôt à sa place, puis ajoute les membres comme collaborateurs. Audrey reçoit les droits nécessaires pour reprendre la gestion du dépôt (tickets, checkpoints, journal) dès son retour.
- **Rôles :** inchangés. Il s'agit d'une suppléance ponctuelle, pas d'un changement de rôle.
- **Validée par :** à valider par Audrey à son retour.
- **Mise à jour (2026-11-17) :** décision remplacée par D002. Aissatou devient cheffe de projet et garde la gestion du dépôt.

---

## D002 – Échange des rôles entre Aissatou et Audrey

- **Date :** 2026-11-17
- **Contexte :** Aissatou a créé et initialisé le dépôt (D001) à la place d'Audrey, alors cheffe de projet.
- **Décision :** Aissatou et Audrey échangent leurs rôles :
  - Aissatou Diallo : responsable pipeline et modèle → **cheffe de projet** ;
  - Audrey : cheffe de projet → **responsable pipeline et modèle**.
- **Raison :** Aissatou ayant créé le dépôt, il est plus simple qu'elle en garde la gestion (tickets, checkpoints, journal des décisions).
- **Rôles inchangés :** Jane (responsable sources) et Melvyn (responsable qualité et conformité).
- **Ticket :** #3
- **Validée par :** le groupe.

---

## D003 – Organisation des pull requests

- **Date :** 2026-11-17
- **Contexte :** chaque membre travaille sur ses propres branches (analyse de la commande, fiches d'identité des sources). Ouvrir et fusionner les pull requests au fil de l'eau risquait de créer des conflits entre les branches.
- **Décision :** les pull requests vers `documentation` sont ouvertes **une fois toutes les fiches d'identité des sources terminées**.
- **Relecture :** les pull requests sont relues par Aissatou Diallo, cheffe de projet.
- **Exceptions :** la pull request de Jane (#2), ouverte avant cette décision, reste ouverte et sera traitée avec les autres. La pull request d'Audrey (#14, analyse de la commande) a été fusionnée dans `documentation` avant que la décision ne soit partagée.
- **Ordre de fusion dans `documentation` :**
  1. **Analyses de la commande** : #2 (Jane), #12 (Melvyn), puis l'analyse d'Aissatou (ticket #1).
  2. **Organisation** : changement de rôles (ticket #3), **puis** cette décision D003 (ticket #7), car les deux modifient ce journal. La correction des règles du README (ticket #17) peut passer à n'importe quel moment de cette étape.
  3. **Fiches d'identité** : #15 (Jane, Météo des forêts et EFFIS) **avant** les fiches d'Aissatou (tickets #4 et #6), qui contiennent un commit de la branche de Jane. Les fiches de Melvyn (#13) et d'Audrey (#16) peuvent passer à n'importe quel moment de cette étape.
- **Ensuite :** `documentation` → `dev` en fin de semaine, puis `dev` → `main` au checkpoint.
- **Ticket :** #7
- **Validée par :** le groupe.

---

## D004 – Organisation en deux équipes et validation des pull requests

- **Date :** 2026-11-18
- **Contexte :** la professeure recommande de diviser le groupe en deux équipes qui travaillent en parallèle, et précise les rôles : la cheffe de projet définit les milestones et attribue les tickets ; le responsable qualité et conformité valide les nouvelles sources, vérifie les tests et valide les pull requests.
- **Décision 1 – Deux équipes :**
  - **Équipe 1 – Schéma et architecture** (tables, clés primaires et étrangères, couches bronze / silver / gold) : Audrey et Aissatou. Ticket parent #35.
  - **Équipe 2 – Qualité des données** (complétude, exactitude, cohérence, validité, unicité, actualité) : Melvyn et Jane. Ticket parent #36.
  - Les tâches communes (inventaire, matrice, glossaire, spec, journal) sont regroupées dans le ticket parent #37.
- **Décision 2 – Validation des pull requests :** les pull requests sont relues et validées par **Melvyn**, responsable qualité et conformité. Cette décision **remplace la règle de relecture de D003** (« relues par la cheffe de projet »). Une pull request de Melvyn est validée par un autre membre du groupe.
- **Décision 3 – Milestones :** le travail est découpé en trois versions : **V0 – Socle** (20/11/2026), **V1 – Version enrichie** (02/12/2026), **V2 – Version finale** (11/12/2026). Chaque ticket est rattaché à un milestone et suivi dans le tableau du projet GitHub (colonnes Backlog, In progress, In review, Done).
- **Décision 4 – Inventaire et matrice :** l'ordinateur de Jane, responsable sources, étant en panne le 18/11 :
  - la mise à jour de l'inventaire (#45) est assignée à Aissatou ;
  - la matrice du groupe (#46) est une tâche de groupe, assignée aux quatre membres : Aissatou la rédige et la coordonne, les autres membres complètent et relisent.
- **Raison :** travailler en parallèle pour tenir les livrables de fin de semaine (spec V1, journal, couche brute), et suivre les rôles définis par la professeure.
- **Ce que la décision coûte :** Aissatou coordonne plus de tâches communes cette semaine ; la relecture repose en grande partie sur une seule personne (Melvyn).
- **Ticket :** #50
- **Validée par :** le groupe.

---

## D005 – Licence de la BDIFF : appliquer la règle la plus stricte

- **Date :** 2026-11-19
- **Source :** BDIFF
- **Constat :** divergence entre la Licence Ouverte 2.0 (data.gouv.fr) et les mentions légales du portail (« sans modification »)
- **Décision :** on applique la règle la plus stricte :
  1. le fichier BDIFF est conservé brut, jamais modifié (couche des données brutes) ;
  2. toutes les transformations (nettoyage, jointures, calculs) se font dans des tables dérivées, présentées comme « calculées à partir de la BDIFF » ;
  3. la source est citée partout où ses données sont utilisées ;
  4. le fichier BDIFF n'est pas publié dans le dépôt, qui est public (`data/raw/` est exclu de Git).
- **Raison :** cette option respecte les deux textes à la fois, alors que n'appliquer que la Licence Ouverte reviendrait à ignorer un texte du producteur. Elle correspond aussi à l'architecture en couches prévue, où la couche brute n'est jamais modifiée. On ne contacte pas le producteur pour savoir quel texte s'applique : l'option retenue respecte déjà les deux textes, et une réponse n'arriverait sans doute pas avant le 11/12.
- **Ce que la décision coûte :** presque rien, car c'est ce qu'on aurait fait de toute façon. Seule contrainte : le fichier BDIFF ne peut pas être partagé par le dépôt, chaque membre doit le télécharger lui-même sur le portail.
- **Auteurs :** Jane (responsable sources), avec le groupe
- **Ticket :** #51

---

> **Décisions D006 à D014 : issues de la matrice questions × sources** (`docs/sources/matrice.md`, exercice 3, partie B, PR #63). Chaque décision porte sur une question du groupe (G1 à G11) ou sur une source.

## D006 – G1 : localiser les feux à la commune

- **Date :** 2026-11-19
- **Question :** G1 – Où se concentrent les départs de feu et les surfaces brûlées en Côte-d'Or ?
- **Manque :** la localisation précise des feux. La BDIFF s'arrête à la commune (pas de coordonnées) et aucune source ne donne de massifs forestiers.
- **Décision :** **approximer**. La zone d'étude est la commune ; le nombre de feux de chaque commune est rapporté à sa surface de forêt (BD Forêt V2 croisée avec les contours des communes d'Admin Express).
- **Raison :** c'est le grain le plus fin disponible dans la BDIFF, et Admin Express permet de relier les deux sources.
- **Ce que la décision coûte :** une grande commune peut regrouper des feux éloignés ; la forêt est dans son état de 2017 ; avec 120 feux, beaucoup de communes n'en ont qu'un seul.
- **Mise à jour (2026-12-05) :** la forêt est en réalité dans son état de **2014** (photos aériennes de 2014) ; 2017 est l'année de diffusion de l'édition de la BD Forêt V2 (métadonnées de l'archive, profil #120, ticket #171).
- **Auteurs :** Jane (Q1), Audrey (Q3), décision du groupe.
- **Ticket :** #52

## D007 – G3 : élargir l'étude des heures et des jours à la région

- **Date :** 2026-11-19
- **Question :** G3 – À quelles heures et quels jours de la semaine partent les feux ?
- **Manque :** assez de feux (120 en Côte-d'Or) pour les répartir par heure et par jour, et l'été 2026, absent de la BDIFF.
- **Décision :** **approximer**. Étudier les heures et les jours sur les feux de Bourgogne-Franche-Comté (752 feux de 2006 à 2025), en plus de la Côte-d'Or.
- **Raison :** la région a six fois plus de feux, avec la même colonne d'heure de première alerte.
- **Ce que la décision coûte :** le résultat ne sera pas propre à la Côte-d'Or, et l'été 2026 reste absent.
- **Auteurs :** Melvyn (Q1), décision du groupe.
- **Ticket :** #52

## D008 – G4, G6, G7, G8 : utiliser l'IFM de Copernicus EWDS à la place du niveau de la Météo des forêts

- **Date :** 2026-11-19
- **Questions :** G4 (part des jours avec feu par niveau), G6 (taille des feux selon le niveau), G7 (feux par indice bas), G8 (Côte-d'Or, région et France).
- **Manque :** un indice sur une longue période. La Météo des forêts n'existe que depuis juin 2024, l'été seulement : 2 feux en Côte-d'Or sur la période commune avec la BDIFF.
- **Décision :** **approximer**. Utiliser l'Indice Forêt Météo (IFM) de Copernicus EWDS pour chaque jour de 2012 à 2025, ramené au département (ou à la commune) avec Admin Express, puis le traduire en classes de danger :
  - **première traduction : les classes de danger de la page EFFIS en vigueur** (« Fire danger forecast », https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast, consultée le 19/11/2026), identiques pour tous les pays : faible < 11,2 ; modéré 11,2 à 21,3 ; **élevé 21,3 à 38,0** ; très élevé 38,0 à 50,0 ; extrême 50,0 à 70,0 ; très extrême > 70,0 (classe introduite en juin 2021, d'après la même page) ;
  - **autres versions, signalées par la relecture de Melvyn :** les publications plus anciennes d'EFFIS (documentation ECMWF, article de Camia et Amatulli, 2010) découpent la classe « faible » en « très faible < 5,2 » et « faible 5,2 à 11,2 », et n'ont pas la classe « très extrême ». Le guide utilisateur de Copernicus EWDS donne seulement une règle générale : un IFM supérieur à 30 indique un danger élevé. **Le seuil « élevé » (21,3), le seul utilisé pour nos questions, est le même dans toutes les versions d'EFFIS** ; l'écart avec le seuil de 30 du guide sera à tester lors de la vérification ci-dessous ;
  - **vérification** : comparer ces classes aux niveaux de la Météo des forêts en Côte-d'Or sur 2024-2026, et les ajuster si l'écart est important. Pour un jour J, le niveau de la Météo des forêts à comparer est la colonne `niveau_j1` du bulletin publié la veille (J-1), puisque `niveau_j1` donne le niveau du lendemain (PDF de présentation de la Météo des forêts, Météo-France).
- **Raison :** l'IFM est la base de l'indice utilisé par Météo-France ; Copernicus EWDS le donne toute l'année depuis 1940, pour chacun des 120 feux de Côte-d'Or. Il n'existe pas de table publique de passage de l'IFM aux niveaux de la Météo des forêts : d'après le PDF de présentation de Météo-France, ces niveaux sont calculés à partir d'un « Indice de danger intégré » (IFM complété par l'état de sécheresse de la végétation), de la surface de forêts et des interfaces forêt-habitat du département, des zones sensibles aux feux (climatologie sur 30 ans) et de l'analyse des prévisionnistes.
- **Ce que la décision coûte :** ce n'est pas le niveau officiel utilisé par la direction ; les classes EFFIS sont européennes (6 classes, non adaptées à la France) et la traduction vers les 4 niveaux de la Météo des forêts restera approximative ; il faut un traitement géographique (mailles d'environ 19 × 28 km) et un format technique (NetCDF).
- **Auteurs :** Audrey (Q1, Q4), Jane (Q2, Q3, Q4), Aissatou (Q1, Q3, Q4), décision du groupe.
- **Ticket :** #52

## D009 – G5 : demander le coût du dispositif renforcé au SDIS 21

- **Date :** 2026-11-19
- **Question :** G5 – Pour chaque seuil possible, combien de jours de dispositif renforcé par saison, et quelle part des feux couverts ?
- **Manque :** le coût d'une journée de dispositif renforcé et le budget 2027 : ce sont des données internes du SDIS 21.
- **Décision :** **collecter** : les demander à la direction du SDIS 21, notre commanditaire. Sans réponse, exprimer le coût en **nombre de jours** de dispositif, et non en euros.
- **Raison :** aucune source ouverte ne contient ces données.
- **Ce que la décision coûte :** dépend du délai de réponse du SDIS 21 ; sans réponse, la recommandation ne pourra pas être chiffrée en euros.
- **Auteurs :** Audrey (Q2), Jane (Q2), décision du groupe.
- **Ticket :** #52

## D010 – G9 : demander l'heure d'arrivée des secours au SDIS 21, sinon renoncer

- **Date :** 2026-11-19
- **Question :** G9 – Les feux qui deviennent gros sont-ils ceux où les secours arrivent le plus tard ?
- **Manque :** l'heure d'arrivée des secours sur chaque feu : aucune source ouverte ne la contient.
- **Décision :** **collecter** auprès du SDIS 21. Sans réponse avant le milestone V1 (02/12/2026), **renoncer** à la question.
- **Raison :** c'est une donnée interne du SDIS ; la question n'est pas centrale pour les deux décisions de la commande.
- **Ce que la décision coûte :** la question risque d'être abandonnée ; elle dépend d'une réponse extérieure.
- **Auteurs :** Melvyn (Q2), décision du groupe.
- **Ticket :** #52

## D011 – G10 : approcher les enjeux par la population des communes

- **Date :** 2026-11-19
- **Question :** G10 – Où un feu ferait-il le plus de dégâts (forêts proches des habitations, des routes) ?
- **Manque :** la localisation des habitations et des routes. La BD TOPO, qui les contient, n'a pas été explorée.
- **Décision :** **approximer** pour le milestone V0 : utiliser la population de chaque commune (colonne `population` d'Admin Express) et la surface de forêt (BD Forêt V2). L'exploration de la BD TOPO est reportée au milestone V1, s'il reste du temps.
- **Raison :** la BD TOPO est une source lourde, à croiser par la carte ; le temps est limité avant le 11/12.
- **Ce que la décision coûte :** la population d'une commune ne dit pas si les habitations sont proches de la forêt ; les routes ne sont pas prises en compte.
- **Auteurs :** Melvyn (Q3), décision du groupe.
- **Ticket :** #52

## D012 – G11 : utiliser Copernicus EWDS pour suivre les jours de danger d'un été à l'autre

- **Date :** 2026-11-19
- **Question :** G11 – Le nombre de jours de danger élevé augmente-t-il d'un été à l'autre ?
- **Manque :** aucun : Copernicus EWDS est « complet » pour cette question (IFM chaque jour de 1940 à 2026, colonne `fwinx`).
- **Décision :** **collecter** les données de Copernicus EWDS. Cette décision **remplace** celle de la section 5 de Melvyn (« approximer avec SIM2 »), prise avant l'ajout de Copernicus EWDS.
- **Raison :** Copernicus EWDS donne directement l'indice, alors que SIM2 ne donne que la météo (donnée indirecte).
- **Ce que la décision coûte :** il faut fixer la valeur d'IFM qui correspond à un « danger élevé » (voir D008) ; compte gratuit et format NetCDF nécessaires.
- **Auteurs :** Melvyn (Q4), décision du groupe.
- **Ticket :** #52

## D013 – EFFIS écartée pour l'indice

- **Date :** 2026-11-19
- **Source :** EFFIS.
- **Constat :** EFFIS donne le même indice (FWI) que Copernicus EWDS, mais seulement sous forme d'images, sans département. Ses zones brûlées n'ont pas été vérifiées.
- **Décision :** **écarter** EFFIS pour l'indice, au profit de Copernicus EWDS. Ses zones brûlées ne seront vérifiées que si elles deviennent nécessaires.
- **Raison :** Copernicus EWDS donne les mêmes valeurs sous une forme exploitable (fiche Copernicus EWDS, « Ce que j'ai découvert »).
- **Ce que la décision coûte :** rien pour l'indice ; l'éventuel apport des zones brûlées reste inconnu.
- **Auteurs :** décision du groupe.
- **Ticket :** #52

## D014 – Sources ajoutées après les sections 5 individuelles

- **Date :** 2026-11-19
- **Constat :** trois sources (Données climatologiques quotidiennes, Copernicus EWDS, Admin Express) ont été ajoutées à l'inventaire après que certains membres ont écrit leur section 5 : les sections 5 n'ont donc pas toutes le même nombre de sources (7 ou 8).
- **Décision :** les sections 5 individuelles ne sont **pas modifiées**. Les nouvelles sources sont prises en compte **seulement dans la matrice du groupe**, où leurs degrés sont établis à partir de leurs fiches.
- **Raison :** les sections 5 gardent la trace de ce que chacun savait au moment de l'écrire, comme le demande l'exercice 3 (« l'écart entre vos prédictions et la réalité »).
- **Ce que la décision coûte :** les sections 5 et la matrice ne comptent pas le même nombre de sources ; c'est expliqué dans la matrice.
- **Auteurs :** décision du groupe.
- **Ticket :** #52

---

## D015 – Validation des pull requests par le responsable du domaine concerné

- **Date :** 2026-11-19
- **Contexte :** la professeure a précisé que chaque pull request est validée par le ou la responsable du domaine qu'elle touche. La décision 2 de D004 confiait toutes les validations à Melvyn.
- **Décision :** cette règle **remplace la décision 2 de D004** :
  - les pull requests sur les sources (fiches, inventaire, matrice) sont validées par **Jane** ;
  - celles sur le pipeline, le chargement et le schéma de l'entrepôt par **Audrey** ;
  - celles sur la qualité (profils, tests, données personnelles) par **Melvyn** ;
  - celles sur la gestion du projet (journal, README, spec, planning) par **Aissatou** ;
  - Melvyn valide en plus chaque nouvelle source et vérifie que les tests ont tourné ;
  - personne ne valide sa propre pull request : un autre membre la relit.
- **Raison :** suivre la consigne de la professeure, et faire relire chaque travail par la personne qui connaît le mieux son domaine.
- **Ce que la décision coûte :** chaque membre doit relire les pull requests de son domaine ; une pull request peut attendre si son responsable est absent.
- **Auteurs :** décision du groupe, sur consigne de la professeure.
- **Ticket :** #71

---

## D016 – Branches d'équipe `modelisation` et `qualite`

- **Date :** 2026-11-19
- **Contexte :** depuis D004, le groupe travaille en deux équipes : Modélisation (Audrey, Aissatou) et Qualité (Melvyn, Jane). Jusqu'ici, toutes les branches de tâches partent de `documentation`, ce qui convient aux documents. À partir du milestone V0, les équipes vont aussi écrire du code (chargement des données, profils qualité) et travailler en parallèle.
- **Décision :**
  - deux branches d'équipe sont créées depuis `dev` : `modelisation` (Audrey, Aissatou) et `qualite` (Melvyn, Jane), après la fusion de `documentation` dans `dev` et l'ajout de l'environnement Python (#38) ;
  - chaque branche de tâche part de la branche de son domaine et y revient par pull request :
    - documents de gestion et de sources (journal, README, glossaire, fiches, inventaire, matrice) → `documentation` ;
    - schéma de l'entrepôt et chargement de la BDIFF → `modelisation` ;
    - profils qualité et chargement de la Météo des forêts → `qualite` ;
  - dans la spec, la partie 6 (architecture) est modifiée par l'équipe Modélisation sur `modelisation`, la partie 7 (qualité) par l'équipe Qualité sur `qualite`, et le reste par la cheffe de projet sur `documentation` ;
  - chaque branche de domaine est fusionnée dans `dev` par pull request en fin de semaine, puis `dev` dans `main` aux checkpoints ;
  - la validation des pull requests reste celle de D015.
- **Raison :** les deux équipes avancent en même temps sans toucher au travail de l'autre. Chaque fichier, et chaque partie de la spec, n'a qu'un seul chemin vers `dev`, ce qui évite les conflits. L'environnement est ajouté à `dev` avant la création des branches, pour que les deux équipes travaillent avec le même.
- **Ce que la décision coûte :** plus de branches à suivre. Chaque branche d'équipe doit récupérer régulièrement les nouveautés de `dev`, et chaque équipe ouvre une pull request de plus par semaine.
- **Auteurs :** décision du groupe.
- **Ticket :** #76

---

## D017 – Validation des nouvelles sources rendue à Jane

- **Date :** 2026-11-19
- **Contexte :** la validation des nouvelles sources relève du domaine de Jane, responsable sources. Pendant la panne de son ordinateur, elle était assurée par Melvyn (D004, D015). Jane a maintenant un nouvel ordinateur.
- **Décision :** cette règle **remplace ce point de D015** :
  - Jane valide chaque nouvelle source ;
  - Melvyn vérifie que les tests ont tourné ;
  - le reste de D015 est inchangé.
- **Raison :** rendre à chaque membre la validation de son domaine, dès que la cause de la répartition provisoire a disparu.
- **Ce que la décision coûte :** Jane relit davantage de pull requests ; Melvyn n'est plus le deuxième regard sur les nouvelles sources.
- **Auteurs :** décision du groupe.
- **Ticket :** #86

---

## D018 – DuckDB pour l'entrepôt plutôt que PostgreSQL

- **Date :** 2026-11-20
- **Contexte :** l'environnement Python du projet (ticket #38, PR #99) doit fournir un outil pour l'entrepôt, c'est-à-dire les couches silver et gold. Les deux options envisagées étaient PostgreSQL (une base de données avec un serveur) et DuckDB (une base SQL dans un seul fichier, sans serveur).
- **Décision :** l'entrepôt est une base **DuckDB** :
  - les couches silver et gold sont des tables DuckDB, construites par les scripts de `src/` à partir des fichiers bruts de `data/raw/` (couche bronze) ;
  - le fichier de l'entrepôt (`*.duckdb`) est exclu de Git : chaque membre le reconstruit sur son ordinateur en relançant les scripts ;
  - la version est fixée dans `requirements.txt` (`duckdb==2.0.0`).
- **Raison :**
  - pas de serveur à installer ni de mot de passe à gérer sur les quatre ordinateurs ;
  - DuckDB lit directement les fichiers des sources, y compris les `.csv.gz` de la Météo des forêts ;
  - les données brutes et l'entrepôt restent hors du dépôt public, ce qui respecte la licence de la BDIFF (D005) ;
  - tout le monde obtient les mêmes tables à partir des mêmes scripts, ce qui oblige à rendre le pipeline reproductible.
- **Ce que la décision coûte :** il n'y a pas de base partagée entre les membres : chacun a sa propre copie de l'entrepôt et doit relancer les scripts après chaque changement ; DuckDB est fait pour l'analyse sur un seul ordinateur, pas pour plusieurs utilisateurs qui écrivent en même temps (ce dont le projet n'a pas besoin).
- **Auteurs :** proposée par Audrey (PR #99), décision du groupe.
- **Ticket :** #100

---

## D019 – Streamlit pour la dataviz du projet, dans un dossier dataviz/

- **Date :** 2026-11-20
- **Contexte :** le module de datavisualisation évalue le pipeline, la dataviz et la proposition au client. La dataviz évaluée doit être disponible sur GitHub : l'enseignant clone le dépôt à partir du 6/12 (kit projet HETIC). Aucun outil n'est imposé ; Power BI est l'outil des exercices en cours.
- **Décision :**
  - le dashboard du projet est développé avec **Streamlit** (Python), avec **Plotly** pour les graphiques ;
  - Power BI reste l'outil des exercices du cours : les captures Power BI du 20/11 viennent de ces exercices ;
  - tout ce qui concerne la dataviz est rangé dans un dossier **`dataviz/`** à la racine du dépôt (code du dashboard, captures, export), comme le conseille le kit ;
  - `streamlit` et `plotly` seront ajoutés à `requirements.txt` au démarrage de la dataviz.
- **Raison :** Streamlit lit directement l'entrepôt DuckDB (D018) ; tout est du code dans le dépôt, donc vérifiable en le clonant, alors qu'un fichier Power BI ne s'affiche pas sur GitHub ; il fonctionne sous Windows et Mac ; le pipeline est déjà en Python. Un dossier unique permet à l'enseignant de trouver la dataviz tout de suite.
- **Ce que la décision coûte :** Streamlit demande plus de temps de prise en main que Power BI, car chaque graphique est codé ; des captures doivent être ajoutées pour que la dataviz soit visible sans lancer le code.
- **Auteurs :** dossier `dataviz/` proposé par Audrey, décision du groupe.
- **Ticket :** #103

---

## D020 – Réduction des questions, des hypothèses et des sources

- **Date :** 2026-11-20
- **Contexte :** les 11 questions du groupe (G1 à G11) sont trop nombreuses pour un tableau de bord, qui doit répondre à 3 questions avec 5 à 7 indicateurs (kit projet HETIC). En cours, il a été conseillé de les réduire par une analyse SWOT.
- **Décision :** à partir de l'analyse SWOT de `docs/perimetre-retenu.md` :
  - les 11 questions sont réduites à **6 questions retenues** (R1 à R6) : G1 et G10 fusionnées, G2 et G3 fusionnées, G4, G6 et G8 fusionnées, G5, G7 et G11 gardées, **G9 écartée** faute de données (D010) ;
  - **H6 est intégrée à H2** (la région et la France deviennent la référence) ; **H7 devient secondaire** ; les autres hypothèses sont gardées ;
  - **6 sources retenues** : BDIFF, Copernicus EWDS, Météo des forêts, Admin Express, BD Forêt V2, Données climatologiques ; **SIM2 et les Statistiques nationales des SDIS sont écartées** ; les Interventions SDIS servent seulement au contrôle de la complétude de la BDIFF.
- **Raison :** garder les questions dont les données sont solides et qui éclairent directement les deux décisions de la commande (où concentrer les moyens, à quel seuil déclencher) ; un tableau de bord efficace répond à peu de questions.
- **Ce que la décision coûte :** les créneaux horaires (G3) et la taille des feux (G6) ne sont plus que des éléments secondaires ; la question du délai des secours (G9) est abandonnée.
- **Auteurs :** réduction proposée par Aissatou, validée par le groupe.
- **Ticket :** #104

---

## D021 – Les 7 indicateurs du tableau de bord et la règle commune des périodes

- **Date :** 2026-11-20
- **Contexte :** le kit projet demande 5 à 7 indicateurs, chacun comparé à une référence. Après la réduction (D020), plusieurs KPI de la spec posaient problème : celui de H1 confirmait l'hypothèse quoi qu'il arrive (les 120 feux sont dans 85 communes sur 698), celui de H3 serait proche de 100 % en Côte-d'Or faute de feux, celui de H5 n'avait pas de définition de l'« indice bas », et les périodes changeaient d'un KPI à l'autre.
- **Décision :** le tableau de bord suit la fiche de cadrage (`docs/fiche-cadrage.md`) :
  - **7 indicateurs**, chacun rattaché à une des 3 questions du tableau de bord, comparé à une référence et affiché avec le nombre de feux sur lequel il est calculé :
    1. part des feux hors juin-septembre (R2, H4) ;
    2. jours de danger élevé du dernier été (R6, H9) ;
    3. taux de jours avec au moins un feu, par classe d'indice, en Côte-d'Or comparée à la région et à la France (R3, H2) ;
    4. part des feux partis par indice bas, IFM < 11,2 (R4, H5) ;
    5. feux par 100 km² de forêt, par commune (R1, H1) ;
    6. pour chaque seuil d'indice, part des jours de feu couverts et jours de dispositif par saison (R5, H2 et H3) ;
    7. part des communes à fort enjeu (R1, H8) ;
  - **règle commune des périodes** : 2015-2025 pour les indicateurs qui comptent des feux (les feux d'avant 2015 sont mal saisis, d'après la fiche BDIFF) ; 1997-2026 pour l'indicateur qui n'utilise que l'indice (30 étés, une normale climatique) ;
  - les tests statistiques restent dans les fiches indicateur ; le tableau de bord montre une valeur simple et sa référence ;
  - H7 reste une analyse secondaire.
- **Raison :** des indicateurs qui peuvent vraiment confirmer ou infirmer les hypothèses, lisibles par le SDIS, et comparables entre eux parce qu'ils portent sur la même période.
- **Ce que la décision coûte :** les années 2006-2014 ne sont plus utilisées pour les indicateurs principaux ; les fiches indicateur et la spec doivent être mises à jour ; le téléchargement de l'IFM doit couvrir toute l'année et la France (#114).
- **Auteurs :** liste proposée par Jane dans la fiche de cadrage (PR #123), relue par Melvyn et Aissatou.
- **Ticket :** #126

---

## D022 – Périmètre de l'entrepôt : la France métropolitaine, sans l'outre-mer

- **Date :** 2026-11-20
- **Contexte :** l'export de la BDIFF couvre toute la France, outre-mer compris : départements `971`, `972`, `974` et `976`, avec des codes de 3 caractères. La Météo des forêts ne couvre que les 96 départements de métropole, et la spec fixe le code département à 2 caractères. Il fallait décider si l'outre-mer entre dans l'entrepôt (schéma v0, ticket #41).
- **Décision :**
  - l'outre-mer est écarté dès la couche silver : il reste dans les fichiers bruts (bronze), mais aucune table silver ou gold ne le contient ;
  - la « France » de référence des indicateurs (R3, H2) est la **France métropolitaine** (96 départements, Corse comprise) ;
  - le code département reste du texte de 2 caractères (`01`, `21`, `2A`), et une contrainte de la base le vérifie.
- **Raison :** la Météo des forêts, qui sert à vérifier la traduction de l'IFM en niveaux (D008), n'existe pas en outre-mer. Les climats tropicaux ne sont pas comparables à la Côte-d'Or. On garde ainsi une seule règle pour le code département.
- **Ce que la décision coûte :** les feux d'outre-mer ne sont pas comptés dans la comparaison avec la France. Il faut toujours écrire « France métropolitaine » dans les indicateurs et le dashboard, et non « France ».
- **Auteurs :** proposée par Audrey, validée par Audrey et Aissatou (équipe Modélisation).
- **Ticket :** #41

---

## D023 – La dimension des communes couvre toute la métropole

- **Date :** 2026-11-20
- **Contexte :** la table `dim_commune` décrit les communes (code INSEE, population, surface, forêt). La BDIFF contient des feux dans toute la France, mais la BD Forêt V2 n'a été téléchargée que pour la Côte-d'Or. Il fallait choisir entre la Côte-d'Or seule, la région ou toute la métropole.
- **Décision :**
  - `dim_commune` contient **toutes les communes de France métropolitaine**, dans l'édition la plus récente d'Admin Express ;
  - la surface de forêt (`surface_foret_km2`, `part_foret`) n'est remplie que pour la **Côte-d'Or**, et reste vide ailleurs ;
  - les codes de communes disparus après une fusion passent par la table `passage_commune`, construite en comparant Admin Express 2017 et l'édition récente.
- **Raison :** chaque feu de la BDIFF doit trouver sa commune, sinon la clé étrangère `code_insee` de `fait_feu` échoue pour la région et la France, alors que ces feux servent de référence (D007). Les questions sur la forêt (R1, H1, H8) ne portent que sur la Côte-d'Or.
- **Ce que la décision coûte :** il faut télécharger Admin Express pour toute la métropole (environ 35 000 communes), et pas seulement pour la Côte-d'Or. Un indicateur de forêt calculé hors de la Côte-d'Or serait faux : la colonne vide doit l'empêcher.
- **Auteurs :** proposée par Audrey, validée par Audrey et Aissatou (équipe Modélisation).
- **Ticket :** #41

---

## D024 – La couche silver garde le grain le plus fin de chaque source

- **Date :** 2026-11-20
- **Contexte :** la première proposition de la spec (partie 6) ramenait l'IFM et la météo à un département pour un jour dès la couche silver (`fait_danger_jour`, `fait_meteo_jour`). Mais les KPI dépendent de réglages à faire varier pour tester leur solidité : seuil d'IFM (21,3 ou 30), moyenne ou maximum des mailles, période (2006, 2015 ou 2020 à 2025).
- **Décision :**
  - en silver, chaque source garde son grain d'origine : **une maille pour un jour** pour l'IFM (`fait_ifm_jour`), **une station pour un jour** pour la météo (`fait_meteo_jour`), **un feu** pour la BDIFF (`fait_feu`) ;
  - les mailles et les stations sont rattachées aux départements et aux communes **par la carte, une seule fois**, dans les dimensions `dim_maille` et `dim_station` ;
  - les résumés par département et par jour, et les classes de danger, sont calculés en **gold** (`gold_departement_jour`, `gold_ete_departement`) ;
  - le décalage de la Météo des forêts (pour un feu du jour J, `niveau_j1` du bulletin de J-1, D008) est fait **une seule fois**, au chargement de `fait_mdf_jour`, et contrôlé par une contrainte de la base.
- **Raison :** on peut refaire chaque KPI avec d'autres réglages sans recharger les sources, et vérifier que la conclusion tient. On peut aussi retrouver la station la plus proche d'un feu (H5). Faire le décalage de la Météo des forêts une seule fois évite l'erreur la plus facile à faire sur la question du seuil.
- **Ce que la décision coûte :** le silver est plus volumineux (environ 4 millions de lignes pour l'IFM en métropole sur 2015-2025, période fixée par D021). Il faut une étape gold de plus avant le dashboard. C'est un écart avec la première proposition de la spec, qui a été mise à jour (partie 6).
- **Auteurs :** proposée par Audrey, validée par Audrey et Aissatou (équipe Modélisation).
- **Ticket :** #41

---

## D025 – Les 30 étés de l'indicateur 2 vont de 1996 à 2025

- **Date :** 2026-11-28
- **Contexte :** D021 fixe la période de l'indicateur 2 (R6, H9) à 1997-2026 : 30 étés, de juin à septembre. Au chargement de l'IFM (#114), le catalogue de Copernicus EWDS montre que la réanalyse **consolidée** s'arrête au **31/08/2026** : septembre 2026 n'existe qu'en version **intermédiaire**, moins contrôlée. De plus, Copernicus a suspendu les mises à jour du jeu depuis le 16/11/2026, jusqu'à nouvel ordre. L'été 2026 est donc incomplet en réanalyse consolidée, et on ne sait pas quand il le sera.
- **Options étudiées :**
  - **1997-2026, avec septembre 2026 en version intermédiaire :** garde la période de D021, mais mélange deux versions de l'indice dans la même série, juste sur le dernier été, celui qui pèse le plus dans la tendance ;
  - **1997-2025 :** que des données consolidées, mais seulement 29 étés, ce qui n'est plus une normale climatique (30 ans, règle de l'Organisation météorologique mondiale) ;
  - **1996-2025 :** que des données consolidées, et toujours 30 étés.
- **Décision :** **approximer**. Les 30 étés de l'indicateur 2 vont de **1996 à 2025**, tous en réanalyse consolidée. Le « dernier été » affiché par le tableau de bord est donc l'**été 2025**. Le script de chargement télécharge la région de 1996 à 2026 : 2026 (janvier à août) sert seulement au contrôle de l'IFM avec la Météo des forêts (2024-2026, D008). Elle n'entre dans aucun indicateur : les indicateurs 3, 4 et 6 comptent des feux sur 2015-2025 (D021), et la BDIFF n'est pas publiée pour 2026.
- **Raison :** on garde la durée d'une normale climatique et une seule version de l'indice sur toute la série. Pour un test de tendance (Mann-Kendall), un changement de version sur le dernier point pourrait créer une hausse ou une baisse artificielle.
- **Ce que la décision coûte :** l'été 2026 n'est pas dans la tendance ni dans le « dernier été » du tableau de bord, alors que la commande porte sur la saison 2027. Il faut le dire au SDIS : ce manque vient de Copernicus, pas d'un choix de l'équipe. La période 1997-2026 de D021 est remplacée par 1996-2025 pour l'indicateur 2 seulement. La spec (H9) et la fiche indicateur de G11 doivent être mises à jour. Si Copernicus publie septembre 2026 en version consolidée avant le rendu, on pourra revenir à 1997-2026 : il suffira de relancer le chargement de 2026 (`--force`).
- **Auteurs :** proposée par Audrey (équipe Modélisation), validée par Aissatou et Melvyn (fiche indicateur de G11).
- **Ticket :** #114

---

## D026 – Les feux dont la commune est introuvable gardent leur département

- **Date :** 2026-12-03
- **Contexte :** en construisant la couche silver (#174), 207 feux de métropole sur 2015-2025 (487 sur 2006-2025) ont dans la BDIFF un code de commune absent de l'édition 2026 d'Admin Express ; 93 (sur 2015-2025) se retrouvent par `passage_commune` (D023, édition 2017), 114 restent introuvables (#168). Ces 114 feux portent **58 codes de commune distincts** (281 feux et 110 codes distincts sur 2006-2025). Recherche de la cause : ces codes n'existent **ni** dans l'édition 2026, **ni** dans l'édition 2017 d'Admin Express — ce qui va avec une commune fusionnée **avant** 2017, première édition d'Admin Express COG (limite déjà notée dans le profil qualité d'Admin Express, #119), puisque la table de passage, construite entre 2017 et 2026, ne peut pas couvrir une fusion antérieure. **Cause la plus probable, à confirmer** : ce n'est pas une preuve, un code pourrait aussi être mal saisi dans la BDIFF ; aucune source du périmètre retenu (D020) ne donne l'historique des communes d'avant 2017. Un seul département concentre une bonne partie des cas : la Lozère porte 17 des 58 codes (60 des 114 feux sur 2015-2025 ; 21 codes et 110 feux sur 2006-2025) — un peu plus de la moitié des feux, pas la quasi-totalité des codes. Aucun de ces feux n'est en Côte-d'Or.
- **Décision :** **approximer**. Le feu est gardé, mais `fait_feu.code_insee` reste vide (`NULL`) : il compte dans les indicateurs par département qui utilisent les feux (R3, R4, R5, via `code_departement`, toujours renseigné depuis la BDIFF), mais pas dans ceux par commune (R1, H1, H8, qui filtrent sur `code_insee`). R6 (H9) ne compte pas de feux : il n'est pas concerné. `src/schema_silver.sql` retire la contrainte NOT NULL de `code_insee` (elle garde sa clé étrangère vers `dim_commune`, qui autorise les valeurs vides).
- **Raison :** supprimer ces feux fausserait les indicateurs par département (surtout en dehors de la Côte-d'Or) ; leur inventer une commune serait faux ; retrouver leur commune d'avant 2017 demanderait une source hors du périmètre retenu (D020). Le compromis garde le feu là où sa donnée est fiable (le département), et l'écarte seulement là où elle ne l'est pas (la commune).
- **Ce que la décision coûte :** `fait_feu.code_insee` peut être vide : toute requête sur la commune doit filtrer `code_insee IS NOT NULL` ou accepter ce vide (comme les clés étrangères nulles le permettent déjà). Aucun effet sur la Côte-d'Or (0 feu concerné) ni sur les indicateurs de la commande.
- **Auteurs :** proposée par Audrey (équipe Modélisation) ; relecture Melvyn et Aissatou (#191).
- **Ticket :** #168

---

## D027 – La définition de la forêt (H1, G10) exclut les peupleraies

- **Date :** 2026-12-07
- **Contexte :** le profil qualité de la BD Forêt V2 (#120) relève que `TFV_G11` compte les **peupleraies** à part, ni « forêt fermée » ni « forêt ouverte ». À la lettre, les fiches H1 et G10 ne retiennent que les 8 libellés « Forêt fermée … » et « Forêt ouverte … » : les peupleraies en sont donc exclues, sauf décision contraire de l'équipe Modélisation. En Côte-d'Or : 759 zones, 2 645 ha (0,8 % de la forêt).
- **Décision :** les peupleraies sont **exclues** de la définition de la forêt utilisée par `dim_commune.surface_foret_km2` (et donc par H1 et H8). Le chargement de la couche silver (`src/construire_silver.py`, #174) ne garde que les 8 libellés `TFV_G11` de forêt fermée et ouverte avant de calculer la surface de forêt de chaque commune.
- **Raison :** suivre la lettre des fiches, écrites avant que le profil qualité ne précise ce cas particulier ; l'effet est faible (0,8 % de la forêt de Côte-d'Or), donc le choix ne change pas la conclusion des indicateurs.
- **Ce que la décision coûte :** une commune à peupleraies (culture de bois, souvent en bord de rivière) compte un peu moins de forêt qu'avec la définition large. Vérifié : la surface de forêt des 698 communes (3 377,6 km²) correspond à la mesure du profil qualité sans les peupleraies.
- **Auteurs :** proposée par Jane (profil qualité, #120), appliquée par Audrey (équipe Modélisation, #174).
- **Ticket :** #120

---

## D028 – Les doubles saisies possibles de la BDIFF sont marquées, pas retirées

- **Date :** 2026-12-07
- **Contexte :** le profil qualité de la BDIFF (#42) relève 75 groupes de feux à la même commune et à la même minute, dont toutes les colonnes sont identiques sauf le numéro (1 054 feux au total dans le groupe le plus large de complétude, 155 feux dans ces 75 groupes précis ; 2 feux en région, 0 en Côte-d'Or). Le schéma n'avait pas de colonne pour les repérer, et les tests de la couche silver (#175) ont signalé ce point en attente de décision.
- **Décision :** une colonne `fait_feu.doublon_possible` (booléen) marque ces feux, calculée avec la même règle que le profil qualité. Les feux ne sont **pas retirés** : ils restent dans `fait_feu`, comme toute la donnée brute (D005).
- **Raison :** on ne sait pas si ce sont deux feux réels partis à la même minute dans la même commune, ou une double saisie : les retirer risquerait de perdre un vrai feu, les garder sans les marquer empêcherait de tester l'effet sur les indicateurs. La colonne laisse chaque indicateur choisir, au cas par cas, de les compter ou non.
- **Ce que la décision coûte :** aucun effet sur la Côte-d'Or (0 feu concerné). Pour la région ou la France, un indicateur qui compte les feux sans regarder cette colonne peut compter deux fois un même feu saisi deux fois ; à vérifier dans les fiches indicateur si un KPI porte sur la région ou la France.
- **Auteurs :** proposée par Audrey (équipe Modélisation), à la demande du profil qualité de Melvyn (#42) et des tests de Melvyn (#175).
- **Ticket :** #175

---

## D029 – Les mailles de l'IFM hors de France métropolitaine sont gardées

- **Date :** 2026-12-07
- **Contexte :** la zone « France » de Copernicus EWDS (#114) est un rectangle qui déborde des frontières, et couvre donc des mailles de pays voisins (Espagne, Italie, Suisse, Allemagne, Belgique, Royaume-Uni) et de la mer. L'IFM y est calculé normalement (ce n'est pas une valeur absente, contrairement aux mailles en mer). `dim_maille` et `fait_ifm_jour` les gardent toutes depuis le début (schéma v0, #41 ; chargement, #174), mais ce choix n'avait jamais été écrit comme décision : les tests de la couche silver (#175) l'ont relevé comme point à trancher.
- **Décision :** les mailles hors de France métropolitaine sont **gardées** dans `dim_maille` et `fait_ifm_jour`, avec `code_departement` vide (`NULL`). Rien ne change dans le chargement : cette décision documente un choix déjà en place.
- **Raison :** les écarter demanderait un filtre de plus (par exemple sur le contour de la France), pour un gain nul : aucun indicateur ne lit l'IFM sans joindre `dim_maille` sur `code_departement`, donc une maille sans département n'est déjà comptée nulle part. Les garder évite aussi de perdre des lignes si un indicateur futur avait besoin d'une comparaison avec un pays voisin.
- **Ce que la décision coûte :** `fait_ifm_jour` est plus volumineux que le strict nécessaire pour la France (9,8 millions de lignes contre environ 5,5 millions en ne gardant que les mailles françaises, #175). Sans effet sur un indicateur du tableau de bord, qui filtrent tous par département.
- **Auteurs :** proposée par Audrey (équipe Modélisation), à la demande des tests de Melvyn (#175).
- **Ticket :** #175

---

## D030 – Les dates des objectifs SMART suivent ce dont chaque hypothèse dépend

- **Date :** 2026-12-08
- **Contexte :** les objectifs SMART de la spec (partie 3) avaient des dates dépassées : 27/11/2026 pour H4 et H7, 04/12/2026 pour les autres. Le 02/12, le groupe a décalé la couche silver et ses tests de V1 à V2, et avec eux les objectifs SMART : 06/12 pour H4 et H7, 08/12 pour les autres. Le 08/12, seules H4 et H7 étaient calculées (PR #193 et #195) : H2, H3 et H5 attendent le modèle de l'analyse et l'indicateur 6, H1, H8 et H9 attendent la couche gold, pas encore commencée.
- **Décision :** les dates sont fixées selon ce dont chaque hypothèse dépend : **06/12** pour H4 et H7 (dates tenues) ; **09/12** pour H2, H3 et H5 (modèle de l'analyse) ; **10/12** pour H1, H8 et H9 (couche gold). La spec (partie 3 et planning) porte ces dates.
- **Raison :** un objectif SMART dont on sait déjà que la date ne sera pas tenue n'est plus réaliste (le « R » de SMART), et ne permet plus de dire à la fin si l'objectif est atteint ou non.
- **Ce que la décision coûte :** il ne reste qu'un jour entre les dernières dates (10/12) et le rendu (11/12) pour écrire les recommandations et le ROI à partir de H1, H8 et H9. Si la couche gold prend du retard, ces trois hypothèses ne seront pas tranchées à temps : la recommandation le dira comme une limite, sans avancer de résultat non calculé.
- **Auteurs :** décalage de V1 à V2 décidé par le groupe le 02/12 ; nouvelles dates proposées par Aissatou le 08/12.
- **Ticket :** #188

---

## D031 – Un seuil d'IFM se nomme par sa valeur et sa couleur de la Météo des forêts

- **Date :** 2026-12-08
- **Contexte :** D008 traduit l'IFM de Copernicus en classes d'EFFIS (faible < 11,2 ; modéré 11,2 à 21,3 ; élevé 21,3 à 38 ; très élevé ≥ 38) et prévoyait de vérifier cette traduction avec les niveaux officiels de la Météo des forêts, que lit le SDIS (1 vert, 2 jaune, 3 orange, 4 rouge). Le contrôle a été fait sur tous les jours publiés du 4 juin 2024 au 31 août 2026 (dernier jour d'IFM chargé), soit 24 600 départements-jours dans 93 départements, en comparant l'IFM moyen de chaque département au niveau du même jour (exploration de la Météo des forêts, `notebooks/exploration_meteo_des_forets.ipynb`, Melvyn ; même constat de Jane sur la Côte-d'Or en 2026) :

  | IFM du jour | Jours comparés (France) | Jaune ou plus | Orange ou plus | Côte-d'Or : jaune ou plus, orange ou plus |
  |---|---|---|---|---|
  | < 11,2 | 15 030 | 2 % | 0 % | 0 %, 0 % (204 jours) |
  | 11,2 à 21,3 | 4 973 | 25 % | 1 % | 11 %, 0 % (56 jours) |
  | **21,3 à 30** | 2 384 | **76 %** | **4 %** | 73 %, 2 % (41 jours) |
  | 30 à 38 | 1 297 | 98 % | 21 % | 94 %, 6 % (16 jours) |
  | ≥ 38 | 916 | 100 % | 66 % | 100 %, 78 % (18 jours) |

  La classe « élevé » d'EFFIS commence donc à un jour **jaune**, pas orange : seuls 4 % des jours à IFM de 21,3 à 30 sont orange. L'orange ne devient majoritaire qu'à partir de 38.
- **Décision :**
  1. Dans les fiches, le gold, le tableau de bord et la présentation, un seuil s'écrit **par sa valeur d'IFM et la couleur la plus fréquente** de la Météo des forêts : « IFM 21,3 (plutôt jaune) », « IFM 30 (jaune, parfois orange) », « IFM 38 (plutôt orange) ». On n'écrit jamais « danger élevé » ou « élevé » seul pour 21,3.
  2. L'« indice bas » (IFM < 11,2) s'affiche avec la mention « (vert) ».
  3. Le gold prévoit au moins les seuils **21,3, 30 et 38** et garde l'IFM brut, pour que le tableau des seuils (indicateur 6) puisse les comparer.
  4. Les classes d'EFFIS restent la référence de calcul (D008) ; seule leur présentation change.
- **Raison :** le SDIS raisonne en couleurs. Lui recommander de déclencher le dispositif « à partir du danger élevé » lui ferait comprendre « à partir de l'orange », alors que l'IFM de 21,3 correspond à des jours jaunes : il déclencherait beaucoup plus tard que ce que l'analyse recommande.
- **Ce que la décision coûte :** les fiches indicateur et les visuels qui écrivent « danger élevé » pour 21,3 sont à reprendre (indicateurs 2, 3 et 6). La correspondance repose sur deux étés et demi (la Météo des forêts n'existe que depuis 2024, de juin à octobre, et l'IFM chargé s'arrête au 31 août 2026) et sur peu de jours en Côte-d'Or (16 à 56 jours par classe) : c'est une tendance, pas une équivalence exacte, d'où « plutôt » dans les libellés.
- **Auteurs :** Melvyn, à la demande d'Aissatou, à partir de son contrôle sur la France et de celui de Jane sur la Côte-d'Or.
- **Ticket :** #220

---

## D032 – La problématique est écrite après les hypothèses et les indicateurs

- **Date :** 2026-12-08
- **Contexte :** la démarche part normalement de la problématique, puis descend vers les objectifs SMART, les hypothèses et les indicateurs. Le groupe a travaillé dans l'autre sens : les hypothèses et leurs objectifs SMART (spec, partie 3), puis les indicateurs (fiche de cadrage et fiches indicateur) ont été écrits d'abord, sans problématique formulée. Le formateur a relevé cette étape sautée le 08/12/2026.
- **Décision :** la problématique est écrite après coup dans le diagnostic du dossier KPI ([`kpi/diagnostic.md`](../kpi/diagnostic.md), partie 1), à partir des deux questions de la commande : P1, le moment (à partir de quel niveau d'indice déclencher le dispositif renforcé) ; P2, le lieu et la période (où et quand concentrer les moyens). Les hypothèses et les indicateurs ne sont pas réécrits : chacun est rangé sous P1 ou P2, pour vérifier qu'il y répond. Les objectifs SMART de la spec sont ensuite rattachés à P1 ou P2 et mis en accord avec leurs fiches (#188).
- **Raison :** refaire les hypothèses et les indicateurs à trois jours du rendu (11/12) retarderait le reste du dossier KPI sans changer le fond : chaque hypothèse et chaque indicateur se range sans difficulté sous l'une des deux questions.
- **Ce que la décision coûte :** la démarche n'a pas suivi l'ordre attendu (problématique, puis hypothèses) ; c'est dit dans le diagnostic plutôt que caché. Si un indicateur ne s'était rangé sous aucune des deux questions, il aurait fallu le justifier ou le retirer tard : ce n'est pas arrivé.
- **Auteurs :** Aissatou, à partir d'une proposition d'Audrey, suite à la remarque du formateur.
- **Ticket :** #229

---

## D033 – Le dossier KPI est rangé dans `kpi/`, le glossaire et le journal restent dans `docs/`

- **Date :** 2026-12-08
- **Contexte :** la consigne du dossier KPI demande un dossier `kpi/` à la racine du dépôt, et que chaque information n'y soit écrite qu'une seule fois. Une partie de ce qu'elle demande existait déjà ailleurs : les 8 fiches indicateur dans `docs/indicateurs/`, le glossaire et le journal des décisions dans `docs/`. Le groupe a demandé à la formatrice où les ranger (08/12/2026).
- **Décision :** tout ce qui concerne les indicateurs, les KPI, le ROI et le classement des objectifs va dans `kpi/`. Les 8 fiches indicateur sont **déplacées** de `docs/indicateurs/` vers `kpi/indicateurs/` (avec `git mv`, sans changer leur contenu), et non recopiées. Le glossaire et le journal **restent dans `docs/`**, car ils servent à tout le projet ; le diagnostic ([`kpi/diagnostic.md`](../kpi/diagnostic.md)) fait un lien vers eux, sans `README` dans `kpi/`. Les décisions liées au dossier KPI continuent d'être écrites dans ce journal. Le `README` à la racine reste la porte d'entrée du dépôt et pointe vers `kpi/`.
- **Raison :** c'est la réponse de la formatrice ; déplacer plutôt que recopier respecte la règle « chaque information s'écrit une seule fois » et garde l'historique de chaque fiche.
- **Ce que la décision coûte :** les liens vers `docs/indicateurs/` ont été mis à jour (`README.md`, spec, fiche de cadrage) ; une ligne de la spec (partie 3) sera mise à jour avec les dates SMART (#188), pour éviter un conflit. Une branche qui modifiait une fiche dans l'ancien dossier devrait être reprise : aucune n'était ouverte au moment du déplacement.
- **Auteurs :** Aissatou, d'après la réponse de la formatrice.
- **Ticket :** #223

---

## D034 – L'historique retenu pour estimer le bruit des indicateurs

- **Date :** 2026-12-08
- **Contexte :** la consigne du dossier KPI (parties D et H) demande, pour chaque indicateur, le bruit (la variation habituelle d'une année à l'autre), l'historique retenu pour l'estimer et la raison de ce choix, et de consigner ce choix dans le journal. Chaque fiche indicateur l'a écrit dans sa ligne Bruit (#234, #237, #240) ; cette décision rassemble la règle commune.
- **Décision :**
  1. **Les indicateurs qui comptent des feux** (1, 3, 4, 5, 6, 7 et H7) : historique **2015-2025**, la règle commune des périodes (D021). Une année qui compte trop peu de feux ou de jours pour donner une part stable est écartée du calcul du bruit, avec le seuil écrit dans la fiche (moins de 20 feux, ou moins de 20 ou 30 départements-jours).
  2. **L'indicateur 2**, qui n'utilise que l'IFM : les **30 étés 1996-2025** (D025), la durée d'une normale climatique.
  3. **La tendance est vérifiée d'abord** (test de Mann-Kendall) : s'il y en a une, le bruit est l'écart de chaque année à la tendance (pente de Sen, indicateur 2) ; sinon, l'écart à la moyenne.
  4. **Quand la Côte-d'Or a trop peu de feux** (0 à 42 par an), le bruit est mesuré dans la **région** (indicateurs 3 et H7, comme D007), ou déclaré **non estimable** en Côte-d'Or, avec la raison (indicateurs 1, 5 et 7) ; l'indicateur se lit alors sur les 11 années réunies, et l'alerte porte sur un nombre plus stable que la part (indicateurs 1 et 4).
- **Raison :** les feux d'avant 2015 sont mal saisis (fiche BDIFF) ; une même période pour tous les indicateurs les rend comparables ; pour l'IFM, seul en cause pour l'indicateur 2, 30 étés couvrent les étés extrêmes (2003, 2019) sans être dominés par une série chaude récente.
- **Ce que la décision coûte :** avec 11 années et peu de feux, le bruit de plusieurs indicateurs n'est pas estimable en Côte-d'Or : leur seuil d'alerte est fixé sur la région ou sur un nombre de feux, pas sur la valeur affichée au SDIS.
- **Auteurs :** Jane, à partir des lignes Bruit des fiches indicateur (Melvyn, Audrey, Aissatou, Jane).
- **Ticket :** #261

---

## D035 – Les recommandations écartées ou abandonnées

- **Date :** 2026-12-09
- **Contexte :** la réponse à la direction ([`kpi/recommandations.md`](../kpi/recommandations.md)) retient quatre recommandations, une par objectif (O1 à O4). D'autres pistes venaient de la commande, des questions de départ ou des hypothèses ; la réponse doit dire pourquoi elles ne sont pas proposées au SDIS 21.
- **Décision :**
  1. **Renforcer le dispositif le week-end et les jours fériés : écartée.** L'hypothèse H7 n'est pas confirmée : sur 2015-2025, 26,3 % des feux de Côte-d'Or sont partis un week-end ou un jour férié, plutôt moins que les 29,6 % attendus avec le calendrier et la saison (fiche H7). Aucun objectif n'en découle (objectifs, Q7).
  2. **Juger la rapidité d'arrivée des secours (question G9) : abandonnée.** L'heure d'arrivée des secours n'est pas dans les sources ouvertes ; demandée au SDIS 21, elle n'a pas été fournie avant le milestone V1 (D010).
  3. **Déclencher le dispositif d'été au seul calendrier, sans l'indice : écartée tant que le modèle (#264) n'a pas conclu.** L'indice annonce les jours de feu (condition 1 du verdict, remplie) et le lien tient probablement à saison égale (condition 2, probable). Si le modèle montre que l'IFM n'apporte plus rien une fois le mois, l'année et le département pris en compte, cette piste remplace la recommandation 1, et la réponse à la direction est revue.
- **Raison :** une recommandation n'est proposée au SDIS que si elle repose sur un résultat (hypothèse confirmée ou indicateur calculé) ; une piste sans donnée ou contredite par les données serait une action sans fondement.
- **Ce que la décision coûte :** le SDIS ne reçoit aucune recommandation sur les week-ends ni sur la rapidité des secours ; la piste du calendrier reste ouverte jusqu'au modèle, et la recommandation 1 peut encore changer.
- **Auteurs :** Jane, à partir du diagnostic, des objectifs et du classement (Aissatou, Melvyn, Audrey, Jane).
- **Ticket :** #280

---

## D036 – La couche gold compte 3 tables ; `gold_ete_departement` n'existe pas

- **Date :** 2026-12-09
- **Contexte :** le schéma v0 (#41) prévoyait 3 tables gold : `gold_departement_jour`, `gold_commune` et `gold_ete_departement`. En construisant la couche gold (#269), ce plan a été revu : les 8 fiches indicateur, écrites depuis, font toutes varier au moins un paramètre (seuil d'IFM, définition de l'été, moyenne ou maximum des mailles…), et plusieurs (1, 4, 5, la fiche G3 pour H7) repartent d'un feu enrichi des mêmes champs (mois, jour férié, EPCI, IFM du département ce jour-là), que chaque script recalculait à sa façon dans les notebooks d'exploration.
- **Décision :** la couche gold compte **3 tables**, différentes du plan v0 : `gold_departement_jour` (un département et un jour, agrandie à tous ceux qui ont une maille d'IFM, pas seulement la Bourgogne-Franche-Comté, pour les indicateurs 3 et 6), `gold_commune` (une commune, avec l'EPCI ajouté à `dim_commune`, #269/#275) et **`gold_feu`** (un feu, nouvelle table). **`gold_ete_departement` n'est pas construite** : un été se calcule depuis `gold_departement_jour` (regrouper les jours de juin à septembre d'une année, compter ceux au-dessus du seuil choisi), ce qui garde le choix du seuil d'IFM (21,3 ou 30) pour l'indicateur 2, au lieu de le figer dans la table.
- **Raison :** D024 fixe la règle (le silver, et donc tout ce qui en dépend directement, garde le grain le plus fin pour laisser varier les paramètres) ; une table `gold_ete_departement` à seuil fixé l'aurait enfreinte pour l'indicateur 2 comme la première proposition du schéma l'avait fait pour le silver. `gold_feu` évite que les indicateurs 1, 4, 5 et H7 refassent chacun les mêmes jointures (mois, jour férié, IFM du jour), avec le risque de ne pas obtenir le même résultat.
- **Ce que la décision coûte :** le plan v0 du schéma (docs/schema-entrepot.md, partie 5) est mis à jour en même temps que cette décision ; une personne qui chercherait encore `gold_ete_departement` ne la trouvera pas. Vérifié : les chiffres déjà obtenus par calcul d'exploration dans les 8 fiches indicateur sont retrouvés à l'identique depuis les 3 tables gold.
- **Auteurs :** proposée par Audrey (équipe Modélisation, #269), choix laissé libre par le groupe tant que chaque indicateur se calcule depuis la gold.
- **Ticket :** #269

---

## D037 – Surveiller 3 secteurs et non 157 communes

- **Date :** 2026-12-10
- **Contexte :** la recommandation 3 de la réponse à la direction ([`kpi/recommandations.md`](../kpi/recommandations.md)) proposait de faire passer les patrouilles des jours de dispositif par les 157 communes à fort enjeu (indicateur 7). À la relecture, la formatrice l'a jugée inapplicable en l'état : il faudrait de l'ordre de 157 équipes d'au moins 2 pompiers pour être présent partout, et la somme des 11 ans peut venir de quelques années exceptionnelles. Vérifié sur la couche silver (2015-2025) : seules 35 des 157 communes ont eu au moins un feu, et 35 de leurs 55 feux sont partis en 2020 et 2022, deux années sèches.
- **Décision :**
  1. **La recommandation 3 vise les 3 EPCI que l'indicateur 5 retient** (nettement plus de feux qu'attendu pour leur surface de forêt, test de Poisson avec correction de Benjamini-Hochberg) : Dijon Métropole, la CA Beaune, Côte et Sud et la CC de Gevrey-Chambertin et de Nuits-Saint-Georges. Ils ont eu 59 des 118 feux (5,4 par an), autant que le reste du département. Les jours de dispositif, une patrouille tourne dans chaque secteur : une patrouille de plus que les 2 comptées dans le prix d'une journée, soit environ 425 € par jour et 11 000 € par été (même base que les 850 €, [ROI](../kpi/roi.md)).
  2. **La piste « déclencher au calendrier, sans l'indice » (D035, point 3) est écartée pour de bon** : le modèle (#264) a conclu que l'indice reste lié aux jours de feu à saison égale ; sur 2023-2025, le calendrier seul aurait couvert 8,1 % des jours de feu, le calendrier et l'IFM 30,2 %.
- **Raison :** une recommandation doit résumer un résultat déjà montré, sans idée nouvelle. Les 3 EPCI sont le résultat de l'indicateur 5, déjà calculé et montré ; ils ont des feux d'une année sur l'autre (6 ou 7 années sur les 9 où la Côte-d'Or en a eu), et 3 patrouilles se chiffrent, là où 157 communes ne peuvent pas être couvertes.
- **Ce que la décision coûte :** les communes à fort enjeu hors de ces 3 secteurs ne sont plus visées ; ces secteurs ont eux aussi leurs feux surtout les années sèches (36 de leurs 59 feux en 2020 et 2022) ; l'objectif O3 est réécrit sur les 3 secteurs (Aissatou, objectifs, classement et jeu d'indicateurs).
- **Auteurs :** Jane, avec Aissatou (objectif O3), après la relecture de la formatrice.
- **Ticket :** #301
