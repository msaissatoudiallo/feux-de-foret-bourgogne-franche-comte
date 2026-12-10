# Jeu d'indicateurs v0

- **Rédigé par :** Melvyn, le 2026-12-09
- **Statut :** proposition du groupe, à valider avec la direction du SDIS 21
- **Ticket :** #260
- **Pour lire ce dossier :** les objectifs O1 à O4 sont dans les [objectifs](objectifs.md) ; le calcul de chaque indicateur est dans sa fiche (`indicateurs/`) ; le sens des mots est dans le [glossaire](../docs/glossaire.md).

Partie C de la consigne du dossier KPI. Le groupe a 8 indicateurs (1 à 7, et H7). Ce document dit **à quoi sert chacun** face aux quatre décisions du SDIS (O1 à O4), puis imagine **pourquoi ce jeu pourrait échouer** d'ici un an (pré-mortem). Il ne recopie pas les fiches : il y renvoie.

## 1. Les rôles

| Rôle | Ce qu'il fait |
|---|---|
| **KPI principal** | Le chiffre qui dit si l'objectif est atteint. **Un seul par décision**, pour que le SDIS sache lequel regarder en premier. |
| **KPI secondaire** | Aide à comprendre le principal (pourquoi il bouge), sans décider à sa place. |
| **Garde-fou** | Empêche de mal lire ou de détourner le principal. Il mesure **autre chose** que lui, sinon il serait détourné en même temps (glossaire, « Garde-fou »). |
| **Contexte** | Utile à connaître, mais ne déclenche aucune décision aujourd'hui. |
| **Écarté** | Ne change aucune décision : si sa valeur doublait, personne ne ferait rien de différent. |

## 2. Le rôle de chaque indicateur

```mermaid
flowchart LR
    O1["O1 Seuil de déclenchement"]
    O2["O2 Budget de jours"]
    O3["O3 Secteurs à surveiller"]
    O4["O4 Prévention de printemps"]
    I6["6 Jours de feu couverts et jours de dispositif"] -->|principal| O1
    I3["3 Taux de jours de feu par classe d'IFM"] -->|secondaire| O1
    I4["4 Feux partis par indice bas"] -->|garde-fou| O1
    I2["2 Jours d'été à IFM ≥ 21,3"] -->|principal| O2
    I5["5 Feux pour 100 km² de forêt"] -->|principal| O3
    I7["7 Communes à fort enjeu"] -->|secondaire| O3
    I1["1 Feux hors juin-septembre"] -->|principal| O4
    I4 -->|secondaire| O4
    H7["H7 Feux le week-end et les jours fériés : contexte, sans objectif"]
```

