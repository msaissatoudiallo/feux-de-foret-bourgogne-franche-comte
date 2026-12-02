"""Profil qualité des Données climatologiques quotidiennes de Météo-France (ticket #121).

Lit les fichiers bruts de la Côte-d'Or déposés par src/charger_climatologie.py
dans data/raw/climatologie/, sans les modifier, et mesure leur qualité selon
les six dimensions de la spec (partie 7) : complétude (cellule, ligne,
période), exactitude, cohérence, validité, unicité et actualité.

- Paramètres étudiés : les cinq de la table silver fait_meteo_jour
  (src/schema_silver.sql) : pluie RR, températures TX et TN, vent moyen FFM,
  humidité minimale UN, avec leurs codes qualité.
- Territoire : la Côte-d'Or, seul département chargé (ticket #117).
- Période principale 2015-2025 (D021), celle de l'indicateur 4 (H5) ; le
  fichier complet (1950-2026) sert aux contrôles de structure.
- Si la BDIFF est aussi téléchargée (data/raw/bdiff/), le profil compte les
  stations qui mesurent chaque paramètre les jours de feu en Côte-d'Or.
- Le résultat est écrit en tableaux Markdown, repris tel quel dans
  docs/qualite/profil-climatologie.md : chaque chiffre du profil vient de ce script.

Utilisation (environnement activé, depuis la racine du dépôt) :
    python src/qualite/profil_climatologie.py                  # affiche le profil
    python src/qualite/profil_climatologie.py --sortie profil.md
"""

import argparse
import csv
import gzip
import io
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent.parent
DOSSIER = RACINE / "data" / "raw" / "climatologie"
DOSSIER_BDIFF = RACINE / "data" / "raw" / "bdiff"

# Les deux groupes de paramètres publiés par Météo-France, et les paramètres
# de fait_meteo_jour que chacun contient.
GROUPES = {"RR-T-Vent": ["RR", "TX", "TN", "FFM"], "autres-parametres": ["UN"]}
PARAMETRES = ["RR", "TX", "TN", "FFM", "UN"]
NOMS = {
    "RR": "pluie, mm", "TX": "température maximale, °C", "TN": "température minimale, °C",
    "FFM": "vent moyen, m/s", "UN": "humidité minimale, %",
}

# Codes qualité définis dans les descriptifs des champs de Météo-France.
CODES_QUALITE = {"0": "protégée", "1": "validée", "9": "filtrée", "2": "douteuse"}

# Période de l'indicateur 4 (H5) : règle commune des indicateurs de feux (D021).
DEBUT, FIN = 2015, 2025
COTE_D_OR = "21"


def lire_groupe(groupe: str) -> tuple[pd.DataFrame, list[dict]]:
    """Lit tous les fichiers d'un groupe de paramètres (périodes ancienne et récente).

    Tout reste en texte (dtype str, vides gardés tels quels) pour voir la donnée
    comme Météo-France l'a écrite. Renvoie aussi, pour chaque fichier, le nombre
    de lignes de données du gzip et son nombre de colonnes, pour le contrôle de lecture.
    """
    fichiers = sorted(DOSSIER.glob(f"Q_{COTE_D_OR}_*_{groupe}.csv.gz"))
    if not fichiers:
        sys.exit(f"Aucun fichier {groupe} dans {DOSSIER} : lancer d'abord python src/charger_climatologie.py")
    morceaux, controles = [], []
    for fichier in fichiers:
        with gzip.open(fichier, "rt", encoding="utf-8") as flux:
            texte = flux.read()
        tableau = pd.read_csv(io.StringIO(texte), sep=";", dtype=str, keep_default_na=False)
        # Le nom contient la période (ex. previous-1950-2024) : on la garde pour
        # repérer un chevauchement entre les fichiers ancien et récent.
        tableau["fichier"] = fichier.name
        morceaux.append(tableau)
        lignes_gzip = sum(1 for ligne in texte.splitlines()[1:] if ligne.strip())
        controles.append({"fichier": fichier.name, "lignes_gzip": lignes_gzip, "lues": len(tableau),
                          "colonnes": len(texte.split("\n", 1)[0].split(";"))})
    return pd.concat(morceaux, ignore_index=True), controles


def lire_descriptif(groupe: str) -> list[str]:
    """Noms des champs décrits par Météo-France pour un groupe (premier mot de chaque ligne « NOM : texte »)."""
    chemin = DOSSIER / f"Q_descriptif_champs_{groupe}.csv"
    noms = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        champ = re.match(r"^([A-Z0-9_]+)\s*:", ligne)
        if champ:
            noms.append(champ.group(1))
    return noms


