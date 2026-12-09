# Diagnostic

- **Rédigé par :** Aissatou, le 2026-12-08
- **Statut :** verdict de l'hypothèse stratégique écrit le 2026-12-08 (partiellement confirmée) ; condition 2 tranchée par le modèle de l'analyse le 2026-12-09 (#264)
- **Ticket :** #224
- **Pour lire ce dossier :** le sens des mots (IFM, jour de feu, seuil…) est dans le [glossaire](../docs/glossaire.md), et chaque choix du groupe dans le [journal des décisions](../docs/journal-decisions.md). Les deux restent dans `docs/`, pour tout le projet.

Partie A de la consigne du dossier KPI (séance S1). Chaque niveau est dit **établi** (une citation de la commande du SDIS 21, ou un résultat de notre analyse) ou **supposé** (ce que nous pensons, sans preuve). Les citations viennent de la commande « Saison feux 2027 » de la direction du SDIS 21 (exercice 1).

## 1. La problématique

> **Avec un budget qui ne permet pas de renforcer le dispositif partout et tout l'été, comment le SDIS 21 peut-il choisir, pour 2027, les jours et les secteurs où le renforcer, alors que l'indice actuel le fait déclencher certains jours sans feu et rate des feux d'autres jours ?**

Elle se découpe en deux, comme les deux questions de la commande :
- **P1, le moment** : à partir de quel niveau d'indice déclencher le dispositif renforcé, pour couvrir le plus de jours de feu possible sans dépasser ce que le budget permet ?
- **P2, le lieu et la période** : sur quels secteurs et à quelles périodes de l'année concentrer la prévention et la surveillance ?

Chaque hypothèse de la spec et chaque indicateur répond à l'une des deux :

| Problématique | Hypothèse | Indicateur |
|---|---|---|
| P1, le moment | H2 : plus l'indice est élevé, plus il y a de feux | 3 : taux de jours avec au moins un feu, par classe d'indice |
| P1 | H3 : l'indice déclenche souvent pour rien | 6 : part des jours de feu couverts et jours de dispositif par an, pour chaque seuil |
| P1 | H5 : des feux partent par temps chaud et sec, même quand l'indice est bas | 4 : part des feux partis par indice bas |
| P1 | H9 : les jours à IFM ≥ 21,3 (plutôt jaune) augmentent d'un été à l'autre | 2 : jours à IFM ≥ 21,3 (plutôt jaune) du dernier été |
| P2, le lieu et la période | H1 : les feux se concentrent sur quelques secteurs boisés | 5 : feux par 100 km² de forêt |
| P2 | H8 : les communes à la fois boisées et habitées sont peu nombreuses | 7 : part des communes à fort enjeu |
| P2 | H4 : une part importante des feux a lieu hors juin-septembre | 1 : part des feux hors juin-septembre |
| P2 | H7 (secondaire) : les feux partent surtout le week-end et les jours fériés | Fiche H7 : part des feux partis un week-end ou un jour férié |

La problématique a été écrite **après** les hypothèses et les indicateurs : une étape sautée, relevée par le formateur le 08/12 et rattrapée ici (D032). Les hypothèses et les indicateurs n'ont pas changé : chacun se range sous P1 ou P2. Les questions analytiques qui en découlent, et les objectifs du SDIS qu'elles servent, sont dans les [objectifs](objectifs.md) (partie B).

## 2. Les quatre niveaux

| Niveau | Pour le SDIS 21 | Établi ou supposé |
|---|---|---|
| **Stratégie** : que veut faire l'organisation ? | Préparer la saison des feux 2027 en luttant au mieux contre les départs de feu de forêt, avec un budget limité. | **Établi** : « Le SDIS de la Côte-d'Or prépare pour l'été 2027 » ; « pour lutter au mieux contre les départs de feu ». |
| **Enjeu** : qu'est-ce qui bloque ? | Le seuil actuel de déclenchement du dispositif renforcé ne convient pas. | **Établi** : « Le seuil actuel ne nous convient pas. » La valeur de ce seuil n'est **pas donnée** dans la commande (limite 4). |
| **Enjeu** : qui s'oppose ? | Les chefs de centre sont divisés, dans deux sens contraires : pour les uns, l'indice alerte pour rien ; pour les autres, il rate des feux. | **Établi** : « Certains chefs de centre estiment que l'indice annonce souvent un danger élevé alors qu'aucun feu ne se déclare. D'autres ont combattu des feux partis des jours où l'indice était au plus bas. » |
| **Enjeu** : qui contraint ? | Le budget : le dispositif renforcé ne peut pas être actif partout, tout l'été. | **Établi** : « notre budget ne nous permet pas de renforcer le dispositif sur tout le département pendant tout l'été ». |
| | Le coût d'une journée de dispositif renforcé et le budget 2027. | **Inconnus** : données internes du SDIS 21, demandées sans réponse (D009). Le budget est donc compté en **jours de dispositif**, pas en euros. |
| | Le nombre de feux attendu en 2027. | **Supposé** par le SDIS : « nous attendons autant de feux de forêt que l'été 2026, voire davantage ». Invérifiable : la BDIFF de 2026 n'est pas encore publiée. |
| **Objectif** : quel résultat vise-t-on ? | Déclencher le dispositif renforcé **les jours où il sert**, et concentrer les moyens **là et au moment où** partent les feux. | **Établi** pour la direction (les deux questions de la commande). **Supposé** pour les valeurs chiffrées (au moins 70 % des jours de feu couverts, moins de 30 jours de dispositif par an) : ce sont des propositions du groupe, non validées par le SDIS (D009, objectifs). |
| **Action** : que décide-t-on ? | Choisir un seuil de déclenchement ; choisir les secteurs et les périodes de l'année à surveiller en priorité. | **Établi** : « à partir de quel niveau de la Météo des forêts devons-nous déclencher le dispositif renforcé » ; « où faut-il concentrer nos moyens, humains comme financiers ». |

## 3. L'hypothèse stratégique

> **L'indice de danger annonce vraiment les jours de feu en Côte-d'Or, même à saison égale : un seuil bien choisi peut couvrir l'essentiel des jours de feu pour un nombre de jours de dispositif que le budget peut payer.**

Elle porte sur **P1**, la décision centrale de la commande : le seuil de déclenchement. **P2**, où concentrer les moyens, en dépend en partie : si l'indice n'annonce rien, les moyens se répartissent par période et par secteur, sans lui.

**Ce qui la fonde :**
- le SDIS déclenche déjà son dispositif sur la Météo des forêts : il fait donc confiance à un indice (**établi**, commande) ;
- l'IFM est calculé à partir de la température, de la pluie, du vent et de l'humidité, c'est-à-dire des conditions qui font partir et se propager un feu (**établi**, définition de l'indice, D008) ;
- les plaintes des chefs de centre vont dans les deux sens, ce qui laisse penser que le problème vient du **seuil choisi** plutôt que de l'indice lui-même (**supposé**) ;
- hypothèses H2 (plus l'indice est élevé, plus il y a de feux) et H3 (l'indice déclenche souvent pour rien) de la spec.

