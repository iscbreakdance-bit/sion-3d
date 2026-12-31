"""NE PAS RELANCER : la règle « volumes flottants » tirait aussi les bords de toit au sol (annulé par restaurer_hauteurs.py).

Suite de l'audit : volumes flottants du centre (n° 9), croix du drapeau de Valère (n° 15).

Un volume n'est prolongé jusqu'au sol que si rien de bâti ni de pavé ne se trouve dessous.
"""
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

raise SystemExit("corrections_audit2.py désactivé : voir l'en-tête")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer, ilots, sol_bvh  # noqa: E402

sol = sol_bvh()
BAS = Vector((0, 0, -1))
BAT = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
objets = [o for o in BAT.objects if not o.hide_render] + [bpy.data.objects["CHEMINS_paves"]]
sommets, faces = [], []
for o in objets:
    base = len(sommets)
    sommets.extend(o.matrix_world @ v.co for v in o.data.vertices)
    faces.extend([base + i for i in p.vertices] for p in o.data.polygons)
monde = BVHTree.FromPolygons(sommets, faces)

prolonges = sous_passage = 0
for o in objets[:-1]:
    me, mw = o.data, o.matrix_world
    if (mw - mw.Identity(4)).to_translation().length > 1e-3:
        continue
    groupes = {}
    for p, i in zip(me.polygons, ilots(me)):
        groupes.setdefault(i, set()).update(p.vertices)
    for vs in groupes.values():
        cos = [me.vertices[v].co for v in vs]
        c = sum(cos, Vector()) / len(cos)
        if not (-400 < c.x < 400 and -600 < c.y < 500):
            continue
        bas = min(q.z for q in cos)
        g = sol(c.x, c.y)
        if g is None or bas - g < 1.5:
            continue
        dessous = [q for q in cos if q.z < bas + 0.3]
        points = [c] + [q.lerp(c, 0.2) for q in dessous[:12]]
        occupe = False
        for q in points:
            hit = monde.ray_cast(Vector((q.x, q.y, bas - 0.15)), BAS)[0]
            if hit is not None and hit.z > (sol(q.x, q.y) or hit.z) - 0.5:
                occupe = True
        if occupe:
            sous_passage += 1
            continue
        for v in vs:
            q = me.vertices[v].co
            if q.z < bas + 0.3:
                s = sol(q.x, q.y)
                if s is not None:
                    q.z = min(q.z, s - 0.5)
        prolonges += 1
    me.update()

croix = bpy.data.objects.get("Valere_croix")
if croix and len(croix.data.polygons) >= 2:
    for p in list(croix.data.polygons)[1::2]:
        n = p.normal.copy()
        for v in p.vertices:
            croix.data.vertices[v].co += n * 0.005

enregistrer()
print("RAPPORT volumes_prolonges", prolonges, "laisses_sur_passage", sous_passage)