def ajouter_colonnes_de_travail(mesures: pd.DataFrame, parametres: list[str]) -> pd.DataFrame:
    """Ajoute la date, l'année et chaque paramètre en nombre, sans toucher aux colonnes d'origine."""
    mesures = mesures.copy()
    # errors="coerce" : une date impossible (ex. 20230231) devient NaT et est
    # comptée en validité, au lieu de faire planter le script.
    mesures["date"] = pd.to_datetime(mesures["AAAAMMJJ"], format="%Y%m%d", errors="coerce")
    mesures["annee"] = mesures["date"].dt.year
    for parametre in parametres:
        mesures[f"{parametre}_val"] = pd.to_numeric(mesures[parametre], errors="coerce")
    return mesures


def part(nombre: int, total: int) -> str:
    """Écrit « nombre (pourcentage) », à la française (même fonction que le profil de la BDIFF)."""
    if total == 0:
        return "0"
    return f"{nombre} ({100 * nombre / total:.1f} %)".replace(".", ",")


def tableau_markdown(lignes: list[list], entetes: list[str]) -> str:
    """Construit un tableau Markdown (même fonction que le profil de la BDIFF)."""
    texte = "| " + " | ".join(entetes) + " |\n|" + "---|" * len(entetes) + "\n"
    for ligne in lignes:
        texte += "| " + " | ".join(str(valeur) for valeur in ligne) + " |\n"
    return texte


def nombre(valeur: float) -> str:
    """Écrit un nombre avec une virgule décimale."""
    return f"{valeur:g}".replace(".", ",")


def periode(mesures: pd.DataFrame) -> pd.DataFrame:
    """Lignes de la période principale (2015-2025)."""
    return mesures[mesures["annee"].between(DEBUT, FIN)]


def volume(groupes: dict, controles: list[dict]) -> str:
    """Lignes et stations par fichier, contrôle de lecture et comparaison des colonnes au descriptif."""
    lignes = []
    for controle in controles:
        groupe = next(g for g in GROUPES if g in controle["fichier"])
        tableau = groupes[groupe][groupes[groupe]["fichier"] == controle["fichier"]]
        lignes.append([
            f"`{controle['fichier']}`", controle["lues"], tableau["NUM_POSTE"].nunique(),
            f"{tableau['AAAAMMJJ'].min()} au {tableau['AAAAMMJJ'].max()}", controle["colonnes"],
        ])
    texte = tableau_markdown(lignes, ["Fichier", "Lignes (station × jour)", "Stations", "Dates", "Colonnes"])
    # Contrôle de lecture : pandas doit lire autant de lignes que le gzip en contient.
    ecarts = [c["fichier"] for c in controles if c["lignes_gzip"] != c["lues"]]
    texte += ("\nContrôle de lecture : écart pour " + ", ".join(ecarts) + ".\n") if ecarts else (
        f"\nContrôle de lecture : pour les {len(controles)} fichiers, le nombre de lignes lues est égal au nombre de lignes du fichier.\n")
    # Chaque colonne de mesure doit être décrite par Météo-France (sinon on ne sait pas la lire).
    for groupe, tableau in groupes.items():
        decrits = set(lire_descriptif(groupe))
        colonnes = [c for c in tableau.columns if c not in ("fichier", "date", "annee") and not c.endswith("_val")]
        # Les codes qualité (Q + nom du champ) sont décrits une seule fois, de façon générale.
        non_decrites = [c for c in colonnes if c not in decrits and not (c.startswith("Q") and c[1:] in decrits)]
        texte += f"\n`{groupe}` : {len(colonnes)} colonnes, dont {len(non_decrites)} absentes du descriptif des champs{(' (' + ', '.join(non_decrites) + ')') if non_decrites else ''}.\n"
    return texte


def tableau_du_parametre(groupes: dict, parametre: str) -> pd.DataFrame:
    """Renvoie le fichier qui contient un paramètre : UN est dans « autres paramètres », le reste dans « RR-T-Vent »."""
    return groupes["autres-parametres"] if parametre == "UN" else groupes["RR-T-Vent"]


