"""Détails d'après photos (Wikimedia Commons, consultées, non copiées) : cathédrale, Tour des Sorciers,
Saint-Théodule, Hôtel de Ville. Posés sur les volumes officiels swissBUILDINGS3D.
"""
from pathlib import Path
import math
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, ilots, maillage, sol_bvh  # noqa: E402

# Relançable : les détails précédents sont refaits.
if "21_DETAILS_MONUMENTS" in bpy.data.collections:
    col = bpy.data.collections["21_DETAILS_MONUMENTS"]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection("21_DETAILS_MONUMENTS")
BAT = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
HAUT = Vector((0, 0, 1))

M = {
    "pierre": couleur("Detail pierre taille", (0.42, 0.36, 0.27), variation=0.25, echelle=1.2),
    "gris": couleur("Detail pierre grise", (0.17, 0.165, 0.16), variation=0.12),
    "noir": couleur("Detail ouverture", (0.008, 0.008, 0.01), 0.5, 0.0),
    "vitrail": couleur("Detail vitrail", (0.015, 0.025, 0.05), 0.2, 0.4, 2.5),
    "rouge": couleur("Detail cadran rouge", (0.36, 0.045, 0.02), 0.6, 0.0),
    "bleu": couleur("Detail cadran bleu", (0.015, 0.035, 0.16), 0.5, 0.0),
    "or": couleur("Detail dore", (0.62, 0.40, 0.07), 0.3, 0.05),
    "bois": couleur("Detail bois porte", (0.12, 0.05, 0.018), variation=0.2, echelle=3),
    "cuivre": couleur("Detail dome", (0.23, 0.16, 0.06), 0.35, 0.25),
    "blanc": couleur("Detail enduit blanc", (0.76, 0.75, 0.71), variation=0.04),
    "crepi": couleur("Detail crepi sorciers", (0.50, 0.47, 0.42), variation=0.2, echelle=0.7),
    "bardeau": couleur("Detail bardeaux", (0.085, 0.078, 0.072), variation=0.35, echelle=2.5),
}
sacs = {}  # matériau -> (sommets, faces)


def poly(mat, pts):
    v, f = sacs.setdefault(mat, ([], []))
    f.append(tuple(range(len(v), len(v) + len(pts))))
    v.extend(pts)


