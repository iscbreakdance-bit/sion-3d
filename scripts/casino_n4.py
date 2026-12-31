"""Casino, Grand-Pont 4 : façade rose à arcades de granit, deux étages de fenêtres cintrées, deux balcons en fonte,
drapeaux, fronton à emblème doré (la terrasse à parasols existait déjà). D'après PHOTOS_FACADES/Grand_Pont/f012.jpg (János Korom Dr.,
CC BY-SA 2.0), utilisée comme référence. Plan du mur mesuré sur le volume swissBUILDINGS3D ; 9 travées et toutes les
autres cotes sont ESTIMÉES. Remplace casino.py, qui construisait par erreur une seconde Grenette : ses faces
déplacées sont d'abord remises en place et 53_CASINO est écartée dans 90_REMPLACES. Relançable."""
import math
import re
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

NOM = "56_CASINO_N4"
Z = Vector((0, 0, 1))


def coll(nom, masquee=False):
    c = bpy.data.collections.get(nom)
    if not c:
        c = bpy.data.collections.new(nom)
        bpy.context.scene.collection.children.link(c)
        c.hide_render = c.hide_viewport = masquee
    return c


remp = coll("90_REMPLACES", masquee=True)


def rendre(prefixe):
    """Remet dans leur objet d'origine les faces gardées dans 90_REMPLACES sous ce préfixe."""
    rendues = 0
    for copie in [o for o in remp.objects if o.name.startswith(prefixe)]:
        souche = re.sub(r"\.\d{3}$", "", copie.name[len(prefixe):])
        cibles = [o for o in bpy.data.objects if o.type == "MESH" and o.name[:40] == souche
                  and o.users_collection and o.users_collection[0] != remp]
        if len(cibles) != 1:
            print("RAPPORT origine introuvable", copie.name, len(cibles))
            continue
        o = cibles[0]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.from_mesh(copie.data)
        rendues += len(copie.data.polygons)
        bm.to_mesh(o.data)
        bm.free()
        bpy.data.objects.remove(copie)
    return rendues


print("RAPPORT faces rendues (doublon)", rendre("CASINO_ancien_"), "(relance)", rendre("N4_ancien_"))

doublon = bpy.data.collections.get("53_CASINO")
if doublon:
    for o in list(doublon.objects):
        o.name = "DOUBLON_" + o.name
        remp.objects.link(o)
        doublon.objects.unlink(o)

col = coll(NOM)
bpy.data.batch_remove(list(col.objects))
sol = sol_bvh()

pts, normales, aire = [], Vector(), 0.0
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    mw = o.matrix_world
    for p in o.data.polygons:
        c = mw @ p.center
        n = (mw.to_3x3() @ p.normal).normalized()
        if abs(n.z) < 0.15 and n.x < -0.9 and -15 < c.x < -10 and 193 < c.y < 221:
            pts.extend(mw @ o.data.vertices[i].co for i in p.vertices)
            normales += n * p.area
            aire += p.area
assert aire > 200, f"mur du n° 4 introuvable ({aire:.0f} m2)"
N = Vector((normales.x, normales.y, 0)).normalized()
U = Vector((N.y, -N.x, 0))
if U.y < 0:
    U = -U
D = sum(q.dot(N) for q in pts) / len(pts)
s0, s1 = min(q.dot(U) for q in pts), max(q.dot(U) for q in pts)
L = s1 - s0
EGOUT = max(q.z for q in pts)


def P(s, z, a=0.0):
    return N * (D + a) + U * (s0 + s) + Z * z


def sol_a(s, a):
    q = P(s, 0, a)
    return sol(q.x, q.y)


