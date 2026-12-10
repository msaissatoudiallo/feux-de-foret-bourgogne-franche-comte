# Objectifs

- **Rédigé par :** Aissatou, le 2026-12-08
- **Statut :** proposition du groupe, à valider avec la direction du SDIS 21
- **Ticket :** #253
- **Pour lire ce dossier :** commencer par le [diagnostic](diagnostic.md) (problématique P1 et P2, hypothèse stratégique) ; le sens des mots est dans le [glossaire](../docs/glossaire.md), chaque choix dans le [journal des décisions](../docs/journal-decisions.md).

Partie B de la consigne du dossier KPI. La problématique (diagnostic, partie 1) se découpe en **questions analytiques**, une par hypothèse. Leurs réponses servent des **objectifs du SDIS 21**, écrits sous la forme action → objectif → SMART. Ce sont les objectifs du SDIS, pas les tâches du groupe : chacun dit ce que le SDIS fait, ce qu'il vise, et à quel chiffre il saura s'il l'a atteint.

## 1. Les questions analytiques

Une question par hypothèse, avec le même numéro (Q2 répond à H2). Chaque question est **atomique** : une seule chose à mesurer, sur un lieu et une période. Elle vient d'une des questions réduites R1 à R6 (D020) et se range sous P1 (le moment) ou P2 (le lieu et la période).

| Q | Question | Vient de | Problématique | Indicateur |
|---|---|---|---|---|
| Q1 | Sur 2015-2025, quels EPCI de Côte-d'Or ont plus de feux par 100 km² de forêt que l'ensemble du département ? | R1 | P2 | [5](indicateurs/fiche-kpi-h1.md) |
| Q2 | Sur 2015-2025, la part des jours avec au moins un feu augmente-t-elle avec la classe d'IFM ? | R3 | P1 | [3](indicateurs/fiche-kpi-h2.md) |
| Q3 | Pour chaque seuil d'IFM, quelle part des jours de feu de la région est couverte, et pour combien de jours de dispositif par an en Côte-d'Or ? | R5 | P1 | [6](indicateurs/fiche-kpi-h3.md) |
| Q4 | Sur 2015-2025, la part des feux de Côte-d'Or partis hors de juin-septembre dépasse-t-elle 25 % ? | R2 | P2 | [1](indicateurs/fiche-kpi-h4.md) |
| Q5 | Sur 2015-2025, quelle part des feux de Côte-d'Or part un jour à IFM inférieur à 11,2 (vert) ? | R4 | P1 | [4](indicateurs/fiche-kpi-h5.md) |
| Q6 | Classe par classe, la Côte-d'Or a-t-elle le même taux de jours de feu que le reste de la région et que le reste de la France ? | R3 | P1 | [3](indicateurs/fiche-kpi-h2.md) |
| Q7 | La part des feux partis un week-end ou un jour férié dépasse-t-elle celle qu'attendent le calendrier et la saison ? | R2 | P2 | [H7](indicateurs/fiche-kpi-g3.md) |
| Q8 | Les communes à la fois plus boisées et plus peuplées que la médiane sont-elles moins d'un quart des communes de Côte-d'Or ? | R1 | P2 | [7](indicateurs/fiche-kpi-g10.md) |
| Q9 | Sur 1996-2025, le nombre de jours d'été à IFM ≥ 21,3 (plutôt jaune) augmente-t-il en Côte-d'Or ? | R6 | P1 | [2](indicateurs/fiche-kpi-g11.md) |

Q2 ne tient pas compte de la saison : une classe élevée tombe surtout l'été. Le contrôle **à saison égale** est le garde-fou de l'indicateur 3 (analyse statistique, X2, puis le modèle) ; Q2 n'est pas tranchée sans lui.