def completude_cellule(groupes: dict) -> str:
    """Pour chaque paramètre (2015-2025) : stations qui le mesurent, puis jours manquants pendant leur période de mesure.

    Une station qui ne mesure pas un paramètre a toujours la cellule vide, et une
    station peut commencer ou arrêter un paramètre en cours de période. Un jour
    ne compte donc comme manquant que s'il tombe entre le premier et le dernier
    jour où la station a mesuré ce paramètre (bornes comprises), et qu'il n'a
    pas de valeur, que la ligne soit vide ou absente du fichier.
    """
    lignes = []
    for parametre in PARAMETRES:
        p = periode(tableau_du_parametre(groupes, parametre))
        mesures = p[p[parametre] != ""]
        bornes = mesures.groupby("NUM_POSTE")["date"].agg(["min", "max", "nunique"])
        jours_attendus = int(((bornes["max"] - bornes["min"]).dt.days + 1).sum())
        jours_manquants = jours_attendus - int(bornes["nunique"].sum())
        lignes.append([
            f"`{parametre}` ({NOMS[parametre]})", f"{len(bornes)} sur {p['NUM_POSTE'].nunique()}",
            part(jours_manquants, jours_attendus),
        ])
    return tableau_markdown(lignes, [
        "Paramètre (2015-2025)", "Stations qui le mesurent",
        "Jours sans valeur, entre le premier et le dernier jour de mesure de chaque station",
    ])


def completude_ligne(mesures: pd.DataFrame) -> str:
    """Station-jours utilisables pour l'indicateur 4 (H5), qui croise TX et RR."""
    p = periode(mesures)
    tx, rr = p["TX"] != "", p["RR"] != ""
    lignes = [
        ["Station-jours de 2015-2025", len(p)],
        ["avec TX et RR", part(int((tx & rr).sum()), len(p))],
        ["avec RR seulement (poste pluviométrique)", part(int((rr & ~tx).sum()), len(p))],
        ["sans aucun des paramètres RR, TX, TN, FFM", part(int((p[["RR", "TX", "TN", "FFM"]] == "").all(axis=1).sum()), len(p))],
    ]
    return tableau_markdown(lignes, ["Lignes (RR-T-Vent)", "Nombre"])


def jours_de_feu() -> pd.Series | None:
    """Dates de première alerte des feux de Côte-d'Or sur 2015-2025, si la BDIFF est téléchargée."""
    fichiers = sorted(DOSSIER_BDIFF.glob("bdiff_*.zip"))
    if not fichiers:
        return None
    dates = []
    for fichier in fichiers:
        with zipfile.ZipFile(fichier) as archive:
            lignes = archive.read("Incendies.csv").decode("utf-8-sig").splitlines()
        debut = next(i for i, ligne in enumerate(lignes) if ligne.startswith("Année;"))
        for feu in csv.DictReader(lignes[debut:], delimiter=";"):
            if feu["Département"] == COTE_D_OR and DEBUT <= int(feu["Année"]) <= FIN:
                dates.append(feu["Date de première alerte"][:10])
    return pd.to_datetime(pd.Series(dates), format="%Y-%m-%d")


def completude_periode(groupes: dict) -> str:
    """Stations actives par année, jours sans aucune mesure, et couverture des jours de feu."""
    rtv, autres = groupes["RR-T-Vent"], groupes["autres-parametres"]
    lignes = []
    for annee in range(DEBUT, FIN + 1):
        ligne = [annee]
        for parametre, tableau in [("RR", rtv), ("TX", rtv), ("FFM", rtv), ("UN", autres)]:
            ligne.append(tableau.loc[(tableau["annee"] == annee) & (tableau[parametre] != ""), "NUM_POSTE"].nunique())
        lignes.append(ligne)
    texte = tableau_markdown(lignes, ["Année", "Stations RR", "Stations TX", "Stations FFM", "Stations UN"])
    # Jours du calendrier sans aucune station pour un paramètre : un trou que
    # le nombre de stations par an ne montre pas.
    calendrier = pd.date_range(f"{DEBUT}-01-01", f"{FIN}-12-31")
    trous = []
    for parametre, tableau in [("RR", rtv), ("TX", rtv), ("FFM", rtv), ("UN", autres)]:
        jours = set(tableau.loc[tableau[parametre] != "", "date"])
        trous.append(f"{parametre} : {sum(1 for jour in calendrier if jour not in jours)}")
    texte += f"\nJours de 2015-2025 ({len(calendrier)} jours) sans aucune station qui mesure : " + ", ".join(trous) + ".\n"
    feux = jours_de_feu()
    if feux is None:
        texte += "\nCouverture des jours de feu : BDIFF absente de data/raw/bdiff/, non calculée.\n"
        return texte
    lignes = []
    for parametre, tableau in [("RR", rtv), ("TX", rtv), ("FFM", rtv), ("UN", autres)]:
        par_jour = tableau[tableau[parametre] != ""].groupby("date")["NUM_POSTE"].nunique()
        stations = feux.map(par_jour).fillna(0).astype(int)
        lignes.append([parametre, int(stations.min()), int(stations.median()), int((stations == 0).sum())])
    texte += f"\n" + tableau_markdown(lignes, [
        f"Jours de feu en Côte-d'Or (2015-2025, {len(feux)} feux)", "Stations au minimum",
        "Stations en médiane", "Feux sans aucune station",
    ])
    return texte


