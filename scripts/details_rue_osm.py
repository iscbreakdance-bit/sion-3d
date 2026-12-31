"""Collection 38_DETAILS_RUE : détails de rue du centre de Sion (±1,3 km autour de la vieille ville).
Données : 03_GEODATA/OSM_commune/details_rue.json (OpenStreetMap, ODbL, © OpenStreetMap contributors), positions ±5 m :
  - potelets/bornes (28), bornes d'incendie (14), défibrillateurs (10, boîtes vertes sur la façade la plus proche),
  - œuvres d'art (9, simple socle), vitrines de commerces/restaurants/cafés (≈ 350 : cadre + vitre sombre + enseigne colorée
    posés sur la façade la plus proche, couleur selon le type de commerce ; ce sont des volumes simples, pas de dessin réel).
AJOUTÉES AU JUGÉ (non relevées) : bouches d'égout, un disque sombre tous les ~40 m sur les rues/routes/ruelles du réseau fusionné
(03_GEODATA/Routes_fusion/reseau_routes.geojson), hors ponts/tunnels. Relançable (collection refaite)."""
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
NOM = "38_DETAILS_RUE"
R = 1300.0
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

NOMS = ["Égout fonte", "Potelet", "Potelet tête", "Borne incendie", "Défibrillateur", "Socle œuvre", "Vitrine cadre", "Vitrine verre",
        "Enseigne resto", "Enseigne mode", "Enseigne alimentation", "Enseigne santé", "Enseigne service", "Enseigne autre", "Store bleu", "Store rouge"]
RGB = [(0.12, 0.12, 0.13), (0.18, 0.19, 0.2), (0.7, 0.7, 0.68), (0.75, 0.1, 0.08), (0.1, 0.6, 0.3), (0.55, 0.5, 0.45), (0.14, 0.13, 0.12),
       (0.05, 0.09, 0.12), (0.55, 0.15, 0.1), (0.2, 0.28, 0.42), (0.7, 0.55, 0.2), (0.15, 0.5, 0.3), (0.35, 0.35, 0.4), (0.8, 0.76, 0.65), (0.08, 0.22, 0.55), (0.6, 0.12, 0.1)]
M = [couleur(n, c, 0.35 if n == "Vitrine verre" else 0.7, 0.05) for n, c in zip(NOMS, RGB)]
(EGOUT, POT, POTT, INC, DEFI, SOCLE, CADRE, VERRE, S_RESTO, S_MODE, S_ALIM, S_SANTE, S_SERV, S_AUTRE, STORE_B, STORE_R) = range(16)
V, F, I = [], [], []


def prisme(x, y, z, r, h, n, mat, haut=True):
    b = len(V)
    for k in range(n):
        a = 2 * math.pi * k / n
        V.append((x + r * math.cos(a), y + r * math.sin(a), z))
        V.append((x + r * math.cos(a), y + r * math.sin(a), z + h))
    for k in range(n):
        k2 = (k + 1) % n
        F.append([b + 2 * k, b + 2 * k2, b + 2 * k2 + 1, b + 2 * k + 1])
        I.append(mat)
    if haut:
        F.append([b + 2 * k + 1 for k in reversed(range(n))])
        I.append(mat)


def boite(x, y, z, w, d, h, mat, ang):
    """Boîte centrée en (x,y), largeur w le long de ang, épaisseur d, hauteur h."""
    ca, sa = math.cos(ang), math.sin(ang)
    b = len(V)
    for dz in (0, h):
        for dx, dy in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            V.append((x + dx * ca - dy * sa, y + dx * sa + dy * ca, z + dz))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        F.append([b + i for i in f])
        I.append(mat)


def store(fx, fy, nx, ny, z0, w, mat):
    """Store incliné (photos Grand-Pont : stores bleus) : bord haut collé à la façade, bord bas à 0,95 m en avant."""
    tx, ty = -ny, nx
    b = len(V)
    for (d, zz) in ((0.12, z0 + 0.1), (0.95, z0 - 0.4)):
        for sgn in (-1, 1):
            V.append((fx + nx * d + tx * w / 2 * sgn, fy + ny * d + ty * w / 2 * sgn, zz))
        for sgn in (-1, 1):
            V.append((fx + nx * d + tx * w / 2 * sgn, fy + ny * d + ty * w / 2 * sgn, zz - 0.25))
    # sommets : 0,1 haut-arrière ; 2,3 bas-arrière ; 4,5 haut-avant ; 6,7 bas-avant
    for f in ((0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5), (4, 5, 7, 6)):
        F.append([b + i for i in f])
        I.append(mat)


def sous_bat(x, y, z):
    return bat.ray_cast(Vector((x, y, z + 0.3)), Vector((0, 0, 1)), 40)[0] is not None


def facade(x, y, z, rayon=10.0):
    """Point et normale horizontale (tournée vers (x,y)) de la façade la plus proche, ou None."""
    loc, nor, _, d = bat.find_nearest(Vector((x, y, z + 1.5)), rayon)
    if loc is None:
        return None
    nx, ny = nor.x, nor.y
    L = math.hypot(nx, ny)
    if L < 0.7:  # surface presque horizontale (toit) : pas une façade
        return None
    nx, ny = nx / L, ny / L
    if (x - loc.x) * nx + (y - loc.y) * ny < 0:
        nx, ny = -nx, -ny
    return loc.x, loc.y, nx, ny


