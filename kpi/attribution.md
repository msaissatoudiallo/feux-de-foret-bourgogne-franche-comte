# Plan d'attribution de l'objectif de rang 1

- **Rédigé par :** Jane, le 2026-12-08
- **Statut :** plan conçu avant toute mise en œuvre ; le test de comparabilité est calculé sur la couche silver (exploration du 2026-12-08), à refaire en gold
- **Calcul :** [`kpi/calculs/attribution_comparabilite.py`](calculs/attribution_comparabilite.py), à lancer depuis la racine du dépôt (`python kpi/calculs/attribution_comparabilite.py`, ou `--seuil 30` pour un autre seuil) ; il lit seulement `entrepot.duckdb`
- **Ticket :** #262
- **Pour lire ce dossier :** l'objectif O1 est détaillé dans les [objectifs](objectifs.md), son rang dans le [classement](classement.md) ; le mot « attribution » est défini dans le [glossaire](../docs/glossaire.md#attribution).

Partie E de la consigne du dossier KPI. La recommandation n'est pas déployée : ce plan dit ce qui se **vérifie** déjà sur les données (référence, bruit, comparabilité) et **conçoit** le reste (comparaison, règle de lecture), pour qu'en 2030 on sache si un changement vient de l'action ou d'autre chose.

## 1. Ce qu'on veut attribuer

| | |
|---|---|
| **L'action** | À partir de 2027, le SDIS 21 déclenche le dispositif renforcé les jours où l'IFM de la Côte-d'Or atteint le seuil choisi dans le tableau des seuils (O1). Valeur de départ : IFM 21,3 (plutôt jaune, D031). |
| **L'indicateur suivi** | [Indicateur 6](indicateurs/fiche-kpi-h3.md) : part des jours de feu couverts (région) et jours de dispositif par an (Côte-d'Or). |
| **La variation attendue** | Objectif SMART d'O1 : sur 2027-2029, au moins 45 % des jours de feu couverts avec au plus 30 jours de dispositif par an, contre 42,8 % et 25,9 jours sur 2015-2025. |
| **La référence et le bruit** | Fiche de l'indicateur 6, lignes Référence et Bruit : la couverture d'une année va de 8 % à 82 % ; elle se juge sur plusieurs années. |

**Ce que la couverture ne mesure pas.** La couverture dit si le seuil **annonce** les jours de feu : elle se calcule à partir de l'IFM et des dates des feux, que le choix du seuil ne change pas. Elle mesure donc la **qualité du seuil**, et non l'**effet du dispositif**. Pire : si le dispositif marche (moins de départs de feu les jours où il est actif), il y a moins de jours de feu couverts, et la couverture **baisse**. L'effet du dispositif se lit sur un second nombre, calculé avec les mêmes données :

- **le taux de feu les jours de dispositif** : la part des jours où l'IFM atteint le seuil qui ont eu au moins un feu (même calcul que l'[indicateur 3](indicateurs/fiche-kpi-h2.md), pour la classe au-dessus du seuil). Sur 2015-2025, à IFM 21,3 : **17,5 %** en Côte-d'Or (50 jours de feu sur 285 jours au-dessus du seuil), **11,3 %** dans le reste de la région. Si le dispositif évite des départs de feu, ce taux doit baisser en Côte-d'Or plus que dans le reste de la région.

Le plan attribue donc deux choses : (1) une variation de la couverture, pour savoir si le seuil reste bon ; (2) une variation du taux de feu les jours de dispositif, pour savoir si le dispositif sert.

## 2. Les explications possibles d'une variation

