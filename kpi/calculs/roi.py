"""ROI prévisionnel de l'objectif de rang 1, O1 (kpi/roi.md, #263).

Lit la couche silver (entrepot.duckdb, lecture seule) pour calculer ce que la recommandation
ajoute à la situation sans elle (la baseline) :
  - les jours de dispositif en plus par an en Côte-d'Or (seuil recommandé contre seuil actuel) ;
  - le plafond du bénéfice : les feux et les hectares de forêt brûlés, par an, les jours que le
    seul seuil recommandé couvre (IFM entre les deux seuils), sur 2015-2025.

Puis il calcule le ROI sur l'horizon 2027-2029, avec l'échéancier, les trois scénarios, la
sensibilité (un paramètre à la fois) et le point de bascule de chaque paramètre.

Les montants en euros reposent sur les paramètres de PARAMETRES, chacun avec son statut
(sourcé, estimé ou hypothèse) : le coût d'une journée de dispositif n'est pas connu (D009).

Seuls des agrégats sont affichés : aucun feu de la BDIFF n'est montré en détail (D005).

Utilisation, depuis la racine du dépôt, environnement activé :
    python kpi/calculs/roi.py
    python kpi/calculs/roi.py --seuil 30 --seuil-actuel 38
"""

import argparse
from pathlib import Path

import duckdb

ANNEES = range(2015, 2026)   # règle commune des périodes (D021)
HORIZON = (2027, 2028, 2029)  # les 3 saisons d'O1

# Paramètres du calcul : (prudent, central, optimiste). Le statut de chaque chiffre est dans kpi/roi.md.
PARAMETRES = {
    # Coût d'une journée de dispositif, en euros (hypothèse : heures de volontaires × indemnité horaire
    # sourcée, plus les véhicules)
    "cout_jour": (1700, 850, 400),
    # Part des hectares brûlés évitée les jours que la recommandation ajoute (hypothèse)
    "part_evitee": (0.10, 0.25, 0.50),
    # Valeur d'un hectare de forêt brûlé, en euros (ONF, cité par Que Choisir) : sourcé, non varié
    "valeur_ha": (8550, 8550, 8550),
    # Part du bénéfice obtenue la première saison, le temps de roder la procédure (hypothèse)
    "rampe_2027": (0.25, 0.50, 0.75),
}
COUT_INITIAL = 5 * 300 + 2 * 100 * 9.35   # procédure (5 jours d'agent à 300 €) + formation (2 h pour 100 volontaires)
COUT_MESURE = 3 * 300                      # mesure de l'indicateur 6 et tenue du registre : 3 jours d'agent par an


