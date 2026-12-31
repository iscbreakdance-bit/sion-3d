"""Apports de la veille (07_SUIVI/veille/REFERENCES_VIDEOS.md) : fontaines, statues, terrasses,
saule, borne, porche voûté. Coordonnées tirées de la veille, formes approximatives. Relançable.
"""
from pathlib import Path
import math
import random
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, ilots, maillage, sol_bvh  # noqa: E402

NOM = "24_APPORTS_VEILLE"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection(NOM)

source = (Path(__file__).resolve().parent / "details_monuments.py").read_text()
exec(source[source.index('BAT = bpy.data.collections'):source.index('# ---------------------------------------------------------------- Cathédrale')])
for nom, rgb in (("granit", (0.24, 0.235, 0.22)), ("eau", (0.03, 0.14, 0.15)), ("bronze", (0.05, 0.07, 0.045)),
                 ("parasol blanc", (0.75, 0.72, 0.65)), ("parasol jaune", (0.80, 0.50, 0.04)),
                 ("parasol rose", (0.70, 0.16, 0.22)), ("parasol turquoise", (0.02, 0.35, 0.36)),
                 ("parasol bleu", (0.02, 0.08, 0.35)), ("saule", (0.17, 0.26, 0.04))):
    M[nom] = couleur("Veille " + nom, rgb, variation=0.1)
rng = random.Random(1217)
sol = sol_bvh()
X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))
BAS = Vector((0, 0, -1))


def local(lat, lon):
    """WGS84 vers LV95 (formules approchées swisstopo), puis repère de la scène."""
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


def au_sol(x, y):
    z = sol(x, y)
    return None if z is None else Vector((x, y, z))


