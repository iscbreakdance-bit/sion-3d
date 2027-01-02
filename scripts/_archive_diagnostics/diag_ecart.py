"""Lecture seule : distance entre les vitres de 70 et le mur officiel derrière elles ; visibilité aux ombres."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

S, F = [], []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if o.type == "MESH" and not o.hide_render:
        base = len(S)
        S.extend(o.matrix_world @ v.co for v in o.data.vertices)
        F.extend([base + i for i in p.vertices] for p in o.data.polygons)
b = BVHTree.FromPolygons(S, F)
for o in bpy.data.collections["70_FENETRES_COMMUNE"].objects:
    me = o.data
    q = np.array([v.co for v in me.vertices]).reshape(-1, 4, 3)
    ec = []
    for k in range(0, len(q), 40):
        c = q[k].mean(axis=0)
        u = q[k, 1] - q[k, 0]
        u = u / np.linalg.norm(u)
        n = Vector((u[1], -u[0], 0))
        h = b.ray_cast(Vector(c) + n * 0.001, -n, 3.0)[0]
        ec.append(9 if h is None else (Vector(c) - h).length)
    e = np.array(ec)
    print("RAPPORT", o.name, "ombre", o.visible_shadow, "vitres testées", len(e), "| <=8cm", int((e <= 0.08).sum()), "8-20cm", int(((e > 0.08) & (e <= 0.2)).sum()),
          "20-80cm", int(((e > 0.2) & (e <= 0.8)).sum()), ">80cm", int((e > 0.8).sum()), flush=True)
    break
o = bpy.data.objects["Fenetres_2_0"]
print("RAPPORT Fenetres_2_0 ombre", o.visible_shadow, flush=True)
print("RESULTAT=OK", flush=True)