def charger(entrepot: Path, seuil: float, seuil_actuel: float) -> dict:
    """Jours de dispositif par an aux deux seuils, et feux et hectares de forêt par an entre les deux."""
    con = duckdb.connect(str(entrepot), read_only=True)
    # IFM de la Côte-d'Or : moyenne des mailles dont le centre est dans le département (comme l'indicateur 6)
    con.sql(f"""
        CREATE TEMP TABLE ifm_21 AS
        SELECT f.date, AVG(f.ifm) AS ifm
        FROM fait_ifm_jour f JOIN dim_maille m USING (id_maille)
        WHERE m.code_departement = '21' AND year(f.date) BETWEEN {min(ANNEES)} AND {max(ANNEES)}
        GROUP BY 1
    """)
    n = len(ANNEES)
    jours = con.sql(f"""
        SELECT COUNT(*) FILTER (WHERE ifm >= {seuil}) / {n}, COUNT(*) FILTER (WHERE ifm >= {seuil_actuel}) / {n}
        FROM ifm_21
    """).fetchall()[0]
    feux = con.sql(f"""
        SELECT COUNT(*), SUM(f.surface_foret_m2) / 1e4, MAX(f.surface_foret_m2) / 1e4,
               COUNT(*) FILTER (WHERE f.precision_surfaces = 'Estimées')
        FROM fait_feu f JOIN ifm_21 i ON i.date = f.date_alerte
        WHERE f.code_departement = '21' AND f.annee BETWEEN {min(ANNEES)} AND {max(ANNEES)}
          AND i.ifm >= {seuil} AND i.ifm < {seuil_actuel}
    """).fetchall()[0]
    # Jours ajoutés sans aucun feu en Côte-d'Or : payés pour rien (coût montré, pas caché)
    ajoutes, sans_feu = con.sql(f"""
        SELECT COUNT(*), COUNT(*) FILTER (WHERE i.date NOT IN (
            SELECT date_alerte FROM fait_feu WHERE code_departement = '21'))
        FROM ifm_21 i WHERE i.ifm >= {seuil} AND i.ifm < {seuil_actuel}
    """).fetchall()[0]
    tous = con.sql(f"""
        SELECT COUNT(*), SUM(surface_foret_m2) / 1e4 FROM fait_feu
        WHERE code_departement = '21' AND annee BETWEEN {min(ANNEES)} AND {max(ANNEES)}
    """).fetchall()[0]
    con.close()
    nb, ha, ha_max, estimees = feux
    return {
        "jours_seuil": jours[0], "jours_actuel": jours[1], "jours_ajoutes": jours[0] - jours[1],
        "feux": nb, "feux_an": nb / n, "ha_an": ha / n, "ha_an_sans_max": (ha - ha_max) / n,
        "estimees": estimees, "feux_tous": tous[0], "ha_tous": tous[1],
        "ajoutes_total": ajoutes, "ajoutes_sans_feu": sans_feu,
    }


def flux(base: dict, p: dict, ha_an: float) -> list:
    """Échéancier : (année, coût initial, coûts récurrents, bénéfices, flux net, cumul net)."""
    lignes, cumul = [], 0.0
    benefice_plein = ha_an * p["part_evitee"] * p["valeur_ha"]
    recurrent = base["jours_ajoutes"] * p["cout_jour"] + COUT_MESURE
    for annee in (2026,) + HORIZON:
        initial = COUT_INITIAL if annee == 2026 else 0.0
        rec = 0.0 if annee == 2026 else recurrent
        ben = 0.0 if annee == 2026 else benefice_plein * (p["rampe_2027"] if annee == 2027 else 1.0)
        net = ben - initial - rec
        cumul += net
        lignes.append((annee, initial, rec, ben, net, cumul))
    return lignes


def roi(base: dict, p: dict, ha_an: float) -> float:
    lignes = flux(base, p, ha_an)
    couts = sum(l[1] + l[2] for l in lignes)
    benefices = sum(l[3] for l in lignes)
    return (benefices - couts) / couts


def scenario(i: int) -> dict:
    return {nom: valeurs[i] for nom, valeurs in PARAMETRES.items()}


def bascule(base: dict, nom: str, ha_an: float) -> float:
    """Valeur du paramètre pour laquelle le ROI central vaut 0 (dichotomie)."""
    central = scenario(1)
    bas, haut = 0.0, central[nom] * 20
    croissant = roi(base, {**central, nom: haut}, ha_an) > roi(base, {**central, nom: bas}, ha_an)
    for _ in range(200):
        milieu = (bas + haut) / 2
        if (roi(base, {**central, nom: milieu}, ha_an) > 0) == croissant:
            haut = milieu
        else:
            bas = milieu
    return (bas + haut) / 2