def exactitude(groupes: dict) -> str:
    """Codes qualité (2015-2025) et valeurs extrêmes, pour repérer une erreur d'unité ou de saisie."""
    lignes = []
    for parametre in PARAMETRES:
        tableau = periode(tableau_du_parametre(groupes, parametre))
        codes = tableau.loc[tableau[parametre] != "", f"Q{parametre}"]
        lignes.append([f"`{parametre}`"] + [part(int((codes == code).sum()), len(codes)) for code in CODES_QUALITE]
                      + [part(int((codes == "").sum()), len(codes))])
    texte = tableau_markdown(lignes, ["Valeurs de 2015-2025"] + [f"Code {c} ({n})" for c, n in CODES_QUALITE.items()] + ["Sans code"])
    lignes = []
    for parametre in PARAMETRES:
        tableau = periode(tableau_du_parametre(groupes, parametre))
        valeurs = tableau.dropna(subset=[f"{parametre}_val"])
        for sens, ligne in [("min", valeurs.loc[valeurs[f"{parametre}_val"].idxmin()]), ("max", valeurs.loc[valeurs[f"{parametre}_val"].idxmax()])]:
            lignes.append([f"`{parametre}` {sens}", nombre(ligne[f"{parametre}_val"]), f"{ligne['NOM_USUEL']} ({ligne['NUM_POSTE']})", ligne["AAAAMMJJ"]])
    texte += "\n" + tableau_markdown(lignes, ["Valeur extrême (2015-2025)", "Valeur", "Station", "Date"])
    return texte


def coherence(groupes: dict) -> str:
    """Accords entre colonnes : TN et TX, valeur et code qualité, position des stations."""
    lignes = []
    rtv = periode(groupes["RR-T-Vent"])
    les_deux = rtv.dropna(subset=["TN_val", "TX_val"])
    lignes.append(["TN plus grande que TX le même jour (2015-2025)", part(int((les_deux["TN_val"] > les_deux["TX_val"]).sum()), len(les_deux))])
    for parametre in PARAMETRES:
        tableau = tableau_du_parametre(groupes, parametre)
        incoherent = (tableau[parametre] == "") & (tableau[f"Q{parametre}"] != "")
        # Deux comptes : tout le fichier, et la période de l'indicateur 4 (H5).
        lignes.append([f"`{parametre}` vide alors que son code qualité est rempli",
                       f"{int(incoherent.sum())} sur 1950-2026, dont {int((incoherent & tableau['annee'].between(DEBUT, FIN)).sum())} sur 2015-2025"])
    for groupe, tableau in groupes.items():
        positions = tableau.groupby("NUM_POSTE")[["LAT", "LON", "ALTI"]].nunique().max(axis=1)
        lignes.append([f"Stations dont la position change dans `{groupe}`", int((positions > 1).sum())])
    return tableau_markdown(lignes, ["Contrôle", "Lignes ou stations concernées"])


