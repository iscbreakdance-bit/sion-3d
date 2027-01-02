"""Lecture seule, version rapide : quels maillages ont des sommets dans le grand terrain de foot (au-dessus ou près du sol)."""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terrains_sport import terrains  # noqa: E402

r = max((r for s, r in terrains() if s == "soccer"), key=lambda r: (max(p.x for p in r) - min(p.x for p in r)) * (max(p.y for p in r) - min(p.y for p in r)))
x0, x1 = min(p.x for p in r), max(p.x for p in r)
y0, y1 = min(p.y for p in r), max(p.y for p in r)
print("RAPPORT terrain", round(x0), round(x1), round(y0), round(y1), flush=True)
for col in bpy.data.collections:
    if col.hide_render:
        continue
    for o in col.objects:
        if o.type != "MESH" or not len(o.data.vertices):
            continue
        mw = o.matrix_world
        bb = np.array([mw @ __import__("mathutils").Vector(c) for c in o.bound_box])
        if bb[:, 0].max() < x0 or bb[:, 0].min() > x1 or bb[:, 1].max() < y0 or bb[:, 1].min() > y1:
            continue
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        w = co.reshape(-1, 3) @ np.array(mw.to_3x3()).T + np.array(mw.translation)
        d = (w[:, 0] > x0 + 3) & (w[:, 0] < x1 - 3) & (w[:, 1] > y0 + 3) & (w[:, 1] < y1 - 3)
        if d.any():
            z = w[d, 2]
            print("RAPPORT", col.name, o.name[:40], int(d.sum()), "z", round(float(z.min()), 2), round(float(np.median(z)), 2), round(float(z.max()), 2),
                  "mat", [m.name[:25] for m in o.data.materials if m][:3], flush=True)
print("RESULTAT=OK", flush=True)