**Ce qui la confirmerait** (les trois conditions ensemble) :
1. le taux de jours avec au moins un feu augmente avec la classe d'indice (indicateur 3, test de Cochran-Armitage unilatéral au seuil de 5 %) ;
2. l'indice reste lié aux jours de feu **à saison égale**, c'est-à-dire une fois le mois et l'année pris en compte (modèle de l'analyse, `docs/analyse-statistique/methode-analyse.md`) : sinon, l'indice ne ferait que suivre l'été, quand les forêts sont aussi plus fréquentées ;
3. un seuil couvre une part utile des jours de feu pour un nombre de jours de dispositif raisonnable, **et ce résultat tient sur des années non utilisées pour le choisir** (seuil choisi sur 2015-2022, vérifié sur 2023-2025, indicateur 6).

**Ce qui l'infirmerait :** l'indice n'apporte plus rien une fois la saison prise en compte (condition 2 non remplie). La recommandation serait alors de planifier le dispositif selon le **calendrier** (périodes à risque), et non selon l'indice.

## 4. Le verdict

**Partiellement confirmée** (2026-12-08 ; condition 2 confirmée par le modèle le 2026-12-09) : l'indice annonce bien les jours de feu, **même à saison égale** ; mais **aucun seuil, à lui seul**, ne tient à la fois nos deux objectifs (au moins 70 % des jours de feu couverts, moins de 30 jours de dispositif par an). Ces deux objectifs sont des propositions du groupe tant que le SDIS n'a pas donné le coût d'une journée de dispositif (D009) : le verdict ne dit pas que l'indice ne marche pas, mais qu'il impose un compromis.

| Condition | Résultat | Verdict |
|---|---|---|
| 1. Le taux de jours de feu monte avec la classe d'indice | En Côte-d'Or : 0,8 % des jours à IFM < 11,2 (vert), 5,2 % de 11,2 à 21,3, 15,1 % de 21,3 à 38 (plutôt jaune), 40,7 % à 38 et plus (plutôt orange, 11 jours de feu sur 27) ; test de Cochran-Armitage : z = 18,9, p < 0,001. Même hausse dans le reste de la région et dans le reste de la France (indicateur 3) | **Remplie** |
| 2. Le lien tient à saison égale | Dans chaque mois de février à septembre, les jours au-dessus de l'IFM médian du mois ont 5 à 40 fois plus de jours de feu que les autres (région, analyse X2) ; une fois le calendrier retiré, la moitié de la variation des feux suit celle de l'IFM (R² = 0,51, analyse X3) | **Remplie** (modèle, 2026-12-09) : à mois, année et département égaux, quand IFM + 1 double, la cote de feu est multipliée par 2,7 en été et 2,4 au printemps (p < 0,001). Sur 2023-2025, des années que le modèle n'avait pas vues, le calendrier seul couvre 8,1 % des jours de feu, le calendrier et l'IFM 30,2 %, à 26 jours de déclenchement par an (analyse, parties 8 et 9) |
| 3. Un seuil couvre une part utile des jours de feu, et tient sur des années non utilisées | Aucun seuil ne couvre 70 % des jours de feu avec moins de 30 jours de dispositif par an. Sous 30 jours, le meilleur seuil (IFM 21,3, plutôt jaune) couvre 45 % des jours de feu sur 2015-2022, mais 31 % sur 2023-2025, et 6,5 % hors de juin-septembre (indicateur 6, analyse X5) | **Non remplie pour nos deux objectifs** (70 % et 30 jours, propositions du groupe, D009) : aucun seuil ne les tient à la fois |

