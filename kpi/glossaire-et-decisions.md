# Termes et décisions du dossier KPI

- **Rédigé par :** Jane, le 2026-12-08
- **Ticket :** #261

Partie H de la consigne du dossier KPI. Cette page est une **table des matières** : les définitions restent dans le [glossaire](../docs/glossaire.md) et les décisions dans le [journal des décisions](../docs/journal-decisions.md), qui servent à tout le projet (D033). Rien n'y est recopié : chaque lien ouvre directement la définition ou la décision.

## 1. Les termes du cours de KPI

| Terme | En une ligne |
|---|---|
| [Situation de référence](../docs/glossaire.md#situation-de-référence) | Ce à quoi on compare une valeur, à saison égale, choisi avant les résultats |
| [Baseline](../docs/glossaire.md#baseline) | Mot anglais du cours pour la situation de référence |
| [Bruit](../docs/glossaire.md#bruit) | La variation habituelle d'une année à l'autre, mesurée après avoir vérifié la tendance |
| [Seuil d'alerte](../docs/glossaire.md#seuil-dalerte) | Au-delà de la plus forte variation observée, lié à une décision écrite |
| [Attribution](../docs/glossaire.md#attribution) | Séparer l'effet d'une action du contexte et des changements de mesure |
| [ROI](../docs/glossaire.md#roi-retour-sur-investissement) | (bénéfices − coûts) / coûts, sur un horizon écrit |
| [Hypothèse critique](../docs/glossaire.md#hypothèse-critique) | Le chiffre posé comme hypothèse dont la variation fait basculer la décision |

## 2. Les termes de nos métriques et de nos données

**La problématique et les objectifs**

| Terme | Où il sert |
|---|---|
| [Problématique](../docs/glossaire.md#problématique) | [Diagnostic](diagnostic.md) |
| [P1, P2](../docs/glossaire.md#p1-p2) | Diagnostic, [objectifs](objectifs.md) |
| [Question analytique](../docs/glossaire.md#question-analytique) | Objectifs (Q1 à Q9) |
| [Indicateur](../docs/glossaire.md#indicateur), [KPI](../docs/glossaire.md#kpi-indicateur-clé), [métrique](../docs/glossaire.md#métrique) | Fiches indicateur |

**Les rubriques des fiches indicateur**

| Terme | Où il sert |
|---|---|
| [Critère de confirmation](../docs/glossaire.md#critère-de-confirmation) | Ligne du même nom de chaque fiche |
| [Paramètre](../docs/glossaire.md#paramètre) | Ligne Paramètres |
| [Lignes utilisables](../docs/glossaire.md#lignes-utilisables) | Ligne du même nom |
| [Proxy](../docs/glossaire.md#proxy) | Ligne Proxys et biais |
| [Détournement](../docs/glossaire.md#détournement), [garde-fou](../docs/glossaire.md#garde-fou), [risque résiduel](../docs/glossaire.md#risque-résiduel) | Lignes du même nom |
| [Pré-mortem](../docs/glossaire.md#pré-mortem) | Jeu d'indicateurs v0 |
| [Tendance](../docs/glossaire.md#tendance), [pente de Sen](../docs/glossaire.md#pente-de-sen) | Lignes Calcul et Bruit (indicateur 2) |
| [p-valeur](../docs/glossaire.md#p-valeur), [intervalle de confiance](../docs/glossaire.md#intervalle-de-confiance) | Lignes Calcul et RACER |

**Les feux et l'indice**

| Terme | Où il sert |
|---|---|
| [Feu de forêt](../docs/glossaire.md#feu-de-forêt), [départ de feu](../docs/glossaire.md#départ-de-feu) | Indicateurs 1, 3 à 6, H7 |
| [Jour de feu](../docs/glossaire.md#jour-de-feu), [jour de feu couvert](../docs/glossaire.md#jour-de-feu-couvert) | Indicateurs 3 et 6 |
| [IFM (Indice Forêt Météo)](../docs/glossaire.md#ifm-indice-forêt-météo), [maille](../docs/glossaire.md#maille) | Indicateurs 2, 3, 4 et 6 |
| [Danger élevé](../docs/glossaire.md#danger-élevé), [niveau de danger](../docs/glossaire.md#niveau-de-danger), [Météo des forêts](../docs/glossaire.md#météo-des-forêts) | Noms des seuils (D031), contrôles |
| [Indice bas](../docs/glossaire.md#indice-bas) | Indicateur 4 |
| [Saison des feux](../docs/glossaire.md#saison-des-feux) | Indicateur 1 |

**Le dispositif et le territoire**

| Terme | Où il sert |
|---|---|
| [Dispositif renforcé](../docs/glossaire.md#dispositif-renforcé), [jour de dispositif](../docs/glossaire.md#jour-de-dispositif), [seuil actuel](../docs/glossaire.md#seuil-actuel) | Indicateurs 2 et 6, objectifs O1 et O4 |
| [Forêt](../docs/glossaire.md#forêt), [EPCI](../docs/glossaire.md#epci) | Indicateur 5 |
| [Commune à fort enjeu](../docs/glossaire.md#commune-à-fort-enjeu), [enjeux](../docs/glossaire.md#enjeux) | Indicateur 7 |
| [Territoire national](../docs/glossaire.md#territoire-national) | Indicateur 3 (comparaison avec la France) |

## 3. Les décisions demandées par la consigne

| Décision | Notre choix | Journal |
|---|---|---|
| **L'historique retenu pour estimer le bruit** | 2015-2025 pour les indicateurs qui comptent des feux, les 30 étés 1996-2025 pour l'indicateur 2 ; tendance vérifiée d'abord ; bruit mesuré dans la région, ou « non estimable », quand la Côte-d'Or a trop peu de feux | [D034](../docs/journal-decisions.md#d034--lhistorique-retenu-pour-estimer-le-bruit-des-indicateurs), [D021](../docs/journal-decisions.md#d021--les-7-indicateurs-du-tableau-de-bord-et-la-règle-commune-des-périodes), [D025](../docs/journal-decisions.md#d025--les-30-étés-de-lindicateur-2-vont-de-1996-à-2025) |
| **Le groupe de comparaison** | Pour les taux, la région (et la France pour l'indicateur 3), car la Côte-d'Or a trop peu de feux ; pour l'attribution de l'objectif de rang 1 : à fixer dans le plan d'attribution (#262) | [D007](../docs/journal-decisions.md#d007--g3--élargir-létude-des-heures-et-des-jours-à-la-région), [D020](../docs/journal-decisions.md#d020--réduction-des-questions-des-hypothèses-et-des-sources) (H6 intégrée à H2) |
| **La période** | 2015-2025 pour les feux (feux d'avant 2015 mal saisis), 1996-2025 pour l'IFM seul ; l'été 2026 sert seulement au contrôle | [D021](../docs/journal-decisions.md#d021--les-7-indicateurs-du-tableau-de-bord-et-la-règle-commune-des-périodes), [D025](../docs/journal-decisions.md#d025--les-30-étés-de-lindicateur-2-vont-de-1996-à-2025) |
| **Les objectifs abandonnés ou reportés** | G9 (heure d'arrivée des secours) abandonnée, faute de réponse du SDIS : on ne sait pas si les gros feux sont ceux où les secours arrivent tard ; H7 secondaire, sans objectif ([objectifs](objectifs.md#q7-na-pas-dobjectif)) ; BD TOPO (habitations, routes) reportée : les enjeux ne voient que la population des communes | [D010](../docs/journal-decisions.md#d010--g9--demander-lheure-darrivée-des-secours-au-sdis-21-sinon-renoncer), [D020](../docs/journal-decisions.md#d020--réduction-des-questions-des-hypothèses-et-des-sources), [D011](../docs/journal-decisions.md#d011--g10--approcher-les-enjeux-par-la-population-des-communes) |
| **Un indicateur impossible à calculer** | **Approximer** : l'IFM de Copernicus à la place du niveau de la Météo des forêts (D008), la région à la place de la Côte-d'Or pour les heures et les jours (D007), la population à la place des enjeux (D011). **Collecter** : le coût d'une journée de dispositif, demandé au SDIS sans réponse, donc compté en jours (D009). **Renoncer** : G9 (D010) | [D007](../docs/journal-decisions.md#d007--g3--élargir-létude-des-heures-et-des-jours-à-la-région), [D008](../docs/journal-decisions.md#d008--g4-g6-g7-g8--utiliser-lifm-de-copernicus-ewds-à-la-place-du-niveau-de-la-météo-des-forêts), [D009](../docs/journal-decisions.md#d009--g5--demander-le-coût-du-dispositif-renforcé-au-sdis-21), [D010](../docs/journal-decisions.md#d010--g9--demander-lheure-darrivée-des-secours-au-sdis-21-sinon-renoncer), [D011](../docs/journal-decisions.md#d011--g10--approcher-les-enjeux-par-la-population-des-communes) |

Les autres décisions liées au dossier KPI sont aussi dans le journal : la façon de nommer un seuil d'IFM ([D031](../docs/journal-decisions.md#d031--un-seuil-difm-se-nomme-par-sa-valeur-et-sa-couleur-de-la-météo-des-forêts)), la problématique écrite après coup ([D032](../docs/journal-decisions.md#d032--la-problématique-est-écrite-après-les-hypothèses-et-les-indicateurs)), le rangement du dossier ([D033](../docs/journal-decisions.md#d033--le-dossier-kpi-est-rangé-dans-kpi-le-glossaire-et-le-journal-restent-dans-docs)).