Q6 vient de la commande (comparer la Côte-d'Or à la région et à la France) ; son hypothèse H6 a été intégrée à H2 (D020), mais la question reste distincte, car elle a sa propre réponse.

## 2. Les objectifs du SDIS

Les objectifs sont numérotés dans l'ordre de leur rang dans le [classement](classement.md). Chaque objectif est écrit en trois formulations successives, comme le demande la consigne : une **action** (ce que fait le SDIS, qui n'est pas un objectif), un **objectif** (le résultat visé, sans chiffre), puis l'**objectif SMART** (un résultat chiffré, une échéance, une condition). Il dit aussi la **décision** que la réponse à ses questions permet de prendre, part d'une **situation de départ mesurée** (2015-2025, calcul commité dans [`calculs/situations_reference.py`](calculs/situations_reference.py), sur la couche silver) et compare l'**écart visé au bruit** de son indicateur. Chaque chiffre et chaque date sont justifiés. Les seuils d'IFM sont nommés par leur valeur et leur couleur de la Météo des forêts (D031).

### O1 – Déclencher le dispositif renforcé au bon seuil (P1 ; Q2, Q3, Q6)

- **Action :** avant l'été 2027, le SDIS fixe un seuil de déclenchement choisi dans le tableau des seuils (indicateur 6).
- **Objectif :** déclencher le dispositif renforcé les jours où il sert, sans dépasser ce que le budget permet.
- **Objectif SMART :** sur les saisons **2027 à 2029**, couvrir **au moins 45 %** des jours de feu de la région avec **au plus 30 jours** de dispositif par an en Côte-d'Or.
- **Décision que la réponse permet de prendre :** si l'indice annonce les jours de feu (Q2, Q6), le SDIS choisit son seuil sur le tableau des seuils (Q3), en connaissant les jours de feu couverts et les jours de dispositif de chaque seuil ; sinon, il planifie le dispositif au calendrier (diagnostic, verdict).
- **Situation de départ :** au seuil IFM 21,3 (plutôt jaune), 42,8 % des jours de feu de la région couverts pour 25,9 jours de dispositif par an en Côte-d'Or (2015-2025). Aucun seuil n'atteint à la fois 70 % et moins de 30 jours (indicateur 6, critère de confirmation).
- **Écart visé et bruit :** l'objectif vise 45 % contre 42,8 % sur 2015-2025, soit un écart de 2 points. D'une année à l'autre, la couverture à ce seuil va de 0 % (2021) à 61 % (2015) parmi les années d'au moins 20 départements-jours de feu, avec jusqu'à 52 points de variation entre deux années (indicateur 6, bruit). **L'écart visé ne dépasse donc pas le bruit** : O1 ne vise pas une hausse visible, mais à garder sur 2027-2029 la couverture de l'historique, ce que la validation sur 2023-2025 (31 %) ne garantit pas. C'est pourquoi il se juge sur la moyenne de 3 saisons.
- **D'où viennent les chiffres :**
  - **30 jours** : le plafond proposé par le groupe dans la spec, en attendant le coût réel d'une journée de dispositif, demandé au SDIS (D009) ;
  - **45 %** : ce qu'a obtenu le meilleur seuil sous 30 jours, l'IFM 21,3 (plutôt jaune), sur 2015-2022 (45,0 % pour 30,0 jours par an) ;
  - **3 saisons** : d'une année à l'autre, la couverture va de 8 % à 82 % (indicateur 6, bruit) ; une seule saison ne dit presque rien de la qualité d'un seuil ;
  - **2027** : la saison visée par la commande « Saison feux 2027 ».
- **Risque :** sur 2023-2025, années qui n'ont pas servi à le choisir, ce seuil n'a couvert que **31,4 %** des jours de feu. L'objectif peut donc ne pas être atteint ; si c'est le cas après 2029, le seuil est à revoir avec la courbe recalculée.
- **Suivi :** indicateur 6 ; indicateurs 3 et 2 pour vérifier que l'indice annonce toujours les jours de feu.

### O2 – Prévoir au budget le bon nombre de jours (P1 ; Q9)