def libre(x, y, rayon=1.5):
    """Point au sol le plus proche qui n'est pas sous un bâtiment."""
    for r in [0] + [i * 1.0 for i in range(1, 16)]:
        for k in range(max(1, int(r * 6))):
            a = 2 * math.pi * k / max(1, int(r * 6))
            px, py = x + r * math.cos(a), y + r * math.sin(a)
            essais = [(px, py)] + [(px + rayon * math.cos(b), py + rayon * math.sin(b))
                                  for b in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
            if all(MONDE.ray_cast(Vector((ex, ey, 900)), BAS)[0] is None for ex, ey in essais):
                p = au_sol(px, py)
                if p is not None:
                    return p
    raise AssertionError(f"pas de place libre près de {x},{y}")


def fontaine(p, cotes, rayon, degres=0, figure=True):
    for i in range(degres):
        revolution("granit", p + HAUT * (0.18 * i), [(rayon + 1.2 - 0.45 * i, 0), (rayon + 1.2 - 0.45 * i, 0.18),
                                                     (0.1, 0.19)], 8)
    b = p + HAUT * (0.18 * degres)
    revolution("granit", b, [(rayon, 0), (rayon * 1.08, 0.85), (rayon * 0.86, 0.86), (rayon * 0.8, 0.55)], cotes)
    revolution("eau", b + HAUT * 0.62, [(rayon * 0.82, 0), (0.05, 0.01)], cotes)
    revolution("granit", b + HAUT * 0.5, [(0.32, 0), (0.22, 2.2), (0.36, 2.3), (0.05, 2.45)], 10)
    if figure:
        revolution("bronze", b + HAUT * 2.9, [(0.2, 0), (0.32, 0.35), (0.14, 0.65), (0.2, 0.85), (0.03, 1.05)], 8)


def lampadaire_globes(p):
    boite(M["noir"], p + HAUT * 1.9, X, Y, 0.14, 3.8, 0.14)
    boite(M["noir"], p + HAUT * 3.75, X, Y, 1.1, 0.08, 0.08)
    for dx, h in ((-0.5, 3.8), (0, 4.05), (0.5, 3.8)):
        revolution("blanc", p + Vector((dx, 0, h)), [(0.02, 0), (0.22, 0.22), (0.02, 0.44)], 8)


def statue(p, matiere, degres, haut_socle):
    for i in range(degres):
        cote = 3.6 - 0.6 * i
        boite(M["pierre"], p + HAUT * (0.11 + 0.22 * i), X, Y, cote, 0.22, cote)
    b = p + HAUT * (0.22 * degres)
    boite(M["pierre"], b + HAUT * (haut_socle / 2), X, Y, 1.1, haut_socle, 1.1)
    boite(M["pierre"], b + HAUT * (haut_socle + 0.08), X, Y, 1.35, 0.16, 1.35)
    revolution(matiere, b + HAUT * (haut_socle + 0.16),
               [(0.42, 0), (0.34, 0.9), (0.45, 1.45), (0.14, 1.65), (0.2, 1.9), (0.02, 2.1)], 10)


def parasol(p, teinte):
    boite(M["gris"], p + HAUT * 1.15, X, Y, 0.06, 2.3, 0.06)
    cone(teinte, p + HAUT * 2.05, 1.35, 0.6, 8)
    revolution("bois", p + HAUT * 0.72, [(0.02, 0), (0.45, 0.01), (0.45, 0.06), (0.02, 0.07)], 10)
    boite(M["gris"], p + HAUT * 0.36, X, Y, 0.07, 0.72, 0.07)
    for k in range(3):
        a = 2 * math.pi * k / 3 + rng.random()
        c = p + Vector((math.cos(a), math.sin(a), 0)) * 0.8
        boite(M["noir"], c + HAUT * 0.45, X, Y, 0.42, 0.05, 0.42)
        boite(M["noir"], c + Vector((math.cos(a), math.sin(a), 0)) * 0.2 + HAUT * 0.68, X, Y, 0.1, 0.45, 0.1)


sites = {}
# Fontaines : place des Théâtres (vasque carrée sur degrés) et rue du Grand-Pont (vasque polygonale).
p = libre(*local(46.23392, 7.36195), 3.0)
fontaine(p, 4, 1.6, degres=2, figure=False)
sites["theatres"] = p
x, y = local(46.23377, 7.36063)
pav = [v.co for v in bpy.data.objects["CHEMINS_paves"].data.vertices]
a = min(pav, key=lambda v: (v.x - x) ** 2 + (v.y - y) ** 2)
p = au_sol(-25.0, 250.0)  # milieu de la rue, en amont de l'Hôtel de Ville
fontaine(p, 8, 1.7)
sites["lion"] = p

# Statues de la Planta.
for nom, geo, mat, degres, h in (("catherine", (46.23326, 7.35778), "pierre", 1, 1.8),
                                 ("soldat", (46.23413, 7.35846), "blanc", 3, 2.8)):
    p = libre(*local(*geo), 2.5)
    statue(p, mat, degres, h)
    for dx in (-3.2, 3.2):
        q = au_sol(p.x + dx, p.y)
        if q is not None:
            lampadaire_globes(q)
    sites[nom] = p

# Terrasses : devant les arcades du Grand-Pont, puis place des Tanneries.
for y in (197, 202, 208, 214, 219):
    p = au_sol(-16.2, y)
    if p is not None and MONDE.ray_cast(Vector((p.x, p.y, 900)), BAS)[0] is None:
        parasol(p, ("parasol blanc", "parasol jaune", "parasol rose")[y % 3])
x, y = local(46.23275, 7.36128)
for i, (dx, dy) in enumerate(((0, 0), (3.4, 1), (-3.2, 2), (1, -3.6), (-2.4, -2.8), (4.2, -2.4))):
    parasol(libre(x + dx, y + dy, 1.4), ("parasol turquoise", "parasol blanc", "parasol bleu")[i % 3])
sites["tanneries"] = au_sol(x, y) or libre(x, y)
# Saule pleureur : tronc, houppier et rameaux tombants.
p = libre(x - 7, y + 4, 3.0)
revolution("bois", p, [(0.38, 0), (0.24, 3.2), (0.12, 4.2)], 8)
# Houppier ajouré : rameaux fins qui partent d'une calotte et retombent, sans volume plein.
for k in range(420):
    ang, t = rng.random() * 2 * math.pi, rng.random() ** 0.5
    r = 2.3 * t
    haut = 3.7 + 1.9 * math.sqrt(1 - t * t) + rng.uniform(-0.25, 0.25)
    c = p + Vector((math.cos(ang) * r, math.sin(ang) * r, 0))
    tangente, radiale = Vector((-math.sin(ang), math.cos(ang), 0)), Vector((math.cos(ang), math.sin(ang), 0))
    longueur = rng.uniform(0.5, 1.0) + 1.8 * t
    boite(M["saule"], c + HAUT * (haut - longueur / 2), tangente, radiale, 0.09, longueur, 0.02)
    boite(M["saule"], c + HAUT * haut, tangente, radiale, 0.35, 0.12, 0.35)
for k in range(5):
    ang = k * 2 * math.pi / 5
    for i in range(1, 7):
        boite(M["bois"], p + Vector((math.cos(ang), math.sin(ang), 0)) * (i * 0.25) + HAUT * (3.9 + i * 0.22),
              X, Y, 0.14, 0.3, 0.14)

# Borne kilométrique en granit.
p = libre(*local(46.23392, 7.36054), 0.4)
boite(M["granit"], p + HAUT * 0.45, X, Y, 0.34, 0.9, 0.26)
revolution("granit", p + HAUT * 0.9, [(0.18, 0), (0.02, 0.16)], 8)

# Porche voûté en pierre brute en travers de la rue des Châteaux.
x, y = local(46.23465, 7.36251)
meilleur = None
for dx in range(-30, 31):
    for dy in range(-30, 31):
        p = au_sol(x + dx, y + dy)
        if p is None or MONDE.ray_cast(Vector((p.x, p.y, 900)), BAS)[0] is not None:
            continue
        for k in range(12):
            d = Vector((math.cos(math.pi * k / 12), math.sin(math.pi * k / 12), 0))
            h1 = MONDE.ray_cast(p + HAUT * 2.5, d, 7)
            h2 = MONDE.ray_cast(p + HAUT * 2.5, -d, 7)
            if h1[0] is None or h2[0] is None or not 2.8 < h1[3] + h2[3] < 7.5:
                continue
            # La ruelle doit être à peu près plate de part et d'autre du porche.
            t = Vector((-d.y, d.x, 0))
            if any((q := au_sol(*(p + t * e).xy)) is None or abs(q.z - p.z) > 1.0
                   or MONDE.ray_cast(p + HAUT * 2.0, t * (1 if e > 0 else -1), abs(e))[0] is not None
                   for e in (-6, -3, 3, 6)):
                continue
            score = math.hypot(dx, dy) + (h1[3] + h2[3])
            if meilleur is None or score < meilleur[0]:
                meilleur = (score, p + d * ((h1[3] - h2[3]) / 2), d, h1[3] + h2[3])
porche = None
if meilleur:
    _, c, u, large = meilleur
    n = Vector((-u.y, u.x, 0))
    ouverture, naissance, rayon_v = large / 2 - 0.35, 2.3, min(large / 2 - 0.35, 1.7)
    for i in range(12):
        s0 = -large / 2 + large * i / 12
        s1 = -large / 2 + large * (i + 1) / 12
        def intrados(s):
            if abs(s) >= ouverture:
                return 0.0
            return naissance + rayon_v * math.sqrt(1 - (s / ouverture) ** 2)
        for cote in (-0.6, 0.6):
            poly(M["granit"], [c + u * s + n * cote + HAUT * h for s, h in
                               ((s0, intrados(s0)), (s1, intrados(s1)), (s1, 5.2), (s0, 5.2))])
        poly(M["pierre"], [c + u * s + n * cote + HAUT * intrados(s) for s, cote in
                           ((s0, -0.6), (s1, -0.6), (s1, 0.6), (s0, 0.6))])
    boite(M["bardeau"], c + HAUT * 5.3, u, n, large + 0.3, 0.2, 1.6)
    porche = c
    sites["porche"] = c

for mat, (v, f) in sacs.items():
    maillage(col, "VEILLE_" + mat.name, v, f, [mat])
enregistrer()
for k, p in sites.items():
    print("SITE", k, round(p.x, 1), round(p.y, 1), round(p.z, 1))
if porche:
    print("AXE", round(n.x, 3), round(n.y, 3))
print("RAPPORT porche", porche is not None)
