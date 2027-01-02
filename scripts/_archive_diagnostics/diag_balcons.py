"""Lecture seule : les dalles de balcon « sous un volume » sont-elles dans un bâtiment (cachées) ou sous un avant-toit ?"""
import sys
from collections import Counter

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

S, F = [], []
for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
    for o in bpy.data.collections[n].all_objects:
        if o.type == "MESH" and not o.hide_render:
            base = len(S)
            S.extend(o.matrix_world @ v.co for v in o.data.vertices)
            F.extend([base + i for i in p.vertices] for p in o.data.polygons)
b = BVHTree.FromPolygons(S, F)
etat, haut = Counter(), Counter()
for c in bpy.data.collections:
    if "_BALCONS_" not in c.name:
        continue
    for o in c.all_objects:
        for p in o.data.polygons:
            if p.normal.z < 0.9 or o.data.materials[p.material_index].name != "QB dalle":
                continue
            q = o.matrix_world @ p.center + Vector((0, 0, 0.5))
            up = b.ray_cast(q, Vector((0, 0, 1)))[0]
            if up is None:
                etat["libre"] += 1
                continue
            cotes = sum(b.ray_cast(q, Vector(d), 40)[0] is not None for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)))
            d = up.z - q.z
            etat["dans" if cotes == 4 else "sous_%d" % cotes] += 1
            haut[int(min(d, 12) // 2 * 2)] += 1
print("RAPPORT dalles", dict(etat), "hauteur au-dessus", sorted(haut.items()), flush=True)
print("RESULTAT=OK", flush=True)