- **Action :** le SDIS inscrit au budget 2027 le nombre de jours de dispositif de l'été.
- **Objectif :** ne pas être pris de court par le nombre de jours de dispositif d'un été.
- **Objectif SMART :** budget 2027 de **22 jours** d'été à IFM ≥ 21,3 (plutôt jaune) en Côte-d'Or : **17** pour la tendance, plus **5** de réserve. **Au 22ᵉ jour** de l'été, le budget est épuisé : le SDIS décide de prolonger le dispositif (réserve ou rallonge) ou de relever le seuil jusqu'à la fin de l'été. **Au-delà de 63 jours**, l'été est hors norme : la tendance est recalculée pour le budget suivant.
- **Décision que la réponse permet de prendre :** si les jours d'été à IFM ≥ 21,3 augmentent (Q9), le SDIS budgète selon la tendance et non selon la moyenne des étés passés ; sinon, la moyenne suffit.
- **Situation de départ :** 13,2 jours par été en moyenne sur 1996-2025, de 0 à 59 jours (2019), 21 jours en 2025 ; hausse de 0,5 jour par été (indicateur 2).
- **Écart visé et bruit :** ici, l'écart est la réserve : 5 jours au-dessus de la tendance, soit l'écart médian d'un été à la tendance (indicateur 2, bruit). Un été sur deux s'écarte donc de plus de 5 jours, dans un sens ou dans l'autre : **la réserve couvre la variation habituelle, pas les étés hors norme** (jusqu'à +46 jours en 2019), d'où la décision prévue au 22ᵉ jour.
- **D'où viennent les chiffres :**
  - **17** : la tendance pour l'été 2027 (16,8 jours, pente de Sen sur 1996-2025) ;
  - **5** : l'écart habituel d'un été à la tendance (écart médian, indicateur 2, bruit) ;
  - **63** : le seuil d'alerte de l'indicateur 2 (la tendance plus le plus fort écart observé, +46 jours en 2019) ;
  - **2027** : la saison de la commande ; le calcul est refait chaque année avec l'été écoulé.
- **Lien avec O1 :** 22 jours d'été restent sous le plafond de 30 jours par an d'O1, qui compte aussi les jours hors été (1,5 par an en moyenne sur 2015-2025). **Si le SDIS choisit dans O1 un autre seuil que 21,3, O2 est recalculé avec ce seuil** : par exemple, à IFM 30 (jaune, parfois orange), tendance de 2,2 jours pour 2027 et écart habituel de 1 jour, soit un budget de 3 jours et une alerte à 28 jours (indicateur 2).
- **Limite :** sur 2015-2025, la Côte-d'Or a compté 24,5 jours d'été à IFM ≥ 21,3 en moyenne, plus que la tendance sur 30 ans (16,8 pour 2027), à cause d'étés comme 2019 (59 jours) et 2020 : le budget de 22 jours peut être dépassé, d'où la décision prévue au 22ᵉ jour. Sur 2015-2025, il l'aurait été **5 étés sur 11** (2015 : 36 jours, 2018 : 37, 2019 : 59, 2020 : 48, 2022 : 30), et l'été de contrôle 2026 en compte déjà 52 de juin à août : la décision du 22ᵉ jour est à prévoir **environ un été sur deux**. Un budget prudent de **37 jours** n'aurait été dépassé que **2 étés sur 11** (2019 et 2020), et en 2026, mais il dépasse le plafond de 30 jours par an d'O1 ; c'est au SDIS de choisir entre les deux (calcul sur la couche silver, le 2026-12-09 : même calcul des jours d'été que [`calculs/situations_reference.py`](calculs/situations_reference.py), partie O2, compté été par été).
- **Suivi :** indicateur 2.

### O3 – Surveiller les 3 secteurs où les feux se concentrent (P2 ; Q1, Q8)

