"""Retire (1) les arbres et arbustes posés dans les parcelles de vigne traitées par vignes.py et (2) les cellules de l'eau
« photo » (objet Eau) qui sont hors des surfaces d'eau OSM (elles débordaient sur les chemins, la voie et les pentes).
Relançable, enregistre. À relancer après nature_mobilier.py."""
import json, math, sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer

parc = [[Vector(p) for p in q["p"]] for q in json.loads((ICI.parent / "07_SUIVI/vignes_parcelles.json").read_text())
        if math.hypot(*q["c"]) <= 2500 and q["aire"] >= 100]
def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: d = not d
    return d
grille = {}
for r in parc:
    xs, ys = [p.x for p in r], [p.y for p in r]
    for i in range(int(min(xs) // 50), int(max(xs) // 50) + 1):
        for j in range(int(min(ys) // 50), int(max(ys) // 50) + 1):
            grille.setdefault((i, j), []).append(r)
sup = []
for o in bpy.data.collections["19_NATURE_MOBILIER"].objects:
    if o.name.startswith("arbre"):
        p = o.matrix_world.translation.xy
        if any(dedans(p, r) for r in grille.get((int(p.x // 50), int(p.y // 50)), ())):
            sup.append(o)
if "46_PLANTES" in bpy.data.collections:
    for o in bpy.data.collections["46_PLANTES"].objects:
        if o.name.split(".")[0] == "plante_buisson":
            p = o.matrix_world.translation.xy
            if any(dedans(p, r) for r in grille.get((int(p.x // 50), int(p.y // 50)), ())):
                sup.append(o)
n_arbres = len(sup)
bpy.data.batch_remove(sup)

o = bpy.data.objects["OSM_eau_surfaces"]
m = o.matrix_world
bvh = BVHTree.FromPolygons([Vector((v.x, v.y, 0)) for v in (m @ p.co for p in o.data.vertices)], [list(p.vertices) for p in o.data.polygons])
eau = bpy.data.objects["Eau"]
bm = bmesh.new(); bm.from_mesh(eau.data)
total = len(bm.faces)
hors = []
for f in bm.faces:
    c = eau.matrix_world @ f.calc_center_median()
    if bvh.ray_cast(Vector((c.x, c.y, 10)), Vector((0, 0, -1)), 20)[0] is None:
        hors.append(f)
bmesh.ops.delete(bm, geom=hors, context="FACES")
bm.to_mesh(eau.data); bm.free(); eau.data.update()
print("RAPPORT arbres et buissons retirés des vignes", n_arbres, "cellules d'eau retirées", len(hors), "sur", total)
enregistrer()
print("RAPPORT enregistré")
