"""Rez-de-chaussée commerçants et corniches le long des rues pavées (d'après les photos de la rue du Grand-Pont).
Les vitrines et stores sont vraisemblables, pas relevés commerce par commerce.
"""
from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, maillage  # noqa: E402

if "22_RUES_VIEILLE_VILLE" in bpy.data.collections:
    col = bpy.data.collections["22_RUES_VIEILLE_VILLE"]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection("22_RUES_VIEILLE_VILLE")
HAUT = Vector((0, 0, 1))
rng = random.Random(1788)
BAT = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]

pav = [v.co.copy() for v in bpy.data.objects["CHEMINS_paves"].data.vertices]
kd = KDTree(len(pav))
for i, p in enumerate(pav):
    kd.insert((p.x, p.y, 0), i)
kd.balance()

mats = [couleur("Rue vitrine", (0.012, 0.016, 0.022), 0.15, 0.3, 0.8),
        couleur("Rue encadrement", (0.30, 0.27, 0.22), variation=0.1),
        couleur("Rue corniche", (0.55, 0.50, 0.40), variation=0.1),
        couleur("Rue enseigne", (0.05, 0.04, 0.035), variation=0.2)]
stores = [couleur(f"Rue store {i}", c, variation=0.05) for i, c in enumerate(
    [(0.45, 0.02, 0.015), (0.02, 0.07, 0.28), (0.05, 0.14, 0.07), (0.62, 0.55, 0.38), (0.55, 0.20, 0.02)])]
mats += stores
v, f, fi = [], [], []


def poly(mat, pts):
    f.append(tuple(range(len(v), len(v) + len(pts))))
    v.extend(pts)
    fi.append(mat)


def panneau(mat, c, u, n, larg, bas, haut, decal):
    poly(mat, [Vector((p.x, p.y, z)) for p, z in (
        (c - u * larg / 2 + n * decal, bas), (c + u * larg / 2 + n * decal, bas),
        (c + u * larg / 2 + n * decal, haut), (c - u * larg / 2 + n * decal, haut))])


mv, mf = [], []
for o in BAT.objects:
    if o.hide_render:
        continue
    base = len(mv)
    mv.extend(x.co for x in o.data.vertices)
    mf.extend([base + i for i in p.vertices] for p in o.data.polygons)
monde = BVHTree.FromPolygons(mv, mf)

# Les monuments ont leurs propres détails.
EXCLUS = [((-122, 296), 45), ((-150, 232), 30), ((-12, 262), 17), ((-248, 387), 14), ((32, 327), 45), ((-12, 207), 14)]
plans = {}
for o in BAT.objects:
    if o.hide_render:
        continue
    for p in o.data.polygons:
        c = p.center
        if not (-260 < c.x < 230 and 130 < c.y < 480) or abs(p.normal.z) > 0.15:
            continue
        if any(math.dist((c.x, c.y), e) < r for e, r in EXCLUS):
            continue
        n = Vector((p.normal.x, p.normal.y, 0)).normalized()
        pts = [o.data.vertices[i].co.copy() for i in p.vertices]
        cle = (o.name, round(math.degrees(math.atan2(n.y, n.x)) / 6), round(n.dot(pts[0]) / 0.6))
        plans.setdefault(cle, (n, []))[1].extend(pts)

nb, baies = 0, []
for n, pts in plans.values():
    u = Vector((-n.y, n.x, 0))
    us = sorted(q.dot(u) for q in pts)
    large = us[-1] - us[0]
    if large < 4 or large > 45:
        continue
    d = sum(q.dot(n) for q in pts) / len(pts)
    milieu = n * d + u * ((us[0] + us[-1]) / 2)
    _, i, dist = kd.find((milieu.x + n.x * 4, milieu.y + n.y * 4, 0))
    if dist > 8:
        continue
    sol = pav[i].z
    haut_mur = max(q.z for q in pts)
    if haut_mur - sol < 6:
        continue
    travees = max(1, int(large / 3.6))
    pas = large / travees
    for k in range(travees):
        c = milieu + u * (-large / 2 + pas * (k + 0.5))
        c.z = 0
        tir = Vector((c.x, c.y, sol + 1.6))
        touche = monde.ray_cast(tir + n * 0.3, -n, 0.6)[0]
        if touche is None or monde.ray_cast(tir + n * 0.2, n, 2.5)[0] is not None:
            continue
        # Corniche seulement là où le mur monte vraiment jusque-là.
        for z0, z1, decal in ((sol + 3.25, sol + 3.5, 0.2), (haut_mur - 0.45, haut_mur - 0.15, 0.25)):
            if haut_mur - sol > 8 and all(monde.ray_cast(
                    Vector((c.x, c.y, z0)) + u * (s_ * pas * 0.48) + n * 0.3, -n, 0.6)[0] is not None
                    for s_ in (-1, 1)):
                panneau(2, c, u, n, pas, z0, z1, decal)
        panneau(1, c, u, n, pas * 0.86, sol - 0.3, sol + 3.0, 0.12)
        panneau(0, c, u, n, pas * 0.72, sol + 0.15, sol + 2.55, 0.14)
        panneau(3, c, u, n, pas * 0.6, sol + 2.65, sol + 2.95, 0.16)
        if rng.random() < 0.45:
            teinte = 4 + rng.randrange(len(stores))
            a, b = c + n * 0.15, c + n * 1.25
            demi = u * pas * 0.4
            poly(teinte, [Vector((q.x, q.y, z)) for q, z in (
                (a - demi, sol + 3.05), (a + demi, sol + 3.05), (b + demi, sol + 2.45), (b - demi, sol + 2.45))])
        baies.append((tir + n * 0.06, u, n, pas * 0.45, sol + 3.45))
        nb += 1

maillage(col, "Rues_vitrines", v, f, mats, fi)
# Retirer les fenêtres génériques cachées derrière les vitrines.
fen = bpy.data.objects["Facades_fenetres_secteur"]
grille = {}
for b in baies:
    grille.setdefault((int(b[0].x // 5), int(b[0].y // 5)), []).append(b)
bm = bmesh.new()
bm.from_mesh(fen.data)
otes = []
for face in bm.faces:
    c = face.calc_center_median()
    voisines = (b for i in (-1, 0, 1) for j in (-1, 0, 1)
                for b in grille.get((int(c.x // 5) + i, int(c.y // 5) + j), []))
    if any(abs((c - p).dot(n)) < 0.3 and abs((c - p).dot(u)) < demi and c.z < haut
           for p, u, n, demi, haut in voisines):
        otes.append(face)
nb_otees = len(otes)
bmesh.ops.delete(bm, geom=otes, context="FACES")
bm.to_mesh(fen.data)
bm.free()
enregistrer()
print("RAPPORT vitrines", nb, "faces", len(f), "fenetres_otees", nb_otees)