CAT = {}
for k in ("restaurant", "cafe", "bar", "pub", "fast_food", "ice_cream", "bakery", "confectionery", "butcher", "deli", "supermarket", "convenience", "kiosk"):
    CAT[k] = S_RESTO if k in ("restaurant", "cafe", "bar", "pub", "fast_food", "ice_cream") else S_ALIM
for k in ("clothes", "shoes", "jewelry", "sports", "bag", "boutique", "fashion", "optician"):
    CAT[k] = S_MODE
for k in ("pharmacy", "hairdresser", "beauty", "massage", "chemist", "doctors"):
    CAT[k] = S_SANTE
for k in ("bank", "estate_agent", "copyshop", "telecommunication", "computer", "travel_agency", "insurance"):
    CAT[k] = S_SERV

nb = {"potelets": 0, "incendie": 0, "defi": 0, "art": 0, "vitrines": 0, "egouts": 0, "sans_facade": 0}
vitrines = []
for e in json.loads((GEO / "OSM_commune" / "details_rue.json").read_text())["elements"]:
    if "lat" not in e:
        continue
    t = e.get("tags", {})
    x, y = local(e["lat"], e["lon"])
    z = sol(x, y)
    if z is None or sous_bat(x, y, z) and not (t.get("shop") or t.get("amenity")):
        continue
    if t.get("barrier") in ("bollard", "post"):
        prisme(x, y, z, 0.07, 0.9, 8, POT)
        prisme(x, y, z + 0.9, 0.075, 0.04, 8, POTT)
        nb["potelets"] += 1
    elif t.get("emergency") == "fire_hydrant":
        prisme(x, y, z, 0.1, 0.7, 8, INC)
        prisme(x, y, z + 0.7, 0.12, 0.08, 8, INC)
        nb["incendie"] += 1
    elif t.get("tourism") == "artwork":
        boite(x, y, z, 0.7, 0.7, 0.5, SOCLE, 0.0)
        prisme(x, y, z + 0.5, 0.18, 1.0, 8, SOCLE)
        nb["art"] += 1
    elif t.get("emergency") == "defibrillator":
        fa = facade(x, y, z, 6.0)
        if fa:
            fx, fy, nx, ny = fa
            boite(fx + nx * 0.08, fy + ny * 0.08, z + 1.4, 0.35, 0.12, 0.4, DEFI, math.atan2(nx, -ny))
            nb["defi"] += 1
    elif t.get("shop") or t.get("amenity") in CAT:
        cat = CAT.get(t.get("shop")) or CAT.get(t.get("amenity")) or S_AUTRE
        if t.get("shop") == "vacant":
            continue
        fa = facade(x, y, z, 10.0)
        if not fa:
            nb["sans_facade"] += 1
            continue
        fx, fy, nx, ny = fa
        if any(math.hypot(fx - a, fy - b) < 3.0 for a, b in vitrines):
            continue
        vitrines.append((fx, fy))
        zg = sol(fx, fy)
        zg = z if zg is None else zg
        ang = math.atan2(nx, -ny)  # direction le long de la façade
        # cadre sombre, vitre, enseigne
        boite(fx + nx * 0.05, fy + ny * 0.05, zg + 0.3, 2.5, 0.1, 2.2, CADRE, ang)
        boite(fx + nx * 0.11, fy + ny * 0.11, zg + 0.45, 2.2, 0.03, 1.9, VERRE, ang)
        boite(fx + nx * 0.12, fy + ny * 0.12, zg + 2.6, 2.5, 0.2, 0.45, cat, ang)
        if cat != S_SERV:
            store(fx, fy, nx, ny, zg + 2.5, 2.5, STORE_R if len(vitrines) % 4 == 0 else STORE_B)
        nb["vitrines"] += 1

# bouches d'égout au jugé sur les rues/routes/ruelles du centre
for f in json.loads((GEO / "Routes_fusion" / "reseau_routes.geojson").read_text())["features"]:
    p = f["properties"]
    if p["type"] not in ("rue", "route", "ruelle") or p.get("pont") or p.get("tunnel") or f["geometry"]["type"] != "LineString":
        continue
    pts = [(c[0] - 2594000, c[1] - 1120000) for c in f["geometry"]["coordinates"]]
    if not any(abs(x) < R and abs(y) < R for x, y in pts):
        continue
    reste = 15.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 0.5:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        t = reste
        while t < L:
            cx, cy = x0 + ux * t + uy * 0.9, y0 + uy * t - ux * 0.9
            if abs(cx) < R and abs(cy) < R:
                z = sol(cx, cy)
                if z is not None and not sous_bat(cx, cy, z):
                    prisme(cx, cy, z + 0.06, 0.32, 0.015, 10, EGOUT)
                    nb["egouts"] += 1
            t += 40.0
        reste = t - L

maillage(col, "Details_rue", V, F, M, I)
print("RAPPORT details_rue", nb, "faces", len(F))
enregistrer()
print("RAPPORT enregistré")
