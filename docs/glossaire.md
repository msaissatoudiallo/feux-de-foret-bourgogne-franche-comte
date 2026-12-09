# Glossaire — Bourgogne-Franche-Comté

Dernière mise à jour : 2026-12-08

Version 0. Les termes viennent des termes inconnus des quatre analyses de la commande (`docs/analyse/`), des termes rencontrés en ouvrant les sources (`docs/sources/`) et du cours sur les KPI (19/11/2026), puis du schéma de l'entrepôt (`docs/schema-entrepot.md`, ticket #146), puis des termes jugés difficiles par la critique RACER des fiches indicateur (critère Facile, ticket #214), puis des termes du cours de KPI (séances 3 et 4, 07/12/2026), des nouvelles rubriques des fiches indicateur et de la problématique (ticket #242). Depuis le ticket #242, chaque nouvelle entrée dit où le terme est utilisé (ligne « Utilisé dans »). Les entrées sont classées par ordre alphabétique. Un terme écarté est listé à la fin, avec la raison.

Statuts : **validé** (définition confirmée par la documentation d'un producteur ou par une décision du groupe consignée dans le journal), **proposé** (définition du groupe, non encore confirmée), **à vérifier** (une information manque), **obsolète**.

## Attribution

- **Définition :** raisonnement qui sépare, dans une variation observée après une action, la part vraiment due à cette action de la part due au contexte (un été plus humide, moins de départs de feu) ou à un changement de la mesure (périmètre, définition, saisie de la source). Une variation qui suit une action dans le temps ne prouve pas que l'action l'a causée.
- **Sources et colonnes :** cours de KPI du 07/12/2026 (séance 3) ; se calcule sur les résultats d'un indicateur, pas sur une colonne d'une source.
- **Divergences :** aucune.
- **Règle retenue :** comparer le territoire où l'action a lieu à des territoires comparables où elle n'a pas lieu (même région, même niveau de risque météo, même couvert végétal, tendances passées proches) : effet attribuable = évolution du territoire traité − évolution des territoires comparables. Le groupe de comparaison et la période sont choisis **avant** de regarder les résultats.
- **Unité ou granularité :** celle de l'indicateur évalué.
- **Exemple :** si, en 2027, la part des jours de feu couverts augmente en Côte-d'Or après un changement de seuil, il faut vérifier qu'elle n'a pas augmenté autant dans les autres départements de la région, avec le même seuil qu'avant : sinon, c'est l'été qui a changé, pas le seuil.
- **Utilisé dans :** [plan d'attribution](../kpi/attribution.md) du dossier KPI (partie E de la consigne) ; journal des décisions (groupe de comparaison, période).
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 3 (« Mesurer un indicateur »).
- **Ajouté par :** Jane, 2026-12-08

## Baseline

- **Définition :** mot anglais employé dans le cours de KPI pour la **situation de référence** (voir cette entrée). Dans le dossier de ROI, c'est aussi la situation sans l'action, à laquelle on compare les bénéfices.
- **Sources et colonnes :** cours de KPI du 07/12/2026 (séance 3 : « la situation de référence (baseline) »).
- **Divergences :** aucune ; les deux mots désignent la même chose.
- **Règle retenue :** le dossier écrit « situation de référence », ou « référence » dans les fiches indicateur (ligne Référence).
- **Unité ou granularité :** celle de l'indicateur.
- **Exemple :** voir « Situation de référence ».
- **Utilisé dans :** voir « Situation de référence ».
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 3.
- **Ajouté par :** Jane, 2026-12-08

## Bruit

- **Définition :** variation habituelle d'un indicateur d'une année à l'autre, qui ne veut rien dire en elle-même. Une variation qui est déjà arrivée dans l'historique est « dans le bruit » ; une variation jamais vue est « au-delà du bruit » et demande une explication.
- **Sources et colonnes :** calculé sur l'historique d'un indicateur (par exemple, les jours à IFM 21,3 ou plus (plutôt jaune) de chaque été, couche silver).
- **Divergences :** s'il y a une tendance, mesurer le bruit autour de la moyenne compte la tendance comme du bruit et le surestime.
- **Règle retenue :** vérifier d'abord s'il y a une tendance ; s'il y en a une, mesurer le bruit comme l'écart de chaque année à la tendance. L'historique retenu et la raison de ce choix sont écrits dans la fiche (ligne Bruit). Si l'historique est trop court, on écrit « non estimable », avec la raison.
- **Unité ou granularité :** celle de l'indicateur, par année.
- **Exemple :** au seuil IFM 21,3 (plutôt jaune), un été s'écarte en général de 5 jours de la tendance, au plus de +46 jours (2019), sur les 30 étés 1996-2025 (fiche de l'indicateur 2).
- **Utilisé dans :** fiches indicateur (ligne Bruit) ; journal des décisions (historique retenu).
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 3 ; consigne du dossier KPI, partie D.
- **Ajouté par :** Jane, 2026-12-08

## Chef de centre

- **Définition :** responsable d'un centre d'incendie et de secours, c'est-à-dire d'une caserne de sapeurs-pompiers du département.
- **Sources et colonnes :** la commande (« certains chefs de centre estiment… ») ; le sigle CIS (« Centre d'incendie et de secours ») figure dans le glossaire de la plaquette « Les statistiques des services d'incendie et de secours » (DGSCGC, édition 2023).
- **Divergences :** aucune source ouverte ne donne la zone couverte par chaque centre de Côte-d'Or.
- **Règle retenue :** aucune pour l'instant (les zones des centres ne sont pas utilisées, voir D006).
- **Unité ou granularité :** un centre d'incendie et de secours.
- **Exemple :** les chefs de centre qui signalent des feux partis « des jours où l'indice était au plus bas » (commande).
- **Statut :** à vérifier.
- **Origine de la définition :** compréhension du groupe, sigle CIS de la plaquette DGSCGC.
- **Ajouté par :** Aissatou Diallo, Jane, 2026-11-17

## Clé primaire, clé étrangère, clé composée

- **Définition :** la **clé primaire** est la colonne qui identifie chaque ligne d'une table, sans doublon ; la **clé étrangère** est une colonne qui renvoie à la clé primaire d'une autre table, ce qui relie les deux tables ; la **clé composée** est une clé primaire formée de plusieurs colonnes ensemble.
- **Sources et colonnes :** schéma de l'entrepôt (`docs/schema-entrepot.md`, partie 6 ; `src/schema_silver.sql`).
- **Divergences :** la BDIFF n'a pas de clé unique : son numéro de feu est réutilisé d'une année à l'autre (12 916 numéros en double sur 2006-2025).
- **Règle retenue :** la clé de `fait_feu` est `id_feu` = année + numéro (0 doublon vérifié). Les clés sont écrites en texte (`code_departement` sur 2 caractères, `code_insee` sur 5 caractères), et la base vérifie chaque clé étrangère.
- **Unité ou granularité :** une ligne de table.
- **Exemple :** clé primaire `2022-13845` (un feu) ; clé étrangère `code_insee` de `fait_feu`, qui renvoie à `dim_commune` ; clé composée (`id_maille`, `date`) dans `fait_ifm_jour`.
- **Statut :** validé.
- **Origine de la définition :** vocabulaire des bases de données, appliqué dans le schéma v0 (ticket #41).
- **Ajouté par :** Aissatou Diallo, 2026-11-23

## Code INSEE de la commune

- **Définition :** code officiel à 5 caractères qui identifie une commune française, attribué par l'INSEE dans le Code officiel géographique (COG), mis à jour chaque 1er janvier.
- **Sources et colonnes :** BDIFF (code INSEE de la commune de chaque feu) ; Admin Express (`code_insee` dans l'édition récente, `insee_com` en 2017 et 2020).
- **Divergences :** les fusions de communes font disparaître des codes : la Côte-d'Or compte 704 communes en 2017 et 698 depuis 2020 (6 codes disparus). Un feu enregistré avec un ancien code ne se relie pas à l'édition récente d'Admin Express.
- **Règle retenue :** clé de jointure entre la BDIFF et Admin Express (D006). La gestion des anciens codes reste à décider (édition de l'année du feu ou table de passage).
- **Unité ou granularité :** une commune.
- **Exemple :** `21329` (Juilly) ; `21213` a disparu après 2017.
- **Statut :** validé.
- **Origine de la définition :** fiche data.gouv.fr d'Admin Express (Code officiel géographique de l'INSEE).
- **Ajouté par :** Aissatou Diallo, Audrey, 2026-11-19

## Commune à fort enjeu

- **Définition :** commune de Côte-d'Or à la fois très boisée et habitée : au-dessus de la médiane des 698 communes pour la part de forêt **et** pour la population. Ce sont les communes où un feu menace le plus de personnes.
- **Sources et colonnes :** Admin Express (`population`, contour de la commune) ; BD Forêt V2 (`TFV_G11`, 8 libellés retenus, D027) ; `dim_commune.part_foret` et `dim_commune.population` dans l'entrepôt.
- **Divergences :** la population remplace la localisation des habitations (proxy, D011) ; le seuil peut être la médiane (valeur de départ) ou le quart des communes les plus boisées et les plus peuplées (paramètre de la fiche de l'indicateur 7).
- **Règle retenue :** au-dessus de la médiane pour les deux critères (fiche de l'indicateur 7, G10) ; une commune égale à la médiane n'est pas comptée.
- **Unité ou granularité :** une commune.
- **Exemple :** Montbard (4 639 habitants, 76 % de forêt) est au-dessus des deux médianes de la Côte-d'Or (197 habitants, 31 % de forêt) : c'est une commune à fort enjeu.
- **Statut :** proposé.
- **Origine de la définition :** fiche de cadrage (indicateur 7) et fiche de l'indicateur 7 (G10).
- **Ajouté par :** Jane, 2026-12-08

## Couches bronze, silver et gold

- **Définition :** les trois étapes par lesquelles passent les données dans l'entrepôt. **Bronze** : les fichiers tels qu'ils ont été téléchargés. **Silver** : les données nettoyées et reliées par les clés. **Gold** : les tables prêtes pour les indicateurs et le tableau de bord.
- **Sources et colonnes :** bronze : `data/raw/` (hors de Git) ; silver : tables DuckDB `dim_*`, `fait_*` et `passage_commune` ; gold : tables `gold_*` (`docs/schema-entrepot.md`, partie 1).
- **Divergences :** aucune.
- **Règle retenue :** le bronze n'est jamais modifié (licence de la BDIFF, D005) ; le silver garde le grain le plus fin de chaque source (D024) ; le gold est recalculé depuis le silver, avec les réglages des indicateurs (seuil, période).
- **Unité ou granularité :** une couche.
- **Exemple :** le fichier `Incendies.csv` (bronze) devient la table `fait_feu` (silver), qui sert à `gold_commune` (gold).
- **Statut :** validé (D018, D024).
- **Origine de la définition :** architecture dite « médaillon », appliquée dans le schéma v0.
- **Ajouté par :** Aissatou Diallo, 2026-11-23

## Critère de confirmation

- **Définition :** règle, écrite avant le calcul, qui dit quel résultat confirme l'hypothèse d'un indicateur (par exemple, un test statistique et un écart minimal). À ne pas confondre avec le seuil d'alerte, qui surveille une valeur dans le temps.
- **Sources et colonnes :** fiches indicateur.
- **Divergences :** dans les premières versions des fiches, cette règle s'appelait « Seuil d'alerte » ; elle a été renommée quand le cours de KPI a donné un autre sens à ce mot (#237).
- **Règle retenue :** ligne « Critère de confirmation » dans chaque fiche ; le mot « seuil d'alerte » est réservé au sens du cours.
- **Unité ou granularité :** selon l'indicateur.
- **Exemple :** H9 est confirmée si le test de Mann-Kendall unilatéral confirme la hausse au seuil de 5 % **et** si la tendance pour 2027 dépasse la moyenne des 30 étés d'au moins 1 jour de dispositif (fiche de l'indicateur 2).
- **Utilisé dans :** fiches indicateur (ligne Critère de confirmation).
- **Statut :** proposé.
- **Origine de la définition :** définition du groupe, ticket #237.
- **Ajouté par :** Jane, 2026-12-08

## Danger élevé

- **Définition :** niveau de danger de feu où les conditions météorologiques et l'état de la végétation rendent un départ et une propagation de feu probables. Dans la Météo des forêts, c'est le niveau 3 (orange) sur 4.
- **Sources et colonnes :** Météo des forêts (`niveau_j1` = 3) ; classes de danger d'EFFIS pour l'IFM (« High » : 21,3 à 38,0) ; guide de Copernicus EWDS (IFM supérieur à 30).
- **Divergences :** trois définitions chiffrées : niveau 3 de la Météo des forêts, IFM de 21,3 à 38,0 pour EFFIS, IFM supérieur à 30 pour le guide de Copernicus EWDS. On ne sait pas quel niveau les chefs de centre désignent quand ils disent que l'indice « annonce un danger élevé ». Une quatrième vient de Météo-France : un IFM supérieur à 20 pour compter les jours propices aux feux (rapport du Sénat n° 856 de 2022, p. 33, voir l'étude externe), proche de notre 21,3. Le contrôle sur tous les jours publiés de la Météo des forêts (4 juin 2024 au 31 août 2026, 93 départements) montre que la classe « élevé » d'EFFIS commence à un jour **jaune**, pas orange : seuls **4 %** des jours à IFM de 21,3 à 30 sont orange (2 % en Côte-d'Or), 21 % de ceux de 30 à 38, et l'orange ne devient majoritaire qu'à partir de **38** (66 % ; 78 % en Côte-d'Or) (D031).
- **Règle retenue :** les classes d'EFFIS restent la référence de calcul (IFM à partir de 21,3, D008), mais un seuil s'écrit **par sa valeur d'IFM et sa couleur** la plus fréquente de la Météo des forêts : « IFM 21,3 (plutôt jaune) », « IFM 30 (jaune, parfois orange) », « IFM 38 (plutôt orange) ». On n'écrit **jamais** « danger élevé » ou « élevé » seul pour 21,3 : le SDIS raisonne en couleurs et comprendrait « orange » (D031). « Danger élevé » ne désigne que le niveau 3 (orange) de la Météo des forêts.
- **Unité ou granularité :** un département et un jour (Météo des forêts) ; une maille et un jour (IFM).
- **Exemple :** 16 jours au niveau 3 en Côte-d'Or en 2026 (fiche Météo des forêts).
- **Statut :** à vérifier (sens exact pour les chefs de centre).
- **Origine de la définition :** PDF de présentation de la Météo des forêts (Météo-France) ; page « Fire danger forecast » d'EFFIS.
- **Ajouté par :** Aissatou Diallo, Audrey, 2026-11-17 ; mis à jour par Jane, 2026-12-08 (seuil de Météo-France et correspondance avec les couleurs, D031, #242)

## Délai d'intervention

- **Définition :** temps entre l'alerte d'un feu et l'arrivée des premiers secours sur place.
- **Sources et colonnes :** aucune source ouverte. La BDIFF donne seulement la date et l'heure de première alerte.
- **Divergences :** on ne sait pas à partir de quel moment le SDIS compte ce délai (appel, alerte des équipes, départ de la caserne).
- **Règle retenue :** donnée à demander au SDIS 21 ; sans réponse avant le 02/12/2026, la question G9 est abandonnée (D010).
- **Unité ou granularité :** un feu ; minutes.
- **Exemple :** non disponible.
- **Statut :** à vérifier.
- **Origine de la définition :** compréhension du groupe.
- **Ajouté par :** Melvyn, 2026-11-17

## Départ de feu

- **Définition :** début d'un feu, compté au moment où l'alerte est donnée, quelle que soit la taille que le feu atteindra.
- **Sources et colonnes :** BDIFF (date et heure de première alerte : « moment où l'information d'un départ de feu parvient au CODIS », page « Définitions » du portail) ; commande (« lutter au mieux contre les départs de feu »).
- **Divergences :** la BDIFF ne compte que les feux classés « forêt » (filtre « Type de feu : F » de l'export) ; les Interventions SDIS comptent des interventions pour feux de végétation. On ne sait pas si la direction compte aussi les feux éteints très vite.
- **Règle retenue :** un départ de feu est une ligne de la BDIFF ; sa date est la date de première alerte.
- **Unité ou granularité :** un feu ; un jour et une heure.
- **Exemple :** feu du 30 juillet 2025 en Côte-d'Or (BDIFF).
- **Statut :** à vérifier (prise en compte des feux éteints très vite).
- **Origine de la définition :** portail BDIFF (page « Définitions »), puis décision du groupe.
- **Ajouté par :** Aissatou Diallo, Audrey, Jane, Melvyn, 2026-11-17

## Département

- **Définition :** division administrative identifiée par un code INSEE à 2 caractères (`21` pour la Côte-d'Or) ; c'est aussi, en général, le territoire d'un SDIS.
- **Sources et colonnes :** Météo des forêts (`num_dep`) ; Interventions SDIS (« Numéro ») ; Statistiques nationales des SDIS (annexes) ; Admin Express (`code_insee_du_departement`) ; SIM2 (`num_dep` dans la table `SHP_SIM_FRANCE`).
- **Divergences :** le territoire d'un SDIS ne coïncide pas toujours avec le département (Paris et la petite couronne sont couverts par la BSPP, Marseille par le BMPM). L'écriture du code change selon les sources : `2A` et `2B` pour la Corse, mais `2a` et `2b` dans les Statistiques nationales des SDIS ; sans zéro devant dans les fichiers 2024 et 2025 de la Météo des forêts (`1` pour l'Ain).
- **Règle retenue :** code INSEE du département, écrit en texte sur 2 caractères (`01`, `21`, `2A`). À consigner dans le journal au moment du chargement.
- **Unité ou granularité :** un département.
- **Exemple :** `21` = Côte-d'Or.
- **Statut :** validé (définition) ; format à décider.
- **Origine de la définition :** Code officiel géographique de l'INSEE (fiche Admin Express) ; fiches des sources.
- **Ajouté par :** Audrey, 2026-11-17

## Détournement

- **Définition :** façon dont quelqu'un peut faire bouger un indicateur dans le sens qui l'arrange, sans que la réalité mesurée change.
- **Sources et colonnes :** consigne du dossier KPI, partie C.
- **Divergences :** aucune.
- **Règle retenue :** chaque fiche dit par qui, comment et avec quel effet l'indicateur peut être détourné, et lui associe un garde-fou.
- **Unité ou granularité :** sans objet.
- **Exemple :** choisir après coup le seuil IFM 21,3 (plutôt jaune) plutôt que IFM 30 (jaune, parfois orange) fait passer la tendance pour 2027 de 2,2 à 16,8 jours au-dessus du seuil, soit environ 15 jours de dispositif en plus au budget (fiche de l'indicateur 2).
- **Utilisé dans :** fiches indicateur (ligne Détournement).
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 2 ; consigne du dossier KPI, partie C.
- **Ajouté par :** Jane, 2026-12-08

## Dimension et table de faits

- **Définition :** une **table de faits** enregistre des événements ou des mesures (un feu, une valeur d'indice un jour donné) ; une **dimension** décrit ce qui entoure ces mesures (quand, où) et sert à les filtrer et à les regrouper.
- **Sources et colonnes :** schéma de l'entrepôt, parties 3 et 4 : 6 dimensions (`dim_date`, `dim_departement`, `dim_commune`, `dim_maille`, `dim_station`, `passage_commune`) et 4 faits (`fait_feu`, `fait_ifm_jour`, `fait_mdf_jour`, `fait_meteo_jour`).
- **Divergences :** `passage_commune` ne commence pas par `dim_`, mais elle est rangée avec les dimensions.
- **Règle retenue :** les faits ne portent que des clés étrangères vers les dimensions ; les rattachements par la carte (mailles, stations) sont faits une seule fois, dans les dimensions.
- **Unité ou granularité :** une table.
- **Exemple :** `fait_feu` renvoie à `dim_date` (le jour de l'alerte) et à `dim_commune` (la commune du feu).
- **Statut :** validé.
- **Origine de la définition :** vocabulaire de la modélisation en étoile, appliqué dans le schéma v0.
- **Ajouté par :** Aissatou Diallo, 2026-11-23

## Dispositif renforcé

- **Définition :** moyens supplémentaires que le SDIS déclenche quand le danger de feu est fort : patrouilles, guet, etc.
- **Sources et colonnes :** commande uniquement.
- **Divergences :** son contenu exact, sa zone de déclenchement et le coût d'une journée ne sont pas connus.
- **Règle retenue :** coût demandé au SDIS 21 ; sans réponse, il est exprimé en nombre de jours de dispositif (D009).
- **Unité ou granularité :** un jour de dispositif.
- **Exemple :** non disponible.
- **Statut :** à vérifier.
- **Origine de la définition :** commande.
- **Ajouté par :** Aissatou Diallo, Audrey, Jane, Melvyn, 2026-11-17

## Donnée

- **Définition :** information brute, telle qu'elle est enregistrée dans une source : une case ou une ligne d'un fichier.
- **Sources et colonnes :** toutes les sources (ex. date et heure de première alerte de la BDIFF, `fwinx` de Copernicus EWDS).
- **Divergences :** pendant la semaine, la professeure a employé « donnée », « métrique », « indicateur » et « KPI » comme des synonymes. Le groupe les distingue comme dans ce glossaire.
- **Règle retenue :** une donnée n'est jamais modifiée dans la couche bronze (D005).
- **Unité ou granularité :** celle de la source (un feu, un jour, une maille…).
- **Exemple :** la date et l'heure de première alerte d'un feu dans la BDIFF.
- **Statut :** proposé.
- **Origine de la définition :** cours du 19/11/2026 (KPI, indicateurs et critères RACER).
- **Ajouté par :** Melvyn, 2026-11-19

## Enjeux

- **Définition :** ce qu'un feu menace : habitations, routes, zones sensibles.
- **Sources et colonnes :** Admin Express (`population` de chaque commune) ; BD Forêt V2 (localisation des forêts) ; PDF de la Météo des forêts (« 80 % des feux se déclenchent à moins de 50 m des habitations »).
- **Divergences :** aucune source explorée ne localise les habitations ni les routes (la BD TOPO n'a pas été explorée).
- **Règle retenue :** approchés par la population de chaque commune et la surface de forêt (D011).
- **Unité ou granularité :** une commune.
- **Exemple :** Juilly, 41 habitants (Admin Express).
- **Statut :** proposé.
- **Origine de la définition :** compréhension du groupe ; PDF de présentation de la Météo des forêts.
- **Ajouté par :** Melvyn, 2026-11-17

## EPCI

- **Définition :** établissement public de coopération intercommunale : groupement de communes voisines qui exercent ensemble certaines compétences (communauté de communes, communauté d'agglomération, métropole). La Côte-d'Or en compte 19.
- **Sources et colonnes :** Admin Express (colonne `codes_siren_des_epci` de la couche des communes).
- **Divergences :** la préfecture découpe la Côte-d'Or autrement pour le risque de feu : en 8 zones (21-1 Auxois à 21-8 Morvan, arrêté préfectoral n° 1018 du 15 juin 2026, voir l'étude externe).
- **Règle retenue :** l'EPCI, pour regrouper les communes de l'indicateur 5, car il est présent dans Admin Express ; les 8 zones de la préfecture sont proposées comme autre découpage, plus proche de celui qu'utilisent la préfecture et le SDIS (étude externe).
- **Unité ou granularité :** un groupement de communes (le plus petit en Côte-d'Or en compte 12).
- **Exemple :** les 118 feux de 2015-2025 en Côte-d'Or touchent 84 communes et 17 EPCI : regroupés par EPCI, 5 seulement ont 2 feux ou moins, au lieu de 62 communes à un seul feu (fiche de l'indicateur 5).
- **Utilisé dans :** fiche de l'indicateur 5 (H1) ; étude externe.
- **Statut :** validé.
- **Origine de la définition :** Admin Express (IGN) ; fiche de l'indicateur 5.
- **Ajouté par :** Jane, 2026-12-08

## Feu de forêt

- **Définition :** incendie qui démarre en forêt ou qui se propage en forêt ou au sein de terres boisées.
- **Sources et colonnes :** BDIFF (export filtré sur « Type de feu : F ») ; commande (« feux de forêt »).
- **Divergences :** les Interventions SDIS ne comptent pas les feux de forêt à part, mais des « feux de végétations » (forêts, champs, broussailles). En 2024, la Côte-d'Or compte 0 feu de forêt dans la BDIFF et 161 feux de végétation dans les Interventions SDIS.
- **Règle retenue :** les feux de forêt comptés sont ceux de la BDIFF. À consigner dans le journal.
- **Unité ou granularité :** un feu.
- **Exemple :** 120 feux de forêt en Côte-d'Or de 2006 à 2025 (BDIFF).
- **Statut :** validé.
- **Origine de la définition :** portail BDIFF (page « Définitions »).
- **Ajouté par :** Aissatou Diallo, Audrey, Jane, Melvyn, 2026-11-17

## Feu de végétation

- **Définition :** feu qui brûle de la végétation au sens large : forêts, mais aussi champs, broussailles, landes.
- **Sources et colonnes :** Interventions SDIS (colonne « Feux de végétations »).
- **Divergences :** plus large que le feu de forêt de la BDIFF (voir « Feu de forêt »). Les fichiers 2011 et 2013 des Interventions SDIS ne détaillent pas les feux de végétation (un seul total « Incendies »).
- **Règle retenue :** non utilisé pour compter les feux de forêt ; peut servir à estimer la complétude de la BDIFF (matrice, sources à interroger).
- **Unité ou granularité :** un département sur une année.
- **Exemple :** 161 feux de végétation en Côte-d'Or en 2024.
- **Statut :** à vérifier (définition exacte de la DGSCGC non lue).
- **Origine de la définition :** fiche Interventions SDIS ; compréhension du groupe.
- **Ajouté par :** Melvyn, 2026-11-17

## Forêt

- **Définition :** surface couverte d'arbres, au sens de la BD Forêt V2 : les zones classées « forêt fermée » ou « forêt ouverte » (8 libellés de la colonne `TFV_G11`), sans les peupleraies.
- **Sources et colonnes :** BD Forêt V2 (`TFV_G11`) ; couche silver (`dim_commune.surface_foret_km2`) ; arrêté préfectoral de la Côte-d'Or n° 1018 du 15 juin 2026 (article 3).
- **Divergences :** l'arrêté préfectoral définit la forêt par la taille (au moins 50 ares, une largeur moyenne d'au moins 20 m, des arbres de plus de 5 m à maturité, un couvert de plus de 10 %) et **inclut les peupleraies** ; notre définition les **exclut** (D027).
- **Règle retenue :** sans les peupleraies (D027). L'écart est faible : 26 km² de peupleraies, soit 0,8 % de la forêt de Côte-d'Or ; la part de forêt du département passe de 38,4 % à 38,7 % avec elles, et les deux valeurs rejoignent les « près de 40 % » de l'arrêté. Il faut le dire si l'on compare nos surfaces à celles de la préfecture.
- **Unité ou granularité :** km² de forêt par commune.
- **Exemple :** 3 377,6 km² de forêt dans les 698 communes de Côte-d'Or, pour 8 787,7 km² de surface totale (couche silver, 2026-12-08).
- **Utilisé dans :** fiches des indicateurs 5 (H1) et 7 (H8) ; journal (D027) ; étude externe.
- **Statut :** validé (D027).
- **Origine de la définition :** BD Forêt V2 (IGN) ; D027.
- **Ajouté par :** Jane, 2026-12-08

## Garde-fou

- **Définition :** mesure ou règle qui empêche un indicateur d'être détourné ou mal lu. Elle ne doit pas mesurer la même chose que l'indicateur, sinon elle serait détournée en même temps que lui.
- **Sources et colonnes :** consigne du dossier KPI, partie C.
- **Divergences :** aucune.
- **Règle retenue :** un garde-fou par indicateur, d'un de ces types : indicateur contrepoids, volume, seuil plancher, contrôle par échantillon, règle fixée à l'avance.
- **Unité ou granularité :** sans objet.
- **Exemple :** pour l'indicateur 2, les paramètres sont fixés à l'avance dans la fiche, et les jours au niveau orange de la Météo des forêts servent de contrepoids : c'est le niveau officiel de Météo-France, et non un calcul du groupe sur l'IFM.
- **Utilisé dans :** fiches indicateur (ligne Garde-fou) ; pré-mortem du jeu d'indicateurs.
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 2 ; consigne du dossier KPI, partie C.
- **Ajouté par :** Jane, 2026-12-08

## Grain

- **Définition :** ce que représente une ligne d'une table.
- **Sources et colonnes :** colonne « Une ligne = » des tableaux du schéma de l'entrepôt (`docs/schema-entrepot.md`).
- **Divergences :** le mot « maille » est parfois employé dans ce sens ; dans ce projet, « maille » désigne seulement le carré de l'IFM (voir « Maille »).
- **Règle retenue :** le silver garde le grain le plus fin de chaque source ; les résumés (par département et par jour, par été) sont calculés en gold, pour pouvoir refaire les calculs avec un autre seuil ou une autre période (D024).
- **Unité ou granularité :** une table.
- **Exemple :** `fait_feu` : une ligne = un feu ; `fait_ifm_jour` : une ligne = une maille pour un jour.
- **Statut :** validé (D024).
- **Origine de la définition :** vocabulaire de la modélisation, appliqué dans le schéma v0.
- **Ajouté par :** Aissatou Diallo, 2026-11-23

## Guet

- **Définition :** surveillance depuis des points hauts pour repérer les fumées au plus tôt.
- **Sources et colonnes :** commande (« patrouilles, guet »).
- **Divergences :** on ne sait pas s'il existe des postes de guet en Côte-d'Or, ni combien.
- **Règle retenue :** aucune.
- **Unité ou granularité :** un poste de guet.
- **Exemple :** non disponible.
- **Statut :** à vérifier.
- **Origine de la définition :** compréhension du groupe.
- **Ajouté par :** Jane, Melvyn, 2026-11-17

## Hypothèse critique

- **Définition :** dans un calcul de ROI, le chiffre posé comme hypothèse (ni sourcé, ni estimé) dont la variation fait basculer la décision. C'est le point que le comité attaquera en premier, et donc celui qu'il faudra vérifier en priorité.
- **Sources et colonnes :** cours de KPI du 07/12/2026 (séance 4).
- **Divergences :** à ne pas confondre avec l'**hypothèse stratégique** du diagnostic, qui porte sur ce que l'on croit vrai du problème, pas sur un chiffre du ROI.
- **Règle retenue :** on la trouve en faisant varier un seul chiffre à la fois (sensibilité) dans le dossier de ROI.
- **Unité ou granularité :** celle du chiffre en cause.
- **Exemple :** pour l'objectif O1, la part des hectares de forêt brûlés que le dispositif évite : le ROI devient nul quand elle passe de 25 % à 23,5 % (−6 %), avant le coût d'une journée de dispositif (+7 %), qui peut être connu si le SDIS 21 répond (D009).
- **Utilisé dans :** [dossier de ROI](../kpi/roi.md) (partie G de la consigne).
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 4 (« Chiffrer une recommandation »).
- **Ajouté par :** Jane, 2026-12-08

## IFM (Indice Forêt Météo)

- **Définition :** indice qui estime le danger météorologique de feu de forêt, en termes de probabilité d'éclosion, de vitesse de propagation et d'intensité du feu. Il est calculé au moment le plus défavorable de la journée à partir de la température, de l'humidité de l'air, de la vitesse du vent et des précipitations. C'est une valeur continue, sans unité.
- **Sources et colonnes :** Copernicus EWDS (`fwinx`, « Fire weather index ») ; EFFIS (cartes du FWI).
- **Divergences :** l'IFM n'est pas le niveau de la Météo des forêts : Météo-France le complète par l'état de sécheresse de la végétation (« Indice de danger intégré »). Les classes de danger de l'IFM diffèrent selon les versions d'EFFIS (voir D008).
- **Règle retenue :** IFM de Copernicus EWDS sur 2015-2025 pour les questions qui croisent l'indice et les feux (D021), et sur les étés 1996-2025 pour l'indicateur 2 (D025), traduit avec les classes de danger de la page EFFIS en vigueur (D008).
- **Unité ou granularité :** une maille de 0,25° et un jour.
- **Exemple :** 4,8 sur la maille la plus proche de Dijon le 30/07/2025.
- **Statut :** validé.
- **Origine de la définition :** PDF de présentation de la Météo des forêts (Météo-France).
- **Ajouté par :** Melvyn, 2026-11-17

## Indicateur

- **Définition :** métrique utilisée pour juger une situation ou un objectif. Dès qu'on mesure un objectif SMART (le « M »), on manipule des indicateurs.
- **Sources et colonnes :** calculé à partir des données des sources.
- **Divergences :** voir « Donnée ».
- **Règle retenue :** chaque indicateur est rattaché à une hypothèse et à un objectif SMART (spec, section 3).
- **Unité ou granularité :** selon le calcul (pourcentage, nombre de jours…).
- **Exemple :** la part des feux de Côte-d'Or hors juin-septembre, comparée au seuil de 25 % de l'objectif SMART de H4 (spec, section 3).
- **Statut :** proposé.
- **Origine de la définition :** cours du 19/11/2026 (KPI, indicateurs et critères RACER).
- **Ajouté par :** Melvyn, 2026-11-19

## Indice bas

- **Définition :** jour où l'IFM est dans la classe « faible » d'EFFIS, c'est-à-dire inférieur à 11,2 : la météo ne rend pas un départ de feu probable. C'est la situation dont se plaint le SDIS : des feux partent quand l'indice est au plus bas.
- **Sources et colonnes :** Copernicus EWDS (`fwinx`, IFM) ; `fait_ifm_jour.ifm` dans l'entrepôt, moyenne des mailles du département.
- **Divergences :** deux seuils sont prévus : 11,2 (classe « faible » d'EFFIS, valeur de départ) et 21,3 (tout ce qui est sous la classe « élevé ») (paramètres de la fiche de l'indicateur 4). En niveaux de la Météo des forêts, un IFM inférieur à 11,2 correspond au vert dans presque tous les jours (contrôle de Melvyn, #213).
- **Règle retenue :** IFM du jour inférieur à 11,2 (D008, fiche de cadrage, indicateur 4).
- **Unité ou granularité :** un département et un jour.
- **Exemple :** en mars, la Côte-d'Or est presque toujours à indice bas : 99,6 % des jours de mars sur 1996-2025 (87,4 % en avril), alors que c'est une saison de feux.
- **Statut :** proposé.
- **Origine de la définition :** classes de danger d'EFFIS (D008) ; fiche de cadrage.
- **Ajouté par :** Jane, 2026-12-08

## Indice de danger intégré

- **Définition :** indice calculé chaque jour par Météo-France à partir de l'IFM, complété par une analyse de l'état de sécheresse de la végétation. Il sert à établir le niveau de la Météo des forêts.
- **Sources et colonnes :** non diffusé dans les sources ouvertes explorées ; décrit dans le PDF de présentation de la Météo des forêts.
- **Divergences :** il n'existe pas de table publique de passage de l'IFM au niveau de la Météo des forêts.
- **Règle retenue :** remplacé par l'IFM et les classes d'EFFIS (D008).
- **Unité ou granularité :** non précisée (« échelle géographique très fine » d'après Météo-France).
- **Exemple :** non disponible.
- **Statut :** validé.
- **Origine de la définition :** PDF de présentation de la Météo des forêts (Météo-France).
- **Ajouté par :** Aissatou Diallo, 2026-11-19

## Intervalle de confiance

- **Définition :** fourchette de valeurs autour d'un résultat, qui contient la vraie valeur avec une confiance de 95 %. Plus le nombre de cas est petit, plus la fourchette est large : elle dit si un écart entre deux taux peut venir du hasard.
- **Sources et colonnes :** calculé à partir des résultats des indicateurs (pas une colonne d'une source).
- **Divergences :** plusieurs méthodes existent ; celle de Wilson est retenue, car elle reste juste avec des petits nombres, fréquents en Côte-d'Or.
- **Règle retenue :** intervalle à 95 %, méthode de Wilson ; deux taux ne sont dits différents que si leurs intervalles ne se recouvrent pas (fiches des indicateurs 3 et 6, spec).
- **Unité ou granularité :** celle du résultat (une part, en %).
- **Exemple :** 6 jours de feu couverts sur 20 donnent une part de 30 %, avec un intervalle de 15 % à 52 % : sur si peu de jours, la vraie part peut être deux fois plus faible ou plus forte.
- **Statut :** proposé.
- **Origine de la définition :** définition statistique usuelle ; usage dans les fiches des indicateurs 3 et 6.
- **Ajouté par :** Jane, 2026-12-08

## Jour de dispositif

- **Définition :** jour où le SDIS active le dispositif renforcé, parce que l'indice atteint le seuil choisi. C'est le coût d'un seuil : plus le seuil est bas, plus il y a de jours de dispositif.
- **Sources et colonnes :** calculé à partir de l'IFM (`fait_ifm_jour.ifm`, moyenne des mailles de Côte-d'Or).
- **Divergences :** le coût réel d'une journée n'est pas connu ; il est demandé au SDIS 21 (D009). On compte donc en jours, pas en euros.
- **Règle retenue :** nombre de jours par an où l'IFM de la Côte-d'Or atteint le seuil, sur l'année entière, car des feux partent au printemps (fiche de cadrage, indicateur 6). Le budget se compte en jours : un écart de moins d'1 jour de dispositif ne change aucune décision (D009, fiche de l'indicateur 2).
- **Unité ou granularité :** un jour, en Côte-d'Or ; résumé en jours par an.
- **Exemple :** au seuil IFM 21,3 (plutôt jaune), la Côte-d'Or aurait compté 21 jours de dispositif en 2025, tous de juin à septembre.
- **Statut :** proposé.
- **Origine de la définition :** fiche de cadrage (indicateur 6) ; D009.
- **Ajouté par :** Jane, 2026-12-08

## Jour de feu

- **Définition :** jour où au moins un départ de feu a été enregistré dans la zone étudiée (commune, département ou région).
- **Sources et colonnes :** BDIFF (date de première alerte).
- **Divergences :** la Météo des forêts donne ses dates en heure UTC ; le fuseau horaire de la date d'alerte de la BDIFF n'a pas été vérifié.
- **Règle retenue :** un jour de feu est une date de première alerte de la BDIFF ; il sert à calculer la part des jours avec feu par niveau (matrice, G4).
- **Unité ou granularité :** un jour et une zone.
- **Exemple :** le 30/07/2025 est un jour de feu en Côte-d'Or.
- **Statut :** proposé.
- **Origine de la définition :** décision du groupe (matrice).
- **Ajouté par :** Aissatou Diallo, Audrey, Jane, Melvyn, 2026-11-19

## Jour de feu couvert

- **Définition :** jour de feu où l'indice atteignait le seuil choisi ce jour-là : le dispositif renforcé aurait été actif. Un jour avec plusieurs feux compte pour un seul jour.
- **Sources et colonnes :** BDIFF (date de première alerte, `fait_feu.date_alerte`) ; IFM de Copernicus EWDS (`fait_ifm_jour.ifm`, moyenne des mailles du département).
- **Divergences :** la couverture est calculée sur la région, en départements-jours de feu, car la Côte-d'Or a trop peu de feux (D007, fiche de l'indicateur 6).
- **Règle retenue :** part des jours de feu couverts = jours de feu où l'IFM atteint le seuil / tous les jours de feu (fiche de cadrage, indicateur 6 ; objectif d'au moins 70 %, D009).
- **Unité ou granularité :** un département et un jour.
- **Exemple :** en Côte-d'Or, au seuil IFM 21,3 (plutôt jaune), le feu du 29/06/2025 (IFM 24,1) est couvert ; celui du 30/07/2025 (IFM 4,2) ne l'est pas.
- **Statut :** proposé.
- **Origine de la définition :** fiche de cadrage (indicateur 6).
- **Ajouté par :** Jane, 2026-12-08

## KPI (indicateur clé)

- **Définition :** indicateur clé (*Key Performance Indicator*), directement lié à un objectif, dont la valeur peut faire changer une décision. Un KPI primaire par question analytique, et des KPI secondaires si besoin.
- **Sources et colonnes :** calculé à partir des données des sources.
- **Divergences :** voir « Donnée ».
- **Règle retenue :** chaque KPI est vérifié avec la grille RACER (pertinent, accepté, crédible [clair même pour un non-spécialiste], facile, robuste) et documenté dans une fiche indicateur.
- **Unité ou granularité :** selon le calcul.
- **Exemple :** la part des feux partis le week-end ou un jour férié, KPI primaire de H7 (spec, section 3).
- **Statut :** proposé.
- **Origine de la définition :** cours du 19/11/2026 (KPI, indicateurs et critères RACER).
- **Ajouté par :** Melvyn, 2026-11-19

## Lignes utilisables

- **Définition :** part des lignes d'une source où tous les champs dont la formule d'un indicateur a besoin sont renseignés. Elle dit sur combien de données l'indicateur est vraiment calculé.
- **Sources et colonnes :** calculée sur la couche silver, pour les colonnes de la formule.
- **Divergences :** si la couche silver retire déjà les lignes vides, il faut compter les lignes présentes contre les lignes attendues, sinon la part paraît toujours de 100 %.
- **Règle retenue :** une ligne « Lignes utilisables » par fiche, en %, avec le nombre de lignes et la date du calcul.
- **Unité ou granularité :** % des lignes.
- **Exemple :** 100 % pour l'indicateur 2 : 58 560 lignes d'IFM sur 58 560 attendues (16 mailles × 122 jours × 30 étés).
- **Utilisé dans :** fiches indicateur (ligne Lignes utilisables).
- **Statut :** proposé.
- **Origine de la définition :** consigne du dossier KPI, partie C (rubrique 6).
- **Ajouté par :** Jane, 2026-12-08

## Maille

- **Définition :** carré de 0,25° de côté (environ 530 km² en Côte-d'Or), sur lequel Copernicus calcule une valeur d'IFM chaque jour.
- **Sources et colonnes :** Copernicus EWDS (`cems-fire-historical-v1`, variable `fwinx`) ; tables `dim_maille` et `fait_ifm_jour`.
- **Divergences :** une maille ne suit pas les limites des départements et peut déborder sur un département voisin.
- **Règle retenue :** une maille compte pour le département qui contient son centre ; elle est rattachée une seule fois, par la carte, dans `dim_maille` (département vide si le centre est en mer ou hors de France).
- **Unité ou granularité :** une maille.
- **Exemple :** `47.25_5.00` (centre à 47,25° de latitude et 5,00° de longitude).
- **Statut :** validé.
- **Origine de la définition :** documentation de Copernicus EWDS ; schéma v0.
- **Ajouté par :** Aissatou Diallo, 2026-11-23

## Massif forestier

- **Définition :** ensemble de forêts d'un seul tenant.
- **Sources et colonnes :** aucune source explorée ne donne de découpage en massifs ; la BD Forêt V2 donne des zones de végétation d'au moins 5 000 m².
- **Divergences :** sans découpage officiel, deux personnes peuvent délimiter un massif différemment.
- **Règle retenue :** la commune remplace le massif comme zone d'étude (D006).
- **Unité ou granularité :** non définie.
- **Exemple :** non disponible.
- **Statut :** à vérifier.
- **Origine de la définition :** compréhension du groupe.
- **Ajouté par :** Audrey, 2026-11-17

## Météo des forêts

- **Définition :** dispositif d'information et de prévention de Météo-France, publié depuis 2023, qui donne chaque jour, pour chaque département de l'Hexagone et de la Corse, le niveau de danger de feu du lendemain et du surlendemain, sur une échelle de 4 niveaux. Il n'indique pas les incendies en cours ou à venir.
- **Sources et colonnes :** archives de la Météo des forêts sur data.gouv.fr (`date`, `num_dep`, `niveau_j1`, `niveau_j2`).
- **Divergences :** archives disponibles seulement depuis le 3 juin 2024, de fin mai ou début juin à l'automne.
- **Règle retenue :** utilisée pour vérifier la traduction de l'IFM en niveaux sur 2024-2026 (D008).
- **Unité ou granularité :** un département et un jour.
- **Exemple :** niveau 1 (faible) en Côte-d'Or pour le 30/07/2025.
- **Statut :** validé.
- **Origine de la définition :** PDF de présentation de la Météo des forêts (Météo-France).
- **Ajouté par :** Aissatou Diallo, Audrey, Jane, Melvyn, 2026-11-17

## Métrique

- **Définition :** valeur calculée à partir d'une ou de plusieurs données.
- **Sources et colonnes :** calculée à partir des données des sources.
- **Divergences :** voir « Donnée ».
- **Règle retenue :** chaque métrique a une formule écrite.
- **Unité ou granularité :** selon le calcul (pourcentage, nombre de jours…).
- **Exemple :** le nombre de feux partis le week-end, divisé par le nombre total de feux (BDIFF).
- **Statut :** proposé.
- **Origine de la définition :** cours du 19/11/2026 (KPI, indicateurs et critères RACER).
- **Ajouté par :** Melvyn, 2026-11-19

## Moyens humains et financiers

- **Définition :** les sapeurs-pompiers, le matériel et le budget dont dispose le SDIS pour lutter contre les feux.
- **Sources et colonnes :** Statistiques nationales des SDIS (annexes : effectifs professionnels et volontaires, dépenses de fonctionnement et d'investissement de chaque SDIS).
- **Divergences :** les statistiques donnent des totaux annuels pour tout le SDIS ; la commande parle des moyens que la direction peut déplacer d'une zone à une autre, qui ne sont pas connus.
- **Règle retenue :** aucune pour l'instant ; source « à interroger » dans la matrice.
- **Unité ou granularité :** un SDIS sur une année ; personnes et euros.
- **Exemple :** SDIS 21 en 2022 : 308 sapeurs-pompiers professionnels, 1 690 volontaires, 34 M€ de dépenses de fonctionnement.
- **Statut :** à vérifier.
- **Origine de la définition :** commande ; plaquette « Les statistiques des services d'incendie et de secours » (DGSCGC, édition 2023).
- **Ajouté par :** Aissatou Diallo, Audrey, Jane, Melvyn, 2026-11-17

## Niveau de danger

- **Définition :** échelle à 4 niveaux de la Météo des forêts : faible (vert), modéré (jaune), élevé (orange), très élevé (rouge).
- **Sources et colonnes :** Météo des forêts (`niveau_j1`, `niveau_j2`, valeurs de 1 à 4).
- **Divergences :** l'IFM n'a pas de niveaux mais une valeur continue ; EFFIS le découpe en 6 classes (voir « Danger élevé » et D008). La commande parle aussi d'« indice » et de « seuil » pour désigner la même échelle.
- **Règle retenue :** pour 2015-2023, niveau approché par les classes d'EFFIS (D008).
- **Unité ou granularité :** un département et un jour.
- **Exemple :** niveau 1 en Côte-d'Or pour le 30/07/2025.
- **Statut :** validé.
- **Origine de la définition :** PDF de présentation de la Météo des forêts (Météo-France).
- **Ajouté par :** Aissatou Diallo, Jane, 2026-11-17

## Niveau j1 / niveau j2

- **Définition :** dans chaque bulletin de la Météo des forêts, `niveau_j1` est le niveau de danger prévu pour le lendemain et `niveau_j2` celui du surlendemain.
- **Sources et colonnes :** Météo des forêts (`niveau_j1`, `niveau_j2`, et `date`, qui est la date du bulletin).
- **Divergences :** la fiche de la Météo des forêts indiquait ce sens comme « à vérifier » (source non officielle) ; il est confirmé par le PDF de Météo-France.
- **Règle retenue :** pour un feu du jour J, on lit `niveau_j1` du bulletin publié la veille (J-1) (D008).
- **Unité ou granularité :** un département et un jour.
- **Exemple :** le bulletin du 29/07/2025 donne `niveau_j1` = 1 pour la Côte-d'Or, c'est-à-dire pour le 30/07/2025.
- **Statut :** validé.
- **Origine de la définition :** PDF de présentation de la Météo des forêts (Météo-France).
- **Ajouté par :** Jane, Aissatou Diallo, 2026-11-19

## p-valeur

- **Définition :** probabilité d'obtenir un résultat au moins aussi marqué que celui observé si, en réalité, il n'y avait aucun effet (seul le hasard jouerait). Plus elle est petite, moins le hasard suffit à expliquer le résultat.
- **Sources et colonnes :** calculée par les tests statistiques des fiches (binomial, Fisher, Mann-Kendall, Mann-Whitney).
- **Divergences :** une petite p-valeur ne dit pas que l'effet est grand ; c'est pourquoi chaque fiche donne aussi l'écart réel (en feux, en jours ou en communes).
- **Règle retenue :** un résultat est retenu si la p-valeur est inférieure à 0,05 (seuil de 5 %), dans un test unilatéral quand l'hypothèse ne regarde qu'un sens.
- **Unité ou granularité :** un nombre entre 0 et 1.
- **Exemple :** indicateur 1 : 35 feux sur 118 hors juin-septembre, p = 0,144 : supérieur à 0,05, donc pas nettement au-dessus des 25 % attendus.
- **Statut :** proposé.
- **Origine de la définition :** définition statistique usuelle ; usage dans les fiches indicateur.
- **Ajouté par :** Jane, 2026-12-08

## P1, P2

- **Définition :** les deux parties de la problématique, une par question de la commande. **P1, le moment** : à partir de quel niveau d'indice déclencher le dispositif renforcé. **P2, le lieu et la période** : sur quels secteurs et à quelles périodes concentrer la prévention et la surveillance.
- **Sources et colonnes :** diagnostic du dossier KPI (`kpi/diagnostic.md`, section 1).
- **Divergences :** aucune.
- **Règle retenue :** chaque hypothèse et chaque indicateur est rattaché à P1 ou à P2 (tableau du diagnostic, spec).
- **Unité ou granularité :** sans objet.
- **Exemple :** l'indicateur 2 (jours à IFM 21,3 ou plus, plutôt jaune, d'un été à l'autre) répond à P1 ; l'indicateur 5 (feux par 100 km² de forêt) répond à P2.
- **Utilisé dans :** diagnostic ; spec ; étude externe.
- **Statut :** proposé.
- **Origine de la définition :** diagnostic (Aissatou, #224).
- **Ajouté par :** Jane, 2026-12-08

## Paramètre

- **Définition :** valeur qu'on peut faire varier dans le calcul d'un KPI, pour observer son effet sur le résultat.
- **Sources et colonnes :** choisi par le groupe, pas lu dans une source.
- **Divergences :** aucune.
- **Règle retenue :** chaque paramètre est testé sur plusieurs valeurs, et l'effet de chaque choix est noté dans la fiche indicateur.
- **Unité ou granularité :** selon le paramètre.
- **Exemple :** le seuil d'IFM retenu pour un indicateur : IFM 21,3 (plutôt jaune, classe « élevé » d'EFFIS) ou IFM 30 (jaune, parfois orange, guide de Copernicus EWDS) (D008, D031).
- **Statut :** proposé.
- **Origine de la définition :** cours du 19/11/2026 (KPI, indicateurs et critères RACER).
- **Ajouté par :** Melvyn, 2026-11-19

## Pente de Sen

- **Définition :** méthode pour mesurer une tendance : on calcule la pente entre toutes les paires d'années, puis on garde la médiane. Elle dit combien une mesure gagne ou perd par an.
- **Sources et colonnes :** calculée sur les résultats d'un indicateur année par année.
- **Divergences :** une droite des moindres carrés serait tirée par une année exceptionnelle ; la pente de Sen, une médiane, ne l'est presque pas.
- **Règle retenue :** pente de Sen, confirmée par le test de Mann-Kendall unilatéral au seuil de 5 % (voir « Tendance »).
- **Unité ou granularité :** unités de la mesure par an.
- **Exemple :** +0,5 jour à IFM 21,3 ou plus (plutôt jaune) par été en Côte-d'Or sur 1996-2025 (fiche de l'indicateur 2).
- **Utilisé dans :** fiche de l'indicateur 2 (Calcul, Bruit, Seuil d'alerte).
- **Statut :** proposé.
- **Origine de la définition :** méthode statistique usuelle (Sen, 1968).
- **Ajouté par :** Jane, 2026-12-08

## Pré-mortem

- **Définition :** exercice qui imagine que l'indicateur a échoué dans un an et cherche pourquoi : trois raisons plausibles, classées par probabilité et par gravité, avec un garde-fou pour les deux premières.
- **Sources et colonnes :** consigne du dossier KPI, partie C (jeu d'indicateurs v0).
- **Divergences :** aucune.
- **Règle retenue :** un pré-mortem pour le jeu d'indicateurs du groupe.
- **Unité ou granularité :** le jeu d'indicateurs.
- **Exemple :** l'indicateur 2 pourrait échouer faute de nouvelles données : les mises à jour de Copernicus EWDS sont arrêtées depuis le 16/11/2026, et l'été 2026 n'est disponible que jusqu'au 31/08.
- **Utilisé dans :** jeu d'indicateurs v0 du dossier KPI (partie C, à écrire).
- **Statut :** proposé.
- **Origine de la définition :** consigne du dossier KPI, partie C.
- **Ajouté par :** Jane, 2026-12-08

## Problématique

- **Définition :** la question centrale que pose la commande, en une phrase : ce que l'organisation veut faire, ce qui l'en empêche, et la décision à prendre. Les hypothèses et les indicateurs en découlent.
- **Sources et colonnes :** diagnostic du dossier KPI (`kpi/diagnostic.md`, section 1) ; commande « Saison feux 2027 ».
- **Divergences :** la nôtre a été écrite après les hypothèses et les indicateurs, une étape sautée puis rattrapée (D032).
- **Règle retenue :** une problématique, découpée en P1 et P2 (voir cette entrée).
- **Unité ou granularité :** sans objet.
- **Exemple :** « Avec un budget qui ne permet pas de renforcer le dispositif partout et tout l'été, comment le SDIS 21 peut-il choisir, pour 2027, les jours et les secteurs où le renforcer, alors que l'indice actuel le fait déclencher certains jours sans feu et rate des feux d'autres jours ? »
- **Utilisé dans :** diagnostic ; journal (D032).
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 1 ; diagnostic (Aissatou, #224).
- **Ajouté par :** Jane, 2026-12-08

## Proxy

- **Définition :** mesure indirecte, utilisée quand ce qu'on veut mesurer n'est dans aucune colonne ou ne se mesure pas directement. Chaque proxy a ses propres biais, à documenter.
- **Sources et colonnes :** selon le proxy.
- **Divergences :** les décisions « approximer » du journal (D006 à D012) reposent souvent sur un proxy.
- **Règle retenue :** chaque proxy est signalé, avec ses biais, dans la fiche indicateur, en disant le **sens** de chaque biais : surestimation ou sous-estimation de ce qu'on veut mesurer (consigne du dossier KPI, partie C). Par exemple, l'IFM 21,3 (plutôt jaune) compte bien plus de jours que le niveau orange de la Météo des forêts : il surestime les jours orange (D031) (fiche de l'indicateur 2).
- **Unité ou granularité :** selon le proxy.
- **Exemple :** la population de chaque commune (Admin Express) pour approcher les enjeux menacés par un feu (D011).
- **Statut :** proposé.
- **Origine de la définition :** cours du 19/11/2026 (KPI, indicateurs et critères RACER).
- **Ajouté par :** Melvyn, 2026-11-19 ; mis à jour par Jane, 2026-12-08 (sens du biais, #242)

## Question analytique

- **Définition :** question à laquelle les données peuvent répondre, et dont la réponse change une décision. Le test : si la réponse est X, la direction fait A ; si elle est Y, elle fait B ; si A et B sont identiques, la question n'est pas utile.
- **Sources et colonnes :** analyses de la commande (`docs/analyse/`) ; consigne du dossier KPI, partie B (« le n° de la question analytique (Q…) »).
- **Divergences :** la consigne les numérote Q… ; le projet les a numérotées Q1 à Q4 par personne dans les analyses de la commande, puis G1 à G11 pour le groupe, puis R1 à R6 après leur réduction (D020), et enfin **Q1 à Q9** dans le dossier KPI : une question atomique par hypothèse, avec le même numéro (Q2 répond à H2), chacune venant d'une question R (`kpi/objectifs.md`, partie 1).
- **Règle retenue :** dans le dossier KPI, les questions sont Q1 à Q9 (`kpi/objectifs.md`) ; chaque objectif dit à quelles questions Q il répond, et chaque Q dit de quelle question R elle vient.
- **Unité ou granularité :** sans objet.
- **Exemple :** Q9 (de R6, ancienne G11) : « sur 1996-2025, le nombre de jours d'été à IFM ≥ 21,3 (plutôt jaune) augmente-t-il en Côte-d'Or ? » ; si oui, le SDIS prévoit plus de jours de dispositif au budget 2027 ; sinon, il se base sur la moyenne (fiche de l'indicateur 2).
- **Utilisé dans :** analyses de la commande ; journal (D020) ; objectifs du dossier KPI ; fiches indicateur (ligne Rattachement).
- **Statut :** proposé.
- **Origine de la définition :** modèle d'analyse de la commande (`docs/analyse/_modele-analyse-commande.md`).
- **Ajouté par :** Jane, 2026-12-08 ; mis à jour par Jane, 2026-12-08 (questions Q1 à Q9 des objectifs, #261)

## Risque résiduel

- **Définition :** ce que le garde-fou d'un indicateur ne voit pas : le détournement ou l'erreur qui peut encore passer malgré lui.
- **Sources et colonnes :** consigne du dossier KPI, partie C.
- **Divergences :** aucune.
- **Règle retenue :** une ligne « Risque résiduel » par fiche, juste après le garde-fou.
- **Unité ou granularité :** sans objet.
- **Exemple :** pour l'indicateur 2, le contrepoids de la Météo des forêts ne couvre que les étés 2024 à 2026 : il vérifie le niveau des derniers étés, pas la tendance sur 30 étés.
- **Utilisé dans :** fiches indicateur (ligne Risque résiduel).
- **Statut :** proposé.
- **Origine de la définition :** consigne du dossier KPI, partie C.
- **Ajouté par :** Jane, 2026-12-08

## ROI (retour sur investissement)

- **Définition :** rapport entre ce qu'une action rapporte et ce qu'elle coûte : ROI = (bénéfices − coûts) / coûts, sur un horizon écrit (2, 3 ou 5 ans). Le coût compté est le coût total sur l'horizon : coût initial + (coût récurrent + coût caché) × nombre d'années. C'est un ratio, pas un montant : 200 % sur 5 000 € rapportent 10 000 €, 40 % sur 200 000 € en rapportent 80 000.
- **Sources et colonnes :** cours de KPI du 07/12/2026 (séance 4).
- **Divergences :** notre budget se compte en jours de dispositif, pas en euros, car le coût d'une journée n'est pas connu (D009) : un ROI en euros repose donc sur une hypothèse.
- **Règle retenue :** chaque chiffre du ROI a un statut (sourcé, estimé ou hypothèse) ; le ROI est **prévisionnel** : la recommandation n'est pas mise en œuvre, il dit ce qui doit être vrai pour qu'elle vaille son coût.
- **Unité ou granularité :** % sur l'horizon.
- **Exemple :** objectif O1, sur 2026-2029 : ROI = (69 955 € − 65 878 €) / 65 878 € = +6 % dans le scénario central ([dossier de ROI](../kpi/roi.md)).
- **Utilisé dans :** [dossier de ROI](../kpi/roi.md) (partie G de la consigne) ; classement des objectifs (partie F).
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 4 (« Chiffrer une recommandation »).
- **Ajouté par :** Jane, 2026-12-08

## Saison des feux

- **Définition :** période de l'année où des feux de forêt se déclarent et où le danger est surveillé.
- **Sources et colonnes :** commande (« l'été », « le printemps et l'été prochains ») ; Météo des forêts (publiée du 3 juin à l'automne) ; BDIFF (date de première alerte).
- **Divergences :** la commande parle de « l'été », la Météo des forêts couvre de juin à l'automne, mais en Côte-d'Or des feux partent dès mars (32 feux sur 120 en mars-avril, BDIFF). La phrase de la commande « autant de feux de forêt que l'été 2026 » ne précise pas s'il s'agit du nombre de feux ou de la surface brûlée.
- **Règle retenue :** aucune pour l'instant ; l'hypothèse sur les feux de printemps est à tester (spec V1).
- **Unité ou granularité :** des mois.
- **Exemple :** feux de Côte-d'Or de mars à octobre (BDIFF, 2006-2025).
- **Statut :** proposé.
- **Origine de la définition :** commande ; PDF de la Météo des forêts ; fiche BDIFF.
- **Ajouté par :** Aissatou Diallo, Audrey, Jane, 2026-11-17

## SDIS

- **Définition :** service départemental d'incendie et de secours : les sapeurs-pompiers d'un département. Avec la BSPP (Paris et petite couronne) et le BMPM (Marseille), ils forment les services d'incendie et de secours (SIS).
- **Sources et colonnes :** Interventions SDIS (une ligne par service) ; Statistiques nationales des SDIS.
- **Divergences :** le territoire d'un SIS ne coïncide pas toujours avec un département (voir « Département »).
- **Règle retenue :** aucune.
- **Unité ou granularité :** un service d'incendie et de secours.
- **Exemple :** SDIS 21 (Côte-d'Or), notre commanditaire.
- **Statut :** validé.
- **Origine de la définition :** description du jeu « Interventions réalisées par les services d'incendie et de secours » (ministère de l'Intérieur, data.gouv.fr).
- **Ajouté par :** Aissatou Diallo, Melvyn, 2026-11-17

## Seuil actuel

- **Définition :** niveau de la Météo des forêts à partir duquel le SDIS 21 déclenche aujourd'hui le dispositif renforcé.
- **Sources et colonnes :** commande (« le seuil actuel ne nous convient pas »).
- **Divergences :** sa valeur n'est pas donnée dans la commande ; on ne sait pas s'il est le même partout dans le département.
- **Règle retenue :** à demander à la direction du SDIS 21.
- **Unité ou granularité :** un niveau de 1 à 4.
- **Exemple :** non disponible.
- **Statut :** à vérifier.
- **Origine de la définition :** commande.
- **Ajouté par :** Audrey, Jane, 2026-11-17

## Seuil d'alerte

- **Définition :** valeur d'un indicateur au-delà de laquelle la variation n'est plus du bruit et déclenche une décision écrite à l'avance. Il est placé au-delà de la plus forte variation observée dans l'historique, à la même période de l'année. Ce n'est pas la cible de l'objectif.
- **Sources et colonnes :** calculé sur l'historique d'un indicateur.
- **Divergences :** trois sens possibles dans le projet : (1) le seuil d'alerte du cours de KPI, retenu ici ; (2) le **seuil de déclenchement** du dispositif renforcé, niveau de l'indice que cherche P1 (voir « Seuil actuel ») ; (3) l'ancien « Seuil d'alerte » des fiches, devenu **critère de confirmation** (#237).
- **Règle retenue :** « seuil d'alerte » au sens du cours seulement ; « seuil de déclenchement » pour le niveau d'indice du dispositif ; « critère de confirmation » pour le test de l'hypothèse.
- **Unité ou granularité :** celle de l'indicateur.
- **Exemple :** un été avec au moins 63 jours à IFM 21,3 ou plus (plutôt jaune) dépasserait la tendance de plus que l'écart le plus fort des 30 derniers étés (+46 jours en 2019) : le SDIS revoit alors le nombre de jours de dispositif (fiche de l'indicateur 2).
- **Utilisé dans :** fiches indicateur (ligne Seuil d'alerte).
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 3 ; consigne du dossier KPI, partie D.
- **Ajouté par :** Jane, 2026-12-08

## Situation de référence

- **Définition :** situation à laquelle on compare la valeur d'un indicateur pour dire si elle est haute ou basse. Elle compare des périodes équivalentes, pour tenir compte de la saison (moins de feux en juin qu'en août), et elle est choisie **avant** de regarder les résultats. En anglais : *baseline*.
- **Sources et colonnes :** cours de KPI du 07/12/2026 (séance 3).
- **Divergences :** s'il y a une tendance, la moyenne des années passées sous-estime la valeur attendue ; la référence est alors la valeur de la tendance pour l'année.
- **Règle retenue :** ligne « Référence » de chaque fiche, avec la saison et la date du choix.
- **Unité ou granularité :** celle de l'indicateur.
- **Exemple :** pour l'indicateur 2, l'été 2025 (21 jours à IFM 21,3 ou plus, plutôt jaune) est comparé à la moyenne des étés de juin à septembre 1996-2025 (13,2 jours), et non à une année entière.
- **Utilisé dans :** fiches indicateur (ligne Référence) ; plan d'attribution ; dossier de ROI.
- **Statut :** proposé.
- **Origine de la définition :** cours de KPI, séance 3 ; consigne du dossier KPI, partie D.
- **Ajouté par :** Jane, 2026-12-08

## Station météo

- **Définition :** poste de mesure de Météo-France, qui enregistre chaque jour la pluie, les températures, le vent et l'humidité.
- **Sources et colonnes :** Données climatologiques (`NUM_POSTE`, `RR`, `TX`, `TN`, `FFM`, `UN`) ; tables `dim_station` et `fait_meteo_jour`.
- **Divergences :** toutes les stations ne mesurent pas le vent et l'humidité ; la pluie du jour J est mesurée de J 6 h à J+1 6 h (UTC), et non de minuit à minuit.
- **Règle retenue :** le département est donné par les 2 premiers chiffres de `NUM_POSTE`, la commune est celle qui contient la station (par la carte) ; les valeurs sont déjà en °C, mm, m/s et % et ne doivent pas être divisées par 10.
- **Unité ou granularité :** une station ; un jour.
- **Exemple :** `21056001`, une station de Côte-d'Or.
- **Statut :** validé.
- **Origine de la définition :** documentation des Données climatologiques de Météo-France ; schéma v0.
- **Ajouté par :** Aissatou Diallo, 2026-11-23

## Surface parcourue

- **Définition :** surface touchée par un feu, détaillée par type de végétation.
- **Sources et colonnes :** BDIFF (colonnes de surfaces parcourues, en m², et colonne de précision des surfaces).
- **Divergences :** en Côte-d'Or, 63 surfaces sur 120 sont estimées et 57 mesurées ; les définitions des surfaces ont changé en 2023 (fusion avec Prométhée), donc les feux de 2022 et avant ne sont pas strictement comparables à ceux de 2023 et après.
- **Règle retenue :** aucune pour l'instant ; à traiter dans le profil qualité de la BDIFF (ticket #42).
- **Unité ou granularité :** un feu ; m² (à convertir en hectares).
- **Exemple :** 439,6 ha parcourus en Côte-d'Or de 2006 à 2025 (BDIFF).
- **Statut :** validé.
- **Origine de la définition :** portail BDIFF (page « Définitions »).
- **Ajouté par :** Audrey, 2026-11-19

## Table de passage des communes fusionnées

- **Définition :** table qui relie chaque ancien code INSEE, disparu après une fusion de communes, au code de la commune actuelle.
- **Sources et colonnes :** Admin Express 2017 et édition la plus récente ; table `passage_commune` (`code_insee_ancien`, `code_insee_actuel`).
- **Divergences :** un feu enregistré avec un ancien code ne se relie pas à l'édition récente d'Admin Express (voir « Code INSEE de la commune »).
- **Règle retenue :** chaque commune de 2017 qui n'existe plus est rattachée à la commune actuelle qui contient un point de son ancien contour (D023) ; `fait_feu` garde le code d'origine (`code_insee_bdiff`) et le code actuel (`code_insee`).
- **Unité ou granularité :** un ancien code de commune.
- **Exemple :** 6 codes ont disparu en Côte-d'Or, dont `21213` ; aucun feu de Côte-d'Or n'en porte (vérifié sur 2006-2025), la table sert pour la région et la France.
- **Statut :** validé (D023).
- **Origine de la définition :** schéma v0 ; Code officiel géographique de l'INSEE.
- **Ajouté par :** Aissatou Diallo, 2026-11-23

## Tendance

- **Définition :** évolution moyenne d'une mesure au fil des années, dite en unités gagnées ou perdues par an (ou par décennie). Elle répond à « est-ce que ça augmente ? », et non à « est-ce que la dernière année était haute ? ».
- **Sources et colonnes :** calculée sur les résultats d'un indicateur année par année (par exemple, les jours à IFM 21,3 ou plus (plutôt jaune) de chaque été).
- **Divergences :** une moyenne des écarts serait tirée par un été exceptionnel (2003, 2019, 2020) ; la pente de Sen, une médiane, ne l'est presque pas.
- **Règle retenue :** pente de Sen (médiane des pentes entre toutes les paires d'années), confirmée par le test de Mann-Kendall unilatéral au seuil de 5 % (fiche de l'indicateur 2).
- **Unité ou granularité :** unités de la mesure par an.
- **Exemple :** au seuil IFM 21,3 (plutôt jaune), les jours au-dessus du seuil en Côte-d'Or augmentent de 0,5 jour par été (5 jours par décennie) sur 1996-2025 (fiche de l'indicateur 2).
- **Statut :** proposé.
- **Origine de la définition :** fiche de l'indicateur 2 (G11, H9).
- **Ajouté par :** Jane, 2026-12-08

## Territoire national

- **Définition :** l'ensemble du territoire français auquel la direction veut comparer la Côte-d'Or.
- **Sources et colonnes :** commande (« par rapport au reste du territoire national ») ; Météo des forêts (`num_dep`) ; BDIFF ; Interventions SDIS.
- **Divergences :** la Météo des forêts ne couvre que l'Hexagone et la Corse (96 départements) ; la BDIFF et les Interventions SDIS comprennent aussi l'outre-mer.
- **Règle retenue :** la France métropolitaine (96 départements, Corse comprise) ; l'outre-mer est écarté dès la couche silver (D022). Il faut écrire « France métropolitaine », et non « France », dans les indicateurs et le tableau de bord.
- **Unité ou granularité :** un département.
- **Exemple :** 2 632 feux en France sur les étés 2024 et 2025 (BDIFF).
- **Statut :** validé (D022).
- **Origine de la définition :** commande ; fiches des sources ; D022.
- **Ajouté par :** Jane, 2026-11-17 ; mis à jour par Aissatou Diallo, 2026-11-23

## Termes écartés

- **« Autant de feux que l'été 2026 »** (proposé par Jane, 2026-11-17) : écarté, car ce n'est pas un terme mais une phrase de la commande. Son ambiguïté (nombre de feux ou surface brûlée ?) est notée dans l'entrée « Saison des feux ».
