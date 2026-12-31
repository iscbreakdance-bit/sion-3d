"""Sans Blender : façades dont les rangées de fenêtres génériques ne collent probablement pas au RegBL.

Les rangées sont ESTIMÉES avec la règle de facades.py (premier centre à 1,6 m, pas de 2,9 m, 9 au plus) appliquée à la
hauteur toit - sol au point RegBL (REGBL_CONTROLE_HAUTEURS.csv). La hauteur inclut le toit : ce sont des candidats,
à confirmer dans la maquette avant toute correction. Grand-Pont : étages sur rez relevés sur photo (grand_pont.json)."""
import csv
import json
import math
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent / "07_SUIVI"
points = list(csv.DictReader(open(R / "veille/REGBL_CONTROLE_HAUTEURS.csv", encoding="utf-8")))


def rangees(h):
    return min(9, max(0, math.ceil((h - 2.5) / 2.9)))


lignes = []
for p in points:
    if not p["hauteur_modele_m"]:
        continue
    h, et = float(p["hauteur_modele_m"]), int(p["etages"])
    r = rangees(h)
    ecart = r - et
    if ecart >= 1 or ecart <= -2:
        lignes.append({"adresse": p["adresse"] or f"EGID {p['egid']}", "egid": p["egid"], "x": p["x"], "y": p["y"],
                       "etages_regbl": et, "hauteur_modele_m": h, "rangees_estimees": r, "ecart": ecart,
                       "sens": "trop de rangées" if ecart > 0 else "rangées manquantes"})
lignes.sort(key=lambda l: (-abs(l["ecart"]), l["adresse"]))

with open(R / "facades/FACADES_CANDIDATES.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(lignes[0]))
    w.writeheader()
    w.writerows(lignes)

# Grand-Pont : la photo prime (étages au-dessus du rez, le rez ayant ses propres devantures)
par_adresse = {p["adresse"]: p for p in points}
gp = []
for b in json.loads((R / "facades/grand_pont.json").read_text(encoding="utf-8"))["batiments"]:
    num = str(b.get("numero", "")).split()[0] if b.get("numero") else ""
    p = par_adresse.get(f"Rue du Grand-Pont {num}")
    attendu = b.get("etages_sur_rez")
    if not p or not p["hauteur_modele_m"] or not isinstance(attendu, int):
        continue
    r = rangees(float(p["hauteur_modele_m"]))
    if r != attendu:
        gp.append((num, attendu, r, b.get("confiance", "?")))

trop = [l for l in lignes if l["ecart"] > 0]
manque = [l for l in lignes if l["ecart"] < 0]
rues = Counter(l["adresse"].rsplit(" ", 1)[0] for l in lignes)
md = ["# Façades à vérifier (fenêtres génériques contre RegBL)", "",
      "Liste **estimée sans Blender** (voir `06_SCRIPTS/facades_incoherentes.py`) : rien n'est corrigé ni confirmé.", "",
      f"- Points RegBL comparés : {sum(1 for p in points if p['hauteur_modele_m'])}",
      f"- Trop de rangées probable : {len(trop)}", f"- Rangées manquantes probable : {len(manque)}",
      "- Détail complet : `FACADES_CANDIDATES.csv`", "",
      "## 1. Grand-Pont, appuyé par les photos (à traiter d'abord)", "",
      "| N° | Étages sur rez (photo) | Rangées estimées | Rattachement photo |", "|---|---|---|---|"]
md += [f"| {n} | {a} | {r} | {c} |" for n, a, r, c in gp if n != "14"]
md += ["", "Le n° 14 est déjà corrigé (26.12).", "", "## 2. Rues les plus touchées", "", "| Rue | Candidats |", "|---|---|"]
md += [f"| {r} | {n} |" for r, n in rues.most_common(10)]
md += ["", "## 3. Plus gros écarts", "", "| Adresse | Étages RegBL | Rangées estimées | Hauteur modèle (m) |", "|---|---|---|---|"]
md += [f"| {l['adresse']} | {l['etages_regbl']} | {l['rangees_estimees']} | {l['hauteur_modele_m']} |" for l in lignes[:25]]
md += ["", "## Corrections préparées", "",
       "1. Mesurer dans la maquette (lecture seule) les rangées réelles par façade et le niveau de la rue, "
       "pour confirmer les candidats.",
       "2. Façades confirmées « trop » : retirer la rangée basse, comme `fenetres_basses_n14.py` (anciens maillages gardés).",
       "3. Façades « manquantes » : ne rien ajouter sans photo ; vérifier d'abord le volume (annexe, toit, point RegBL mal placé).",
       "", "© swisstopo · © OpenStreetMap contributors · RegBL (OFS)"]
(R / "facades/FACADES_A_CORRIGER.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("trop", len(trop), "manque", len(manque), "grand-pont", gp)
print(rues.most_common(8))