- **Action :** dès l'été 2027, les tournées de surveillance des jours de dispositif passent par les **3 secteurs prioritaires** de l'indicateur 5 : **Dijon Métropole**, la **CA de Beaune** (Beaune, Côte et Sud) et la **CC de Gevrey-Chambertin et de Nuits-Saint-Georges**, une tournée par secteur.
- **Objectif :** réduire les feux dans les secteurs où ils se concentrent.
- **Objectif SMART :** sur **2027-2029**, (1) **l'action est faite** : une tournée dans **chacun des 3 secteurs** **chaque** jour de dispositif (registre des tournées du SDIS) ; (2) **le résultat** : moins de **5,4 feux par an** en moyenne dans ces secteurs. Les secteurs sont revus si les feux du **reste du département** dépassent **5,4 par an** en moyenne.
- **Décision que la réponse permet de prendre :** si les feux se concentrent dans certains secteurs (Q1), le SDIS y envoie ses tournées ; sinon, il répartit la surveillance sur tout le département. Les communes à la fois boisées et habitées (Q8, indicateur 7) restent le contexte : 157 communes, trop nombreuses pour une tournée chaque jour de dispositif, d'où le passage aux 3 secteurs (D037).
- **Situation de départ :** les 3 secteurs (126 communes sur 698, 14 % de la forêt de la Côte-d'Or) ont eu **59 des 118 feux** de 2015-2025, soit **50 %** et **5,4 par an**, autant que tout le reste du département (572 communes, 59 feux). Leurs feux sont **réguliers** : chaque secteur a eu des feux **6 ou 7** des 9 années où la Côte-d'Or en a eu (Dijon Métropole 6, Beaune 7, Gevrey-Nuits 7), et les 3 secteurs ensemble, les **9**.
- **Écart visé et bruit :** l'objectif vise moins de 5,4 feux par an, contre 5,4 sur 2015-2025 : il demande seulement de ne pas faire pire. Les feux des 3 secteurs vont de 0 à 19 selon l'année (feux de l'indicateur 5 comptés année par année ; détail par année dans le tableau de bord, #304) : **le bruit est bien plus grand que l'écart visé**, et l'effet des tournées ne pourra pas être lu sur ce nombre seul. Il le sera avec le plan d'attribution, en comparant ces secteurs au reste du département.
- **D'où viennent les chiffres :**
  - **3 secteurs** : les EPCI prioritaires de l'indicateur 5 (plus de feux qu'attendu pour leur surface de forêt, test de Poisson avec correction de Benjamini-Hochberg) ;
  - **5,4 feux par an** : la moyenne de ces secteurs sur 2015-2025 (59 feux en 11 ans). L'objectif porte sur leur nombre de feux et non sur leur part : si la surveillance marche, leur part baisse, ce qui serait lu à tort comme un échec ;
  - **5,4 feux par an pour le reste** : la moyenne des autres communes (59 feux en 11 ans) ; au-delà, les feux se sont déplacés et les tournées ne visent plus les bons secteurs ;
  - **3 ans** : environ 10 feux par an en Côte-d'Or, trop peu pour juger sur une seule année.
- **Limite :** comme dans tout le département, les feux de ces secteurs viennent surtout des **années sèches** : **36 des 59** sont partis en 2020 et 2022 (19 des 26 de Beaune). Un objectif en nombre de feux peut donc être atteint par des étés calmes ; il se lit avec les jours à IFM ≥ 21,3 (plutôt jaune) de chaque été (indicateur 2).
- **Suivi :** indicateur 5 (feux des 3 secteurs, comptés chaque année), avec l'indicateur 7 en contexte.

### O4 – Prévenir les feux de printemps, sans attendre l'indice (P2 ; Q4, Q5)

- **Action :** à partir de 2027, le SDIS mène chaque année une campagne de prévention en mars-avril (sensibilisation, contrôle des écobuages), **quel que soit l'indice**.
- **Objectif :** réduire les feux de printemps en Côte-d'Or, que l'indice ne voit pas.
- **Objectif SMART :** sur **2027-2029**, la part de la Côte-d'Or dans les feux de mars-avril de la région passe **sous 22 %**, et la Côte-d'Or ne dépasse **15** feux de mars-avril aucune année.
- **Décision que la réponse permet de prendre :** si une part importante des feux part hors de l'été (Q4) et par indice vert (Q5), le SDIS mène une prévention de printemps qui ne dépend pas de l'indice ; sinon, il concentre ses moyens sur l'été.
- **Situation de départ :** 35 feux sur 118 (29,7 %) partis hors de juin-septembre en Côte-d'Or (indicateur 1) ; 2,8 feux de mars-avril par an en moyenne, de 0 à 15 selon l'année (15 en 2020), mais 0 la plupart des années (médiane 0 ; 31 feux sur 2015-2025, dont 28 en 2020-2022) ; la Côte-d'Or a eu **22 %** des feux de mars-avril de la région (31 sur 140) ; en mars et en avril, l'IFM de la Côte-d'Or est presque toujours inférieur à 11,2 (vert), et 29 feux sur 118 sont partis un jour à IFM inférieur à 11,2 (indicateur 4).
- **Écart visé et bruit :** l'objectif vise une part sous 22 %, contre 22,1 % sur 2015-2025. Selon l'année, cette part va de 0 % (2015, 2016, 2024 et 2025) à 41 % (2021) parmi les années avec au moins un feu de mars-avril dans la région. **L'écart visé ne dépasse pas le bruit d'une année** ; sur 3 ans réunis (environ 38 feux de mars-avril dans la région, au rythme de 2015-2025 : 140 en 11 ans), seule une part de 8 % ou moins (3 feux de Côte-d'Or sur environ 38) se distinguerait du hasard (test binomial unilatéral, seuil de 5 %).
- **D'où viennent les chiffres :**
  - **22 %** : la part de la Côte-d'Or dans les feux de mars-avril de la région sur 2015-2025. La campagne n'est faite qu'en Côte-d'Or : le reste de la région sert de **comparaison**. Un printemps calme l'est aussi chez les voisins et ne change pas la part ; seule une baisse propre à la Côte-d'Or la fait descendre. Un objectif en nombre de feux (rester sous la moyenne de 2,8 par an) serait atteint par trois printemps calmes, campagne ou pas ;
  - **15** : le seuil d'alerte de l'indicateur 1, au-delà de tout ce qui a été observé sur 2015-2025 ;
  - **3 ans** : avec 0 à 15 feux de printemps par an, une seule année ne permet pas de juger.
- **Limite :** environ 13 feux de mars-avril par an dans la région : une part calculée sur 3 ans reste fragile. La cause des feux (écobuages ou non) ne peut pas servir de mesure : elle est vide pour 98 feux sur 118 en Côte-d'Or.
- **Pourquoi une action sans l'indice :** au printemps, l'indice est vert presque tous les jours ; un seuil d'IFM ne peut pas y déclencher quoi que ce soit (notebook des croisements, étape 5 : au seuil IFM 21,3, 6,5 % des jours de feu couverts hors de juin-septembre).
- **Suivi :** indicateur 1 (KPI secondaire, feux de mars-avril, Côte-d'Or et région) ; indicateur 4.

### Q7 n'a pas d'objectif

L'hypothèse H7 (les feux partent surtout le week-end et les jours fériés) est secondaire. Elle ne changerait une action (renforcer les week-ends) que si elle se confirmait ; sur 2015-2025, la part observée (26,3 % en Côte-d'Or) est plutôt sous la part attendue (29,6 %) (fiche H7).

## 3. Ce que ces objectifs ne disent pas

- Les chiffres viennent de **calculs d'exploration** (fiches indicateur) ; ils seront refaits sur la couche gold.
- Le plafond de 30 jours d'O1 est une **proposition du groupe** : le coût réel d'une journée de dispositif n'a pas été fourni (D009).
- Les objectifs sont à **valider avec la direction du SDIS 21** : c'est elle qui choisit son compromis entre couverture et budget.
