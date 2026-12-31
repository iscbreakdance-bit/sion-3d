"""LECTURE SEULE (rien enregistré) : rangées de fenêtres réelles de la maquette, face à la liste RegBL.

Chaque vitre de `Facades_fenetres_secteur` est rattachée au point RegBL le plus proche (< 15 m, rattachement approché).
Sortie : 07_SUIVI/facades/RANGEES_MESUREES.csv (rangées max sur un même plan, hauteur de la plus basse au-dessus de la rue).
  creneau.sh releve_rangees.py tout"""
import csv
import math
import sys
from pathlib import Path

import bpy

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import sol_bvh, sol_chaussee  # noqa: E402

R = ICI.parent / "07_SUIVI"
points = [(float(p["x"]), float(p["y"]), p) for p in
          csv.DictReader(open(R / "veille/REGBL_CONTROLE_HAUTEURS.csv", encoding="utf-8"))]
sol = sol_chaussee(sol_bvh())
o = bpy.data.objects["Facades_fenetres_secteur"]
M = o.matrix_world
R3 = M.to_3x3()
maisons = {}
for f in o.data.polygons:
    if f.material_index != 0:  # 0 = vitre
        continue
    c = M @ f.center
    n = (R3 @ f.normal).normalized()
    d, _, p = min(((c.x - x) ** 2 + (c.y - y) ** 2, i, p) for i, (x, y, p) in enumerate(points))
    if d > 15 ** 2:
        continue
    plan = (round(math.degrees(math.atan2(n.y, n.x)) / 5), round((n.x * c.x + n.y * c.y) / 0.5))
    zbas = min((M @ o.data.vertices[v].co).z for v in f.vertices)
    maisons.setdefault(p["egid"], (p, {}))[1].setdefault(plan, []).append((zbas, c, n))

lignes, detail = [], []
for egid, (p, plans) in maisons.items():
    rangs, bas, enterrees = 0, [], 0
    for vitres in plans.values():
        zs = []
        for z, c, n in vitres:
            g = sol(c.x + n.x * 0.8, c.y + n.y * 0.8)
            if g is None:
                continue
            if z - g < -0.3:  # sous le terrain : invisible, ne compte pas comme étage
                enterrees += 1
                continue
            zs.append(z)
            bas.append(z - g)
        zs.sort()
        if zs:
            vus = [v for v in vitres if sol(v[1].x + v[2].x * 0.8, v[1].y + v[2].y * 0.8) is not None]
            cx, cy = sum(v[1].x for v in vus) / len(vus), sum(v[1].y for v in vus) / len(vus)
            r = 1 + sum(1 for x, y in zip(zs, zs[1:]) if y - x > 1.0)
            g = sol(cx + vus[0][2].x * 0.8, cy + vus[0][2].y * 0.8)
            detail.append([egid, p["adresse"], p["etages"], round(cx, 2), round(cy, 2), round(vus[0][2].x, 3),
                           round(vus[0][2].y, 3), r, round(zs[0] - g, 1) if g is not None else ""])
            rangs = max(rangs, 1 + sum(1 for x, y in zip(zs, zs[1:]) if y - x > 1.0))
    lignes.append([egid, p["adresse"], p["etages"], rangs, round(min(bas), 1) if bas else "", len(plans), enterrees])
lignes.sort(key=lambda l: (-(l[3] - int(l[2])), l[1]))
with open(R / "facades/RANGEES_MESUREES.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["egid", "adresse", "etages_regbl", "rangees_mesurees", "plus_basse_sur_rue_m", "plans", "vitres_sous_terrain"])
    w.writerows(lignes)
with open(R / "facades/PLANS_MESURES.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["egid", "adresse", "etages_regbl", "x", "y", "nx", "ny", "rangees", "plus_basse_sur_rue_m"])
    w.writerows(detail)
print("RAPPORT maisons", len(lignes), "rangées > étages", sum(l[3] > int(l[2]) for l in lignes), "vitres sous terrain", sum(l[6] for l in lignes), flush=True)