def validite(groupes: dict) -> str:
    """Formats et plages de valeurs attendus par le schéma silver (fait_meteo_jour, dim_station)."""
    lignes = []
    for groupe, tableau in groupes.items():
        lignes.append([f"`{groupe}` : date AAAAMMJJ impossible", int(tableau["date"].isna().sum())])
        lignes.append([f"`{groupe}` : NUM_POSTE qui n'a pas 8 chiffres ou ne commence pas par 21",
                       int((~tableau["NUM_POSTE"].str.fullmatch(r"21\d{6}")).sum())])
    for parametre in PARAMETRES:
        tableau = tableau_du_parametre(groupes, parametre)
        rempli = tableau[tableau[parametre] != ""]
        lignes.append([f"`{parametre}` rempli mais pas un nombre", int(rempli[f"{parametre}_val"].isna().sum())])
        lignes.append([f"`Q{parametre}` hors des codes 0, 1, 2, 9 (vide exclu)",
                       int(((tableau[f"Q{parametre}"] != "") & ~tableau[f"Q{parametre}"].isin(CODES_QUALITE)).sum())])
    rtv, autres = groupes["RR-T-Vent"], groupes["autres-parametres"]
    # Contraintes CHECK de fait_meteo_jour.
    lignes.append(["`RR` négative (CHECK rr_mm >= 0)", int((rtv["RR_val"] < 0).sum())])
    lignes.append(["`FFM` négatif (CHECK ffm_ms >= 0)", int((rtv["FFM_val"] < 0).sum())])
    lignes.append(["`UN` hors de 0 à 100 (CHECK)", int((~autres["UN_val"].dropna().between(0, 100)).sum())])
    texte = tableau_markdown(lignes, ["Contrôle (1950-2026)", "Lignes concernées"])
    lat = pd.to_numeric(rtv["LAT"], errors="coerce")
    lon = pd.to_numeric(rtv["LON"], errors="coerce")
    texte += (f"\nPosition des stations : latitude de {nombre(lat.min())} à {nombre(lat.max())}, "
              f"longitude de {nombre(lon.min())} à {nombre(lon.max())} (à comparer au contour de la Côte-d'Or d'Admin Express).\n")
    return texte


def unicite(groupes: dict) -> str:
    """Doublons sur la clé de fait_meteo_jour (station + date), dans et entre les fichiers."""
    lignes = []
    for groupe, tableau in groupes.items():
        lignes.append([f"`{groupe}` : station + date en double", int(tableau.duplicated(["NUM_POSTE", "AAAAMMJJ"]).sum())])
        lignes.append([f"`{groupe}` : station + date présente dans les deux fichiers (ancien et récent)",
                       int((tableau.groupby(["NUM_POSTE", "AAAAMMJJ"])["fichier"].nunique() > 1).sum())])
    return tableau_markdown(lignes, ["Contrôle (1950-2026)", "Résultat"])


def actualite(groupes: dict) -> str:
    """Première et dernière date de chaque fichier, et date de téléchargement.

    Le fichier récent (« latest ») est mis à jour chaque jour par Météo-France :
    ses valeurs et ses codes qualité peuvent changer d'un téléchargement à
    l'autre. La date de téléchargement (date de modification du fichier sur le
    disque) dit donc à quel état des données correspondent les chiffres.
    """
    lignes = []
    for groupe, tableau in groupes.items():
        for fichier, partie in tableau.groupby("fichier"):
            telecharge = pd.Timestamp((DOSSIER / fichier).stat().st_mtime, unit="s").strftime("%Y-%m-%d")
            lignes.append([f"`{fichier}`", partie["AAAAMMJJ"].min(), partie["AAAAMMJJ"].max(), telecharge])
    return tableau_markdown(lignes, ["Fichier", "Première date", "Dernière date", "Téléchargé le"])


def main() -> None:
    """Calcule le profil et l'écrit à l'écran ou dans un fichier Markdown."""
    parser = argparse.ArgumentParser(description="Profil qualité des Données climatologiques (ticket #121).")
    parser.add_argument("--sortie", type=Path, help="fichier Markdown où écrire le profil (défaut : écran)")
    args = parser.parse_args()

    groupes, controles = {}, []
    for groupe, parametres in GROUPES.items():
        tableau, controle = lire_groupe(groupe)
        groupes[groupe] = ajouter_colonnes_de_travail(tableau, parametres)
        controles += controle
    # Chaque section est une fonction sans argument (lambda) : les fichiers ne
    # sont lus qu'une fois, puis chaque section reçoit ce dont elle a besoin.
    sections = [
        ("Volume", lambda: volume(groupes, controles)),
        ("Complétude : cellule", lambda: completude_cellule(groupes)),
        ("Complétude : ligne", lambda: completude_ligne(groupes["RR-T-Vent"])),
        ("Complétude : période", lambda: completude_periode(groupes)),
        ("Exactitude", lambda: exactitude(groupes)), ("Cohérence", lambda: coherence(groupes)),
        ("Validité", lambda: validite(groupes)), ("Unicité", lambda: unicite(groupes)),
        ("Actualité", lambda: actualite(groupes)),
    ]
    texte = "".join(f"### {titre}\n\n{fonction()}\n" for titre, fonction in sections)

    if args.sortie:
        args.sortie.write_text(texte, encoding="utf-8")
        print(f"Profil écrit dans {args.sortie}")
    else:
        # La console Windows n'affiche pas l'UTF-8 par défaut : on le force.
        sys.stdout.reconfigure(encoding="utf-8")
        print(texte)


if __name__ == "__main__":
    main()
