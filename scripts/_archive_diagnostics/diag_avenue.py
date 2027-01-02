"""Lecture seule : qu'est-ce qui dépasse du sol autour de la vue C23 (bosses au bord de l'avenue) ?"""
import collections
import re
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import sol_bvh  # noqa: E402

l = next(l for l in (ICI / "controle_enregistre.py").read_text().splitlines() if '"C23_avenue"' in l)
cx, cy, _, vx, vy = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", l.split("(", 1)[1])][:5]
c, u = Vector((cx, cy)), (Vector((vx, vy)) - Vector((cx, cy))).normalized()
n = Vector((-u.y, u.x))
sol = sol_bvh()
dg = bpy.context.evaluated_depsgraph_get()
bilan, ex = collections.Counter(), {}
for i in range(4, 40):
    for j in range(-14, 15):
        p = c + u * i + n * j
        z = sol(p.x, p.y)
        if z is None:
            continue
        ok, pos, _, _, ob, _ = bpy.context.scene.ray_cast(dg, Vector((p.x, p.y, z + 6)), Vector((0, 0, -1)), distance=8)
        if ok:
            h = pos.z - z
            cle = (ob.users_collection[0].name, re.sub(r"\.\d+$", "", ob.name), "haut" if h > 0.6 else "creux" if h < -0.4 else "sol")
            bilan[cle] += 1
            ex.setdefault(cle, (round(p.x), round(p.y), round(h, 1)))
for cle, k in bilan.most_common(25):
    print("RAPPORT", k, cle, ex[cle], flush=True)
print("RESULTAT=OK", flush=True)
