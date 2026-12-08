# Les sources du projet

Dernière mise à jour : 2026-12-05 (ticket #196)

Cette page rassemble, pour chacune des **6 sources retenues** (D020), ce qui existe dans le dépôt : sa fiche d'identité, son script de chargement et son profil qualité. Le détail de chaque source est dans sa fiche ; l'inventaire et la matrice questions × sources sont dans `docs/sources/`.

**Les données brutes ne sont pas dans le dépôt.** Chaque membre les télécharge avec les scripts de `src/`, dans `data/raw/`, qui est exclu de Git. Pour la BDIFF, c'est aussi une condition de sa licence (D005).

## Les 6 sources retenues

| Source | Producteur | Ce qu'on en utilise | Licence | Fiche | Chargement | Profil qualité |
|---|---|---|---|---|---|---|
| **BDIFF** (Base de données sur les incendies de forêts en France) | Ministère de l'Agriculture ; portail de l'IGN | Feux de forêt de France métropolitaine (D022), 2006-2025 téléchargés, **2015-2025** pour les indicateurs (D021) | Divergence entre la Licence Ouverte et les mentions légales : on applique la règle la plus stricte, sans publier ni modifier les fichiers (D005) | [fiche](sources/fiche-bdiff.md) | [`charger_bdiff.py`](../src/charger_bdiff.py) | [profil](qualite/profil-bdiff.md) |
| **Copernicus EWDS** (Indice Forêt Météo, IFM) | Copernicus Emergency Management Service (ECMWF) | Région : **1996-2025** pour les 30 étés de l'indicateur 2 (D025), 2026 (janvier à août) pour le contrôle ; France métropolitaine : **2015-2025** (indicateur 3) | CC-BY 4.0, avec citation de la source | [fiche](sources/fiche-copernicus-ewds-ifm.md) | [`charger_copernicus.py`](../src/charger_copernicus.py) | à venir (#118) |
| **Météo des forêts** | Météo-France | Niveaux de danger des 96 départements de métropole, **2024-2026**, pour contrôler la traduction de l'IFM en niveaux (D008) | Licence Ouverte 2.0 | [fiche](sources/fiche-meteo-des-forets.md) | [`charger_meteo_des_forets.py`](../src/charger_meteo_des_forets.py) | [profil](qualite/profil-meteo-des-forets.md) |
| **Admin Express COG** | IGN | Communes de France métropolitaine, édition la plus récente (2026) et **2017** pour la table de passage des communes fusionnées (D023) ; contours des départements | Licence Ouverte 2.0 | [fiche](sources/fiche-admin-express.md) | [`charger_admin_express.py`](../src/charger_admin_express.py) | [profil](qualite/profil-admin-express.md) |
| **BD Forêt V2** | IGN | Zones de forêt de la **Côte-d'Or**, d'après les photos aériennes de **2014** (édition diffusée en 2017) | Licence Ouverte 2.0 | [fiche](sources/fiche-bd-foret-v2.md) | [`charger_bd_foret.py`](../src/charger_bd_foret.py) | [profil](qualite/profil-bd-foret.md) |
| **Données climatologiques quotidiennes** | Météo-France | Mesures des stations de la **Côte-d'Or** (pluie, températures, vent, humidité), **2015-2025** pour l'indicateur 4 (H5) | Licence Ouverte 2.0 | [fiche](sources/fiche-donnees-climatologiques-quotidiennes.md) | [`charger_climatologie.py`](../src/charger_climatologie.py) | [profil](qualite/profil-climatologie.md) |

Comment lancer chaque script : README, partie « Charger les données (couche bronze) ». Comment les tables de l'entrepôt sont construites à partir de ces sources : `docs/schema-entrepot.md`.

## Les sources écartées

| Source | Statut | Raison |
|---|---|---|
| [SIM2](sources/fiche-sim2-meteo-france.md) (Météo-France) | Écartée (D020) | Redondante avec les Données climatologiques, qui sont mesurées et non modélisées |
| [Statistiques nationales des SDIS](sources/fiche-statistiques-nationales-sdis.md) (DGSCGC) | Écartée (D020) | Ne sert à aucune question retenue |
| [EFFIS](sources/fiche-effis.md) (Commission européenne) | Écartée (D013) | L'indice n'est disponible qu'en images ; Copernicus EWDS donne le même indice en valeurs |
| [Interventions SDIS](sources/fiche-interventions-sdis.md) (ministère de l'Intérieur) | Contrôle seulement (D020) | Sert à vérifier la complétude de la BDIFF, pas au tableau de bord |

## Pour aller plus loin

- [Inventaire des sources](sources/inventaire.md) : toutes les sources étudiées au départ.
- [Matrice questions × sources](sources/matrice.md) : ce que chaque source apporte à chaque question.
- [Périmètre retenu](perimetre-retenu.md) : l'analyse SWOT qui a conduit aux 6 sources (D020).
