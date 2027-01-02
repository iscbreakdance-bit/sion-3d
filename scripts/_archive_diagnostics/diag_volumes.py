"""Lecture seule : contour et hauteur de toit de chaque volume estimé (106) ; mobilier dans un bâtiment ou décollé du sol."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import sol_bvh

sortie = Path(sys.argv[-1])
sol = sol_bvh()
o = bpy.data.collections["106_VOLUMES_MANQUANTS"].objects[0]
me = o.data
par = list(range(len(me.vertices)))


def r(i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


for p in me.polygons:
    for v in p.vertices[1:]:
        par[r(v)] = r(p.vertices[0])
groupes = {}
for v in me.vertices:
    groupes.setdefault(r(v.index), []).append(v)
res = []
for g in groupes.values():
    m = len(g) // 2
    haut = g[m:]
    res.append({"ids": [v.index for v in haut], "contour": [[v.co.x, v.co.y] for v in haut], "toit": haut[0].co.z,
                "sol": max(sol(v.co.x, v.co.y) for v in haut)})
(sortie / "volumes.json").write_text(json.dumps(res))
print("RAPPORT volumes", len(res), flush=True)

S, F = [], []
for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
    for ob in bpy.data.collections[n].all_objects:
        if ob.type == "MESH" and not ob.hide_render:
            base = len(S)
            S.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
            F.extend([base + i for i in p.vertices] for p in ob.data.polygons)
b = BVHTree.FromPolygons(S, F)
for n in ("33_MOBILIER_OSM", "38_DETAILS_RUE", "100_PANNEAUX_STOP"):
    tot = dedans = haut = 0
    for ob in bpy.data.collections[n].all_objects:
        if ob.type != "MESH":
            continue
        pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
        cases = {}
        for p in pts:
            k = (int(p.x // 2), int(p.y // 2))
            if k not in cases or p.z < cases[k].z:
                cases[k] = p
        for p in cases.values():
            s = sol(p.x, p.y)
            if s is None:
                continue
            tot += 1
            h = b.ray_cast(Vector((p.x, p.y, 20000)), Vector((0, 0, -1)))[0]
            if h is not None and h.z > p.z + 2.5:
                dedans += 1
            elif p.z - s > 1.0:
                haut += 1
    print("RAPPORT mobilier", n, "points", tot, "sous un toit", dedans, "à plus de 1 m du sol", haut, flush=True)
print("RESULTAT=OK", flush=True)