| Explication | Ce qu'on observerait | Comment le vérifier |
|---|---|---|
| **L'action : le dispositif évite des départs de feu ou les détecte plus tôt** | Le taux de feu les jours de dispositif baisse en Côte-d'Or, pas dans le reste de la région ; la couverture de la Côte-d'Or baisse aussi. Si le dispositif détecte surtout plus tôt, les feux sont plus petits plutôt que moins nombreux | Comparaison avec le reste de la région (parties 3 et 4) ; en complément, surface médiane des feux les jours de dispositif (BDIFF, `surface_parcourue_m2`) |
| **L'action : le seuil choisi n'est plus le bon** | La couverture baisse dans **toute** la région, Côte-d'Or comprise, alors que le taux de feu ne bouge pas | Couverture du même seuil, calculée dans le reste de la région |
| **Autre chose change en même temps : la météo** | Des étés plus chauds ou plus humides changent le nombre de jours au-dessus du seuil et la place des feux | Les jours au-dessus du seuil évoluent de la même façon en Côte-d'Or et dans le reste de la région (corrélation de 0,97 sur 2015-2025) : la comparaison retire l'effet de la météo |
| **Autre chose change en même temps : une mesure propre à la Côte-d'Or** | Le taux baisse en Côte-d'Or, mais à cause d'une autre mesure lancée au même moment | L'arrêté préfectoral n° 1018 du 15 juin 2026 (interdictions par niveau de risque, 8 zones, voir l'[étude externe](../docs/etude-externe.md)) ne s'applique qu'à la Côte-d'Or et commence juste avant l'action : noter chaque année les jours de restriction préfectorale, et les retirer du calcul en complément |
| **Autre chose change en même temps : les départements voisins** | Un SDIS voisin change son propre seuil ou ses moyens, et le reste de la région ne sert plus de référence | Demander chaque année aux SDIS de la région s'ils ont changé leur règle ; écarter un département qui a changé |
| **Faux changement : le bruit** | Un écart qui reste dans ce qui a déjà été vu sur 2015-2025 | Règle de lecture (partie 4) : on ne conclut qu'au-delà de la plus forte variation observée |
| **Faux changement : la mesure** | La saisie de la BDIFF change (nouveau formulaire depuis 2023, doubles saisies, D028) ; le dispositif lui-même fait **voir** plus de petits feux, qui sont alors saisis | La couverture bouge sans que le taux bouge, ou le nombre de très petits feux augmente en Côte-d'Or seulement : vérifier les feux de moins de 1 ha avant de conclure |
| **Faux changement : le hasard** | Peu de jours de feu en Côte-d'Or (0 à 37 par an) : un écart de quelques jours déplace fortement les parts | Seuil minimal de jours de feu (partie 4) ; sinon, « on ne conclut pas » |

## 3. Le point de comparaison : le reste de la région

**Le groupe :** les 7 autres départements de Bourgogne-Franche-Comté, où le seuil du SDIS 21 ne s'applique pas. On y calcule les mêmes nombres, avec le même seuil, la même source et la même méthode, comme si le seuil y était appliqué.

**Pourquoi il est comparable :**
- même région, même source (BDIFF, IFM de Copernicus), même règle de calcul que les indicateurs 3 et 6 ; la région est déjà la référence des taux, car la Côte-d'Or a trop peu de feux ([D007](../docs/journal-decisions.md#d007--g3--élargir-létude-des-heures-et-des-jours-à-la-région)) ;
- **même rythme de météo** : le nombre de jours par an où l'IFM atteint 21,3 en Côte-d'Or suit celui des autres départements (corrélation de **0,97** sur 2015-2025 ; 25,9 jours par an en Côte-d'Or, environ 20 par département ailleurs) ;
- **la couverture évolue dans le même sens** : sur les 6 années où chaque groupe a au moins 5 jours de feu, les couvertures annuelles de la Côte-d'Or et du reste de la région ont une corrélation de **0,73**.

**Ce qui l'empêche d'être tout à fait comparable :**
- la Côte-d'Or n'a **pas le même niveau** : sur 2015-2025, sa couverture est plus haute de **10,7 points** (51,5 % contre 40,9 %), et son taux de feu les jours de dispositif aussi (+6,3 points). La comparaison porte donc sur l'**évolution** de l'écart, pas sur l'écart lui-même ;
- l'écart **varie beaucoup** d'une période à l'autre (partie 4), à cause du petit nombre de jours de feu en Côte-d'Or ;
- les SDIS voisins ne déclenchent pas tous de la même façon, et ils peuvent changer leurs règles ; les renforts envoyés d'un département à l'autre (colonnes de renfort, rapport du Sénat, voir l'étude externe) mêlent les deux groupes ;
- la saisie de la BDIFF varie d'une année à l'autre (analyse statistique, X9), et chaque SDIS saisit ses propres feux.

**Le test de comparabilité sur l'historique** (2015-2025, IFM 21,3, années entières, exploration sur la couche silver du 2026-12-08, script [`attribution_comparabilite.py`](calculs/attribution_comparabilite.py)) : on découpe l'historique en fenêtres de 3 saisons, la durée d'O1, et on regarde de combien l'écart entre la Côte-d'Or et le reste de la région s'éloigne de son niveau de 2015-2025.

| Fenêtre | Jours de feu en Côte-d'Or | Couverture : Côte-d'Or / reste | Écart, moins 10,7 points | Taux de feu les jours de dispositif : Côte-d'Or / reste | Écart, moins 6,3 points |
|---|---|---|---|---|---|
| 2015-2017 | 10 | 50,0 % / 47,1 % | −7,7 | 9,1 % / 11,1 % | −8,3 |
| 2016-2018 | 5 | 20,0 % / 34,5 % | (trop peu de jours) | 1,7 % / 2,8 % | (trop peu de jours) |
| 2017-2019 | 17 | 64,7 % / 33,8 % | +20,2 | 9,8 % / 4,1 % | −0,6 |
| 2018-2020 | 52 | 51,9 % / 42,6 % | −1,3 | 17,8 % / 9,2 % | +2,3 |
| 2019-2021 | 55 | 47,3 % / 37,6 % | −1,0 | 23,2 % / 12,4 % | +4,5 |
| 2020-2022 | 64 | 46,9 % / 43,2 % | −7,0 | 35,3 % / 20,0 % | +9,0 |
| 2021-2023 | 33 | 51,5 % / 43,3 % | −2,4 | 30,4 % / 15,5 % | +8,6 |
| 2022-2024 | 27 | 63,0 % / 41,5 % | +10,7 | 30,4 % / 16,2 % | +7,9 |
| 2023-2025 | 8 | 50,0 % / 29,5 % | (trop peu de jours) | 8,9 % / 8,4 % | (trop peu de jours) |

Sur les 7 fenêtres d'au moins 10 jours de feu en Côte-d'Or, sans aucune action : l'écart de couverture s'éloigne de son niveau de **7,0 points** en valeur médiane, et au plus de **20,2 points** ; l'écart de taux de feu, au plus de **9,0 points**. **Conclusion du test :** le reste de la région est un bon point de comparaison pour la météo (0,97), un point de comparaison correct pour la couverture (0,73), mais l'écart est bruité : seul un effet fort pourra être distingué.

## 4. La règle de lecture, fixée avant les résultats

1. **Période :** les saisons 2027, 2028 et 2029, années entières, jours de feu réunis, comparées à 2015-2025. La BDIFF d'une année n'est publiée qu'au cours de l'année suivante : la lecture se fait en **2030**.
2. **Seuil :** celui que le SDIS aura choisi ; toutes les valeurs de référence ci-dessous (10,7 ; 6,3 ; 20,2 ; 9,0 points ; 29,5 % et 47,1 %) sont **recalculées pour ce seuil** avant 2027 avec le script (`--seuil`), puis ne changent plus.
3. **L'action a bien eu lieu :** le SDIS tient le registre des jours où il a réellement déclenché le dispositif. Si ces jours s'écartent de plus de 10 % des jours au-dessus du seuil, on lit l'effet sur les jours réellement déclenchés, et on le dit.
4. **Calcul de l'effet :**
   - effet sur la couverture = (couverture de la Côte-d'Or − couverture du reste de la région) sur 2027-2029 − 10,7 points ;
   - effet du dispositif = (taux de feu les jours de dispositif en Côte-d'Or − même taux dans le reste de la région) sur 2027-2029 − 6,3 points.
5. **On conclut que le dispositif a un effet** si les trois conditions sont réunies : au moins **10 jours de feu** en Côte-d'Or sur 2027-2029 ; l'effet du dispositif est **inférieur à −9,0 points** (au-delà de la plus forte variation vue sans action) ; la couverture du même seuil dans le reste de la région reste entre **29,5 % et 47,1 %**, les valeurs extrêmes des fenêtres de 3 saisons sur 2015-2025 (sinon, c'est la météo ou le seuil qui a changé, pas le dispositif). En ordre de grandeur, si le reste de la région ne bouge pas, il faut que le taux de feu les jours de dispositif passe en Côte-d'Or de 17,5 % à **moins de 8,5 %**, c'est-à-dire qu'il soit à peu près **divisé par deux**.
6. **On conclut que le seuil n'est plus le bon** si, sur 2027-2029, la couverture du seuil dans le reste de la région descend **sous 29,5 %**, la plus basse des 9 fenêtres de 3 saisons de 2015-2025, et que celle de la Côte-d'Or baisse aussi : le seuil n'annonce plus les jours de feu, quel que soit le dispositif, et le SDIS refait la courbe des seuils (indicateur 6).
7. **On ne conclut pas** dans tous les autres cas, et on l'écrit : « les données ne permettent pas d'attribuer la variation au dispositif », avec la raison (trop peu de jours de feu, écart dans le bruit, autre mesure en même temps, changement de saisie).
8. **L'objectif O1 se lit à part :** atteint ou non (au moins 45 % de jours de feu couverts, au plus 30 jours par an), qu'on puisse ou non en attribuer la cause.

## 5. Les limites

- **Peu de jours de feu :** 97 jours de feu en Côte-d'Or sur 11 ans. Sur 3 saisons, seul un effet très fort (taux divisé par deux) se distingue du bruit ; un effet réel mais modeste ne sera **pas visible**. Si le résultat n'est pas net en 2030, prolonger la période plutôt que conclure.
- **L'IFM de Copernicus peut manquer :** ses mises à jour sont arrêtées depuis le 16/11/2026. Sans IFM pour 2027-2029, on calcule les jours au-dessus du seuil avec la couleur correspondante de la Météo des forêts (D031), ce qui change la mesure : l'écrire.
- **Le SDIS ne décide pas seul :** les restrictions de la préfecture suivent une « analyse croisée » (arrêté n° 1018), et les jours réellement déclenchés peuvent s'écarter du seuil ; d'où le registre de la règle 3.
- **Le dispositif peut changer la mesure :** plus de surveillance fait voir et saisir plus de petits feux, ce qui peut cacher un effet réel ; d'où le contrôle des feux de moins de 1 ha.
- **Une seule mesure propre à la Côte-d'Or peut tout brouiller :** l'arrêté préfectoral de 2026, ou toute nouvelle mesure du département, agit en même temps que l'action et ne peut pas être séparée par la comparaison.
- **Le coût n'entre pas ici :** ce plan dit si le dispositif sert ; ce qu'il rapporte au regard de son coût est dans le [dossier de ROI](roi.md) (#263).
