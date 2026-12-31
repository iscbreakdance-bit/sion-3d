"""Les plantes sauvages de 46_PLANTES posées sur un pavage, une route ou un chemin sont mises de côté (90_REMPLACES).
Rien n'est supprimé. Usage : plantes_sur_pave.py essai|enregistrer"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402

sols = [o for n in ("OSM_pavage", "CHEMINS_paves") if (o := bpy.data.objects.get(n))]
for nom in ("35_PAVAGE", "36_ROUTES_FUSION", "05_ROUTES_SWISSTLM3D"):
    c = bpy.data.collections.get(nom)
    if c:
        sols += [o for o in c.all_objects if o.type == "MESH" and o not in sols and not o.hide_render]
V, F = [], []
for o in sols:
    b, M = len(V), o.matrix_world
    V.extend(M @ v.co for v in o.data.vertices)
    F.extend([b + i for i in p.vertices] for p in o.data.polygons)
arbre = BVHTree.FromPolygons(V, F)
cote = bpy.data.collections.get("90_REMPLACES")
if cote is None:
    cote = bpy.data.collections.new("90_REMPLACES")
    bpy.context.scene.collection.children.link(cote)
    cote.hide_render = cote.hide_viewport = True
src = bpy.data.collections["46_PLANTES"]
total = deplaces = 0
for c in [src, *src.children_recursive]:
    for o in list(c.objects):
        total += 1
        p = o.matrix_world.translation
        if arbre.ray_cast(Vector((p.x, p.y, p.z + 0.8)), Vector((0, 0, -1)), 1.6)[0] is None:
            continue
        cote.objects.link(o)
        c.objects.unlink(o)
        deplaces += 1
print("RAPPORT plantes mises de côté", deplaces, "sur", total, "; surfaces", [o.name[:25] for o in sols][:8], flush=True)
if sys.argv[-1] == "enregistrer":
    enregistrer()
    print("RAPPORT enregistré", flush=True)
