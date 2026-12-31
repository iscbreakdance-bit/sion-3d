"""Lecture seule : objets longs et fins près du Grand-Pont (barres diagonales)."""
import bpy
from mathutils import Vector
cx, cy = -29.0, 370.0
res = []
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE"): continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    d = mx - mn
    if mx.x < cx - 250 or mn.x > cx + 250 or mx.y < cy - 250 or mn.y > cy + 250: continue
    L = d.length
    if L < 40: continue
    dims = sorted([d.x, d.y, d.z])
    if dims[0] < 12 and dims[1] < 12 or (dims[2] > 40 and dims[1] < 0.15 * dims[2]):
        res.append((L, o.name, [c.name for c in o.users_collection], len(o.data.polygons) if o.type == "MESH" else -1, tuple(round(x) for x in d), tuple(round(x) for x in (mn + mx) / 2)))
res.sort(reverse=True)
print("RAPPORT candidats", len(res))
for r in res[:25]:
    print("RAPPORT  ", r)