# anciens éléments plaqués sur ce mur → 90_REMPLACES ; le mobilier de rue reste
deplacees = 0
for nom, loin in (("18_FACADES", 1.2), ("22_RUES_VIEILLE_VILLE", 1.2), ("23_MAJORIE_PLANTA_CASINO", 6.0),
                  ("24_APPORTS_VEILLE", 1.2), ("28_BALCONS_DRAPEAUX", 2.0), ("38_DETAILS_RUE", 1.2),
                  ("54_MENUISERIES", 1.2)):
    source = bpy.data.collections.get(nom)
    for o in list(source.objects if source else []):
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        dedans = []
        for p in o.data.polygons:
            c = mw @ p.center
            s, a = c.dot(U) - s0, c.dot(N) - D
            dedans.append(-0.3 < s < L + 0.3 and -0.6 < a < loin and 512 < c.z < 535)
        if not any(dedans):
            continue
        copie = o.copy()
        copie.data = o.data.copy()
        copie.name = "N4_ancien_" + o.name[:40]
        remp.objects.link(copie)
        for objet, garder in ((copie, True), (o, False)):
            bm = bmesh.new()
            bm.from_mesh(objet.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[f for f, d in zip(bm.faces, dedans) if d != garder], context="FACES")
            bm.to_mesh(objet.data)
            bm.free()
        deplacees += sum(dedans)

M = {
    "rose": couleur("Casino rose saumon", (0.76, 0.40, 0.25), 0.85, 0.05),
    "granit": couleur("Grenette granit", (0.33, 0.33, 0.32), 0.8),
    "sombre": couleur("Grenette corniche", (0.08, 0.085, 0.09), 0.7),
    "vitre": couleur("Grenette vitre", (0.06, 0.09, 0.12), 0.08, 0.5),
    "bois": couleur("Casino boiserie", (0.17, 0.07, 0.03), 0.7),
    "fonte": couleur("Casino fonte claire", (0.62, 0.62, 0.60), 0.5, 0.05),
    "or": couleur("Grenette doré", (0.65, 0.45, 0.09), 0.35, 0.3),
    "f_rouge": couleur("Drapeau rouge", (0.55, 0.005, 0.005), 0.9, 0.0),
    "f_blanc": couleur("Drapeau blanc", (0.80, 0.80, 0.78), 0.9, 0.0),
}
sacs = {k: ([], []) for k in M}


def poly(mat, points):
    v, f = sacs[mat]
    b = len(v)
    v.extend(points)
    f.append(list(range(b, len(v))))


FACES_BOITE = ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4))


def bloc(mat, sa, sb, z0, z1, a0, a1):
    c = [P(s, z, a) for a in (a0, a1) for z in (z0, z1) for s in (sa, sb)]
    for f in FACES_BOITE:
        poly(mat, [c[i] for i in f])


def courbe(sa, sb, zn, fleche, n=14):
    cx, rx = (sa + sb) / 2, (sb - sa) / 2
    return [(cx - rx * math.cos(math.pi * i / n), zn + fleche * math.sin(math.pi * i / n)) for i in range(n + 1)]


def archivolte(mat, sa, sb, zn, ep, a0, a1):
    r = (sb - sa) / 2
    dedans, dehors = courbe(sa, sb, zn, r), courbe(sa - ep, sb + ep, zn, r + ep)
    for p, q, t, u in zip(dedans, dedans[1:], dehors[1:], dehors):
        poly(mat, [P(p[0], p[1], a1), P(q[0], q[1], a1), P(t[0], t[1], a1), P(u[0], u[1], a1)])
        poly(mat, [P(p[0], p[1], a0), P(q[0], q[1], a0), P(q[0], q[1], a1), P(p[0], p[1], a1)])
        poly(mat, [P(u[0], u[1], a0), P(t[0], t[1], a0), P(t[0], t[1], a1), P(u[0], u[1], a1)])