def boite(mat, centre, u, n, larg, haut, prof):
    """Bloc posé sur un mur : largeur selon u, saillie selon n."""
    c = [centre + u * (a * larg / 2) + n * (b * prof) + HAUT * (h * haut / 2)
         for a in (-1, 1) for b in (0, 1) for h in (-1, 1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        poly(mat, [c[i] for i in f])


def arc(centre, u, n, larg, haut, pointu=False, decal=0.06):
    """Contour d'une baie en plein cintre ou en ogive, base en bas."""
    r, bas = larg / 2, -haut / 2
    naissance = haut / 2 - (r * (1.5 if pointu else 1.0))
    pts = [(-r, bas), (r, bas)]
    for i in range(9):
        a = math.pi * i / 8
        x, y = r * math.cos(a), math.sin(a) * r
        if pointu:
            y = r * 1.5 * (1 - abs(x / r) ** 1.6)
        pts.append((x, naissance + y))
    return [centre + n * decal + u * x + HAUT * y for x, y in pts]


def baie(centre, u, n, larg, haut, fond="noir", pointu=False, cadre="pierre"):
    poly(M[cadre], arc(centre, u, n, larg + 0.35, haut + 0.35, pointu, 0.05))
    poly(M[fond], arc(centre, u, n, larg, haut, pointu, 0.09))


def disque(mat, centre, u, n, r, decal, seg=28):
    poly(M[mat], [centre + n * decal + u * (r * math.cos(a)) + HAUT * (r * math.sin(a))
                  for a in (math.tau * i / seg for i in range(seg))])


def horloge(centre, u, n, r, fond="rouge"):
    disque("pierre", centre, u, n, r * 1.18, 0.10)
    disque(fond, centre, u, n, r, 0.13)
    disque("or", centre, u, n, r * 0.62, 0.15)
    disque(fond, centre, u, n, r * 0.52, 0.17)
    for i in range(12):
        a = math.tau * i / 12
        boite(M["or"], centre + n * 0.18 + u * (r * 0.81 * math.cos(a)) + HAUT * (r * 0.81 * math.sin(a)),
              u, n, r * 0.09, r * 0.2, 0.02)
    for a, long, ep in ((math.radians(60), 0.75, 0.07), (math.radians(160), 0.5, 0.1)):
        d = u * math.cos(a) + HAUT * math.sin(a)
        t = u * -math.sin(a) + HAUT * math.cos(a)
        p = centre + n * 0.22
        poly(M["or"], [p - t * ep * r, p + d * long * r, p + t * ep * r])
    disque("or", centre, u, n, r * 0.09, 0.24, 10)


def cone(mat, centre, rayon, haut, seg=8, phase=0.0):
    base = [centre + Vector((rayon * math.cos(phase + math.tau * i / seg),
                             rayon * math.sin(phase + math.tau * i / seg), 0)) for i in range(seg)]
    pointe = centre + HAUT * haut
    for i in range(seg):
        poly(M[mat], [base[i], base[(i + 1) % seg], pointe])


def revolution(mat, centre, profil, seg=12):
    """Dôme : liste (rayon, hauteur)."""
    for (r0, h0), (r1, h1) in zip(profil, profil[1:]):
        for i in range(seg):
            a, b = math.tau * i / seg, math.tau * (i + 1) / seg
            poly(M[mat], [centre + Vector((r * math.cos(t), r * math.sin(t), h))
                          for r, t, h in ((r0, a, h0), (r0, b, h0), (r1, b, h1), (r1, a, h1))])


def faces_pres(x, y, r, z0=0):
    for o in BAT.objects:
        if o.hide_render:
            continue
        for p in o.data.polygons:
            if math.dist((p.center.x, p.center.y), (x, y)) < r and p.center.z > z0:
                yield o, p


def murs(x, y, r, z0):
    """Murs verticaux regroupés par plan : (surface, n, u, d, s_min, s_max, z_min, z_max)."""
    plans = {}
    for o, p in faces_pres(x, y, r, z0):
        if abs(p.normal.z) > 0.15:
            continue
        n = Vector((p.normal.x, p.normal.y, 0)).normalized()
        pts = [o.data.vertices[i].co.copy() for i in p.vertices]
        cle = (round(math.degrees(math.atan2(n.y, n.x)) / 6), round(n.dot(pts[0]) / 0.6))
        plans.setdefault(cle, [0, n, []])
        plans[cle][0] += p.area
        plans[cle][2].extend(pts)
    sortie = []
    for aire, n, pts in plans.values():
        u = Vector((-n.y, n.x, 0))
        us, zs = [q.dot(u) for q in pts], [q.z for q in pts]
        sortie.append((aire, n, u, sum(q.dot(n) for q in pts) / len(pts), min(us), max(us), min(zs), max(zs)))
    return sorted(sortie, key=lambda m: -m[0])


def arbre_obstacle():
    v, f = [], []
    for o in BAT.objects:
        if o.hide_render:
            continue
        base = len(v)
        v.extend(x.co for x in o.data.vertices)
        f.extend([base + i for i in p.vertices] for p in o.data.polygons)
    return BVHTree.FromPolygons(v, f)


MONDE = arbre_obstacle()


def degage(point, n, dist=6.0):
    return MONDE.ray_cast(point + n * 0.3, n, dist)[0] is None


def retirer_fenetres(centre, rayon):
    """Retire les fenêtres génériques avant d'en poser de plus fidèles."""
    o = bpy.data.objects["Facades_fenetres_secteur"]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    otes = [f for f in bm.faces if math.dist(f.calc_center_median().xy, centre) < rayon]
    bmesh.ops.delete(bm, geom=otes, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def repeindre(objet_faces, mat_mur, mat_toit=None):
    for o, p in objet_faces:
        m = mat_toit if (mat_toit and p.normal.z > 0.3) else (mat_mur if abs(p.normal.z) <= 0.3 else None)
        if m is None:
            continue
        if m.name not in o.data.materials:
            o.data.materials.append(m)
        p.material_index = o.data.materials.find(m.name)


# ---------------------------------------------------------------- Cathédrale : clocher roman
coins = [Vector(c) for c in ((-150.6, 279.5), (-145.9, 270.1), (-136.5, 274.7), (-141.2, 284.1))]
axe = sum(coins, Vector((0, 0))) / 4
TOP = 547.5
for a, b in zip(coins, coins[1:] + coins[:1]):
    milieu2 = (a + b) / 2
    n = Vector((*(milieu2 - axe), 0)).normalized()
    u = Vector((-n.y, n.x, 0))
    large = (b - a).length
    mur = Vector((milieu2.x, milieu2.y, 0))
    for z, nb, h in ((527.5, 2, 2.6), (533.5, 3, 2.9), (540.0, 3, 3.2)):
        pas = 1.55
        for i in range(nb):
            baie(mur + u * ((i - (nb - 1) / 2) * pas) + HAUT * z, u, n, 1.0, h)
        boite(M["gris"], mur + HAUT * (z - h / 2 - 0.35), u, n, large * 0.96, 0.3, 0.22)
    horloge(mur + HAUT * 544.6, u, n, 1.75)
    boite(M["pierre"], mur + HAUT * (TOP - 0.15), u, n, large + 0.5, 0.45, 0.4)
    for k in range(5):
        boite(M["pierre"], mur + u * ((k - 2) * large / 4.6) + HAUT * (TOP + 0.55), u, n, large / 9, 1.0, 0.35)
    for coin in (a,):
        c3 = Vector((coin.x + (axe.x - coin.x) * 0.22, coin.y + (axe.y - coin.y) * 0.22, TOP))
        cone("pierre", c3, 0.9, 5.0, 8)
croix = Vector((-143.4, 277.4, 565.1))
boite(M["or"], croix + HAUT * 1.0, Vector((1, 0, 0)), Vector((0, 1, 0)), 0.14, 2.2, 0.14)
boite(M["or"], croix + HAUT * 1.4, Vector((1, 0, 0)), Vector((0, 1, 0)), 1.0, 0.14, 0.14)

# Nef et chœur : hautes fenêtres gothiques et contreforts sur les murs dégagés.
for aire, n, u, d, s0, s1, z0, z1 in murs(-122, 292, 36, 505):
    large, haut = s1 - s0, z1 - z0
    milieu = n * d + u * ((s0 + s1) / 2)
    if large < 5 or haut < 8 or math.dist(milieu.xy, axe) < 9 or math.dist(milieu.xy, (-92, 268)) < 17:  # pas la Maison du Chapitre
        continue
    k = max(1, int(large / 5.5))
    for i in range(k):
        c = n * d + u * (s0 + large * (i + 0.5) / k) + HAUT * (z0 + haut * 0.56)
        if degage(c, n, 3):
            baie(c, u, n, 1.5, min(haut * 0.5, 7.0), "vitrail", True)
    for i in range(k + 1):
        c = n * d + u * (s0 + 0.5 + (large - 1.0) * i / k) + HAUT * (z0 + haut * 0.4)
        if degage(c, n, 2):
            boite(M["pierre"], c, u, n, 0.8, haut * 0.8, 0.9)
    porte = milieu + HAUT * (max(z0, 515.5) + 2.2)
    if large > 9 and n.x < -0.5 and degage(porte, n, 4):
        baie(porte, u, n, 2.6, 4.4, "bois", True)

# ---------------------------------------------------------------- Tour des Sorciers
repeindre(list(faces_pres(-248, 387, 12)), M["crepi"], M["bardeau"])
retirer_fenetres((-248, 387), 12)
for aire, n, u, d, s0, s1, z0, z1 in murs(-248, 387, 12, 512):
    if s1 - s0 < 1.6 or z1 - z0 < 6:
        continue
    for k, z in enumerate((521.0, 525.5, 530.0, 534.0)):
        if z > z1 - 1.2:
            continue
        c = n * d + u * ((s0 + s1) / 2 + (0.8 if k % 2 else -0.6)) + HAUT * z
        if degage(c, n, 2):
            boite(M["gris"], c, u, n, 0.95, 1.25, 0.07)
            boite(M["noir"], c + n * 0.08, u, n, 0.6, 0.9, 0.02)
for x, y, z in ((-250.0, 388.1, 547.1), (-246.2, 381.2, 539.8)):
    pointe = Vector((x, y, z))
    boite(M["noir"], pointe + HAUT * 1.0, Vector((1, 0, 0)), Vector((0, 1, 0)), 0.1, 2.0, 0.1)
    revolution("noir", pointe + HAUT * 2.0, [(0.02, 0), (0.22, 0.2), (0.02, 0.4)], 8)
boite(M["crepi"], Vector((-247.0, 386.0, 541.0)), Vector((1, 0, 0)), Vector((0, 1, 0)), 1.0, 3.6, 0.9)

# ---------------------------------------------------------------- Saint-Théodule : façade à tourelle
tourelle = Vector((-143.2, 237.7))
facades = [m for m in murs(-153, 230, 22, 505)
           if m[5] - m[4] > 6 and m[7] - m[6] > 9 and m[1].dot(Vector((-0.7, -0.7, 0))) > 0.3]
for m in facades:
    print("THEODULE", round(m[5] - m[4], 1), [round(x, 2) for x in m[1].xy],
          [round(x) for x in (m[1] * m[3] + m[2] * m[5]).xy])
ouest = [m for m in facades if m[1].x < -0.8 and m[5] - m[4] > 7]
facade = min(ouest, key=lambda m: (m[1] * m[3] + m[2] * ((m[4] + m[5]) / 2) - Vector((-168, 227, 0))).xy.length)
print("THEODULE choisi", round(facade[5] - facade[4], 1),
      [round(x) for x in (facade[1] * facade[3] + facade[2] * ((facade[4] + facade[5]) / 2)).xy])
aire, n, u, d, s0, s1, z0, z1 = facade
milieu = n * d + u * ((s0 + s1) / 2)
sol = max(z0, sol_bvh()((milieu + n * 2).x, (milieu + n * 2).y))
large = s1 - s0
retirer_fenetres(milieu.xy, large / 2 + 1)
repeindre([(o, p) for o, p in faces_pres(milieu.x, milieu.y, large / 2 + 1, 505)
           if p.normal.dot(n) > 0.95 and abs(n.dot(p.center) - d) < 0.8], M["blanc"])
porte = milieu + HAUT * (sol + 3.2)
poly(M["gris"], arc(porte, u, n, 4.6, 6.4, True, 0.03))
baie(porte - HAUT * 0.5, u, n, 2.6, 5.0, "bois", True, "pierre")
rosace = milieu + HAUT * (sol + 10.6)
disque("gris", rosace, u, n, 1.8, 0.05)
disque("vitrail", rosace, u, n, 1.45, 0.08)
for i in range(8):
    a = math.tau * i / 8
    disque("pierre", rosace + u * (0.75 * math.cos(a)) + HAUT * (0.75 * math.sin(a)), u, n, 0.17, 0.11, 8)
disque("pierre", rosace, u, n, 0.3, 0.12, 10)
for s in (-large / 2 + 0.5, -large / 6, large / 6, large / 2 - 0.5):
    if abs(s) > 2.5:
        boite(M["pierre"], milieu + u * s + HAUT * (sol + 4.5), u, n, 0.9, 9.0, 1.0)

# ---------------------------------------------------------------- Hôtel de Ville
AX, AY = -16.4, 261.9
cible = None
for o in BAT.objects:
    if o.hide_render:
        continue
    groupes = {}
    for p, g in zip(o.data.polygons, ilots(o.data)):
        groupes.setdefault(g, []).append(p)
    for faces in groupes.values():
        if any(math.dist(p.center.xy, (AX, AY)) < 4 and p.center.z > 533 for p in faces):
            cible = [(o, p) for p in faces]
            break
    if cible:
        break
assert cible, "Hôtel de Ville introuvable"
repeindre(cible, M["blanc"])
pts = [o.data.vertices[i].co for o, p in cible for i in p.vertices]
cx = sum(p.x for p in pts) / len(pts)
cy = sum(p.y for p in pts) / len(pts)
rayon = max(math.dist((p.x, p.y), (cx, cy)) for p in pts)
pav = bpy.data.objects["CHEMINS_paves"].data.vertices
rue = min((v.co for v in pav), key=lambda v: math.dist((v.x, v.y), (AX, AY)))
vers_rue = Vector((rue.x - AX, rue.y - AY, 0)).normalized()
candidats = [m for m in murs(cx, cy, rayon + 1, 505)
             if m[5] - m[4] > 4 and m[7] - m[6] > 6 and m[1].dot(vers_rue) > 0.2]
for m in candidats[:8]:
    print("FACADE", round(m[5] - m[4], 1), round(m[7] - m[6], 1), round(m[1].dot(vers_rue), 2),
          [round(x) for x in (m[1] * m[3] + m[2] * ((m[4] + m[5]) / 2))])
assert candidats, "Façade sur rue de l'Hôtel de Ville introuvable"
facades = sorted(candidats, key=lambda m: -m[0] * m[1].dot(vers_rue) *
                 (1.0 if degage(m[1] * m[3] + m[2] * ((m[4] + m[5]) / 2) + HAUT * (m[7] - 3), m[1], 3) else 0.3))
print("RUE", [round(x) for x in rue], "centre", round(cx), round(cy), "rayon", round(rayon))
grandes = [m for m in murs(-12, 262, 16, 505) if m[1].dot(vers_rue) > 0.9 and m[5] - m[4] > 8]
facade_hdv = max(grandes, key=lambda m: m[0]) if grandes else facades[0]
aire, n, u, d, s0, s1, z0, z1 = facade_hdv
repeindre([(o, p) for o, p in faces_pres(-12, 262, 16, 505)
           if abs(p.normal.z) < 0.15 and p.normal.dot(n) > 0.9 and abs(n.dot(p.center) - d) < 1.0], M["blanc"])
milieu = n * d + u * ((s0 + s1) / 2)
large = s1 - s0
sol = max(z0, rue.z)
retirer_fenetres(milieu.xy, large / 2 + 0.5)
colonnes = max(3, int(large / 2.9))
for etage in range(4):
    z = sol + 2.2 + etage * 3.1
    if z + 1.2 > z1:
        break
    for i in range(colonnes):
        s = -large / 2 + large * (i + 0.5) / colonnes
        if etage == 0 and abs(s) < 1.6:
            continue
        c = milieu + u * s + HAUT * z
        boite(M["gris"], c, u, n, 1.45, 2.05, 0.09)
        boite(M["noir"], c + n * 0.1, u, n, 1.0, 1.6, 0.02)
        boite(M["gris"], c + HAUT * 1.2, u, n, 1.75, 0.22, 0.25)
        boite(M["bois"], c + n * 0.13, u, n, 0.09, 1.6, 0.02)
for cote in (-large / 2 + 0.35, large / 2 - 0.35):
    z = sol + 0.3
    k = 0
    while z < min(z1, sol + 13.0) - 0.3:
        boite(M["gris"], milieu + u * cote + HAUT * z, u, n, 0.95 if k % 2 else 0.65, 0.5, 0.1)
        z += 0.55
        k += 1
porte = milieu + HAUT * (sol + 1.9)
boite(M["gris"], porte + HAUT * 0.1, u, n, 2.9, 4.0, 0.18)
baie(porte + n * 0.15, u, n, 1.9, 3.4, "bois", False, "gris")
poly(M["gris"], [porte + n * 0.25 + u * s + HAUT * h for s, h in ((-1.8, 2.2), (1.8, 2.2), (0, 3.3))])
# Tourelle : horloge astronomique côté rue et dôme doré à lanternon.
haut_tour = max((v for o, p in cible for v in (o.data.vertices[i].co for i in p.vertices)
                 if math.dist((v.x, v.y), (AX, AY)) < 6), key=lambda v: v.z).z
murs_tour = [m for m in murs(AX, AY, 5, z1 - 1) if m[1].dot(n) > 0.6]
if murs_tour:
    _, tn, tu, td, ts0, ts1, tz0, tz1 = murs_tour[0]
    horloge(tn * td + tu * ((ts0 + ts1) / 2) + HAUT * ((tz0 + tz1) / 2), tu, tn,
            min(1.5, (ts1 - ts0) * 0.36), "bleu")
sommet = Vector((AX, AY, haut_tour - 0.2))
revolution("cuivre", sommet, [(2.3, 0), (2.55, 0.7), (2.1, 1.6), (1.1, 2.3), (0.75, 2.6)])
revolution("blanc", sommet, [(0.75, 2.6), (0.75, 4.0)], 8)
revolution("cuivre", sommet, [(1.0, 4.0), (0.85, 4.5), (0.25, 5.2), (0.05, 6.6)])
revolution("or", sommet + HAUT * 6.6, [(0.02, 0), (0.3, 0.3), (0.02, 0.6)], 8)

for mat, (v, f) in sacs.items():
    maillage(col, mat.name.replace("Detail ", "Monuments_"), v, f, [mat])
enregistrer()
print("RAPPORT faces", sum(len(f) for _, f in sacs.values()), "hdv_facade", round(large, 1), [round(x) for x in milieu.xy])
