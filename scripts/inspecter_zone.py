"""LECTURE SEULE. Liste ce qui se trouve dans une boîte (repère scène) : objet, collection, matériau, faces, altitudes.
Usage : creneau.sh inspecter_zone.py x0 x1 y0 y1 z0 z1 [sortie.json]   (sortie dans 07_SUIVI/)
Option finale poly:Nom1,Nom2 : écrit aussi les sommets de chaque face des objets dont le nom commence ainsi."""
import json, sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
x0, x1, y0, y1, z0, z1 = map(float, a[:6])
prefixes = tuple(a.pop()[5:].split(",")) if a[-1].startswith("poly:") else ()
vus, res, par_poly = set(), [], []
for col in bpy.data.collections:
    if col.hide_render: continue
    for o in col.objects:
        if o.name in vus or o.hide_render or o.type != "MESH": continue
        vus.add(o.name)
        M = o.matrix_world; bb = [M @ Vector(c) for c in o.bound_box]
        if any(max(v[i] for v in bb) < lo or min(v[i] for v in bb) > hi for i, lo, hi in ((0, x0, x1), (1, y0, y1), (2, z0, z1))): continue
        par = defaultdict(lambda: [0, 1e9, -1e9, 1e9, -1e9, 1e9, -1e9])
        for p in o.data.polygons:
            c = M @ p.center
            if x0 <= c.x <= x1 and y0 <= c.y <= y1 and z0 <= c.z <= z1:
                m = o.data.materials[p.material_index] if p.material_index < len(o.data.materials) else None
                r = par[m.name if m else "-"]; r[0] += 1
                if prefixes and o.name.startswith(prefixes): par_poly.append([o.name, m.name if m else "-", [[round(k, 2) for k in M @ o.data.vertices[v].co] for v in p.vertices]])
                for k in range(3): r[1 + 2 * k] = min(r[1 + 2 * k], c[k]); r[2 + 2 * k] = max(r[2 + 2 * k], c[k])
        for m, r in par.items():
            res.append({"collection": col.name, "objet": o.name, "materiau": m, "faces": r[0], "boite": [round(v, 2) for v in r[1:]]})
            print("RAPPORT", col.name, "|", o.name, "|", m, "|", r[0], [round(v, 2) for v in r[1:]])
if len(a) > 6: (Path(__file__).resolve().parent.parent / "07_SUIVI" / a[6]).write_text(json.dumps({"liste": res, "faces": par_poly}, ensure_ascii=False))
