"""Étape 6 : arbres (commune), eau du Rhône, lampadaires de la vieille ville.

Arbres et eau sont repérés par leur couleur sur les photos aériennes : positions approximatives.
"""
from pathlib import Path
import math
import random
import sys

import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, maillage, sol_bvh  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
col = collection("19_NATURE_MOBILIER")
rng = random.Random(46)
z_sol = sol_bvh()


def lire(chemin):
    img = oiio.ImageInput.open(str(chemin))
    s = img.spec()
    a = np.asarray(img.read_image(oiio.UINT8)).reshape(s.height, s.width, s.nchannels)[:, :, :3]
    img.close()
    return a.astype(np.int16)


# Obstacles : bâtiments et chemins (vus de dessus).
obst_v, obst_f = [], []
for nom in ("03_BATIMENTS_OFFICIELS_3D", "14_CHEMINS_SECTEUR", "05_ROUTES_SWISSTLM3D"):
    for o in bpy.data.collections[nom].objects:
        if o.type != "MESH" or o.hide_render:
            continue
        base, mw = len(obst_v), o.matrix_world
        obst_v.extend(mw @ v.co for v in o.data.vertices)
        obst_f.extend([base + i for i in p.vertices] for p in o.data.polygons)
obstacles = BVHTree.FromPolygons(obst_v, obst_f)


def libre(x, y):
    return all(obstacles.ray_cast(Vector((x + dx, y + dy, 20000)), Vector((0, 0, -1)))[0] is None
               for dx, dy in ((0, 0), (1.8, 0), (-1.8, 0), (0, 1.8), (0, -1.8)))


# Deux modèles d'arbres réutilisés en instances.
def arbre(nom, feuillage, haut, large, pointu):
    n = 7
    v = [Vector((0.18 * math.cos(math.tau * i / n), 0.18 * math.sin(math.tau * i / n), z))
         for z in (-0.3, haut * 0.35) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    idx = [1] * n
    profils = ((0.25, 0.35), (0.40, 1.0), (0.62, 0.7), (0.82, 0.4), (1.0, 0.05)) if pointu else (
        (0.3, 0.35), (0.45, 0.95), (0.66, 1.0), (0.86, 0.7), (1.0, 0.1))
    base = len(v)
    for k, (h, r) in enumerate(profils):
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            j = 1 + 0.25 * rng.uniform(-1, 1)
            v.append(Vector((large * r * j * math.cos(a), large * r * j * math.sin(a), haut * h)))
    for k in range(len(profils) - 1):
        for i in range(n):
            a, b = base + k * n + i, base + k * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
            idx.append(0)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], f)
    me.materials.append(feuillage)
    me.materials.append(couleur("Tronc", (0.06, 0.04, 0.025)))
    me.polygons.foreach_set("material_index", np.array(idx, dtype=np.int32))
    me.update()
    return me


modeles = [
    arbre("Arbre_feuillu", couleur("Feuillage clair", (0.075, 0.13, 0.025), variation=0.45, echelle=1.5), 7.5, 2.7, False),
    arbre("Arbre_sapin", couleur("Feuillage sombre", (0.022, 0.06, 0.022), variation=0.4, echelle=1.5), 10, 2.3, True),
    arbre("Arbuste", couleur("Feuillage sec", (0.13, 0.12, 0.035), variation=0.4, echelle=2), 2.6, 1.3, False),
]
nb = [0, 0, 0]