**Ce que cela veut dire pour le SDIS :**
- **Les deux groupes de chefs de centre ont en partie raison.** L'indice « alerte pour rien » : au seuil IFM 21,3 (plutôt jaune), il déclencherait 26 jours par an en Côte-d'Or, pour environ 9 jours de feu par an (97 en 11 ans) ; c'est inévitable, même avec le meilleur seuil. Et il « rate des feux » : au printemps, il est vert presque tous les jours, et 29 des 118 feux sont partis un jour à IFM < 11,2 (vert) (indicateur 4).
- **L'indice reste la bonne base pour déclencher l'été** (objectif O1), mais le seuil est un **compromis** entre jours de feu couverts et jours de dispositif, que le SDIS choisit sur le tableau des seuils. C'est un élément de l'analyse croisée que fait déjà la préfecture (arrêté préfectoral n° 1018, voir l'[étude externe](../docs/etude-externe.md)), pas une règle automatique.
- **Le printemps ne peut pas dépendre de l'indice** : la prévention s'y décide au calendrier (objectif O4). Les objectifs O1 à O4 sont dans les [objectifs](objectifs.md).

**Ce que le modèle a tranché** (`notebooks/modele.ipynb`, analyse parties 8 et 9, #264) : l'IFM apporte une information que le calendrier n'a pas, donc l'hypothèse n'est pas infirmée. Le verdict reste **partiellement confirmée** à cause de la seule condition 3, qui dépend de nos deux objectifs (D009). Le modèle montre aussi que, pour décider, **un seuil d'IFM seul suffit** : il couvre 38,4 % des jours de feu de 2023-2025 à 26 jours par an, mieux que le modèle complet, que les écarts entre départements (dus surtout à la saisie) dégradent.

**Les autres hypothèses, à ce jour :**
- **H2 confirmée** (condition 1) ; **H9 confirmée** : hausse des jours d'été à IFM ≥ 21,3 (plutôt jaune) sur 1996-2025 (indicateur 2) ;
- **H3** : traitée par l'indicateur 6 (condition 3) ;
- **H5** : critère de confirmation atteint (29 feux à IFM < 11,2, pour au moins 11 attendus) ; les jours de ces feux sont plus secs que les autres jours des mêmes mois (analyse X6), test de Mann-Whitney à faire (indicateur 4) ;
- **H4 non confirmée** : 35 feux sur 118 hors juin-septembre (29,7 %, p = 0,144), pas nettement au-dessus de 25 % (indicateur 1) ;
- **H7 non confirmée** : pas plus de feux le week-end ou les jours fériés qu'attendu (fiche H7) ;
- **H1 et H8** : tests de Poisson et de Fisher à faire (indicateurs 5 et 7).

## 5. Les limites du diagnostic

1. **Peu de feux** : 118 en Côte-d'Or sur 2015-2025. Les taux sont calculés sur la région (601 feux) puis appliqués à la Côte-d'Or (D007), ce qui suppose que la Côte-d'Or réagit comme la région.
2. **Causes inconnues** : la cause est inconnue pour 98 des 118 feux de Côte-d'Or sur 2015-2025, et pour 461 des 601 feux de la région (77 %) (BDIFF, `docs/analyse-statistique/methode-analyse.md`, B9). Le facteur humain, qui pèse sur les départs de feu, reste invisible dans nos données.
3. **L'indice utilisé n'est pas celui du SDIS** : l'IFM de Copernicus remplace le niveau de la Météo des forêts, publié seulement depuis 2024 (D008). D'après les contrôles de l'analyse, l'IFM de 21,3 (classe « élevé » d'EFFIS) correspond plutôt au **jaune** de la Météo des forêts, pas à l'orange (D031).
4. **Seuil actuel et coût inconnus** : la commande ne donne ni la valeur du seuil actuel, ni le coût d'une journée de dispositif (D009). On ne peut donc pas comparer notre proposition à la pratique actuelle, ni la chiffrer en euros sans hypothèse. L'arrêté préfectoral n° 1018 du 15 juin 2026 ne le donne pas non plus : le niveau de risque y est décidé par la préfecture, par une analyse croisée dont la Météo des forêts n'est qu'un élément (étude externe).
5. **Pas d'échange avec le SDIS** : ce qu'il juge acceptable (part de feux couverts, nombre de jours de dispositif) reste supposé.
6. **Feux de forêt seulement** : les autres feux de végétation (landes, cultures) ne sont pas comptés (BDIFF, filtre « forêt »).
