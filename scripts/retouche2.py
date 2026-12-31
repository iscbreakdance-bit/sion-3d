"""Retouche 2 : le rempart bas de Valère avait été traité comme des maisons."""
from pathlib import Path
import math
import sys

import bpy
import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402

pierre = bpy.data.materials["Valere pierre"]


def rempart(c):
    return math.dist((c.x, c.y), (268, 272)) < 130 and c.z > 588


n = 0
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if o.hide_render:
        continue
    me = o.data
    faces = [p for p in me.polygons if rempart(p.center)
             and not me.materials[p.material_index].name.startswith("Valere")]
    if not faces:
        continue
    if pierre.name not in me.materials:
        me.materials.append(pierre)
    i = me.materials.find(pierre.name)
    for p in faces:
        p.material_index = i
    n += len(faces)

fen = bpy.data.objects["Facades_fenetres_secteur"]
bm = bmesh.new()
bm.from_mesh(fen.data)
otes = [f for f in bm.faces if rempart(f.calc_center_median())]
m = len(otes)
bmesh.ops.delete(bm, geom=otes, context="FACES")
bm.to_mesh(fen.data)
bm.free()
enregistrer()
print("RAPPORT faces_pierre", n, "fenetres_otees", m)