| Indicateur | Décision | Rôle | Pourquoi ce rôle |
|---|---|---|---|
| [6](indicateurs/fiche-kpi-h3.md) Jours de feu couverts et jours de dispositif, pour chaque seuil | O1 | **Principal** | Il répond directement à la question de la commande : pour un seuil donné, quelle part des jours de feu est couverte, et pour combien de jours de dispositif. L'objectif SMART d'O1 est écrit avec ses deux nombres. |
| [3](indicateurs/fiche-kpi-h2.md) Taux de jours de feu par classe d'IFM | O1 | Secondaire | Il explique pourquoi un seuil couvre plus ou moins de jours de feu : plus la classe monte, plus les jours de feu sont fréquents. Il ne choisit pas le seuil, car il ne compte pas les jours de dispositif. |
| [4](indicateurs/fiche-kpi-h5.md) Part des feux partis par indice bas | O1 | Garde-fou | Il montre ce que **tout** seuil d'IFM rate : les feux partis un jour à IFM < 11,2 (vert). Il mesure autre chose que la couverture (une part de feux, pas une part de jours couverts), et empêche de présenter un seuil comme s'il couvrait tous les feux. |
| | O4 | Secondaire | Il dit si les feux de printemps partent bien par indice bas, ce qui justifie une prévention au calendrier plutôt qu'à l'indice. |
| [2](indicateurs/fiche-kpi-g11.md) Jours d'été à IFM ≥ 21,3 (plutôt jaune, D031) | O2 | **Principal** | Le budget d'O2 est calculé sur sa tendance et son bruit (17 jours de tendance, 5 de réserve). |
| [5](indicateurs/fiche-kpi-h1.md) Feux pour 100 km² de forêt, par EPCI | O3 | **Principal** | Il désigne les 3 secteurs prioritaires à surveiller (Dijon Métropole, Beaune, Gevrey-Nuits), et compte leurs feux par année, le résultat visé par O3. |
| [7](indicateurs/fiche-kpi-g10.md) Communes à fort enjeu | O3 | Secondaire | Il montre où la forêt rencontre les habitants (157 communes, 47 % des feux) : le contexte des tournées, trop de communes pour en être la cible (D037). |
| [1](indicateurs/fiche-kpi-h4.md) Part des feux hors juin-septembre | O4 | **Principal** | Son KPI secondaire (feux de mars-avril, Côte-d'Or et région) donne les deux chiffres de l'objectif SMART d'O4. |
| [H7](indicateurs/fiche-kpi-g3.md) Part des feux le week-end ou un jour férié | Aucune | Contexte | L'hypothèse H7 n'est pas confirmée (26,3 % des feux pour 31,0 % attendus) et n'a pas d'objectif (objectifs, « Q7 n'a pas d'objectif »). Elle reste suivie, car elle passe le test du doublement (partie 3). |

## 3. Le test du doublement

Pour chaque indicateur : **si sa valeur doublait, qui ferait quoi de différent ?** Si personne, l'indicateur est écarté.

| Indicateur | Valeur actuelle | Si elle doublait | Qui fait quoi |
|---|---|---|---|
| 6 | 42,8 % des jours de feu couverts pour 25,9 jours par an, au seuil IFM 21,3 (plutôt jaune) | 85,6 % couverts, ou 52 jours de dispositif | Le SDIS garde ce seuil (objectif dépassé), ou revoit son budget de jours |
| 3 | 15,1 % de jours de feu à IFM 21,3 à 38 en Côte-d'Or | 30,2 % | Le SDIS peut s'appuyer davantage sur l'indice pour déclencher |
| 4 | 29 feux sur 118 partis à IFM < 11,2 | 58 feux | Le SDIS renforce les actions qui ne dépendent pas de l'indice (prévention, O4) |
| 2 | +0,5 jour d'été à IFM ≥ 21,3 par an | +1 jour par an | Le SDIS augmente le budget de jours de l'année suivante (O2) |
| 7 | 157 communes à fort enjeu, 47 % des feux | 314 communes | La forêt rencontre les habitants dans bien plus de communes : le SDIS revoit les secteurs de ses tournées |
| 5 | 10,7 feux par an en Côte-d'Or, rapportés à la forêt de chaque EPCI | Taux doublé dans un EPCI | Le SDIS ajoute cet EPCI aux tournées |
| 1 | 31 feux de mars-avril sur 140 dans la région (22 %) | 44 % | Le SDIS élargit sa campagne de prévention de printemps |
| H7 | 26,3 % des feux le week-end ou un jour férié | 52,6 % | Le SDIS renforce les patrouilles le week-end |

**Aucun indicateur n'est écarté** : chacun changerait une action s'il doublait. Les deux plus proches de l'être sont **H7**, sans objectif tant que l'hypothèse n'est pas confirmée, et le **KPI primaire de l'indicateur 7** (la part de communes à fort enjeu, 22,5 %), qui ne bouge qu'avec une nouvelle édition d'Admin Express ou de la BD Forêt V2 : il sert de contexte au KPI secondaire, qui compte les feux.

## 4. Pré-mortem

Nous sommes en décembre 2027, et le jeu d'indicateurs a échoué : le SDIS ne s'en sert plus pour décider. Pourquoi ?

| Rang | Raison | Probabilité | Gravité | Indicateurs touchés |
|---|---|---|---|---|
| 1 | **Plus d'IFM à jour.** Les mises à jour de Copernicus EWDS sont arrêtées depuis le 16/11/2026 (fiche de l'indicateur 3, ligne Périmètre) ; si elles ne reprennent pas, les indicateurs ne peuvent plus être recalculés après l'été 2026. | **Élevée** : l'arrêt a déjà commencé | **Élevée** : O1 et O2, les objectifs de rang 1 et 2, n'ont plus de suivi | 2, 3, 4, 6 |
| 2 | **Le seuil choisi ne tient pas.** Le seuil IFM 21,3 (plutôt jaune) couvre 45,0 % des jours de feu sur 2015-2022, mais 31,4 % sur 2023-2025, des années qui n'ont pas servi à le choisir (objectifs, O1, risque). | **Élevée** : c'est déjà le cas sur 2023-2025 | **Élevée** : le dispositif est payé des jours où il ne sert pas, et manque des jours de feu | 6 |
| 3 | **La saisie des feux change.** Le nouveau formulaire de la BDIFF en 2023 (`ancien_formulaire` dans `fait_feu`) ou une meilleure déclaration des petits feux peut faire bouger les nombres de feux sans que les feux eux-mêmes changent. | Moyenne | Moyenne : une hausse lue à tort comme une aggravation | 1, 4, 5, 7, H7 |

Les deux premières raisons sont aussi probables et aussi graves ; la première passe devant, car elle a déjà commencé.

**Garde-fou de la raison 1 : contrôle de la date des données, et relais par le niveau officiel.** Avant chaque saison, la date de la dernière valeur d'IFM chargée (`fait_ifm_jour`) est vérifiée. Si l'été écoulé manque, les indicateurs 3 et 6 sont recalculés avec le niveau officiel de la Météo des forêts (`fait_mdf_jour`, depuis 2024), en suivant la correspondance de D031 (IFM 21,3 plutôt jaune, IFM 38 plutôt orange). Limite : le niveau officiel n'existe que l'été et depuis 2024, il ne remplace pas la tendance sur 30 ans de l'indicateur 2.

**Garde-fou de la raison 2 : validation sur des années non utilisées, refaite chaque année.** C'est la règle déjà fixée dans la fiche de l'indicateur 6 (seuil choisi sur 2015-2022, vérifié sur 2023-2025, les deux couvertures côte à côte). Elle est refaite après chaque saison : la saison écoulée est ajoutée aux années de vérification, et si la couverture reste sous l'objectif de 45 % deux saisons de suite, le seuil est revu (objectifs, O1). L'indicateur 4 dit ce que le seuil a manqué.

## 5. Ce que ce jeu ne dit pas

- Les valeurs viennent des calculs d'exploration des fiches, sur la couche silver ; elles seront refaites sur la couche gold.
- Le rôle de l'indicateur 3 a été vérifié par le modèle de l'analyse (#264) : l'IFM garde un effet une fois le mois, l'année et le département pris en compte, donc l'indicateur 3 ne fait pas que suivre la saison, et l'indicateur 6 garde son fondement (diagnostic, verdict, condition 2).
- Les rôles sont à valider avec la direction du SDIS 21, comme les objectifs.
