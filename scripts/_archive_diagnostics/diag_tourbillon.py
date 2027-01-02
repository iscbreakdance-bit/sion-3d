"""Lecture seule : hauteur du dessus du château de Tourbillon (rayons verticaux, maille 1 m) et objet touché."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sortie = Path([a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"][0])
CX, CY, R = 484, 562, 60
dg = bpy.context.evaluated_depsgraph_get()
arbres = []
for nom in ("03_BATIMENTS_OFFICIELS_3D", "17_MONUMENTS", "21_DETAILS_MONUMENTS"):
    for o in bpy.data.collections[nom].all_objects:
        if o.type != "MESH" or o.hide_render:
            continue
        mw = o.matrix_world
        pts = [mw @ v.co for v in o.data.vertices]
        if not pts or max(p.x for p in pts) < CX - R or min(p.x for p in pts) > CX + R or max(p.y for p in pts) < CY - R or min(p.y for p in pts) > CY + R:
            continue
        arbres.append((o.name, BVHTree.FromPolygons(pts, [list(p.vertices) for p in o.data.polygons])))
haut = []
for j in range(2 * R):
    for i in range(2 * R):
        x, y = CX - R + i + .5, CY + R - j - .5
        best = None
        for nom, t in arbres:
            h = t.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))
            if h[0] is not None and (best is None or h[0].z > best[0]):
                best = (round(h[0].z, 2), nom)
        haut.append(best)
(sortie / "dessus.json").write_text(json.dumps(haut))
print("RAPPORT objets", [n for n, _ in arbres][:20], len(arbres))
print("RESULTAT=OK", flush=True)
