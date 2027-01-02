"""Lecture seule : quels objets forment les fenêtres doublées de la vue piéton de Grand-Champsec ?"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quartier_balcons import QUARTIERS, local

c = local({"lat": QUARTIERS["GrandChampsec"][0], "lon": QUARTIERS["GrandChampsec"][1]})
rues = [o.matrix_world @ v.co for n in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION")
        for o in bpy.data.collections[n].objects if o.type == "MESH" for v in o.data.vertices]
ici = min(rues, key=lambda v: (v.x - c.x) ** 2 + (v.y - c.y) ** 2)
la = min(rues, key=lambda v: abs(((v.x - ici.x) ** 2 + (v.y - ici.y) ** 2) ** 0.5 - 30))
o = ici + Vector((0, 0, 1.7))
q = (la + Vector((0, 0, 1.7)) - o).to_track_quat("-Z", "Y")
dg = bpy.context.evaluated_depsgraph_get()
# pixels de l'image 960×640, focale 24 mm, capteur 36 mm : mur rose puis mur clair
for px, py in ((900, 200), (890, 95), (700, 215), (720, 170), (740, 440), (700, 400), (40, 230), (55, 245), (100, 228), (112, 250), (40, 200)):
    d = q @ Vector(((px - 480) / 960 * 36 / 24, -(py - 320) / 960 * 36 / 24, -1)).normalized()
    ok, p, n, i, ob, mw = bpy.context.scene.ray_cast(dg, o, d)
    if not ok:
        print("RAPPORT rayon", (px, py), "rien", flush=True)
        continue
    me = ob.evaluated_get(dg).data
    mat = me.materials[me.polygons[i].material_index].name if me.materials else "?"
    print("RAPPORT rayon", (px, py), ob.name, [x.name for x in ob.users_collection][:2], mat, "dist", round((p - o).length, 2),
          "aire", round(me.polygons[i].area, 2), "normale", [round(x, 2) for x in n], flush=True)
print("RESULTAT=OK", flush=True)
