"""Profil qualité de la Météo des forêts (ticket #43).

Lit les fichiers bruts de data/raw/meteo_des_forets/ (téléchargés par
src/charger_meteo_des_forets.py) sans les modifier, et affiche les mesures du
profil qualité selon les 6 dimensions du cours : complétude (cellule, ligne,
période), exactitude, cohérence, validité, unicité, actualité.

Le résultat est commenté dans docs/qualite/profil-meteo-des-forets.md.

Utilisation (environnement activé, depuis la racine du dépôt) :
    python src/qualite/profil_meteo_des_forets.py
"""

import gzip
import io
from pathlib import Path

import pandas as pd

DOSSIER = Path(__file__).resolve().parents[2] / "data" / "raw" / "meteo_des_forets"
ANNEES = (2024, 2025, 2026)
NIVEAUX_VALIDES = {"1", "2", "3", "4"}
COTE_D_OR = "21"


def lire_annee(annee: int) -> tuple[pd.DataFrame, str, list[str]]:
    """Lit un fichier tel quel, en texte, avec son propre séparateur."""
    fichier = DOSSIER / f"mdf_{annee}.csv.gz"
    if not fichier.exists():
        raise SystemExit(f"{fichier} absent : lancer d'abord python src/charger_meteo_des_forets.py")
    texte = gzip.decompress(fichier.read_bytes()).decode("utf-8-sig")
    entete = texte.splitlines()[0]
    separateur = ";" if entete.count(";") > entete.count(",") else ","
    brut = pd.read_csv(io.StringIO(texte), sep=separateur, dtype=str, keep_default_na=False)
    colonnes = list(brut.columns)
    # Le nom de la dernière colonne change en 2025 (dep_nom) : on l'aligne pour comparer.
    return brut.rename(columns={"dep_nom": "nom_dep"}), separateur, colonnes


def titre(texte: str) -> None:
    print(f"\n--- {texte}")


def profiler(annee: int) -> pd.DataFrame:
    df, separateur, colonnes = lire_annee(annee)
    print(f"\n===== {annee} =====")

    titre("Structure")
    print(f"séparateur « {separateur} », {len(df)} lignes, colonnes : {colonnes}")

    titre("Complétude, cellule : cases vides par colonne")
    vides = (df.apply(lambda colonne: colonne.str.strip()) == "").sum()
    print(vides.to_dict())

    date_utc = pd.to_datetime(df["date"], utc=True, errors="coerce")
    date_bulletin = date_utc.dt.tz_convert("Europe/Paris").dt.date
    jours = pd.Series(date_bulletin)

    titre("Complétude, période : jours de bulletin")
    debut, fin = jours.min(), jours.max()
    attendus = (fin - debut).days + 1
    print(f"du {debut} au {fin} : {jours.nunique()} jours présents sur {attendus} attendus "
          f"({attendus - jours.nunique()} manquant(s))")

    titre("Complétude, ligne : départements par jour")
    par_jour = jours.value_counts()
    print(f"nombre de départements par jour -> nombre de jours : {par_jour.value_counts().to_dict()}")

    titre("Validité")
    print(f"dates illisibles : {date_utc.isna().sum()}")
    print(f"heures des bulletins (UTC) : {date_utc.dt.strftime('%H:%M').value_counts().to_dict()}")
    for colonne in ("niveau_j1", "niveau_j2"):
        hors = (~df[colonne].isin(NIVEAUX_VALIDES)).sum()
        print(f"{colonne} : {df[colonne].value_counts().sort_index().to_dict()} ; hors de 1 à 4 : {hors}")
    sans_zero = df["num_dep"].str.fullmatch(r"\d").sum()
    print(f"num_dep écrits sur 1 chiffre (sans zéro) : {sans_zero} lignes ; "
          f"Corse : {sorted(x for x in df['num_dep'].unique() if not x.isdigit())}")

    titre("Unicité : doublons du couple (jour du bulletin, département)")
    doublons = pd.DataFrame({"jour": jours, "dep": df["num_dep"]}).duplicated().sum()
    print(f"{doublons} doublon(s)")

    titre("Cohérence : un seul nom par département")
    noms = df.groupby("num_dep")["nom_dep"].nunique()
    print(f"départements : {df['num_dep'].nunique()} ; départements avec plusieurs noms : {(noms > 1).sum()}")

    titre("Cohérence : niveau_j2 du bulletin J comparé à niveau_j1 du bulletin J+1 (même jour visé)")
    t = pd.DataFrame({"jour": pd.to_datetime(jours), "dep": df["num_dep"],
                      "j1": df["niveau_j1"].astype(int), "j2": df["niveau_j2"].astype(int)})
    lendemain = t.assign(jour=t["jour"] - pd.Timedelta(days=1))[["jour", "dep", "j1"]]
    paires = t.merge(lendemain, on=["jour", "dep"], suffixes=("", "_suivant"))
    ecart = paires["j1_suivant"] - paires["j2"]
    print(f"{len(paires)} paires ; identiques : {(ecart == 0).mean():.1%} ; "
          f"revu à la hausse : {(ecart > 0).sum()} ; à la baisse : {(ecart < 0).sum()} ; "
          f"écart de plus d'un niveau : {(ecart.abs() > 1).sum()}")

    titre("Côte-d'Or : niveau_j1 (nombre de bulletins)")
    cote_d_or = df[df["num_dep"].str.zfill(2) == COTE_D_OR]
    print(f"{len(cote_d_or)} bulletins : {cote_d_or['niveau_j1'].value_counts().sort_index().to_dict()}")

    titre("Actualité")
    print(f"dernier bulletin : {date_utc.max()} (UTC)")

    return df.assign(num_dep=df["num_dep"].str.zfill(2))[["num_dep", "nom_dep"]].drop_duplicates()


def main() -> None:
    departements = {annee: profiler(annee) for annee in ANNEES}

    print("\n===== Entre les années =====")
    reference = set(map(tuple, departements[ANNEES[0]].values))
    for annee in ANNEES[1:]:
        autre = set(map(tuple, departements[annee].values))
        print(f"mêmes départements et mêmes noms en {ANNEES[0]} et {annee} "
              f"(après ajout du zéro) : {reference == autre}")


if __name__ == "__main__":
    main()
