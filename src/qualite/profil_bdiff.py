"""Profil qualité de la BDIFF (ticket #42).

Lit les exports bruts de la BDIFF déposés par src/charger_bdiff.py dans
data/raw/bdiff/bdiff_AAAA.zip, sans jamais les modifier (licence, D005), et
mesure leur qualité selon les six dimensions de la spec (partie 7) :
complétude (cellule, ligne, période), exactitude, cohérence, validité,
unicité et actualité.

- Trois territoires : France métropolitaine (D022 : l'outre-mer est écarté
  dès la couche silver), Bourgogne-Franche-Comté et Côte-d'Or.
- Période principale 2015-2025 (D021) ; 2006-2025 sert de comparaison, pour
  montrer ce que la règle de période retire.
- Le résultat est écrit en tableaux Markdown, repris tel quel dans
  docs/qualite/profil-bdiff.md : chaque chiffre du profil vient donc de ce
  script, et peut être recompté.

Utilisation (environnement activé, depuis la racine du dépôt) :
    python src/qualite/profil_bdiff.py                  # affiche le profil
    python src/qualite/profil_bdiff.py --sortie profil.md
"""

import argparse
import csv
import io
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

DOSSIER = Path(__file__).resolve().parent.parent.parent / "data" / "raw" / "bdiff"

# Départements de la Bourgogne-Franche-Comté (D007) et de la Côte-d'Or.
DEPARTEMENTS_BFC = ["21", "25", "39", "58", "70", "71", "89", "90"]
COTE_D_OR = "21"

# Périodes : 2015-2025 est la règle commune des indicateurs de feux (D021).
PERIODES = {"2015-2025": (2015, 2025), "2006-2025": (2006, 2025)}

# Le nouveau formulaire de saisie date de 2023 (fusion avec Prométhée) : les
# feux de 2022 et avant suivent d'autres définitions de surfaces (fiche BDIFF).
DERNIERE_ANNEE_ANCIEN_FORMULAIRE = 2022

# Colonnes obligatoires de la table silver fait_feu (NOT NULL dans
# src/schema_silver.sql) : une ligne sans l'une d'elles ne peut pas être chargée.
COLONNES_OBLIGATOIRES = [
    "Année", "Numéro", "Département", "Code INSEE",
    "Date de première alerte", "Surface parcourue (m2)",
]

# Sous-surfaces du nouveau formulaire (2023 et après) : leur somme doit
# redonner la surface parcourue.
SOUS_SURFACES_NOUVEAU_FORMULAIRE = [
    "Surface forêt (m2)", "Surface maquis garrigues (m2)",
    "Autres surfaces naturelles hors forêt (m2)", "Surfaces agricoles (m2)",
    "Autres surfaces (m2)",
]

# Valeurs autorisées par la contrainte CHECK de fait_feu.
PRECISIONS_AUTORISEES = {"Estimées", "Mesurées"}


def lire_preambule(lignes: list[str], fichier: str) -> dict:
    """Extrait du préambule le nombre de feux annoncé par le portail et les notes du producteur.

    Le portail écrit « Nombre d'incendies suivant les critères de sélection : N ».
    Les notes ont la forme « AAAA - département : texte » (ex. données perdues
    une année dans un département) : elles signalent des trous que les lignes
    seules ne montrent pas.
    """
    texte = " ".join(lignes)
    annonce = re.search(r"critères de sélection : (\d+)", texte)
    notes = []
    for ligne in lignes:
        note = re.match(r'"(\d{4}) - (\w+) : ";"(.*)"', ligne)
        if note:
            notes.append({"annee": note.group(1), "departement": note.group(2), "texte": note.group(3)})
    return {"fichier": fichier, "annonce": int(annonce.group(1)) if annonce else None, "notes": notes}


