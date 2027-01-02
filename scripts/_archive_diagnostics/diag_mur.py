"""Lecture seule : les fenêtres posées sur le mur rose (x constant) de la vue piéton de Grand-Champsec."""
import bpy
import numpy as np
from mathutils import Vector

dg = bpy.context.evaluated_depsgraph_get()
ob = bpy.data.objects["Fenetres_2_0"]
me = ob.data
co = np.array([v.co for v in me.vertices])
q = co.reshape(-1, 4, 3)
c = q.mean(axis=1)
# fenêtre vue au pixel (900, 200)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from quartier_balcons import QUARTIERS, local
k = local({"lat": QUARTIERS["GrandChampsec"][0], "lon": QUARTIERS["GrandChampsec"][1]})
rues = [o.matrix_world @ v.co for n in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION")
        for o in bpy.data.collections[n].objects if o.type == "MESH" for v in o.data.vertices]
ici = min(rues, key=lambda v: (v.x - k.x) ** 2 + (v.y - k.y) ** 2)
la = min(rues, key=lambda v: abs(((v.x - ici.x) ** 2 + (v.y - ici.y) ** 2) ** 0.5 - 30))
o = ici + Vector((0, 0, 1.7))
rot = (la + Vector((0, 0, 1.7)) - o).to_track_quat("-Z", "Y")
d = rot @ Vector(((900 - 480) / 960 * 1.5, -(200 - 320) / 960 * 1.5, -1)).normalized()
ok, p, n, i, hit, mw = bpy.context.scene.ray_cast(dg, o, d)
x = p.x
sel = np.where((np.abs(c[:, 0] - x) < 1.2) & (np.abs(c[:, 1] - p.y) < 8) & (np.abs(c[:, 2] - p.z) < 4))[0]
print("RAPPORT point", [round(v, 2) for v in p], "objets", len([o for o in bpy.data.objects if o.name.startswith("Fenetres_2_0")]), flush=True)
for j in sorted(sel, key=lambda j: (round(c[j, 2], 1), c[j, 1]))[:30]:
    u = q[j, 1] - q[j, 0]
    print("RAPPORT f", int(j), "x", round(float(c[j, 0]), 3), "y", round(float(c[j, 1]), 2), "z", round(float(c[j, 2]), 2), "larg", round(float(np.linalg.norm(u)), 2), "u", np.round(u[:2] / np.linalg.norm(u[:2]), 2).tolist(), flush=True)
print("RESULTAT=OK", flush=True)