def planter(x, y, k):
    z = z_sol(x, y)
    if z is None or not libre(x, y):
        return
    o = bpy.data.objects.new("arbre", modeles[k])
    e = rng.uniform(0.65, 1.25)
    o.matrix_world = Matrix.LocRotScale(Vector((x, y, z)), Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z"), (e, e, e))
    col.objects.link(o)
    nb[k] += 1


# Secteur : photo 10 cm. Végétation haute = sombre, texturée, pas bleue.
for nom, x0, y0 in (("2593-1119", -1000, -1000), ("2594-1119", 0, -1000),
                    ("2593-1120", -1000, 0), ("2594-1120", 0, 0)):
    a = lire(ROOT / "03_GEODATA" / "Secteur_fin" / "textures" / f"ortho_{nom}.jpg")
    pas = 55  # pixels, soit 5,5 m
    for ly in range(pas // 2, a.shape[0] - pas, pas):
        for lx in range(pas // 2, a.shape[1] - pas, pas):
            t = a[ly - 15:ly + 15:3, lx - 15:lx + 15:3].reshape(-1, 3)
            r, g, b = t.mean(axis=0)
            lum = (r + g + b) / 3
            rugueux = t.mean(axis=1).std()
            if lum < 105 and rugueux > 17 and g >= b and r > b - 4:
                x = x0 + lx / 10 + rng.uniform(-2, 2)
                y = y0 + 1000 - ly / 10 + rng.uniform(-2, 2)
                k = 0 if g - r > 2 else 2
                if g - b > 14 and lum < 75:
                    k = 1
                planter(x, y, k)

# Commune hors secteur : forêts, d'après la photo à 3,4 m (vert sombre).
base = ROOT / "03_GEODATA" / "Orthophotos_actuelles" / "Sion_commune_actuelle_3072"
a = lire(base.with_suffix(".png"))
px, _, _, py, ox, oy = [float(v) for v in base.with_suffix(".pgw").read_text().split()]
pas = max(1, round(14 / px))
for ly in range(pas, a.shape[0] - pas, pas):
    for lx in range(pas, a.shape[1] - pas, pas):
        x = ox + lx * px - 2594000 + rng.uniform(-5, 5)
        y = oy + ly * py - 1120000 + rng.uniform(-5, 5)
        if -1000 < x < 1000 and -1000 < y < 1000:
            continue
        r, g, b = a[ly - 1:ly + 2, lx - 1:lx + 2].reshape(-1, 3).mean(axis=0)
        if g < 100 and g > r + 4 and g >= b - 2 and b < 95:
            planter(x, y, 1)

# Rhône et plans d'eau : teinte turquoise/vert d'eau lisse, maille de 4 m.
eau = couleur("Eau du Rhone", (0.045, 0.16, 0.15), 0.08, 0.12, 0.05)
ev, ef = [], []
for ly in range(1, a.shape[0] - 1, max(1, round(4 / px))):
    for lx in range(1, a.shape[1] - 1, max(1, round(4 / px))):
        t = a[ly - 1:ly + 2, lx - 1:lx + 2].reshape(-1, 3)
        r, g, b = t.mean(axis=0)
        if not (g > r + 18 and b > r + 10 and 80 < g < 190 and t.mean(axis=1).std() < 7):
            continue
        x, y = ox + lx * px - 2594000, oy + ly * py - 1120000
        z = z_sol(x, y)
        if z is None:
            continue
        d = max(1, round(4 / px)) * px / 2 + 0.2
        i = len(ev)
        for cx, cy in ((x - d, y - d), (x + d, y - d), (x + d, y + d), (x - d, y + d)):
            zc = z_sol(cx, cy)
            ev.append(Vector((cx, cy, min(z, zc if zc is not None else z) + 0.25)))
        ef.append((i, i + 1, i + 2, i + 3))
if ef:
    maillage(col, "Eau", ev, ef, [eau], ombre=False)

# Lampadaires le long des ruelles de la vieille ville, un tous les 22 m environ.
metal = couleur("Lampadaire metal", (0.015, 0.015, 0.017), 0.4, 0.0)
verre = couleur("Lampadaire verre", (0.7, 0.55, 0.25), 0.3, 0.0)
lv, lf, li, poses = [], [], [], []
cube = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (0, 1)]
cf = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
pav = bpy.data.objects.get("CHEMINS_paves")
if pav:
    for v in pav.data.vertices:
        p = v.co
        if any((p.xy - q).length < 22 for q in poses):
            continue
        poses.append(p.xy.copy())
        for (w, z0, h, m) in ((0.14, 0, 3.4, 0), (0.45, 3.4, 0.55, 1)):
            i = len(lv)
            lv.extend(Vector((p.x + 0.9 + cx * w, p.y + cy * w, p.z + z0 + cz * h)) for cx, cy, cz in cube)
            lf.extend([i + j for j in f] for f in cf)
            li.extend([m] * 6)
if lf:
    maillage(col, "Lampadaires", lv, lf, [metal, verre], li)

enregistrer()
print("RAPPORT arbres feuillus/sapins/arbustes", nb, "cellules_eau", len(ef), "lampadaires", len(poses))
