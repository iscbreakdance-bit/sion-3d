"""Contrôle (lecture seule, rien enregistré) : compare la hauteur du modèle (toit - sol) au point de chaque bâtiment du RegBL
(07_SUIVI/veille/REGBL_VIEILLE_VILLE.csv, étages x 3 m) -> 07_SUIVI/veille/REGBL_CONTROLE_HAUTEURS.csv."""
import csv, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import sol_bvh
sol = sol_bvh()
bv, bf = [], []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    b0, mw = len(bv), o.matrix_world
    bv.extend(mw @ v.co for v in o.data.vertices)
    bf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
bat = BVHTree.FromPolygons(bv, bf)
src = ICI.parent / "07_SUIVI/veille/REGBL_VIEILLE_VILLE.csv"
out = []
for r in csv.DictReader(open(src, encoding="utf-8")):
    try:
        x, y = float(r["E_LV95"]) - 2594000, float(r["N_LV95"]) - 1120000
        et = int(r["etages_gastw"])
    except ValueError:
        continue
    z = sol(x, y)
    h = bat.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))[0]
    if z is None:
        continue
    hm = round(h.z - z, 1) if h is not None else None
    out.append([r["egid"], r["adresse"], round(x, 1), round(y, 1), et, et * 3, hm, r["periode_gbaup"]])
w = csv.writer(open(ICI.parent / "07_SUIVI/veille/REGBL_CONTROLE_HAUTEURS.csv", "w", newline="", encoding="utf-8"))
w.writerow(["egid", "adresse", "x", "y", "etages", "hauteur_regbl_m", "hauteur_modele_m", "periode"])
w.writerows(out)
ok = [o for o in out if o[6] is not None]
ecart = [o for o in ok if abs(o[6] - o[5]) > 6]
print("RAPPORT points", len(out), "avec bâtiment", len(ok), "sans bâtiment", len(out) - len(ok), "écart>6 m", len(ecart))
