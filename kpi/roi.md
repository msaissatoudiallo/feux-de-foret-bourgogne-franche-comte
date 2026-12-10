# Dossier de ROI de l'objectif de rang 1

- **Rédigé par :** Jane, le 2026-12-09 ; mis à jour le 2026-12-10 (jours sans feu rendus visibles, D037, #301)
- **Statut :** ROI **prévisionnel** : la recommandation n'est pas mise en œuvre. Les volumes (jours, feux, hectares) sont calculés sur la couche silver ; les euros reposent sur des hypothèses, car le coût d'une journée de dispositif n'est pas connu (D009).
- **Calcul :** [`kpi/calculs/roi.py`](calculs/roi.py), à lancer depuis la racine du dépôt (`python kpi/calculs/roi.py`, ou `--seuil-actuel 30` pour une autre baseline) ; il lit seulement `entrepot.duckdb`
- **Ticket :** #263
- **Pour lire ce dossier :** l'objectif O1 est détaillé dans les [objectifs](objectifs.md), son rang dans le [classement](classement.md), et la façon de savoir s'il marche dans le [plan d'attribution](attribution.md). Les mots [ROI](../docs/glossaire.md#roi-retour-sur-investissement), [baseline](../docs/glossaire.md#baseline) et [hypothèse critique](../docs/glossaire.md#hypothèse-critique) sont définis dans le glossaire.

Partie G de la consigne du dossier KPI. Ce dossier ne démontre pas que l'objectif O1 est rentable. Il dit **ce qui doit être vrai pour qu'il vaille son coût**, et quel chiffre vérifier en premier.

**En une phrase :** avec les paramètres centraux, O1 rapporte un peu plus qu'il ne coûte sur 2027-2029 (**ROI +6 %**, retour en 2029). Le résultat tient à une condition : que le dispositif évite **environ 3 hectares de forêt brûlée par an**, soit à peu près un feu moyen des jours qu'il ajoute. Le plan d'attribution ne pourra confirmer ce bénéfice que s'il est bien plus grand.

**Ce que la recommandation coûte pour rien :** sur 2015-2025, **85 % des jours qu'elle ajoute n'ont eu aucun feu** en Côte-d'Or (219 sur 258). Sur les 23,5 jours ajoutés chaque été, environ **20 jours** mobilisent les équipes sans qu'un feu parte, soit environ **17 000 € des 20 000 €** du coût de ces jours. C'est le prix d'un dispositif de prévention, qui ne peut pas savoir d'avance quel jour un feu partira ; il est compté dans tous les calculs qui suivent.

## 1. Ce qu'on compare

| | |
|---|---|
| **La recommandation** | À partir de l'été 2027, le SDIS 21 déclenche le dispositif renforcé les jours où l'IFM de la Côte-d'Or atteint **21,3 (plutôt jaune, D031)** : 25,9 jours par an sur 2015-2025 (indicateur 6). |
| **La baseline** | Ce que le SDIS fait sans la recommandation : il garde son **seuil actuel**. Sa valeur n'est pas connue ([glossaire](../docs/glossaire.md#seuil-actuel)). **Hypothèse :** il déclenche au niveau orange de la Météo des forêts, soit **IFM 38 (plutôt orange)** : **2,5 jours par an** sur 2015-2025. On teste aussi IFM 30 (jaune, parfois orange) : 9,0 jours par an. |
| **Ce qui entre dans le ROI** | Seulement ce que la recommandation **ajoute** : les **23,5 jours** de dispositif par an en plus (25,9 − 2,5), et les feux de ces jours-là. Les jours que le SDIS déclenche déjà ne coûtent et ne rapportent rien de plus. |
| **L'horizon** | **3 saisons, 2027 à 2029**, celles de l'objectif O1. Les coûts initiaux tombent en 2026, avant la première saison. |

## 2. Les coûts

| Famille | Coût | Montant (central) | Statut |
|---|---|---|---|
| **Initial** (une fois, 2026) | Choisir le seuil et écrire la procédure de déclenchement : 5 jours d'agent à 300 € | 1 500 € | Hypothèse |
| | Former les volontaires à la procédure : 2 heures pour 100 volontaires, à l'indemnité horaire d'un caporal (9,35 €) | 1 870 € | Estimé |
| **Récurrent** (chaque saison) | Les **23,5 jours de dispositif ajoutés**, à **850 €** la journée | 19 936 € | Volume estimé, prix hypothèse |
| | **Mesurer l'indicateur** : recalculer l'indicateur 6, tenir le registre des jours déclenchés (règle 3 du plan d'attribution) : 3 jours d'agent | 900 € | Hypothèse |
| | **dont les jours ajoutés sans aucun feu** : 85 % des jours entre IFM 21,3 et 38 sur 2015-2025 (219 sur 258), soit environ 20 jours par saison, payés pour rien | environ 17 000 € (compris dans les 19 936 €) | Estimé |
| **Caché** (non chiffré) | La fatigue des volontaires : leur nombre baisse ([étude externe](../docs/etude-externe.md)) ; 23,5 jours de plus par été pèsent sur leur disponibilité | non chiffré | — |
| | Le coût d'opportunité : une équipe en patrouille n'est pas disponible pour autre chose | non chiffré | — |

**D'où vient le prix d'une journée (850 €).** Il n'est pas connu (D009, demandé au SDIS sans réponse). On l'**approche** : 2 patrouilles de 4 volontaires pendant 10 heures, soit 80 heures à **9,35 € de l'heure** (indemnité horaire de base d'un caporal, arrêté du 17 novembre 2025), soit 748 €, plus 100 € de véhicules et de carburant. L'indemnité horaire est sourcée ; la composition de la journée et les véhicules sont des hypothèses. Le prix entier est donc une **hypothèse**. Il ne compte pas les sapeurs-pompiers professionnels, déjà payés sans le projet. Trois raisons de le discuter :

- **une patrouille mêle plusieurs grades** : avec 1 sous-officier (10,55 €) et 3 sapeurs (8,71 €), l'heure coûte 9,17 € en moyenne, presque le taux retenu ;
- **l'indemnité a été revalorisée au 1er novembre 2026** (arrêté du 29 septembre 2026) : la hausse est légère et change à peine le prix d'une journée ;
- **100 € de véhicules est sans doute peu** pour deux engins de feux de forêt pendant 10 heures, et les dimanches et jours fériés sont majorés.

C'est pour couvrir ces écarts que le scénario prudent double le prix (1 700 €). Mais le ROI central devient nul dès **908 €** la journée (section 6) : le prix réel, à demander au SDIS, est le premier chiffre à vérifier après la part évitée.

**Le total des coûts** sur l'horizon : 3 370 € la première fois, puis 20 836 € par saison, soit **65 878 €** sur 2026-2029.

## 3. Les bénéfices

| Famille | Bénéfice | Indicateur qui le mesurera | Plafond calculé sur la couche silver |
|---|---|---|---|
| **Direct** | Aucun : le SDIS n'encaisse aucune recette. | — | — |
| **Évité** | Les **hectares de forêt qui ne brûlent pas**, les jours que le dispositif ajoute, valorisés à **8 550 € l'hectare** (valeur de l'ONF, travaux de sécurisation, de reboisement et carbone compris) | Taux de feu les jours de dispositif ([indicateur 3](indicateurs/fiche-kpi-h2.md), classe au-dessus du seuil, lu par le [plan d'attribution](attribution.md)) ; surface de forêt brûlée ces jours-là, calculée sur les mêmes tables (`fait_feu.surface_foret_m2`), qui n'est pas un indicateur du jeu | Sur 2015-2025, les jours à IFM entre 21,3 et 38 ont eu **44 feux sur 118** (4,0 par an) et **13,1 ha de forêt brûlés par an** : **111 929 € par an**, si le dispositif évitait tout |
| | Les coûts de lutte évités (engins, heures d'intervention) | Indicateur 3 (moins de jours de feu) | Non chiffré : aucune source pour la Côte-d'Or. Le ROI est donc **plutôt sous-estimé**. |
| **Non monétaire** | Une règle de déclenchement écrite et chiffrée, que le SDIS peut défendre devant la préfecture et les élus | [Indicateur 6](indicateurs/fiche-kpi-h3.md) (couverture et jours) | — |
| | Un nombre de jours connu d'avance, qui sert au budget (objectif O2) | [Indicateur 2](indicateurs/fiche-kpi-g11.md) | — |
| | Les tournées dans les 3 secteurs prioritaires se font pendant ces jours-là (objectif O3, D037) | [Indicateur 5](indicateurs/fiche-kpi-h1.md) | — |

**La part évitée.** Le dispositif ne supprime pas tous les feux : il en évite certains (présence dissuasive) et en arrête d'autres plus tôt (détection). Le bénéfice compté est une **part** du plafond : **25 %** dans le scénario central. Aucune étude ne chiffre cette part pour une patrouille en forêt de feuillus : c'est une **hypothèse**.

**Un plafond fragile.** Sur les 13,1 hectares par an, plus de la moitié vient d'**un seul feu de 2015**. Sans lui, le plafond tombe à **6,4 ha par an**. Les surfaces de 21 des 44 feux sont estimées et non mesurées (colonne `precision_surfaces`).

**La première saison.** La procédure est neuve en 2027 : le bénéfice n'est compté qu'à **50 %** cette saison-là (hypothèse), puis en entier en 2028 et 2029.

## 4. Le statut de chaque chiffre

| Chiffre | Valeur | Statut | Origine |
|---|---|---|---|
| Valeur d'un hectare de forêt brûlé | 8 550 € | **Sourcé** | ONF, cité par [Que Choisir](https://www.quechoisir.org/enquete-feux-de-foret-les-budgets-flambent-n9017/) ; le document de l'ONF n'a pas été retrouvé |
| Indemnité horaire d'un caporal volontaire | 9,35 € | **Sourcé** | Arrêté du 17 novembre 2025, JO du 28 novembre 2025, en vigueur au 1er décembre 2025 ([Banque des Territoires](https://www.banquedesterritoires.fr/lindemnite-horaire-de-base-des-sapeurs-pompiers-volontaires-faiblement-revalorisee-la-bonification)) |
| Jours de dispositif par an au seuil recommandé | 25,9 | **Estimé** | Couche silver, règle de l'indicateur 6, 2015-2025 |
| Jours au seuil actuel, jours ajoutés | 2,5 ; 23,5 | **Estimé**, sur une baseline **hypothèse** (IFM 38) | Couche silver |
| Feux et hectares de forêt des jours ajoutés | 44 feux ; 13,1 ha par an | **Estimé** | Couche silver, `fait_feu` croisé avec l'IFM de la Côte-d'Or |
| Formation des volontaires | 1 870 € | **Estimé** | 2 h × 100 volontaires (hypothèse) × 9,35 € (sourcé) |
| Seuil actuel du SDIS | IFM 38 | **Hypothèse** | Niveau orange de la Météo des forêts ; à demander au SDIS |
| Prix d'une journée de dispositif | 850 € | **Hypothèse** | 80 heures de volontaires (hypothèse) × 9,35 € (sourcé) + 100 € (hypothèse) |
| Part des hectares évitée | 25 % | **Hypothèse** | Aucune source |
| Part du bénéfice la première saison | 50 % | **Hypothèse** | Rodage de la procédure |
| Coût d'une journée d'agent | 300 € | **Hypothèse** | Aucune source ; sert à la procédure et à la mesure |

## 5. Le ROI et l'échéancier (scénario central)

| Année | Coût initial | Coûts récurrents | Bénéfices | Flux net | Cumul net |
|---|---|---|---|---|---|
| 2026 | 3 370 € | 0 € | 0 € | −3 370 € | −3 370 € |
| 2027 | 0 € | 20 836 € | 13 991 € | −6 845 € | −10 215 € |
| 2028 | 0 € | 20 836 € | 27 982 € | +7 146 € | −3 069 € |
| 2029 | 0 € | 20 836 € | 27 982 € | +7 146 € | **+4 076 €** |

- **ROI sur 2026-2029** = (69 955 − 65 878) / 65 878 = **+6 %**.
- **Délai de retour :** le cumul net passe au-dessus de zéro en **2029**, la dernière saison de l'horizon. Sur 2 saisons, le ROI serait négatif.
- **Le point d'équilibre :** pour couvrir ses 65 878 € de coûts, O1 doit éviter **3,1 hectares de forêt brûlée par saison pleine**. C'est à peu près **un feu moyen** des jours ajoutés (13,1 ha pour 4,0 feux par an, soit 3,3 ha par feu).

## 6. Les scénarios et l'hypothèse critique

**Trois scénarios**, tous les paramètres déplacés ensemble :

| Scénario | Prix d'une journée | Part évitée | Première saison | ROI 2026-2029 | Cumul net en 2029 | Délai de retour |
|---|---|---|---|---|---|---|
| Prudent | 1 700 € | 10 % | 25 % | **−80 %** | −100 504 € | au-delà de 2029 |
| Central | 850 € | 25 % | 50 % | **+6 %** | +4 076 € | 2029 |
| Optimiste | 400 € | 50 % | 75 % | **+350 %** | +119 687 € | 2027 |

**La sensibilité**, un paramètre à la fois, les autres au central :

| Paramètre | Valeur prudente → ROI | Valeur optimiste → ROI | ROI nul à… | Variation depuis le central |
|---|---|---|---|---|
| **Part des hectares évitée** | 10 % → −58 % | 50 % → +112 % | 23,5 % | **−6 %** |
| Prix d'une journée | 1 700 € → −44 % | 400 € → +104 % | 908 € | +7 % |
| Jours ajoutés par an (baseline) | — | IFM 30 au lieu de 38 : 16,9 jours → +13 % | 25,1 jours | +7 % |
| Part du bénéfice en 2027 | 25 % → −4 % | 75 % → +17 % | 35 % | −29 % |
| Hectares par an | sans le plus grand feu : 6,4 ha → **−48 %** | — | 12,3 ha | −6 % |

**L'hypothèse critique est la part des hectares évitée.** Elle fait basculer la décision pour la plus petite variation (de 25 % à 23,5 %), et c'est le chiffre le moins sourcé : aucune étude ne la donne. Le prix d'une journée vient juste après (+7 %), mais il peut être **connu** : il suffit que le SDIS réponde à la question posée (D009). Le vrai risque est donc dans le bénéfice, comme le dit le cours.

**Ce que le comité attaquera en premier :** « vous supposez que le dispositif évite un quart des hectares brûlés ». La réponse du dossier : le ROI ne dépend pas d'un quart en soi, mais de **3 hectares par an**. Si le SDIS juge qu'une patrouille n'empêche même pas un feu moyen par été, O1 ne se justifie pas par l'argent ; il se justifie alors par la règle écrite et par la commande (section 3, bénéfices non monétaires).

## 7. Le lien avec le plan d'attribution

Le [plan d'attribution](attribution.md) dit, en 2030, si le dispositif sert. Il lit le **taux de feu les jours de dispositif** en Côte-d'Or (17,5 % sur 2015-2025 à IFM 21,3), comparé au reste de la région.

| Ce que dira le plan en 2030 | Ce que cela veut dire pour le ROI |
|---|---|
| **Le dispositif a un effet** : l'effet est inférieur à −9,0 points, avec au moins 10 jours de feu ; en ordre de grandeur, le taux passe **sous 8,5 %**, soit environ la moitié des jours de feu évités | La part évitée est proche de **50 %**, celle du scénario optimiste : **le ROI est confirmé**, à condition que le prix réel d'une journée reste sous **1 900 €** (prix pour lequel le ROI est nul quand la moitié des hectares est évitée) |
| **On ne conclut pas** | Le ROI n'est **ni confirmé ni infirmé**. Le point d'équilibre (23,5 % d'hectares évités) est bien plus petit que ce que le plan peut voir (environ 50 %) : avec une dizaine de feux par an, trois saisons ne distinguent pas 25 % de 0 %. |
| **Le seuil n'est plus le bon** : la couverture du reste de la région passe sous 29,5 % | Le plafond des bénéfices a changé : le ROI est à refaire avec la nouvelle courbe des seuils |

**Deux mesures en plus, pour que la lecture tienne :**

- **les jours réellement déclenchés**, dans le registre du SDIS (règle 3 du plan) : s'ils dépassent **25,1 jours ajoutés** par an au prix central, le ROI devient négatif ;
- **la surface de forêt brûlée les jours de dispositif**, calculée sur 2027-2029 avec le même croisement que le script : le plan d'attribution compte des jours de feu, alors que le bénéfice se compte en hectares. On suppose que la part d'hectares évitée suit la part de jours de feu évitée ; c'est une hypothèse de plus, et la surface d'une saison peut dépendre d'un seul feu.

## 8. Ce que ce ROI ne dit pas

- **Ce n'est qu'un ratio.** Avec 3 370 € de départ et environ 21 000 € par saison, O1 coûte peu à l'échelle du SDIS (34 M€ de dépenses de fonctionnement en 2022, [glossaire](../docs/glossaire.md)) ; un ROI de +6 % ou de −40 % ne change pas grand-chose au budget, mais il dit si l'argent est bien placé.
- **Le seuil recommandé peut moins bien marcher qu'avant.** Sur 2023-2025, années qui n'ont pas servi à le choisir, il n'a couvert que 31,4 % des jours de feu, contre 42,8 % sur 2015-2025 (objectif O1). Si c'est durable, les hectares des jours ajoutés baissent, et le ROI avec.
- **La baseline est supposée.** Si le SDIS déclenche déjà dès le jaune, la recommandation ajoute peu de jours et peu de bénéfice ; le ROI est alors proche de celui d'une simple règle écrite.
- **Les volontaires ne sont pas une ressource sans limite.** Leur nombre baisse ; 23,5 jours de plus par été peuvent coûter plus que l'indemnité, en départs de volontaires. Ce coût caché n'est pas chiffré.
- **Ce qu'il faut demander au SDIS 21**, par ordre d'importance : (1) le prix réel d'une journée de dispositif (D009) ; (2) son seuil actuel ; (3) son avis sur la part de feux qu'une patrouille peut éviter ou arrêter tôt.