def lire_bdiff(dossier: Path) -> tuple[pd.DataFrame, list[dict]]:
    """Lit tous les zips de la BDIFF et renvoie un seul tableau, en texte brut, et leurs préambules.

    Toutes les colonnes restent du texte (dtype str, sans conversion des vides
    en NaN) : un profil doit voir la donnée telle que le producteur l'a écrite,
    y compris les cellules vides et les formats inattendus.
    """
    fichiers = sorted(dossier.glob("bdiff_*.zip"))
    if not fichiers:
        sys.exit(f"Aucun export dans {dossier} : lancer d'abord python src/charger_bdiff.py")
    morceaux, preambules = [], []
    for fichier in fichiers:
        with zipfile.ZipFile(fichier) as archive:
            texte = archive.read("Incendies.csv").decode("utf-8-sig")
        lignes = texte.splitlines()
        # Le fichier commence par un préambule (critères de recherche, notes du
        # producteur) de 2 à 5 lignes selon l'année : on part de la ligne d'en-tête.
        debut = next(i for i, ligne in enumerate(lignes) if ligne.startswith("Année;"))
        tableau = pd.read_csv(
            io.StringIO("\n".join(lignes[debut:])), sep=";", dtype=str,
            keep_default_na=False, quoting=csv.QUOTE_MINIMAL,
        )
        tableau["fichier"] = fichier.name
        morceaux.append(tableau)
        preambule = lire_preambule(lignes[:debut], fichier.name)
        preambule["lu"] = len(tableau)
        preambules.append(preambule)
    return pd.concat(morceaux, ignore_index=True), preambules


