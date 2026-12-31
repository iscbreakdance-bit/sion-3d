"""Étapes 5 et 8 : couleurs des murs et toits de toute la commune, fenêtres et portes dans le secteur.

Les couleurs sont tirées au hasard dans une palette valaisanne : ce n'est pas la teinte réelle
de chaque maison. Les monuments déjà habillés sont laissés tels quels.
"""
from pathlib import Path
import math
import random
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, ilots, maillage  # noqa: E402

col = collection("18_FACADES")
murs = [couleur(f"Mur {i}", c, variation=0.08) for i, c in enumerate([
    (0.62, 0.55, 0.42), (0.70, 0.66, 0.56), (0.55, 0.38, 0.22), (0.50, 0.30, 0.22),
    (0.42, 0.41, 0.38), (0.66, 0.50, 0.28), (0.74, 0.72, 0.68), (0.36, 0.40, 0.38)])]
tuiles = [couleur(f"Toit tuile {i}", c, variation=0.22, echelle=0.9) for i, c in enumerate([
    (0.22, 0.08, 0.045), (0.16, 0.07, 0.04), (0.10, 0.06, 0.045), (0.06, 0.055, 0.055)])]
plat = couleur("Toit plat", (0.24, 0.24, 0.23), variation=0.15)
vitre = couleur("Fenetre vitre", (0.012, 0.018, 0.028), 0.25, 0.3, 0.2)
volet = [couleur(f"Volet {i}", c, variation=0.05) for i, c in enumerate(
    [(0.05, 0.11, 0.07), (0.16, 0.04, 0.03), (0.12, 0.09, 0.05), (0.45, 0.43, 0.38)])]
porte = couleur("Porte bois", (0.07, 0.035, 0.015))
DEJA = ("Valere", "Tourbillon", "Monument")

fv, ff, fi = [], [], []  # fenêtres : sommets, faces, matériaux
MATS_F = [vitre, *volet, porte]
rng = random.Random(1950)


def quad(c, u, n, largeur, z0, z1, decal, mat):
    base = len(fv)
    for du, z in ((-0.5, z0), (0.5, z0), (0.5, z1), (-0.5, z1)):
        p = c + u * (du * largeur) + n * decal
        fv.append(Vector((p.x, p.y, z)))
    ff.append((base, base + 1, base + 2, base + 3))
    fi.append(mat)


nb_bat = nb_fen = 0
for o in list(bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects):
    if o.hide_render:
        continue
    me = o.data
    groupes = {}
    for p, g in zip(me.polygons, ilots(me)):
        groupes.setdefault(g, []).append(p)
    mats = list(me.materials)

    def indice(m):
        if m not in mats:
            mats.append(m)
            me.materials.append(m)
        return mats.index(m)

    for faces in groupes.values():
        libres = [p for p in faces if not (mats and p.material_index < len(mats) and mats[p.material_index]
                                           and mats[p.material_index].name.startswith(DEJA))]
        if len(libres) < 6:
            continue
        nb_bat += 1
        mur, toit = rng.choice(murs), rng.choice(tuiles)
        inclines = sum(p.area for p in libres if 0.3 < p.normal.z < 0.97)
        for p in libres:
            if p.normal.z > 0.97:
                m = toit if inclines > p.area else plat
            elif p.normal.z > 0.3:
                m = toit
            else:
                m = mur
            p.material_index = indice(m)
        c = sum((p.center for p in libres), Vector()) / len(libres)
        if not (-1000 < c.x < 1000 and -1000 < c.y < 1000):
            continue
        # Fenêtres : par plan de façade, seulement là où le mur est plein.
        verts = [[me.vertices[v].co.copy() for v in p.vertices] for p in libres]
        sommets, poly = [], []
        for pts in verts:
            poly.append(list(range(len(sommets), len(sommets) + len(pts))))
            sommets.extend(pts)
        bvh = BVHTree.FromPolygons(sommets, poly)
        plans = {}
        for p, pts in zip(libres, verts):
            if abs(p.normal.z) > 0.15:
                continue
            n = Vector((p.normal.x, p.normal.y, 0)).normalized()
            cle = (round(math.degrees(math.atan2(n.y, n.x)) / 5), round(n.dot(pts[0]) / 0.5))
            plans.setdefault(cle, (n, []))[1].extend(pts)
        pied = min(v.z for pts in verts for v in pts)
        teinte = 1 + rng.randrange(len(volet))
        for n, pts in plans.values():
            u = Vector((-n.y, n.x, 0))
            us, zs = [q.dot(u) for q in pts], [q.z for q in pts]
            large, z0, z1 = max(us) - min(us), min(zs), max(zs)
            if large < 3 or z1 - z0 < 3:
                continue
            d = sum(q.dot(n) for q in pts) / len(pts)
            colonnes = max(1, int((large - 0.8) / 2.8))
            sol = max(z0, pied + 2.0)  # les volumes descendent sous le terrain

            def plein(centre, z, demi):
                for du, dz in ((-0.7, -0.8), (0.7, -0.8), (-0.7, 0.8), (0.7, 0.8)):
                    q = Vector((centre.x, centre.y, z + dz * demi)) + u * du
                    hit = bvh.ray_cast(q + n * 0.3, -n, 0.6)[0]
                    if hit is None or abs((hit - q).dot(n)) > 0.12:
                        return False
                return True

            z, etage = sol + 1.6, 0
            while z + 0.9 < z1 and etage < 9:
                for i in range(colonnes):
                    centre = n * d + u * (min(us) + large * (i + 0.5) / colonnes)
                    if not plein(centre, z, 0.75):
                        continue
                    quad(centre, u, n, 1.0, z - 0.7, z + 0.75, 0.05, 0)
                    for cote in (-1, 1):
                        quad(centre + u * (cote * 0.75), u, n, 0.42, z - 0.7, z + 0.75, 0.07, teinte)
                    nb_fen += 1
                z += 2.9
                etage += 1
            milieu = n * d + u * ((max(us) + min(us)) / 2)
            if large > 5 and rng.random() < 0.35 and plein(milieu, sol + 0.2, 0.9):
                quad(milieu, u, n, 1.3, sol - 1.0, sol + 1.1, 0.09, len(MATS_F) - 1)

maillage(col, "Facades_fenetres_secteur", fv, ff, MATS_F, fi, ombre=False)
enregistrer()
print("RAPPORT batiments", nb_bat, "fenetres", nb_fen, "faces", len(ff))
