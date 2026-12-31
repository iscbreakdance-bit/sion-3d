"""Place de la Planta : pavage brun-rouge à bandes de granit clair, et terrasse du Palais du Gouvernement (mur de
soutènement, garde-corps, escalier central) qui remplace à l'œil les bosses du terrain au pied de la façade.
D'après PHOTOS_FACADES/place_de_la_Planta/f051.jpg (RdA-CH, CC BY 2.0), utilisée comme référence. Façade reprise de
l'emprise OSM 223035838 ; largeur de terrasse, pas des bandes, escalier et contour de la place ESTIMÉS. Le terrain
officiel n'est pas modifié. Relançable (collection 57_PLANTA refaite). © swisstopo · © OpenStreetMap contributors."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

NOM = "57_PLANTA"
col = bpy.data.collections.get(NOM)
if not col:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
bpy.data.batch_remove(list(col.objects))
sol = sol_bvh()
Z = Vector((0, 0, 1))

M = {
    "pave": couleur("Planta pavé brique", (0.27, 0.15, 0.115), 0.93, 0.35, 9.0),  # sans les dalles du Grand-Pont
    "bande": couleur("Planta bande granit", (0.40, 0.37, 0.32), 0.85, 0.12, 2.0),
    "mur": couleur("Planta mur de terrasse", (0.34, 0.31, 0.26), 0.9, 0.2, 3.0),
    "dalle": couleur("Planta dalle de terrasse", (0.30, 0.28, 0.25), 0.9, 0.12, 2.0),
    "fer": couleur("Planta garde-corps", (0.03, 0.032, 0.035), 0.5, 0.05),
}
sacs = {k: ([], []) for k in M}


def poly(mat, pts):
    v, f = sacs[mat]
    b = len(v)
    v.extend(pts)
    f.append(list(range(b, len(v))))


# façade ouest du Palais : de A (sud) à B (nord), N vers la place
A, B = Vector((-185.7, 175.0, 0)), Vector((-196.0, 205.6, 0))
L = (B - A).length
U = (B - A) / L
N = Vector((-U.y, U.x, 0))
if N.x > 0:
    N = -N
LARGE = 8.5


def P(s, d, z):
    q = A + U * s + N * d
    return Vector((q.x, q.y, z))


def g(s, d):
    q = A + U * s + N * d
    return sol(q.x, q.y)


def bloc(mat, s0, s1, d0, d1, z0, z1):
    c = [P(s, d, z) for d in (d0, d1) for z in (z0, z1) for s in (s0, s1)]
    for f in ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4)):
        poly(mat, [c[i] for i in f])


n = math.ceil(L)
S = [L * i / n for i in range(n + 1)]
brut = [max(g(s, d) for d in (0.3, 1.5, 3.0, 4.5, 6.0, 7.5, 8.3)) + 0.06 for s in S]
T = [max(brut[max(i - 3, 0):i + 4]) for i in range(n + 1)]
T = [sum(T[max(i - 3, 0):i + 4]) / len(T[max(i - 3, 0):i + 4]) for i in range(n + 1)]
T = [max(a, b) for a, b in zip(T, brut)]

MIL, DEMI = L / 2, 2.5
for i in range(n):
    s0, s1, z0, z1 = S[i], S[i + 1], T[i], T[i + 1]
    poly("dalle", [P(s0, -0.3, z0), P(s0, LARGE, z0), P(s1, LARGE, z1), P(s1, -0.3, z1)])
    b0, b1 = g(s0, LARGE + 0.3) - 0.4, g(s1, LARGE + 0.3) - 0.4
    poly("mur", [P(s0, LARGE, b0), P(s1, LARGE, b1), P(s1, LARGE, z1), P(s0, LARGE, z0)])
    sm = (s0 + s1) / 2
    if abs(sm - MIL) > DEMI:  # chaperon et garde-corps, interrompus à l'escalier
        h = max(z0, z1)
        bloc("bande", s0, s1, LARGE - 0.18, LARGE + 0.16, h - 0.05, h + 0.16)
        for dz in (0.55, 1.05):
            bloc("fer", s0, s1, LARGE - 0.03, LARGE + 0.03, h + dz - 0.03, h + dz + 0.03)
        for k in range(6):
            s = s0 + (s1 - s0) * k / 6
            bloc("fer", s - 0.012, s + 0.012, LARGE - 0.012, LARGE + 0.012, h + 0.16, h + 1.05)
for s, z in ((S[0], T[0]), (S[-1], T[-1])):  # abouts
    poly("mur", [P(s, -0.3, min(g(s, 0.3), g(s, LARGE)) - 0.4), P(s, LARGE, g(s, LARGE + 0.3) - 0.4),
                 P(s, LARGE, z), P(s, -0.3, z)])
haut = T[n // 2]
bas = g(MIL, LARGE + 2.0)
marches = max(2, math.ceil((haut - bas) / 0.17))
hm = (haut - bas) / marches
for k in range(marches):
    bloc("bande", MIL - DEMI, MIL + DEMI, LARGE + 0.34 * k - 0.05, LARGE + 0.34 * (k + 1),
         bas - 0.5, haut - hm * k)

# pavage de la place : entre le parc (x < -222) et la terrasse ; contour ESTIMÉ
CONTOUR = [(-221, 140), (-193, 140), (A + N * LARGE).to_2d()[:], (B + N * LARGE).to_2d()[:], (-207, 214), (-221, 214)]


def dedans(x, y):
    d = False
    for (ax, ay), (bx, by) in zip(CONTOUR, CONTOUR[1:] + CONTOUR[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            d = not d
    return d


PAS_BANDE, LARGE_BANDE, MAILLE = 9.0, 0.65, 0.65
O = Vector((-221, 140, 0))
cases = 0
i0, i1 = -int(20 / MAILLE), int(95 / MAILLE)
for i in range(i0, i1):
    for j in range(i0, int(110 / MAILLE)):
        # repère de la place : parallèle à la façade (j) et perpendiculaire (i)
        coins = [O - N * (MAILLE * (i + a)) + U * (MAILLE * (j + b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        c = (coins[0] + coins[2]) / 2
        if not dedans(c.x, c.y):
            continue
        zs = [sol(q.x, q.y) for q in coins]
        if None in zs:
            continue
        bande = (MAILLE * i) % PAS_BANDE < LARGE_BANDE or (MAILLE * j) % PAS_BANDE < LARGE_BANDE
        poly("bande" if bande else "pave", [Vector((q.x, q.y, z + 0.05)) for q, z in zip(coins, zs)])
        cases += 1

for nom, (v, f) in sacs.items():
    if f:
        o = maillage(col, "PLANTA_" + nom, v, f, [M[nom]])
        if nom in ("pave", "bande"):  # normales vers le haut
            if o.data.polygons[0].normal.z < 0:
                o.data.flip_normals()
enregistrer()
print("RAPPORT planta terrasse %.1f m, hauteur %.2f→%.2f, marches %d, cases de pavage %d, faces %d" %
      (L, T[0], T[-1], marches, cases, sum(len(f) for _, f in sacs.values())))
