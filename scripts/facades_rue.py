"""Sans Blender : parmi les plans mesurés (PLANS_MESURES.csv, par releve_rangees.py), garde ceux qui donnent sur une rue OSM
et liste les maisons dont cette façade a plus de rangées que le RegBL -> 07_SUIVI/facades/FACADES_SUR_RUE.csv."""
import csv
import json
import math
from pathlib import Path

from largeur_rue import local

R = Path(__file__).resolve().parent.parent
segments = []
for e in json.loads((R / "03_GEODATA/Routes_fusion/osm_highway.json").read_text())["elements"]:
    pts = [local(g["lat"], g["lon"]) for g in e.get("geometry", [])]
    segments += [(a, b) for a, b in zip(pts, pts[1:]) if abs(a[0]) < 1100 and abs(a[1]) < 1100]


def sur_rue(x, y, nx, ny):
    """Vrai si un tronçon de rue est à moins de 14 m devant la façade."""
    for (ax, ay), (bx, by) in segments:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0)))
        vx, vy = ax + t * dx - x, ay + t * dy - y
        d = math.hypot(vx, vy)
        if 0.5 < d < 14 and (vx * nx + vy * ny) / d > 0.7:
            return True
    return False


pire = {}
for l in csv.DictReader(open(R / "07_SUIVI/facades/PLANS_MESURES.csv", encoding="utf-8")):
    ecart = int(l["rangees"]) - int(l["etages_regbl"])
    if ecart >= 1 and sur_rue(*(float(l[k]) for k in ("x", "y", "nx", "ny"))):
        if l["egid"] not in pire or ecart > pire[l["egid"]][0]:
            pire[l["egid"]] = (ecart, l)
sortie = sorted(pire.values(), key=lambda t: (-t[0], t[1]["adresse"]))
with open(R / "07_SUIVI/facades/FACADES_SUR_RUE.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ecart", "egid", "adresse", "etages_regbl", "rangees", "x", "y", "plus_basse_sur_rue_m"])
    w.writerows([e, l["egid"], l["adresse"], l["etages_regbl"], l["rangees"], l["x"], l["y"], l["plus_basse_sur_rue_m"]]
                for e, l in sortie)
print("maisons avec façade sur rue trop fenêtrée :", len(sortie), "| segments", len(segments))
