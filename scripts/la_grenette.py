"""À relancer après pavage_osm.py, facades_rues.py et facades_grand_pont.py.
Façade de La Grenette (Grand-Pont, 1869 : « MDCCCLXIX ») d'après la photo PHOTOS_FACADES/Grand_Pont/f006.jpg
(Wikimedia Commons, voir CREDITS.csv), utilisée comme référence. Posée sur le volume officiel swissBUILDINGS3D :
mur ouest mesuré (10,7 m, terrasse à 526,1). Les cotes sont tirées des proportions de la photo : ESTIMÉES.
Construite en coordonnées « pixel de la photo ». Relançable (collection 50_GRENETTE refaite)."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import couleur, enregistrer, ilots, maillage  # noqa: E402

NOM = "50_GRENETTE"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)

TERRASSE, DESSOUS = 526.1, 525.7
Y_GAUCHE, LARGEUR = 342.0, 10.7  # gauche de la photo = nord
U = Vector((-0.07, -1.0, 0)).normalized()   # le long du mur, de la gauche vers la droite de la photo
N = Vector((-1.0, 0.07, 0)).normalized()    # vers la rue (ouest)
Z = Vector((0, 0, 1))


def mur(y):
    return Vector((-25.8 + (y - 331.5) * 0.07, y, 0))


def haut(py):
    return TERRASSE + (870 - py) / 79.5 if py >= 385 else TERRASSE + 485 / 79.5 + (385 - py) / 90


def Y(px):
    return Y_GAUCHE - (px - 440) / 1020 * LARGEUR


def P(px, z, avant=0.0):
    return mur(Y(px)) + N * avant + Z * z


MATS = {
    "creme": couleur("Grenette enduit clair", (0.74, 0.72, 0.66), 0.85),
    "olive": couleur("Grenette vert olive", (0.27, 0.29, 0.17), 0.8),
    "granit": couleur("Grenette granit", (0.33, 0.33, 0.32), 0.8),
    "sombre": couleur("Grenette corniche", (0.08, 0.085, 0.09), 0.7),
    "vitre": couleur("Grenette vitre", (0.06, 0.09, 0.12), 0.08, 0.5),
    "blanc": couleur("Grenette menuiserie", (0.82, 0.82, 0.8), 0.5),
    "dalle": couleur("Grenette dalles", (0.20, 0.20, 0.19), 0.85, 0.2, 2.0),
    "beige": couleur("Grenette mur beige", (0.62, 0.47, 0.31), 0.85, 0.07),
    "bois": couleur("Grenette enseigne bois", (0.20, 0.09, 0.04), 0.7),
    "or": couleur("Grenette doré", (0.65, 0.45, 0.09), 0.35, 0.3),
}
IDX = list(MATS)
V, F, I = [], [], []


def poly(mat, pts):
    b = len(V)
    V.extend(pts)
    F.append(list(range(b, len(V))))
    I.append(IDX.index(mat))


def bloc(mat, px0, px1, z0, z1, avant, prof):
    """Parallélépipède : de px0 à px1, de z0 à z1, face avant à `avant` mètres devant le mur."""
    c = [P(px, z, a) for a in (avant - prof, avant) for z in (z0, z1) for px in (px0, px1)]
    for f in ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4)):
        poly(mat, [c[i] for i in f])


def arche(mat, px0, px1, z_naissance, z_clef, ep, avant, prof, n=14):
    """Bandeau en arc surbaissé (demi-ellipse), face avant et intrados."""
    cx, rx, rz = (px0 + px1) / 2, (px1 - px0) / 2, z_clef - z_naissance
    for i in range(n):
        a0, a1 = math.pi * (1 - i / n), math.pi * (1 - (i + 1) / n)
        q = [(cx + rx * math.cos(a), z_naissance + rz * math.sin(a)) for a in (a0, a1)]
        (x0, h0), (x1, h1) = q
        poly(mat, [P(x0, h0, avant), P(x1, h1, avant), P(x1, h1 + ep, avant), P(x0, h0 + ep, avant)])
        poly(mat, [P(x0, h0, avant - prof), P(x1, h1, avant - prof), P(x1, h1, avant), P(x0, h0, avant)])


def demi_disque(mat, px0, px1, z0, z1, avant, n=14):
    cx, rx = (px0 + px1) / 2, (px1 - px0) / 2
    poly(mat, [P(cx + rx * math.cos(math.pi * (1 - i / n)), z0 + (z1 - z0) * math.sin(math.pi * i / n), avant)
               for i in range(n + 1)])


# ---------------- loggia vitrée (étage) ----------------
bloc("creme", 440, 1460, TERRASSE, haut(385), 0.06, 0.05)
for px, gros in zip((475, 635, 790, 945, 1105, 1260, 1420), (1, 0, 1, 0, 1, 0, 1)):
    d = 22 if gros else 15
    bloc("granit", px - d, px + d, TERRASSE, haut(565), 0.26 if gros else 0.2, 0.2)
    bloc("granit", px - d - 10, px + d + 10, haut(575), haut(548), 0.32, 0.26)
    bloc("granit", px - d - 6, px + d + 6, TERRASSE, haut(848), 0.3, 0.24)
for px0, px1 in ((510, 622), (650, 762), (820, 933), (962, 1075), (1135, 1250), (1273, 1397)):
    z0, z1 = haut(800), haut(598)
    bloc("vitre", px0, px1, z0, z1, 0.09, 0.02)
    larg = px1 - px0
    for k in range(7):  # montants : deux vantaux de trois carreaux
        x, e = px0 + larg * k / 6, 5 if k in (0, 3, 6) else 2
        bloc("blanc", x - e, x + e, z0, z1, 0.13, 0.04)
    for py, e in ((598, 0.05), (648, 0.02), (700, 0.07), (752, 0.02), (800, 0.05)):
        bloc("blanc", px0, px1, haut(py) - e / 2, haut(py) + e / 2, 0.135, 0.04)
    demi_disque("olive", px0 - 6, px1 + 6, haut(590), haut(536), 0.12)
    for a, b, h in ((0.12, 0.46, 548), (0.54, 0.88, 548), (0.32, 0.68, 562)):  # rinceaux simplifiés
        arche("creme", px0 + larg * a, px0 + larg * b, haut(580), haut(h), 0.035, 0.135, 0.01, 10)
    bloc("granit", px0 - 6, px1 + 6, haut(598), haut(590), 0.16, 0.08)
for px0, px1 in ((475, 790), (790, 1105), (1105, 1420)):  # trois grands arcs
    arche("olive", px0 + 12, px1 - 12, haut(548), haut(500), 0.2, 0.24, 0.2, 20)
    arche("granit", px0 + 8, px1 - 8, haut(548) + 0.2, haut(500) + 0.2, 0.06, 0.28, 0.1, 20)
bloc("granit", 452, 1448, haut(818), haut(802), 0.3, 0.26)
for px0, px1 in ((500, 615), (660, 775), (815, 930), (968, 1085), (1125, 1240), (1282, 1395)):
    bloc("blanc", px0, px1, haut(862), haut(826), 0.1, 0.03)

# ---------------- corniche et fronton ----------------
for px0, px1 in ((430, 785), (1110, 1470)):
    bloc("sombre", px0, px1, haut(405), haut(385), 0.45, 0.45)
    bloc("granit", px0 + 10, px1 - 10, haut(418), haut(405), 0.28, 0.24)
    bloc("granit", px0 + 10, px1 - 10, haut(465), haut(455), 0.14, 0.1)
for px in (498, 645, 1250, 1400):
    bloc("granit", px - 9, px + 9, haut(455), haut(418), 0.3, 0.24)
contour = ((808, 465), (808, 305), (945, 250), (1090, 305), (1090, 465))
poly("creme", [P(px, haut(py), 0.1) for px, py in contour])
poly("olive", [P(px, haut(py), 0.08) for px, py in
               ((795, 465), (795, 298), (945, 236), (1103, 298), (1103, 465))])
for (ax, ay), (bx, by) in (((795, 298), (945, 236)), ((945, 236), (1103, 298))):  # rampants
    poly("sombre", [P(ax, haut(ay), 0.3), P(bx, haut(by), 0.3), P(bx, haut(by - 16), 0.3), P(ax, haut(ay - 16), 0.3)])
    poly("sombre", [P(ax, haut(ay - 16), 0.3), P(bx, haut(by - 16), 0.3), P(bx, haut(by - 16), -0.2), P(ax, haut(ay - 16), -0.2)])
for px in (797, 1097):  # pilastres d'angle à pinacle
    bloc("granit", px - 17, px + 17, haut(470), haut(270), 0.3, 0.34)
    for py in (440, 380, 310):
        bloc("granit", px - 22, px + 22, haut(py + 8), haut(py - 8), 0.34, 0.4)
    bloc("granit", px - 12, px + 12, haut(270), haut(248), 0.28, 0.3)
for px in (887, 1006):  # deux meurtrières
    bloc("granit", px - 17, px + 17, haut(420), haut(346), 0.15, 0.05)
    bloc("sombre", px - 7, px + 7, haut(412), haut(358), 0.17, 0.02)

# ---------------- clocheton ----------------
bloc("granit", 908, 990, haut(300), haut(235), 0.34, 0.6)
bloc("or", 928, 966, haut(286), haut(252), 0.37, 0.02)
bloc("granit", 900, 998, haut(316), haut(300), 0.38, 0.66)
bloc("creme", 915, 978, haut(235), haut(160), 0.28, 0.6)
bloc("sombre", 934, 958, haut(222), haut(170), 0.3, 0.02)
bloc("granit", 903, 992, haut(162), haut(142), 0.36, 0.76)
bloc("sombre", 912, 982, haut(142), haut(128), 0.3, 0.64)
bloc("sombre", 944, 950, haut(128), haut(60), 0.01, 0.05)
bloc("or", 920, 972, haut(82), haut(72), 0.0, 0.03)

# ---------------- rez : arcade sur piliers carrés de granit (photos f005, f015) ----------------
# Longueur : celle de la terrasse swissBUILDINGS3D (y 320,4 à 352,7). Sol : pavage mesuré le long du bord + une marche.
# Écart des piliers d'après la photo ; second rang, escalier et vitrine : ESTIMÉS.
def zsol(y):
    return 519.66 + (y - 322.0) * 0.0247


def boite(mat, x0, x1, y0, y1, z0, z1):
    c = [Vector((x, y, z)) for x in (x0, x1) for z in (z0, z1) for y in (y0, y1)]
    for f in ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4)):
        poly(mat, [c[i] for i in f])


def tronc(c, bas, haut_, z0, z1):
    """Pilier carré : demi-côté `bas` en z0, `haut_` en z1."""
    q = [[c + U * (i * r) + N * (j * r) + Z * z for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
         for r, z in ((bas, z0), (haut_, z1))]
    for k in range(4):
        poly("granit", [q[0][k], q[0][(k + 1) % 4], q[1][(k + 1) % 4], q[1][k]])
    poly("granit", q[1])


colonnes = (-540, -207, 125, 445, 775, 1120, 1460, 1795, 2128, 2460)
CHAPITEAU = DESSOUS - 1.15
for rang, avant in ((0, 0.02), (1, -3.0)):
    for px in colonnes:
        if rang and px == 2460:
            continue  # trop près du mur
        c, zs = P(px, 0, avant), zsol(Y(px))
        tronc(c, 0.31, 0.29, zs - 0.4, zs + 0.95)
        tronc(c, 0.23, 0.2, zs + 0.95, CHAPITEAU)
        for r, z0, z1 in ((0.26, 0, 0.1), (0.3, 0.1, 0.3), (0.35, 0.3, 0.42)):
            tronc(c, r, r, CHAPITEAU - 0.1 + z0, CHAPITEAU - 0.1 + z1)
        if rang:
            tronc(c, 0.25, 0.25, CHAPITEAU + 0.3, DESSOUS + 0.2)
for px0, px1 in zip(colonnes, colonnes[1:]):
    z0, zc = CHAPITEAU + 0.22, DESSOUS - 0.2
    arche("olive", px0 + 30, px1 - 30, z0, zc, 0.14, 0.22, 0.45)
    cx, rx = (px0 + px1) / 2, (px1 - px0) / 2 - 30
    pts = [(cx + rx * math.cos(math.pi * (1 - i / 14)), z0 + (zc - z0) * math.sin(math.pi * i / 14) + 0.14)
           for i in range(15)]
    for (x0, h0), (x1, h1) in zip([(px0, z0)] + pts, pts + [(px1, z0)]):  # écoinçons
        poly("creme", [P(x0, h0, 0.2), P(x1, h1, 0.2), P(x1, DESSOUS, 0.2), P(x0, DESSOUS, 0.2)])
    bloc("granit", cx - 10, cx + 10, DESSOUS - 0.3, DESSOUS, 0.42, 0.22)
bloc("sombre", -565, 2485, DESSOUS, TERRASSE, 0.48, 0.5)

# sol dallé : du bord (0,45 m devant les piliers) jusqu'aux murs mesurés du volume officiel
PALIER = -17.95  # au-delà, le passage du fond garde le niveau du terrain


def bord(y):
    return -25.8 + (y - 331.5) * 0.07 - 0.45


def fond(y):
    if y < 330.4:
        return -22.96 + (y - 321.13) * 0.249 + 0.05
    if y < 335.0:
        return PALIER
    return -15.75 if y < 342.0 else -20.7


ys = sorted({320.4, 330.39, 330.41, 334.99, 335.0, 341.99, 342.0, 352.7} | {float(k) for k in range(321, 353)})
for ya, yb in zip(ys, ys[1:]):
    za, zb, xa, xb = zsol(ya), zsol(yb), bord(ya), bord(yb)
    poly("dalle", [Vector((xa, ya, za)), Vector((fond(ya + 1e-4), ya, za)), Vector((fond(yb - 1e-4), yb, zb)), Vector((xb, yb, zb))])
    poly("granit", [Vector((xa, ya, za)), Vector((xb, yb, zb)), Vector((xb, yb, zb - 0.6)), Vector((xa, ya, za - 0.6))])
Z_HAUT = 522.55  # niveau du passage du fond
boite("beige", PALIER, PALIER + 0.12, 330.0, 335.1, 519.0, Z_HAUT)
boite("beige", PALIER, -15.7, 334.95, 335.1, 519.0, Z_HAUT + 0.9)
Y0, Y1, n_m = 331.8, 333.2, 15
haut_m = (Z_HAUT - zsol(332.5)) / n_m
for k in range(n_m):
    x1 = PALIER - 0.28 * (n_m - 1 - k)
    boite("granit", x1 - 0.28, PALIER, Y0, Y1, zsol(332.5) + haut_m * k, zsol(332.5) + haut_m * (k + 1))
for y in (Y0, Y1):  # rampes
    a, b_ = Vector((PALIER - 0.28 * n_m, y, zsol(332.5) + 0.95)), Vector((PALIER, y, Z_HAUT + 0.95))
    for dz in (0.0, -0.45):
        poly("sombre", [a + Z * dz, b_ + Z * dz, b_ + Z * (dz + 0.05), a + Z * (dz + 0.05)])
    for k in range(6):
        q = a.lerp(b_, k / 5)
        boite("sombre", q.x - 0.02, q.x + 0.02, y - 0.02, y + 0.02, q.z - 0.95, q.z)
# devanture du fond : deux vitrines et une porte à cadre blanc, enseigne en bois (f005)
for y0, y1, bas in ((338.8, 340.9, 0.6), (336.5, 338.3, 0.6), (335.5, 336.4, 0.05)):
    z0, z1 = zsol(y0) + bas, zsol(y0) + 2.6
    boite("blanc", -16.35, -16.0, y0, y1, z0, z1)
    boite("vitre", -16.38, -16.34, y0 + 0.08, y1 - 0.08, z0 + 0.08, z1 - 0.08)
boite("bois", -16.35, -16.0, 335.8, 340.4, zsol(338) + 2.95, zsol(338) + 3.35)

# ---------------- balustrade de la terrasse, de part et d'autre de la loggia ----------------
for px0, px1 in ((-540, 440), (1470, 2460)):
    bloc("granit", px0, px1, TERRASSE + 0.82, TERRASSE + 0.92, 0.42, 0.12)
    bloc("granit", px0, px1, TERRASSE, TERRASSE + 0.1, 0.42, 0.12)
    for k in range(int((px1 - px0) / 24) + 1):
        x = px0 + k * 24
        bloc("granit", x - 3, x + 3, TERRASSE + 0.1, TERRASSE + 0.82, 0.39, 0.05)
    for x in (px0, px1):
        bloc("granit", x - 18, x + 18, TERRASSE, TERRASSE + 0.98, 0.45, 0.2)

o = maillage(col, "Grenette_facade", V, F, list(MATS.values()), I)

# inscription
txt = bpy.data.curves.new("Grenette_date", "FONT")
txt.body, txt.align_x, txt.size = "MDCCCLXIX", "CENTER", 0.27
t = bpy.data.objects.new("Grenette_date", txt)
t.data.materials.append(MATS["or"])
col.objects.link(t)
x_axe, z_axe = U.copy(), Z.copy()
t.matrix_world = Matrix.Translation(P(948, haut(486), 0.16)) @ Matrix((x_axe, z_axe, x_axe.cross(z_axe))).transposed().to_4x4()

# ---------------- fenêtres génériques retirées et flancs repeints ----------------
def dans(c):
    return -26.8 < c.x < -24.3 and 331.2 < c.y < 342.1 and TERRASSE - 0.1 < c.z < 533.0


otes = {}
for c in bpy.data.collections:
    if not c.name.startswith(("18_", "22_", "23_", "26_", "38_")):
        continue
    for ob in c.objects:
        if ob.type != "MESH" or not ob.data.polygons:
            continue
        M = ob.matrix_world
        bb = [M @ Vector(k) for k in ob.bound_box]
        if (min(v.x for v in bb) > -24.3 or max(v.x for v in bb) < -26.8 or min(v.y for v in bb) > 342.1
                or max(v.y for v in bb) < 331.2):
            continue
        groupes = {}
        for p, g in zip(ob.data.polygons, ilots(ob.data)):
            groupes.setdefault(g, []).append(p)
        oter = [p.index for faces in groupes.values()
                if all(dans(M @ p.center) for p in faces) for p in faces]
        if oter:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in oter], context="FACES")
            bm.to_mesh(ob.data)
            bm.free()
            otes[ob.name] = len(oter)

peints = 0
for ob in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    M = ob.matrix_world
    bb = [M @ Vector(k) for k in ob.bound_box]
    if ob.hide_render or min(v.x for v in bb) > -25 or max(v.x for v in bb) < -25 or min(v.y for v in bb) > 337 or max(v.y for v in bb) < 337:
        continue
    choix = [p for p in ob.data.polygons
             if -26.3 < (M @ p.center).x < -20.0 and 330.8 < (M @ p.center).y < 342.6
             and TERRASSE < (M @ p.center).z < 533.0 and abs(p.normal.z) < 0.15]
    if choix:
        if MATS["creme"].name not in [m.name for m in ob.data.materials if m]:
            ob.data.materials.append(MATS["creme"])
        k = [m.name if m else "" for m in ob.data.materials].index(MATS["creme"].name)
        for p in choix:
            p.material_index = k
        peints += len(choix)

# ---------------- sous l'arcade : terrain ramené sous les dalles, objets posés sur l'ancien talus retirés ----------------
def sous(x, y, marge=0.0):
    return 320.4 - marge <= y <= 352.7 + marge and bord(y) <= x <= fond(y) + (0.0 if 330.4 <= y < 335.0 else marge)


baisses = 0
for ob in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects:
    M = ob.matrix_world; inv = M.inverted()
    bb = [M @ Vector(k) for k in ob.bound_box]
    if min(v.x for v in bb) > -15 or max(v.x for v in bb) < -28 or min(v.y for v in bb) > 353 or max(v.y for v in bb) < 320:
        continue
    for v in ob.data.vertices:
        w = M @ v.co
        if sous(w.x, w.y, 1.3) and w.z > zsol(w.y) - 0.2:
            w.z = zsol(w.y) - 0.2; v.co = inv @ w; baisses += 1
    ob.data.update()
retires = {}
for c in bpy.data.collections:
    if not c.name.startswith(("14_", "22_", "34_", "35_", "36_", "38_", "41_", "43_")):
        continue
    for ob in c.objects:
        if ob.type != "MESH" or not ob.data.polygons:
            continue
        M = ob.matrix_world
        bb = [M @ Vector(k) for k in ob.bound_box]
        if min(v.x for v in bb) > -15 or max(v.x for v in bb) < -28 or min(v.y for v in bb) > 353 or max(v.y for v in bb) < 320:
            continue
        escalier = ob.name == "CHEMINS_escaliers"
        lim = -16.9 if escalier else None
        oter = []
        for p in ob.data.polygons:
            q = M @ p.center
            if q.z > 525.9:
                continue
            if c.name[:3] in ("22_", "38_"):  # devantures : seulement celles du renfoncement central
                ok = 330.4 < q.y < 341.95 and bord(q.y) < q.x < -15.6
            else:
                ok = sous(q.x, q.y) or (escalier and 330.4 < q.y < 335 and -26.5 < q.x < lim)
            if ok:
                oter.append(p.index)
        if oter:
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in oter], context="FACES_ONLY" if ob.name == "CHEMINS_paves" else "FACES")
            bm.to_mesh(ob.data); bm.free(); retires[ob.name] = len(oter)
print("RAPPORT arcades : sommets de terrain abaissés", baisses, "faces retirées", retires)

# murs du renfoncement et voisin nord : beige (f005) au lieu du rose tiré au hasard ; volets du voisin : taupe
beiges = 0
for ob in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    M = ob.matrix_world; noms = [m.name if m else "" for m in ob.data.materials]
    if ob.hide_render or "Mur rue rose" not in noms:
        continue
    choix = []
    for p in ob.data.polygons:
        if noms[p.material_index] == "Mur rue rose":
            q = M @ p.center
            if -21.6 < q.x < -13.0 and 329.2 < q.y < 352.8:
                choix.append(p)
    if choix:
        if MATS["beige"].name not in noms:
            ob.data.materials.append(MATS["beige"]); noms.append(MATS["beige"].name)
        for p in choix:
            p.material_index = noms.index(MATS["beige"].name)
        beiges += len(choix)
fe = bpy.data.objects["Facades_fenetres_secteur"]
noms = [m.name for m in fe.data.materials]
taupe = couleur("Volet taupe Grand-Pont", (0.24, 0.17, 0.13), variation=0.04)
if taupe.name not in noms:
    fe.data.materials.append(taupe); noms.append(taupe.name)
nv = 0
for p in fe.data.polygons:
    if noms[p.material_index].startswith("Volet rue"):
        q = fe.matrix_world @ p.center
        if -21.6 < q.x < -20.2 and 341.9 < q.y < 352.8:
            p.material_index = noms.index(taupe.name); nv += 1
print("RAPPORT beiges", beiges, "volets taupe", nv)

enregistrer()
print("RAPPORT Grenette faces", len(F), "retirées", otes, "repeintes", peints)
