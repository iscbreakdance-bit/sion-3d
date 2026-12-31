"""Collection 49_OUVRAGES : stade de Tourbillon et tour de contrôle de l'aéroport.
Terrain : contour OSM (leisure=pitch, ODbL © OpenStreetMap contributors). Tour : description de
01_REFERENCES/RECHERCHE_2026-12-23_monuments.md (photo « Control tower.jpg », LorenzMusso, CC BY-SA 4.0).
Hauteurs des mâts, buts aux cotes réglementaires, taille des vigies : SUPPOSÉES. Retire les arbres posés sur les
terrains et repeint le fût de la tour (les fenêtres génériques qui y sont posées restent). Relançable (à relancer après facades.py)."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import collection, couleur, enregistrer, maillage, sol_bvh  # noqa: E402

NOM = "49_OUVRAGES"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection(NOM)
sol = sol_bvh()
M = {n: couleur("Ouvrage " + n, c, r, 0.05) for n, c, r in (
    ("blanc", (0.85, 0.85, 0.83), 0.6), ("metal", (0.25, 0.27, 0.29), 0.4), ("beton", (0.55, 0.53, 0.50), 0.85),
    ("vitrage", (0.03, 0.06, 0.09), 0.08), ("toit", (0.12, 0.14, 0.17), 0.5))}
sacs = {n: ([], []) for n in M}


def face(mat, pts):
    v, f = sacs[mat]
    f.append(list(range(len(v), len(v) + len(pts))))
    v.extend(tuple(p) for p in pts)


def barre(mat, a, b, r, n=6, r2=None):
    """prisme à n côtés de a à b (mât, poteau, fût)."""
    a, b = Vector(a), Vector(b)
    axe = (b - a).normalized()
    u = axe.orthogonal().normalized()
    w = axe.cross(u)
    anneaux = [[p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * rr for k in range(n)]
               for p, rr in ((a, r), (b, r if r2 is None else r2))]
    for k in range(n):
        k2 = (k + 1) % n
        face(mat, [anneaux[0][k], anneaux[0][k2], anneaux[1][k2], anneaux[1][k]])
    face(mat, anneaux[1])
    face(mat, anneaux[0][::-1])


# ------------------------------------------------ terrains de football
TERRAINS = [[(1138.0, 272.6), (1097.6, 211.1), (1190.8, 150.2), (1231.3, 211.7)],
            [(1192.7, 350.7), (1157.6, 297.5), (1242.6, 241.9), (1277.5, 295.7)]]


def dedans(x, y, poly):
    oui = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            oui = not oui
    return oui


arbres = [o for c in ("19_NATURE_MOBILIER", "46_PLANTES") for o in bpy.data.collections[c].objects
          if 1090 < o.location.x < 1285 and 145 < o.location.y < 356 and any(dedans(o.location.x, o.location.y, t) for t in TERRAINS)]
n_arbres = len(arbres)
if arbres:
    bpy.data.batch_remove(arbres)

dg = bpy.context.evaluated_depsgraph_get()


def pelouse(x, y):
    """surface visible (la pelouse OSM est au-dessus du sol nu)."""
    z = sol(x, y)
    hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((x, y, z + 1.5)), Vector((0, 0, -1)), distance=3.0)
    return max(z, loc.z) if hit else z


for i, t in enumerate(TERRAINS):
    p = [Vector((x, y, 0)) for x, y in t]
    centre = sum(p, Vector()) / 4
    a, b = p[2] - p[1], p[0] - p[1]  # a : longueur, b : largeur
    u, v = a.normalized(), b.normalized()
    L, l = min(a.length - 4, 105.0), min(b.length - 4, 68.0)

    def pt(s, q, h=0.06):
        r = centre + u * s + v * q
        return Vector((r.x, r.y, pelouse(r.x, r.y) + h))

    def ligne(s0, q0, s1, q1, larg=0.14):
        d = Vector((s1 - s0, q1 - q0)).normalized() * larg / 2
        k = max(1, int(math.hypot(s1 - s0, q1 - q0) // 2))
        for j in range(k):
            sa, qa = s0 + (s1 - s0) * j / k, q0 + (q1 - q0) * j / k
            sb, qb = s0 + (s1 - s0) * (j + 1) / k, q0 + (q1 - q0) * (j + 1) / k
            face("blanc", [pt(sa - d.y, qa + d.x), pt(sa + d.y, qa - d.x), pt(sb + d.y, qb - d.x), pt(sb - d.y, qb + d.x)])

    for q in (-l / 2, l / 2):
        ligne(-L / 2, q, L / 2, q)
    for s in (-L / 2, 0.0, L / 2):
        ligne(s, -l / 2, s, l / 2)
    for k in range(48):  # rond central
        a0, a1 = 2 * math.pi * k / 48, 2 * math.pi * (k + 1) / 48
        ligne(9.15 * math.cos(a0), 9.15 * math.sin(a0), 9.15 * math.cos(a1), 9.15 * math.sin(a1))
    for c in (-1, 1):
        for prof, demi in ((16.5, 20.16), (5.5, 9.16)):  # surfaces de réparation et de but
            s0, s1 = c * L / 2, c * (L / 2 - prof)
            ligne(s0, -demi, s1, -demi)
            ligne(s0, demi, s1, demi)
            ligne(s1, -demi, s1, demi)
        for q in (-3.66, 3.66):
            barre("blanc", pt(c * L / 2, q, 0), pt(c * L / 2, q, 2.44), 0.06)
            barre("blanc", pt(c * L / 2, q, 2.44), pt(c * (L / 2 + 1.8), q, 0), 0.03, 4)
        barre("blanc", pt(c * L / 2, -3.66, 2.44), pt(c * L / 2, 3.66, 2.44), 0.06)
    if False and i == 0:  # mâts refaits aux vraies positions par stade_gare.py ; anciens : quatre mâts d'éclairage du stade (hauteur supposée 25 m)
        for cs in (-1, 1):
            for cq in (-1, 1):
                pied = pt(cs * (L / 2 + 9), cq * (l / 2 + 9), 0)
                haut = pied + Vector((0, 0, 25.0))
                barre("metal", pied, haut, 0.28, 8, 0.14)
                barre("metal", haut - u * 1.6, haut + u * 1.6, 0.09, 4)
                for j in range(5):
                    q = haut + u * (-1.4 + j * 0.7)
                    barre("blanc", q, q - v * cq * 0.35 - Vector((0, 0, 0.15)), 0.22, 8)

# ------------------------------------------------ tour de contrôle (OSM way 692313512)
T = (-1905.0, -1300.0)
bas = sol(*T)
sommet, otes = bas, 0
beton = M["beton"]
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    mw = o.matrix_world
    coins = [mw @ Vector(c) for c in o.bound_box]
    if not (min(c.x for c in coins) - 7 < T[0] < max(c.x for c in coins) + 7
            and min(c.y for c in coins) - 7 < T[1] < max(c.y for c in coins) + 7):
        continue
    for p in o.data.polygons:
        c = mw @ p.center
        if math.hypot(c.x - T[0], c.y - T[1]) < 7:
            sommet = max(sommet, max((mw @ o.data.vertices[k].co).z for k in p.vertices))
            if c.z > bas + 9 and abs(p.normal.z) < 0.5:  # fût : béton clair, sans les fenêtres dessinées par le shader
                if beton.name not in o.data.materials:
                    o.data.materials.append(beton)
                p.material_index = o.data.materials.find(beton.name)
                otes += 1


def anneau(z, r, n=12):
    return [Vector((T[0] + r * math.cos(2 * math.pi * k / n), T[1] + r * math.sin(2 * math.pi * k / n), z)) for k in range(n)]


def tronc(mat, z0, r0, z1, r1):
    a, b = anneau(z0, r0), anneau(z1, r1)
    for k in range(12):
        k2 = (k + 1) % 12
        face(mat, [a[k], a[k2], b[k2], b[k]])


def dalle(mat, z, r, ep):
    tronc(mat, z, r, z + ep, r)
    face(mat, anneau(z + ep, r))
    face(mat, anneau(z, r)[::-1])


def vigie(z, r_sol, r_haut, h):
    """dalle en porte-à-faux, balustrade, vitrage à facettes incliné vers l'extérieur, toit."""
    dalle("beton", z, r_sol + 0.9, 0.35)
    for p in anneau(z + 0.35, r_sol + 0.8, 24):
        barre("metal", p, p + Vector((0, 0, 1.0)), 0.03, 4)
    bord = anneau(z + 1.35, r_sol + 0.8, 24)
    for a, b in zip(bord, bord[1:] + bord[:1]):
        barre("metal", a, b, 0.035, 4)
    tronc("vitrage", z + 0.35, r_sol - 0.3, z + 0.35 + h, r_haut - 0.3)
    for a, b in zip(anneau(z + 0.35, r_sol - 0.28), anneau(z + 0.35 + h, r_haut - 0.28)):
        barre("metal", a, b, 0.07, 4)
    dalle("toit", z + 0.35 + h, r_haut + 0.2, 0.3)
    return z + 0.65 + h


z = vigie(sommet + 0.1, 5.2, 5.9, 2.6)
tronc("beton", z, 2.8, z + 1.2, 2.8)
z = vigie(z + 1.2, 3.8, 4.4, 2.4)
for dx in (-1.4, 1.4):
    barre("metal", (T[0] + dx, T[1], z), (T[0] + dx, T[1], z + 5.0), 0.07, 6, 0.03)

for n, (v, f) in sacs.items():
    if f:
        maillage(col, "Ouvrage_" + n, v, f, [M[n]], [0] * len(f))
print("RAPPORT arbres retirés des terrains", n_arbres, "| faces du fût en béton", otes,
      "| fût", round(sommet - bas, 1), "m")
enregistrer()
print("RAPPORT enregistré")