def baie(sa, sb, z0, zn, a, cadre=0.22):
    """Ouverture en plein cintre : vitrage, menuiserie, jambages et archivolte de granit."""
    r, cx = (sb - sa) / 2, (sa + sb) / 2
    poly("vitre", [P(sa, z0, a)] + [P(s, z, a) for s, z in courbe(sa, sb, zn, r)] + [P(sb, z0, a)])
    archivolte("granit", sa, sb, zn, cadre, a - 0.02, a + 0.14)
    for s in (sa - cadre, sb):
        bloc("granit", s, s + cadre, z0, zn, a - 0.02, a + 0.14)
    bloc("bois", cx - 0.035, cx + 0.035, z0, zn + r, a, a + 0.05)
    for z in (z0, z0 + (zn - z0) * 0.55, zn):
        bloc("bois", sa, sb, z - 0.035, z + 0.035, a, a + 0.05)
    for s in (sa, sb - 0.07):
        bloc("bois", s, s + 0.07, z0, zn, a, a + 0.05)
    for k in (1, 2, 3, 5, 6, 7):  # rayons de l'imposte
        if k % 2:
            t = math.pi * k / 8
            p0, p1 = (cx, zn), (cx - r * math.cos(t), zn + r * math.sin(t))
            poly("bois", [P(p0[0] - 0.025, p0[1], a + 0.04), P(p0[0] + 0.025, p0[1], a + 0.04),
                          P(p1[0] + 0.025, p1[1], a + 0.04), P(p1[0] - 0.025, p1[1], a + 0.04)])


def disque(s, z, r, a=0.08):
    for mat, k, prof in (("granit", 1.0, a), ("rose", 0.55, a + 0.02)):
        poly(mat, [P(s + r * k * math.cos(t * math.pi / 8), z + r * k * math.sin(t * math.pi / 8), prof) for t in range(16)])


NB = 9
PAS = L / NB
CENTRE = NB // 2
SEUIL = max(sol_a(s, 0.5) for s in (0, L / 2, L)) + 0.05
BAS = min(sol_a(s, 0.5) for s in (0, L / 2, L)) - 0.4
H = EGOUT - SEUIL
ETAGE1, ETAGE2 = SEUIL + H * 0.36, SEUIL + H * 0.66

poly("rose", [P(0, BAS, 0.02), P(L, BAS, 0.02), P(L, EGOUT, 0.02), P(0, EGOUT, 0.02)])
# rez : arcades de granit sur piliers
for i in range(NB):
    cx = PAS * (i + 0.5)
    r = PAS / 2 - 0.55
    zn = min(ETAGE1 - 0.6 - r, SEUIL + 3.1)
    baie(cx - r, cx + r, SEUIL, zn, 0.05, 0.3)
    bloc("granit", cx - 0.14, cx + 0.14, zn + r + 0.12, zn + r + 0.55, 0.0, 0.28)  # clé
for i in range(NB + 1):
    s = PAS * i
    sa, sb = max(s - 0.36, 0), min(s + 0.36, L)
    zn = min(ETAGE1 - 0.6 - (PAS / 2 - 0.55), SEUIL + 3.1)
    bloc("granit", sa, sb, BAS, zn, 0.0, 0.2)
    bloc("granit", max(sa - 0.08, 0), min(sb + 0.08, L), zn - 0.18, zn + 0.04, 0.0, 0.28)  # imposte
    if 0 < i < NB:
        disque(s, ETAGE1 - 0.55, 0.24)
# bandeaux et corniche à modillons
for z in (ETAGE1, ETAGE2):
    bloc("granit", 0, L, z - 0.22, z, 0.0, 0.24)
bloc("granit", -0.05, L + 0.05, EGOUT - 0.75, EGOUT - 0.6, 0.0, 0.2)
bloc("sombre", -0.2, L + 0.2, EGOUT - 0.2, EGOUT + 0.06, 0.0, 0.6)
s = 0.3
while s < L - 0.2:
    bloc("granit", s - 0.08, s + 0.08, EGOUT - 0.5, EGOUT - 0.2, 0.0, 0.45)
    s += 0.62
# étages : fenêtres cintrées, allèges à médaillon
for bas_, haut_ in ((ETAGE1, ETAGE2 - 0.22), (ETAGE2, EGOUT - 0.75)):
    for i in range(NB):
        cx = PAS * (i + 0.5)
        r = min(0.62, PAS / 2 - 0.6)
        z0 = bas_ + 0.75
        zn = haut_ - 0.45 - r
        baie(cx - r, cx + r, z0, zn, 0.05)
        bloc("granit", cx - r - 0.22, cx + r + 0.22, bas_, z0, 0.0, 0.1)
        bloc("sombre", cx - r - 0.26, cx + r + 0.26, z0 - 0.07, z0 + 0.03, 0.0, 0.2)
        disque(cx, bas_ + 0.36, 0.2, 0.12)
    for i in range(1, NB):
        disque(PAS * i, haut_ - 0.55, 0.17)