def euros(x: float) -> str:
    return f"{x:>9,.0f} €".replace(",", " ")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seuil", type=float, default=21.3, help="seuil recommandé (défaut : IFM 21,3, plutôt jaune)")
    parser.add_argument("--seuil-actuel", type=float, default=38.0,
                        help="seuil de la baseline (défaut : IFM 38, plutôt orange, hypothèse)")
    parser.add_argument("--entrepot", type=Path, default=Path("entrepot.duckdb"))
    args = parser.parse_args()

    b = charger(args.entrepot, args.seuil, args.seuil_actuel)
    print(f"Seuil recommandé IFM {args.seuil}, seuil actuel (baseline) IFM {args.seuil_actuel}, Côte-d'Or, 2015-2025\n")
    print(f"Jours de dispositif par an : {b['jours_seuil']:.1f} au seuil recommandé, {b['jours_actuel']:.1f} au seuil actuel, "
          f"soit {b['jours_ajoutes']:.1f} jours ajoutés")
    part_sans_feu = b["ajoutes_sans_feu"] / b["ajoutes_total"]
    print(f"Jours ajoutés sans aucun feu : {b['ajoutes_sans_feu']} sur {b['ajoutes_total']} ({part_sans_feu:.1%}), "
          f"soit {euros(b['jours_ajoutes'] * part_sans_feu * PARAMETRES['cout_jour'][1])} par saison au prix central")
    print(f"Plafond du bénéfice (jours ajoutés) : {b['feux']} feux sur {b['feux_tous']} ({b['feux_an']:.1f} par an), "
          f"{b['ha_an']:.1f} ha de forêt brûlés par an (sur {b['ha_tous'] / len(ANNEES):.1f} ha par an en tout) ; "
          f"{b['ha_an_sans_max']:.1f} ha par an sans le plus grand feu ; "
          f"surfaces estimées et non mesurées pour {b['estimees']} de ces feux")
    print(f"Plafond en euros : {euros(b['ha_an'] * PARAMETRES['valeur_ha'][1])} par an si tout était évité\n")

    noms = ("prudent", "central", "optimiste")
    print("Scénarios (tous les paramètres ensemble) :")
    for i, nom in enumerate(noms):
        p = scenario(i)
        lignes = flux(b, p, b["ha_an"])
        retour = next((l[0] for l in lignes if l[5] >= 0), None)
        print(f"  {nom:9} : ROI {roi(b, p, b['ha_an']):+.0%} sur 2027-2029 ; cumul net {euros(lignes[-1][5])} ; "
              f"délai de retour : {retour or 'au-delà de 2029'}")

    print("\nÉchéancier du scénario central :")
    print("  année | coût initial | coûts récurrents | bénéfices | flux net | cumul net")
    for a, ini, rec, ben, net, cum in flux(b, scenario(1), b["ha_an"]):
        print(f"  {a}  | {euros(ini)}  | {euros(rec)}      | {euros(ben)} | {euros(net)} | {euros(cum)}")

    print("\nSensibilité : un paramètre à la fois, les autres au central")
    for nom, valeurs in PARAMETRES.items():
        if len(set(valeurs)) == 1:
            continue
        rois = [roi(b, {**scenario(1), nom: v}, b["ha_an"]) for v in (valeurs[0], valeurs[2])]
        v0 = bascule(b, nom, b["ha_an"])
        ecart = (v0 - valeurs[1]) / valeurs[1]
        print(f"  {nom:12} : prudent {valeurs[0]} → ROI {rois[0]:+.0%} ; optimiste {valeurs[2]} → ROI {rois[1]:+.0%} ; "
              f"ROI nul à {v0:.3g} ({ecart:+.0%} par rapport au central)")
    ha_bascule = bascule(b, "valeur_ha", b["ha_an"])
    print(f"  hectares     : sans le plus grand feu ({b['ha_an_sans_max']:.1f} ha par an) → ROI "
          f"{roi(b, scenario(1), b['ha_an_sans_max']):+.0%} ; ROI nul si les hectares (ou leur valeur) baissent de "
          f"{1 - ha_bascule / PARAMETRES['valeur_ha'][1]:.0%}")
    p = scenario(1)
    jours_bascule = (sum(l[3] for l in flux(b, p, b["ha_an"])) - COUT_INITIAL - 3 * COUT_MESURE) / (3 * p["cout_jour"])
    print(f"  jours ajoutés: ROI nul à {jours_bascule:.1f} jours par an "
          f"({(jours_bascule - b['jours_ajoutes']) / b['jours_ajoutes']:+.0%})")


if __name__ == "__main__":
    main()
