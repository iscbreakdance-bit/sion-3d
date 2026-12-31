"""Collection 37_LAMPADAIRES : lampadaires de rue.
1) les 88 lampadaires OSM (mobilier.json, ODbL © OpenStreetMap contributors) à leur position ;
2) lampadaires AJOUTÉS « au jugé » le long des rues et routes du réseau fusionné (03_GEODATA/Routes_fusion/reseau_routes.geojson),
   tous les ~35 m, côté alterné, seulement là où un bâtiment est à moins de 40 m (zone bâtie), jamais sur autoroute/pont/tunnel,
   jamais à moins de 14 m d'un lampadaire déjà posé. Ce ne sont PAS des positions relevées : à remplacer par un relevé réel.
Mât 6 m + bras + tête. Relançable (collection refaite)."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

GEO = ICI.parent / "03_GEODATA"
NOM = "37_LAMPADAIRES"
PAS, COTE_MIN, DIST_BAT, DIST_LAMPE = 35.0, 1.0, 40.0, 14.0
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
sol = sol_bvh()


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


bv, bf = [], []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    b0, mw = len(bv), o.matrix_world
    bv.extend(mw @ v.co for v in o.data.vertices)
    bf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
bat = BVHTree.FromPolygons(bv, bf)
del bv, bf

M = [couleur("Lampadaire mât", (0.10, 0.11, 0.12), 0.5, 0.05),
     couleur("Lampadaire tête", (0.75, 0.72, 0.6), 0.4, 0.05),
     couleur("Globe blanc", (0.92, 0.92, 0.9), 0.3, 0.02)]
PLANTA = (-215.0, 150.0, 75.0)  # centre estimé (vue PT_pl3) et rayon de la place de la Planta
V, F, I = [], [], []
grille = {}  # cellules de DIST_LAMPE m
npos = 0


def boite(x, y, z, w, d, h, mat, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    b = len(V)
    for dz in (0, h):
        for dx, dy in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            V.append((x + dx * ca - dy * sa, y + dx * sa + dy * ca, z + dz))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        F.append([b + i for i in f])
        I.append(mat)


def lampadaire(x, y, z, ang):
    """Mât fin 5 m à tête plate ; candélabre à 3 globes dans la zone de la Planta."""
    if math.hypot(x - PLANTA[0], y - PLANTA[1]) < PLANTA[2]:
        candelabre(x, y, z)
        return
    b = len(V)
    # d'après photos Commons (Grand-Pont) : mât fin sombre ~5 m, tête plate ronde au sommet
    H = 5.0
    for k in range(8):
        a = 2 * math.pi * k / 8
        V.append((x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), z))
        V.append((x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), z + H))
    for k in range(8):
        k2 = (k + 1) % 8
        F.append([b + 2 * k, b + 2 * k2, b + 2 * k2 + 1, b + 2 * k + 1])
        I.append(0)
    boite(x, y, z + H, 0.55, 0.55, 0.12, 1, ang)
    boite(x, y, z + H + 0.12, 0.4, 0.4, 0.05, 0, ang)


def globe(x, y, z, r):
    b = len(V)
    for k in range(8):
        a = 2 * math.pi * k / 8
        V.append((x + r * math.cos(a), y + r * math.sin(a), z))
        V.append((x + r * math.cos(a), y + r * math.sin(a), z + 2 * r))
    for k in range(8):
        k2 = (k + 1) % 8
        F.append([b + 2 * k, b + 2 * k2, b + 2 * k2 + 1, b + 2 * k + 1])
        I.append(2)
    F.append([b + 2 * k + 1 for k in range(8)])
    I.append(2)


def candelabre(x, y, z):
    """Place de la Planta (photos Commons) : mât sombre ~4 m, 3 globes blancs (1 au sommet, 2 sur bras courts)."""
    b = len(V)
    for k in range(8):
        a = 2 * math.pi * k / 8
        V.append((x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), z))
        V.append((x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), z + 4.0))
    for k in range(8):
        k2 = (k + 1) % 8
        F.append([b + 2 * k, b + 2 * k2, b + 2 * k2 + 1, b + 2 * k + 1])
        I.append(0)
    globe(x, y, z + 4.0, 0.2)
    for dx, dy in ((0.55, 0.0), (-0.55, 0.0)):
        boite(x + dx / 2, y + dy / 2, z + 3.3, 0.55, 0.04, 0.04, 0, 0.0)
        globe(x + dx, y + dy, z + 3.35, 0.18)


def libre(x, y):
    """Sol connu, pas sous un bâtiment, assez loin d'un lampadaire déjà posé ; renvoie z ou None."""
    z = sol(x, y)
    if z is None:
        return None
    if bat.ray_cast(Vector((x, y, z + 0.3)), Vector((0, 0, 1)), 40)[0] is not None:
        return None
    cx, cy = int(x // DIST_LAMPE), int(y // DIST_LAMPE)
    for i in (cx - 1, cx, cx + 1):
        for j in (cy - 1, cy, cy + 1):
            for qx, qy in grille.get((i, j), ()):
                if math.hypot(qx - x, qy - y) < DIST_LAMPE:
                    return None
    return z


def poser(x, y, z, ang):
    global npos
    lampadaire(x, y, z, ang)
    grille.setdefault((int(x // DIST_LAMPE), int(y // DIST_LAMPE)), []).append((x, y))
    npos += 1


# 1) lampadaires OSM
n_osm = 0
for e in json.loads((GEO / "OSM_commune" / "mobilier.json").read_text())["elements"]:
    if e.get("tags", {}).get("highway") != "street_lamp" or "lat" not in e:
        continue
    x, y = local(e["lat"], e["lon"])
    z = sol(x, y)
    if z is None or bat.ray_cast(Vector((x, y, z + 0.3)), Vector((0, 0, 1)), 40)[0] is not None:
        continue
    poser(x, y, z, 0.0)
    n_osm += 1

# 2) lampadaires ajoutés le long des rues
n_ajout = 0
cote = 1.0
for f in json.loads((GEO / "Routes_fusion" / "reseau_routes.geojson").read_text())["features"]:
    p = f["properties"]
    if p["type"] not in ("rue", "route") or p.get("pont") or p.get("tunnel") or f["geometry"]["type"] != "LineString":
        continue
    pts = [(c[0] - 2594000, c[1] - 1120000) for c in f["geometry"]["coordinates"]]
    dec = 12.0  # premier lampadaire à 12 m du début
    reste = dec
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 0.5:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        t = reste
        while t < L:
            cx, cy = x0 + ux * t, y0 + uy * t
            off = p.get("largeur", 6.0) / 2 + COTE_MIN + 0.5
            px, py = cx - uy * off * cote, cy + ux * off * cote  # côté alterné
            cote = -cote
            z = libre(px, py)
            if z is not None and bat.find_nearest(Vector((px, py, z + 3)), DIST_BAT)[0] is not None:
                poser(px, py, z, math.atan2(cy - py, cx - px))
                n_ajout += 1
            t += PAS
        reste = t - L
# 3) candélabres AJOUTÉS « au jugé » sur la place de la Planta : grille de 22 m, hors bâtiments
n_planta = 0
gx = PLANTA[0] - PLANTA[2]
while gx < PLANTA[0] + PLANTA[2]:
    gy = PLANTA[1] - PLANTA[2]
    while gy < PLANTA[1] + PLANTA[2]:
        if math.hypot(gx - PLANTA[0], gy - PLANTA[1]) < PLANTA[2] - 8:
            z = libre(gx, gy)
            if z is not None and bat.find_nearest(Vector((gx, gy, z + 3)), 5.0)[0] is None:
                poser(gx, gy, z, 0.0)
                n_planta += 1
        gy += 22.0
    gx += 22.0
maillage(col, "Lampadaires", V, F, M, I)
print("RAPPORT candélabres Planta ajoutés", n_planta)
print("RAPPORT lampadaires OSM", n_osm, "ajoutés", n_ajout, "faces", len(F))
enregistrer()
print("RAPPORT enregistré")
