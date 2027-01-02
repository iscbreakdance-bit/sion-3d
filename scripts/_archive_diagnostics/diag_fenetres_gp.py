"""Lecture seule, sans rendu : rue du Grand-Pont, fenêtres et rez cachés derrière le mur (de combien ?), maison par maison."""
import math
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from essai_devantures_gp import _axe, _bvh

bat = _bvh([o for nom in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS") for o in bpy.data.collections[nom].objects])
res = defaultdict(list)
for nom in ("18_FACADES", "54_MENUISERIES", "55_REZ_GRAND_PONT", "22_RUES_VIEILLE_VILLE"):
    for o in bpy.data.collections[nom].all_objects:
        if o.type != "MESH" or not o.data.polygons:
            continue
        mw, mats = o.matrix_world, o.data.materials
        utiles = {i for i, m in enumerate(mats) if m and any(t in m.name.lower() for t in ("vitre", "vitrine", "volet", "bois", "encadrement"))}
        n = len(o.data.polygons)
        c = np.empty(n * 3); o.data.polygons.foreach_get("center", c)
        idx = np.empty(n, dtype=np.int32); o.data.polygons.foreach_get("material_index", idx)
        M = np.array(mw); w = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        ok = np.isin(idx, list(utiles)) & (w[:, 0] > -60) & (w[:, 0] < 15) & (w[:, 1] > 188) & (w[:, 1] < 443)
        for i in np.nonzero(ok)[0]:
            p = Vector(w[i])
            try:
                a, d = _axe(p.y)
            except ValueError:
                continue
            if (p.xy - a.xy).length > 20:
                continue
            dep = Vector((a.x, a.y, p.z))
            t = bat.ray_cast(dep, (p - dep).normalized(), 40)[0]
            if t is None:
                continue
            ecart = (p - dep).length - (t - dep).length  # > 0 : derrière le mur
            if abs(ecart) < 4:
                res[(nom, "est" if p.x > a.x else "ouest", int(p.y // 10) * 10)].append(ecart)
for k in sorted(res, key=lambda k: (k[1], k[2], k[0])):
    e = np.array(res[k])
    print("RAPPORT", *k, "| faces", len(e), "| cachées", int((e > 0.02).sum()), "| écart médian des cachées",
          round(float(np.median(e[e > 0.02])), 2) if (e > 0.02).any() else "-", flush=True)
print("RAPPORT terminé, rien enregistré", flush=True)