def ajouter_colonnes_de_travail(feux: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les colonnes utiles au profil, sans toucher aux colonnes d'origine."""
    feux = feux.copy()
    feux["annee"] = pd.to_numeric(feux["Année"], errors="coerce")
    # errors="coerce" : une date mal écrite devient NaT, et elle est comptée
    # en validité au lieu de faire planter le script.
    feux["date"] = pd.to_datetime(feux["Date de première alerte"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    feux["surface_m2"] = pd.to_numeric(feux["Surface parcourue (m2)"], errors="coerce")
    feux["metropole"] = feux["Département"].str.len() == 2
    return feux


def selectionner(feux: pd.DataFrame, territoire: str, periode: str) -> pd.DataFrame:
    """Renvoie les feux d'un territoire et d'une période."""
    debut, fin = PERIODES[periode]
    dans_periode = feux["annee"].between(debut, fin)
    if territoire == "France métropolitaine":
        masque = feux["metropole"]
    elif territoire == "Bourgogne-Franche-Comté":
        masque = feux["Département"].isin(DEPARTEMENTS_BFC)
    else:
        masque = feux["Département"] == COTE_D_OR
    return feux[masque & dans_periode]


TERRITOIRES = ["France métropolitaine", "Bourgogne-Franche-Comté", "Côte-d'Or"]


def part(nombre: int, total: int) -> str:
    """Écrit « nombre (pourcentage) », à la française : on garde toujours les deux nombres."""
    if total == 0:
        return "0"
    return f"{nombre} ({100 * nombre / total:.1f} %)".replace(".", ",")


def tableau_markdown(lignes: list[list], entetes: list[str]) -> str:
    """Construit un tableau Markdown (pandas.to_markdown demande tabulate, absent du projet)."""
    texte = "| " + " | ".join(entetes) + " |\n|" + "---|" * len(entetes) + "\n"
    for ligne in lignes:
        texte += "| " + " | ".join(str(valeur) for valeur in ligne) + " |\n"
    return texte


def volume(feux: pd.DataFrame, preambules: list[dict]) -> str:
    """Nombre de feux par territoire et par période, contrôle de lecture et feux d'outre-mer écartés (D022)."""
    lignes = [[t] + [len(selectionner(feux, t, p)) for p in PERIODES] for t in TERRITOIRES]
    outre_mer = feux[~feux["metropole"]]
    texte = tableau_markdown(lignes, ["Territoire"] + [f"Feux {p}" for p in PERIODES])
    detail = ", ".join(f"{d} : {n}" for d, n in outre_mer["Département"].value_counts().sort_index().items())
    texte += f"\nFichiers bruts : {len(feux)} feux, dont {len(outre_mer)} en outre-mer ({detail}), écartés en silver (D022).\n"
    # Contrôle de lecture : chaque fichier doit contenir autant de lignes que
    # le nombre annoncé par le portail, sinon des lignes ont été perdues.
    ecarts = [p for p in preambules if p["annonce"] != p["lu"]]
    if ecarts:
        texte += "\nÉcarts entre feux annoncés et feux lus : " + ", ".join(
            f"{p['fichier']} ({p['annonce']} annoncés, {p['lu']} lus)" for p in ecarts) + ".\n"
    else:
        texte += f"\nContrôle de lecture : pour les {len(preambules)} fichiers, le nombre de feux lus est égal au nombre annoncé par le portail.\n"
    return texte


def completude_cellule(feux: pd.DataFrame) -> str:
    """Part de cellules vides par colonne, sur 2015-2025."""
    colonnes = [c for c in feux.columns if c not in ("fichier", "annee", "date", "surface_m2", "metropole")]
    lignes = []
    for colonne in colonnes:
        ligne = [f"`{colonne}`"]
        for territoire in TERRITOIRES:
            selection = selectionner(feux, territoire, "2015-2025")
            ligne.append(part(int((selection[colonne].str.strip() == "").sum()), len(selection)))
        lignes.append(ligne)
    return tableau_markdown(lignes, ["Colonne (cellules vides, 2015-2025)"] + TERRITOIRES)


def completude_ligne(feux: pd.DataFrame) -> str:
    """Lignes incomplètes : sur les colonnes obligatoires de fait_feu, puis sur celles des analyses."""
    lignes = []
    for territoire in TERRITOIRES:
        selection = selectionner(feux, territoire, "2015-2025")
        vides = selection[COLONNES_OBLIGATOIRES].apply(lambda c: c.str.strip() == "")
        incompletes = int(vides.any(axis=1).sum())
        # Pour expliquer un feu (cause, fiabilité de la surface), il faut aussi
        # la nature et la précision des surfaces.
        analyse = COLONNES_OBLIGATOIRES + ["Nature", "Précision des surfaces"]
        vides_analyse = selection[analyse].apply(lambda c: c.str.strip() == "")
        lignes.append([
            territoire, len(selection), part(incompletes, len(selection)),
            part(int((~vides_analyse.any(axis=1)).sum()), len(selection)),
        ])
    return tableau_markdown(lignes, [
        "Territoire (2015-2025)", "Feux", "Lignes avec une colonne obligatoire vide",
        "Lignes complètes, nature et précision comprises",
    ])


def completude_periode(feux: pd.DataFrame, preambules: list[dict]) -> str:
    """Notes du producteur, feux par année (2006-2025) et par mois (2015-2025) : trous et saisons."""
    notes = [n for p in preambules for n in p["notes"]]
    texte = ""
    if notes:
        texte += "Notes du producteur dans les fichiers : " + " ; ".join(
            # rstrip(".") : le texte du producteur finit déjà par un point.
            f"{n['annee']}, département {n['departement']} : « {n['texte'].rstrip('.')} »" for n in notes) + ".\n\n"
    lignes = []
    for annee in range(2006, 2026):
        ligne = [annee]
        for territoire in TERRITOIRES:
            selection = selectionner(feux, territoire, "2006-2025")
            ligne.append(int((selection["annee"] == annee).sum()))
        lignes.append(ligne)
    texte += tableau_markdown(lignes, ["Année"] + TERRITOIRES)
    lignes = []
    for mois in range(1, 13):
        ligne = [mois]
        for territoire in TERRITOIRES:
            selection = selectionner(feux, territoire, "2015-2025")
            ligne.append(int((selection["date"].dt.month == mois).sum()))
        lignes.append(ligne)
    texte += "\n" + tableau_markdown(lignes, ["Mois (2015-2025)"] + TERRITOIRES)
    return texte


def exactitude(feux: pd.DataFrame) -> str:
    """Indices d'une donnée approximative : surfaces estimées, heure non saisie, donnée signalée partielle."""
    lignes = []
    for territoire in TERRITOIRES:
        s = selectionner(feux, territoire, "2015-2025")
        precision = s["Précision des surfaces"].str.strip()
        lignes.append([
            territoire,
            part(int((precision == "Estimées").sum()), len(s)),
            part(int((precision == "Mesurées").sum()), len(s)),
            part(int((precision == "").sum()), len(s)),
            # 00:00:00 pile : l'heure n'a peut-être pas été saisie (commentaire de fait_feu).
            part(int((s["date"].dt.strftime("%H:%M:%S") == "00:00:00").sum()), len(s)),
            part(int((s["Précision de la donnée"].str.strip() != "").sum()), len(s)),
            part(int((s["surface_m2"] < 10_000).sum()), len(s)),
        ])
    texte = tableau_markdown(lignes, [
        "Territoire (2015-2025)", "Surfaces estimées", "Surfaces mesurées", "Précision vide",
        "Heure à 00:00", "Donnée signalée partielle ou non valide", "Feux de moins de 1 ha",
    ])
    # Valeurs extrêmes : les plus grands feux doivent correspondre à des feux
    # connus ; une surface aberrante (erreur d'unité, zéro de trop) se verrait ici.
    lignes = []
    for territoire, nombre in [("France métropolitaine", 5), ("Bourgogne-Franche-Comté", 3), ("Côte-d'Or", 3)]:
        s = selectionner(feux, territoire, "2006-2025").nlargest(nombre, "surface_m2")
        for _, feu in s.iterrows():
            hectares = f"{feu['surface_m2'] / 10_000:,.1f}".replace(",", " ").replace(".", ",")
            lignes.append([territoire, feu["Année"], f"{feu['Nom de la commune']} ({feu['Département']})", hectares])
    texte += "\n" + tableau_markdown(lignes, ["Plus grands feux (2006-2025)", "Année", "Commune", "Surface (ha)"])
    texte += f"\nFeux de plus de 1 000 ha en France métropolitaine (2006-2025) : {int((feux[feux['metropole']]['surface_m2'] > 10_000_000).sum())}.\n"
    # Heure à 00:00 selon le périmètre : le commentaire de fait_feu (schema_silver.sql)
    # compte toute la France, outre-mer compris ; la silver écarte l'outre-mer (D022).
    minuit = feux["date"].dt.strftime("%H:%M:%S") == "00:00:00"
    texte += (
        f"\nHeure à 00:00 : {int(minuit.sum())} feux en France entière (2006-2025, outre-mer compris), "
        f"{int((minuit & feux['metropole']).sum())} en France métropolitaine (2006-2025), "
        f"{int((minuit & feux['metropole'] & feux['annee'].between(2015, 2025)).sum())} en France métropolitaine (2015-2025).\n"
    )
    return texte


def coherence(feux: pd.DataFrame) -> str:
    """Accords entre colonnes : année, département, surfaces."""
    m = feux[feux["metropole"]]
    nouveau = m[m["annee"] > DERNIERE_ANNEE_ANCIEN_FORMULAIRE]
    sous_surfaces = nouveau[SOUS_SURFACES_NOUVEAU_FORMULAIRE].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1)
    foret = pd.to_numeric(m["Surface forêt (m2)"], errors="coerce")
    lignes = [
        ["`Année` différente de l'année de la date d'alerte", part(int((m["annee"] != m["date"].dt.year).sum()), len(m))],
        ["Code INSEE qui ne commence pas par le département", part(int((~m.apply(lambda x: x["Code INSEE"].startswith(x["Département"]), axis=1)).sum()), len(m))],
        ["Surface forêt plus grande que la surface parcourue", part(int((foret > m["surface_m2"]).sum()), len(m))],
        [f"Feux de {DERNIERE_ANNEE_ANCIEN_FORMULAIRE + 1} et après : somme des 5 sous-surfaces différente de la surface parcourue", part(int((sous_surfaces != nouveau["surface_m2"]).sum()), len(nouveau))],
        [f"Feux saisis dans l'ancien formulaire (2006-{DERNIERE_ANNEE_ANCIEN_FORMULAIRE})", part(int((m["annee"] <= DERNIERE_ANNEE_ANCIEN_FORMULAIRE).sum()), len(m))],
    ]
    return tableau_markdown(lignes, ["Contrôle (France métropolitaine, 2006-2025)", "Feux concernés"])


def validite(feux: pd.DataFrame) -> str:
    """Formats et valeurs attendus par le schéma silver (fait_feu)."""
    m = feux[feux["metropole"]]
    precision = m["Précision des surfaces"].str.strip()
    lignes = [
        ["Date d'alerte au format AAAA-MM-JJ HH:MM:SS illisible", part(int(m["date"].isna().sum()), len(m))],
        ["Code INSEE qui n'a pas 5 caractères", part(int((m["Code INSEE"].str.len() != 5).sum()), len(m))],
        ["Code département de 3 caractères (outre-mer, D022)", part(int((~feux["metropole"]).sum()), len(feux))],
        ["Surface parcourue absente, non entière ou nulle (CHECK > 0)", part(int((~(m["surface_m2"] > 0)).sum()), len(m))],
        ["Précision des surfaces hors de « Estimées » et « Mesurées » (vide exclu)", part(int(((precision != "") & ~precision.isin(PRECISIONS_AUTORISEES)).sum()), len(m))],
    ]
    texte = tableau_markdown(lignes, ["Contrôle (France métropolitaine, 2006-2025)", "Feux concernés"])
    valeurs = m["Nature"].str.strip().replace("", "(vide)").value_counts()
    texte += "\nValeurs de `Nature` : " + ", ".join(f"{v} {n}" for v, n in valeurs.items()) + ".\n"
    return texte


def unicite(feux: pd.DataFrame) -> str:
    """Doublons : clé de fait_feu, lignes identiques, et feux à la même commune et à la même minute."""
    m = feux[feux["metropole"]]
    colonnes_origine = [c for c in feux.columns if c not in ("fichier", "annee", "date", "surface_m2", "metropole")]
    meme_cle = int(m.duplicated(["Année", "Numéro"], keep=False).sum())
    identiques = int(m.duplicated(colonnes_origine, keep=False).sum())
    groupes = m.groupby(["Code INSEE", "Date de première alerte"])
    tailles = groupes.size()
    multiples = tailles[tailles > 1]
    # Un groupe dont toutes les colonnes sauf le numéro sont égales ressemble
    # à une double saisie ; sinon, ce sont peut-être deux départs simultanés.
    sans_numero = [c for c in colonnes_origine if c != "Numéro"]
    doubles_saisies = sum(
        1 for cle in multiples.index if groupes.get_group(cle)[sans_numero].drop_duplicates().shape[0] == 1
    )
    par_territoire = ", ".join(
        f"{t} : {int(selectionner(feux, t, '2006-2025').duplicated(['Code INSEE', 'Date de première alerte'], keep=False).sum())} feux"
        for t in TERRITOIRES[1:]
    )
    lignes = [
        ["Clé `Année` + `Numéro` en double", meme_cle],
        ["Lignes entièrement identiques", identiques],
        ["Groupes de feux à la même commune et à la même minute", f"{len(multiples)} groupes, {int(multiples.sum())} feux"],
        ["dont groupes identiques sauf le numéro (double saisie possible)", doubles_saisies],
    ]
    texte = tableau_markdown(lignes, ["Contrôle (France métropolitaine, 2006-2025)", "Résultat"])
    texte += f"\nMême commune et même minute, sur 2006-2025 : {par_territoire}.\n"
    return texte


def actualite(feux: pd.DataFrame) -> str:
    """Années publiées, dernière année disponible."""
    annees = sorted(feux["annee"].dropna().astype(int).unique())
    manquantes = [a for a in range(annees[0], annees[-1] + 1) if a not in annees]
    return (
        f"Années présentes : {annees[0]} à {annees[-1]} ({len(annees)} fichiers), "
        f"années manquantes : {manquantes or 'aucune'}. "
        f"Dernière année publiée : {annees[-1]} ({int((feux['annee'] == annees[-1]).sum())} feux, outre-mer compris). "
        f"{annees[-1] + 1} est en cours de saisie et n'est pas diffusée (fiche BDIFF).\n"
    )


def main() -> None:
    """Calcule le profil et l'écrit à l'écran ou dans un fichier Markdown."""
    parser = argparse.ArgumentParser(description="Profil qualité de la BDIFF (ticket #42).")
    parser.add_argument("--sortie", type=Path, help="fichier Markdown où écrire le profil (défaut : écran)")
    args = parser.parse_args()

    feux, preambules = lire_bdiff(DOSSIER)
    feux = ajouter_colonnes_de_travail(feux)
    # Les sections qui ont besoin des préambules (contrôle de lecture, notes du
    # producteur) les reçoivent en plus des feux.
    sections = [
        ("Volume", lambda f: volume(f, preambules)), ("Complétude : cellule", completude_cellule),
        ("Complétude : ligne", completude_ligne),
        ("Complétude : période", lambda f: completude_periode(f, preambules)),
        ("Exactitude", exactitude), ("Cohérence", coherence), ("Validité", validite),
        ("Unicité", unicite), ("Actualité", actualite),
    ]
    texte = "".join(f"### {titre}\n\n{fonction(feux)}\n" for titre, fonction in sections)

    if args.sortie:
        args.sortie.write_text(texte, encoding="utf-8")
        print(f"Profil écrit dans {args.sortie}")
    else:
        # La console Windows n'affiche pas l'UTF-8 par défaut : on le force.
        sys.stdout.reconfigure(encoding="utf-8")
        print(texte)


if __name__ == "__main__":
    main()
