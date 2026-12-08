# Diagnostic

- **Rédigé par :** Aissatou, le 2026-12-08
- **Statut :** verdict de l'hypothèse stratégique en attente des résultats de l'indicateur 6 et du modèle (09/12)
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

**En attente** : les conditions 2 et 3 dépendent du modèle et de l'indicateur 6, attendus le 09/12. Le verdict sera écrit ici : confirmée, infirmée, ou « les données ne permettent pas de trancher », avec la limite en cause.

Résultats déjà connus, qui ne tranchent pas l'hypothèse mais l'entourent :
- **H4 non confirmée** : 35 feux sur 118 hors juin-septembre (29,7 %, p = 0,144), pas nettement au-dessus de 25 % (fiche de l'indicateur 1) ;
- **H7 non confirmée** : pas plus de feux le week-end ou les jours fériés que le hasard (fiche de H7) ;
- **hausse confirmée** des jours à IFM ≥ 21,3 (plutôt jaune) sur les 30 étés 1996-2025, aux deux seuils (fiche de l'indicateur 2) ;
- en mars, l'IFM de la Côte-d'Or est presque toujours inférieur à 11,2 alors que c'est une saison de feux (fiche de l'indicateur 4) : un premier signe que l'indice ne voit pas tous les feux.

## 5. Les limites du diagnostic

1. **Peu de feux** : 118 en Côte-d'Or sur 2015-2025. Les taux sont calculés sur la région (601 feux) puis appliqués à la Côte-d'Or (D007), ce qui suppose que la Côte-d'Or réagit comme la région.
2. **Causes inconnues** : la cause est inconnue pour 98 des 118 feux de Côte-d'Or sur 2015-2025, et pour 461 des 601 feux de la région (77 %) (BDIFF, `docs/analyse-statistique/methode-analyse.md`, B9). Le facteur humain, qui pèse sur les départs de feu, reste invisible dans nos données.
3. **L'indice utilisé n'est pas celui du SDIS** : l'IFM de Copernicus remplace le niveau de la Météo des forêts, publié seulement depuis 2024 (D008). D'après les contrôles de l'analyse, l'IFM de 21,3 (classe « élevé » d'EFFIS) correspond plutôt au **jaune** de la Météo des forêts, pas à l'orange (décision D031, en cours, #220).
4. **Seuil actuel et coût inconnus** : la commande ne donne ni la valeur du seuil actuel, ni le coût d'une journée de dispositif (D009). On ne peut donc pas comparer notre proposition à la pratique actuelle, ni la chiffrer en euros sans hypothèse.
5. **Pas d'échange avec le SDIS** : ce qu'il juge acceptable (part de feux couverts, nombre de jours de dispositif) reste supposé.
6. **Feux de forêt seulement** : les autres feux de végétation (landes, cultures) ne sont pas comptés (BDIFF, filtre « forêt »).