for s in (0.0, PAS * CENTRE, PAS * (CENTRE + 1), L):  # pilastres de granit
    bloc("granit", max(s - 0.22, 0), min(s + 0.22, L), ETAGE1, EGOUT - 0.75, 0.0, 0.16)
# balcons centraux en fonte
CA, CB = PAS * CENTRE - 0.1, PAS * (CENTRE + 1) + 0.1
for z in (ETAGE1, ETAGE2):
    bloc("granit", CA, CB, z - 0.24, z, 0.0, 1.0)
    for s in (CA + 0.15, CB - 0.15):
        bloc("granit", s - 0.12, s + 0.12, z - 0.75, z - 0.24, 0.0, 0.55)  # consoles
    for z0, z1 in ((z + 0.1, z + 0.16), (z + 0.98, z + 1.05)):
        bloc("fonte", CA, CB, z0, z1, 0.9, 0.96)
        for s in (CA, CB - 0.06):
            bloc("fonte", s, s + 0.06, z0, z1, 0.0, 0.96)
    n = round((CB - CA) / 0.42)
    pas = (CB - CA) / n
    for i in range(n + 1):
        s = CA + pas * i
        bloc("fonte", s - 0.022, s + 0.022, z, z + 1.0, 0.9, 0.95)
    for i in range(n):  # croisillons
        s = CA + pas * i
        for za, zb in ((z + 0.16, z + 0.98), (z + 0.98, z + 0.16)):
            poly("fonte", [P(s, za - 0.025, 0.93), P(s + pas, zb - 0.025, 0.93), P(s + pas, zb + 0.025, 0.93), P(s, za + 0.025, 0.93)])
# trois drapeaux au balcon du 1er
for k, s in enumerate((CA + 0.45, (CA + CB) / 2, CB - 0.45)):
    pied, bout = (s, ETAGE1 + 0.9, 0.95), (s, ETAGE1 + 2.5, 2.0)
    for d in (-0.03, 0.03):
        poly("sombre", [P(pied[0] + d, pied[1], pied[2]), P(bout[0] + d, bout[1], bout[2]),
                        P(bout[0] - d, bout[1], bout[2]), P(pied[0] - d, pied[1], pied[2])])
    A_, B_ = P(*bout), P(s, ETAGE1 + 1.8, 1.55)
    chute, mi = Z * -1.45, U * 0.14
    poly("f_rouge", [A_, B_, B_ + chute + mi, A_ + chute - mi])
    c = (A_ + B_) / 2 + chute * 0.45 + N * 0.03
    for du, dz in ((0.19, 0.06), (0.06, 0.19)):
        for cote in (0, -0.06):
            poly("f_blanc", [c + N * cote + U * x + Z * y for x, y in ((-du, -dz), (du, -dz), (du, dz), (-du, dz))])
# fronton à emblème doré
MIL = L / 2
bloc("granit", MIL - 2.2, MIL + 2.2, EGOUT + 0.06, EGOUT + 1.0, -0.1, 0.35)
bloc("sombre", MIL - 2.35, MIL + 2.35, EGOUT + 1.0, EGOUT + 1.14, -0.15, 0.45)
for r, z in ((0.3, EGOUT + 0.55),):
    poly("or", [P(MIL + r * math.cos(t * math.pi / 6), z + r * 1.15 * math.sin(t * math.pi / 6), 0.38) for t in range(12)])
for cote in (-1, 1):
    poly("or", [P(MIL + cote * x, EGOUT + y, 0.37) for x, y in ((0.35, 0.2), (0.95, 0.2), (0.8, 0.55), (0.5, 0.85), (0.3, 0.6))])
for nom, (v, f) in sacs.items():
    if f:
        maillage(col, "N4_" + nom, v, f, [M[nom]])
enregistrer()
print("RAPPORT casino n4 longueur %.1f hauteur %.1f deplacees %d faces %d" %
      (L, H, deplacees, sum(len(f) for _, f in sacs.values())))
