"""Lecture seule : quels objets sont visibles aux points rouges à l'est du stade."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quartier_balcons import local

c = local({"lat": 46.2334, "lon": 7.3760})
points = {"terrain_vague": (c.x + 140, c.y - 10), "courts": (c.x + 183, c.y + 63), "courts_ouest": (c.x + 150, c.y + 63)}
for nom, (x, y) in points.items():
    hits = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        bb = [o.matrix_world @ Vector(b) for b in o.bound_box]
        if not (min(v.x for v in bb) <= x <= max(v.x for v in bb) and min(v.y for v in bb) <= y <= max(v.y for v in bb)):
            continue
        mw = o.matrix_world
        vs = [mw @ v.co for v in o.data.vertices]
        faces = [p for p in o.data.polygons if min(vs[i].x for i in p.vertices) - 1 <= x <= max(vs[i].x for i in p.vertices) + 1
                 and min(vs[i].y for i in p.vertices) - 1 <= y <= max(vs[i].y for i in p.vertices) + 1]
        if not faces:
            continue
        t = BVHTree.FromPolygons(vs, [list(p.vertices) for p in faces])
        h = t.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))
        if h[0] is not None:
            m = o.data.materials[faces[h[2]].material_index] if o.data.materials else None
            hits.append((round(h[0].z, 2), o.users_collection[0].name, o.name[:30], m.name if m else None))
    print("RAPPORT", nom, sorted(hits, reverse=True)[:5], flush=True)
print("RESULTAT=OK", flush=True)
