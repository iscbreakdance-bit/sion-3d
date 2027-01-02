"""Lecture seule : quels objets passent au-dessus du sol près de (x, y), et de combien."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import sol_bvh
x0, y0, R = float(sys.argv[-3]), float(sys.argv[-2]), float(sys.argv[-1])
sol = sol_bvh()
for o in bpy.context.scene.objects:
    if o.type != "MESH" or o.hide_render or not o.data.polygons: continue
    mw = o.matrix_world
    if len(o.data.vertices) == 0: continue
    b = [mw @ __import__("mathutils").Vector(c) for c in o.bound_box]
    if min(p.x for p in b) > x0 + R or max(p.x for p in b) < x0 - R or min(p.y for p in b) > y0 + R or max(p.y for p in b) < y0 - R: continue
    h = []
    for p in o.data.polygons:
        c = mw @ p.center
        if abs(c.x - x0) < R and abs(c.y - y0) < R:
            z = sol(c.x, c.y)
            if z is not None: h.append(c.z - z)
    if h:
        h.sort()
        print("RAPPORT", o.users_collection[0].name, "|", o.name, "| faces", len(h), "| h min %.2f med %.2f max %.2f" % (h[0], h[len(h) // 2], h[-1]), "| >1m", sum(v > 1 for v in h))
