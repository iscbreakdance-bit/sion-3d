"""Exporte les faces de toit (normale vers le haut) de 03_BATIMENTS_OFFICIELS_3D dans |x|,|y| < 1000 m : objet, index, x, y, matériau.
Lecture seule, rien enregistré. Sortie : 07_SUIVI/toits/faces_toits.json"""
import json
from pathlib import Path

import bpy

R = 1000
out = []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if o.type != "MESH":
        continue
    me = o.data
    mw = o.matrix_world
    for p in me.polygons:
        if p.normal.z < 0.3:
            continue
        c = mw @ p.center
        if abs(c.x) > R or abs(c.y) > R:
            continue
        mi = p.material_index
        mat = o.material_slots[mi].material.name if mi < len(o.material_slots) and o.material_slots[mi].material else None
        out.append([o.name, p.index, round(c.x, 2), round(c.y, 2), mat])
Path(__file__).resolve().parents[1].joinpath("07_SUIVI/toits/faces_toits.json").write_text(json.dumps(out))
from collections import Counter
print("RAPPORT faces toit", len(out), Counter(m for *_, m in out).most_common(12))
