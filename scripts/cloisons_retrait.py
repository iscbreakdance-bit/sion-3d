"""Cloisons intérieures (INT_CLOISONS) qui affleurent les façades : elles se voyaient en traits blancs.
Chaque bout qui touche ou dépasse un mur extérieur est reculé de RETRAIT. Raccourcit seulement ; relançable.
L'ancien maillage est gardé (INT_CLOISONS_ancien). À relancer après interieurs.py. Enregistre."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402

RETRAIT = 0.05  # m

mv, mf = [], []
objets = [o for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects if o.type == "MESH" and not o.hide_render]
neuf = bpy.data.objects.get("IMMEUBLES_MANQUANTS")
for o in objets + ([neuf] if neuf else []):
    base, mw = len(mv), o.matrix_world
    mv.extend(mw @ v.co for v in o.data.vertices)
    mf.extend([base + i for i in q.vertices] for q in o.data.polygons)
murs = BVHTree.FromPolygons(mv, mf)

ob = bpy.data.objects["INT_CLOISONS"]
me = ob.data
mw, inv = ob.matrix_world.copy(), ob.matrix_world.inverted()
P = [mw @ v.co for v in me.vertices]

# boîtes = groupes de sommets reliés par des faces
chef = list(range(len(P)))


def racine(i):
    while chef[i] != i:
        chef[i] = chef[chef[i]]
        i = chef[i]
    return i


for f in me.polygons:
    a = racine(f.vertices[0])
    for i in f.vertices[1:]:
        chef[racine(i)] = a
boites = {}
for i in range(len(P)):
    boites.setdefault(racine(i), []).append(i)

recules = ignorees = 0
nouveaux = {}
for ids in boites.values():
    if len(ids) != 8:
        ignorees += 1
        continue
    # grand axe horizontal : la plus longue arête horizontale de la boîte
    axe = max(((P[j] - P[i]) for i in ids for j in ids if abs(P[j].z - P[i].z) < 0.01), key=lambda d: d.length)
    # la diagonale est la plus longue : on prend l'arête la plus longue qui laisse 4 sommets de chaque côté
    cand = sorted((P[j] - P[i] for i in ids for j in ids if i != j and abs(P[j].z - P[i].z) < 0.01),
                  key=lambda d: -d.length)
    axe = None
    for d in cand:
        a = d.normalized()
        t = sorted(P[i].dot(a) for i in ids)
        if t[3] - t[0] < 0.02 and t[7] - t[4] < 0.02:
            axe = a
            break
    if axe is None:
        ignorees += 1
        continue
    t = [P[i].dot(axe) for i in ids]
    milieu, demi = (max(t) + min(t)) / 2, (max(t) - min(t)) / 2
    for i in ids:
        sens = 1.0 if P[i].dot(axe) > milieu else -1.0
        d = axe * sens
        depart = P[i] - d * demi
        depart.z += 0.02 if P[i].z <= min(P[k].z for k in ids) + 0.01 else -0.02
        hit = murs.ray_cast(depart, d, demi + 0.08)
        if hit[0] is None:
            continue
        voulu = hit[3] - RETRAIT
        if 0.05 < voulu < demi - 0.001:
            nouveaux[i] = inv @ (P[i] - d * (demi - voulu))

if nouveaux:
    if "INT_CLOISONS_ancien" not in bpy.data.meshes:
        vieux = me.copy()
        vieux.name = "INT_CLOISONS_ancien"
        vieux.use_fake_user = True
    for i, co in nouveaux.items():
        me.vertices[i].co = co
    me.update()
    recules = len(nouveaux)
    enregistrer()
print("RAPPORT cloisons : boîtes %d, ignorées %d, sommets reculés %d sur %d" % (len(boites), ignorees, recules, len(P)))
