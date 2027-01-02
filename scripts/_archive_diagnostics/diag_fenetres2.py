"""Lecture seule : quelles collections posent des fenêtres autour de l'hôpital (doublons décalés vus sur le contrôle) ?"""
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from quartier_balcons import QUARTIERS, local

c0 = local({"lat": QUARTIERS["GrandChampsec"][0], "lon": QUARTIERS["GrandChampsec"][1]})
res = defaultdict(lambda: defaultdict(int))
for c in bpy.data.collections:
    if c.hide_render or "NATURE" in c.name or "TERRAIN" in c.name:
        continue
    for o in c.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        me = o.data
        n = len(me.polygons)
        if not n:
            continue
        ce = np.empty(n * 3, np.float32)
        me.polygons.foreach_get("center", ce)
        no = np.empty(n * 3, np.float32)
        me.polygons.foreach_get("normal", no)
        mi = np.empty(n, np.int32)
        me.polygons.foreach_get("material_index", mi)
        m = np.array(o.matrix_world, np.float32)
        P = ce.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        sel = (np.abs(P[:, 0] - c0.x) < 80) & (np.abs(P[:, 1] - c0.y) < 80) & (np.abs(no.reshape(-1, 3)[:, 2]) < 0.2)
        if not sel.any():
            continue
        for i, k in zip(*np.unique(mi[sel], return_counts=True)):
            mat = me.materials[i].name if i < len(me.materials) and me.materials[i] else "?"
            res[c.name][mat] += int(k)
for c, d in res.items():
    print("RAPPORT fen", c, dict(sorted(d.items(), key=lambda x: -x[1])[:6]), flush=True)
print("RESULTAT=OK", flush=True)
