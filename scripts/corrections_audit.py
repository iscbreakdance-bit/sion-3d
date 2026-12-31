"""Corrections de 07_SUIVI/audit/AUDIT.md et derniers apports de la veille (section 6). Relançable.

Passe unique (les fenêtres refaites dépendent de l'état avant correction).
1 quartier manquant (volumes approximatifs d'après l'orthophoto) · 2-3 matériaux de monument débordants
4 pavés sur la Sionne · 5 ouvertures enterrées · 6 lampadaires · 7 arbres dans l'eau
+ toits gris de la vieille ville, statue Saint-Théodule, entrée du tunnel, lettres SION.
"""
from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, ilots, maillage, sol_bvh  # noqa: E402

NOM = "27_CORRECTIONS"
col = collection(NOM)  # refuse un second passage

ici = Path(__file__).resolve().parent
source = (ici / "details_monuments.py").read_text()
exec(source[source.index('BAT = bpy.data.collections'):source.index('# ---------------------------------------------------------------- Cathédrale')])
source = (ici / "apports_veille.py").read_text()
exec(source[source.index('X, Y = Vector'):source.index('def fontaine(')])
ardoise = couleur("Toit ardoise", (0.065, 0.068, 0.075), variation=0.22)
for nom, rgb in (("mur creme", (0.70, 0.62, 0.46)), ("mur rose", (0.60, 0.34, 0.26)), ("mur blanc", (0.72, 0.70, 0.64)),
                 ("jaune chapitre", (0.76, 0.62, 0.30)), ("beton", (0.34, 0.34, 0.33)), ("rouge sion", (0.55, 0.01, 0.01)),
                 ("bronze", (0.04, 0.12, 0.09)), ("eau", (0.02, 0.30, 0.32))):
    M[nom] = couleur("Corr " + nom, rgb, variation=0.08)
rng = random.Random(1788)
sol = sol_bvh()
bilan = {}


def dessus_libre(x, y):
    return MONDE.ray_cast(Vector((x, y, 900)), BAS)[0] is None


def supprimer(o, choisir):
    """Supprime les faces choisies d'un maillage et les sommets devenus seuls."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    otes = [f for f in bm.faces if choisir(f)]
    if otes:
        bmesh.ops.delete(bm, geom=otes, context="FACES")
        bm.to_mesh(o.data)
    bm.free()
    return len(otes)


# ---------------------------------------------------------------- 1. Quartier manquant (rue de Conthey)
def px(u, v):
    """Pixel du découpage orthophoto (14 px par mètre, coin haut gauche -110 / 265)."""
    return Vector((-110 + u / 14, 265 - v / 14, 0))


EMPRISES = [
    [(975, 215), (1050, 290), (625, 622), (535, 545)], [(535, 545), (625, 622), (420, 735), (375, 655)],
    [(240, 690), (385, 650), (425, 735), (270, 800)], [(275, 185), (385, 160), (465, 470), (390, 490)],
    [(415, 130), (595, 75), (635, 195), (465, 270)], [(530, 340), (685, 255), (750, 335), (600, 445)],
    [(705, 230), (880, 190), (955, 215), (765, 325)], [(430, 800), (650, 720), (695, 815), (455, 890)],
    [(645, 700), (850, 590), (900, 695), (700, 795)], [(945, 520), (1105, 445), (1135, 615), (985, 660)],
    [(895, 690), (1125, 625), (1150, 860), (960, 880)], [(470, 885), (720, 805), (775, 960), (520, 1035)],
    [(745, 815), (935, 745), (955, 895), (785, 955)], [(105, 470), (190, 432), (278, 575), (182, 610)],
    [(15, 745), (200, 690), (255, 795), (45, 915)],
]
nb = 0
for coins in EMPRISES:
    q = [px(*c) for c in coins]
    centre = sum(q, Vector((0, 0, 0))) / 4
    interieur = [centre] + [centre.lerp(c, 0.55) for c in q]
    if sum(not dessus_libre(p.x, p.y) for p in interieur) >= 2:
        continue  # déjà bâti
    if (q[1] - q[0]).length + (q[3] - q[2]).length < (q[2] - q[1]).length + (q[0] - q[3]).length:
        q = q[1:] + q[:1]  # q0-q1 et q2-q3 : les longs côtés
    hauteurs = [z for z in (sol(c.x, c.y) for c in q) if z is not None]
    bas, mur = min(hauteurs) - 0.5, max(hauteurs) + rng.uniform(9.5, 12.5)
    teinte = M[("mur creme", "mur rose", "mur blanc")[rng.randrange(3)]]
    haut = [Vector((c.x, c.y, mur)) for c in q]
    pied = [Vector((c.x, c.y, bas)) for c in q]
    for i in range(4):
        j = (i + 1) % 4
        poly(teinte, [pied[i], pied[j], haut[j], haut[i]])
        a, b = q[i], q[j]
        u = (b - a).normalized()
        n = Vector((u.y, -u.x, 0))
        if n.dot((a + b) / 2 - centre) < 0:
            n = -n
        large = (b - a).length
        for e in range(3):
            z = max(hauteurs) + 2.0 + 3.0 * e
            for k in range(int(large / 2.8)):
                c = a + u * ((k + 0.5) * large / int(large / 2.8)) + HAUT * z
                if z < mur - 1.0 and MONDE.ray_cast(c + n * 0.3, n, 1.2)[0] is None:
                    boite(M["pierre"], c, u, n, 1.1, 1.7, 0.08)
                    boite(M["noir"], c + n * 0.08, u, n, 0.8, 1.4, 0.02)
    f1 = (haut[1] + haut[2]) / 2 + HAUT * 3.0
    f0 = (haut[3] + haut[0]) / 2 + HAUT * 3.0
    poly(ardoise, [haut[0], haut[1], f1, f0])
    poly(ardoise, [haut[2], haut[3], f0, f1])
    poly(teinte, [haut[1], haut[2], f1])
    poly(teinte, [haut[3], haut[0], f0])
    nb += 1
bilan["volumes_ajoutes"] = nb

# ---------------------------------------------------------------- 2-3. Matériaux des monuments hors emprise, toits gris
MONUMENTS = [((-122, 292), 34), ((-148, 232), 22), ((32, 327), 30), ((-12, 262), 17), ((-248, 387), 14)]
CHAPITRE = [(-93, 269), (-69, 278)]
murs_ord = [m for m in bpy.data.materials if m.name.startswith("Mur")] or [M["mur creme"]]
restaures = {}
nb_rest = nb_toit = 0


def indice(me, mat):
    for i, m in enumerate(me.materials):
        if m == mat:
            return i
    me.materials.append(mat)
    return len(me.materials) - 1


for o in BAT.objects:
    if o.hide_render:
        continue
    me = o.data
    ile = ilots(me)
    somme = {}
    for p, i in zip(me.polygons, ile):
        s = somme.setdefault(i, [0.0, 0.0, 0])
        s[0] += p.center.x
        s[1] += p.center.y
        s[2] += 1
    centres = {i: (s[0] / s[2], s[1] / s[2]) for i, s in somme.items()}
    for p, i in zip(me.polygons, ile):
        cx, cy = centres[i]
        if not (-200 < cx < 150 and 150 < cy < 420):
            continue
        nom = me.materials[p.material_index].name if p.material_index < len(me.materials) else ""
        monument = any(math.dist((cx, cy), c) < r for c, r in MONUMENTS)
        chapitre = any(math.dist((cx, cy), c) < 8 for c in CHAPITRE)
        toit = p.normal.z > 0.15
        if chapitre and abs(p.normal.z) <= 0.15:
            p.material_index = indice(me, M["jaune chapitre"])
        elif not monument and nom.startswith("Monument"):
            if toit:
                p.material_index = indice(me, ardoise)
            else:
                p.material_index = indice(me, murs_ord[i % len(murs_ord)])
                restaures.setdefault((o.name, i), []).append(p.index)
            nb_rest += 1
        elif not monument and toit and "tuile" in nom.lower() and i % 10:
            p.material_index = indice(me, ardoise)
            nb_toit += 1
    me.update()
bilan["faces_restaurees"], bilan["toits_gris"] = nb_rest, nb_toit

# Les petites fenêtres « Majorie » posées sur les maisons voisines sont remplacées par des fenêtres ordinaires.
otes = 0
for o in list(bpy.data.collections["23_MAJORIE_PLANTA_CASINO"].objects):
    if o.name.startswith(("MPC_pierre", "MPC_noir")):
        def loin(f):
            c = f.calc_center_median()
            d = math.dist((c.x, c.y), (32, 327))
            return 30 < d < 55
        otes += supprimer(o, loin)
bilan["fenetres_majorie_otees"] = otes
nb = 0
for (nom_o, _), indices in restaures.items():
    o = BAT.objects[nom_o]
    plans = {}
    for k in indices:
        p = o.data.polygons[k]
        n = Vector((p.normal.x, p.normal.y, 0)).normalized()
        cle = (round(math.degrees(math.atan2(n.y, n.x)) / 8), round(n.dot(p.center) / 0.8))
        plans.setdefault(cle, (n, []))[1].extend(o.data.vertices[i].co.copy() for i in p.vertices)
    for n, pts in plans.values():
        u = Vector((-n.y, n.x, 0))
        s = [q.dot(u) for q in pts]
        large = max(s) - min(s)
        if large < 3:
            continue
        d = sum(q.dot(n) for q in pts) / len(pts)
        z0, z1 = min(q.z for q in pts), max(q.z for q in pts)
        milieu = n * d + u * ((max(s) + min(s)) / 2)
        pied = max(z0, sol((milieu + n).x, (milieu + n).y) or z0)
        colonnes = max(1, int(large / 3.0))
        z = pied + 1.9
        while z < z1 - 1.2:
            for i in range(colonnes):
                c = milieu + u * (-large / 2 + large * (i + 0.5) / colonnes) + HAUT * z
                if MONDE.ray_cast(c + n * 0.3, -n, 0.6)[0] is not None and MONDE.ray_cast(c + n * 0.2, n, 1.5)[0] is None:
                    boite(M["pierre"], c, u, n, 1.05, 1.55, 0.07)
                    boite(M["noir"], c + n * 0.08, u, n, 0.75, 1.25, 0.02)
                    nb += 1
            z += 3.0
bilan["fenetres_ordinaires"] = nb

# ---------------------------------------------------------------- 4. Pavés au-dessus de la Sionne
AXE = [Vector((x, y)) for x, y in ((36, 134), (46, 127), (57, 119), (64, 115), (76, 109), (89, 106), (100, 103))]


def sur_canal(f):
    c = f.calc_center_median()
    p = Vector((c.x, c.y))
    for a, b in zip(AXE, AXE[1:]):
        t = max(0.0, min(1.0, (p - a).dot(b - a) / (b - a).length_squared))
        if (p - a - (b - a) * t).length < 1.9:
            return True
    return False


bilan["paves_otes"] = supprimer(bpy.data.objects["CHEMINS_paves"], sur_canal)

# ---------------------------------------------------------------- 5. Ouvertures enterrées
nb = 0
for o in bpy.data.objects:
    if o.type != "MESH" or not any(m in o.name.lower() for m in ("ouverture", "vitrine")):
        continue
    me = o.data
    ile = ilots(me)
    groupes = {}
    for p, i in zip(me.polygons, ile):
        groupes.setdefault(i, []).append(p)
    enterres = set()
    for faces in groupes.values():
        zs = [me.vertices[v].co.z for p in faces for v in p.vertices]
        c = sum((p.center for p in faces), Vector()) / len(faces)
        n = faces[0].normal
        g = [z for z in (sol(c.x + n.x * s, c.y + n.y * s) for s in (-0.4, 0.4)) if z is not None]
        if g and (max(zs) < min(g) + 0.6 or min(zs) < min(g) - 1.0):
            enterres.update(p.index for p in faces)
    if enterres:
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in enterres], context="FACES")
        bm.to_mesh(me)
        bm.free()
        nb += len(enterres)
bilan["ouvertures_enterrees_otees"] = nb

# ---------------------------------------------------------------- 6. Lampadaires (16 sommets chacun)
o = bpy.data.objects["Lampadaires"]
bm = bmesh.new()
bm.from_mesh(o.data)
bm.verts.ensure_lookup_table()
a_oter, deplaces = [], 0
for i in range(0, len(bm.verts), 16):
    groupe = bm.verts[i:i + 16]
    c = sum((v.co for v in groupe[:8]), Vector()) / 8
    g = sol(c.x, c.y)
    if not dessus_libre(c.x, c.y) or g is None:
        a_oter.extend(groupe)
        continue
    ecart = g - min(v.co.z for v in groupe)
    if abs(ecart) > 0.4:
        for v in groupe:
            v.co.z += ecart
        deplaces += 1
bmesh.ops.delete(bm, geom=a_oter, context="VERTS")
bm.to_mesh(o.data)
bm.free()
bilan["lampadaires_otes"], bilan["lampadaires_recales"] = len(a_oter) // 16, deplaces

# ---------------------------------------------------------------- 7. Arbres dans l'eau
eau = bpy.data.objects.get("Eau")
if eau:
    bvh_eau = BVHTree.FromPolygons([v.co for v in eau.data.vertices], [list(p.vertices) for p in eau.data.polygons])
    noyes = [a for a in bpy.data.collections["19_NATURE_MOBILIER"].objects
             if a.name.startswith("arbre")
             and bvh_eau.ray_cast(Vector((a.matrix_world.translation.x, a.matrix_world.translation.y, 20000)), BAS)[0]]
    bpy.data.batch_remove(noyes)
    bilan["arbres_otes"] = len(noyes)

# ---------------------------------------------------------------- Veille : statue Saint-Théodule, tunnel, lettres SION
p = libre(*local(46.23450, 7.36187), 2.5)
boite(M["pierre"], p + HAUT * 0.3, X, Y, 4.6, 0.6, 1.8)
boite(M["eau"], p + HAUT * 0.62, X, Y, 4.2, 0.05, 1.4)
b = p + Vector((0, 1.3, 0))
boite(M["pierre"], b + HAUT * 1.0, X, Y, 0.9, 2.0, 0.9)
revolution("bronze", b + HAUT * 2.0, [(0.38, 0), (0.3, 0.9), (0.36, 1.35), (0.14, 1.55), (0.19, 1.8), (0.2, 1.95), (0.01, 2.3)], 10)
boite(M["bronze"], b + Vector((0.5, 0, 3.2)), X, Y, 0.07, 2.4, 0.07)
for i in range(8):
    boite(M["pierre"], p + Vector((3.4, -0.6 + i * 0.32, 0)) + HAUT * (0.1 + i * 0.09), X, Y, 1.6, 0.2 + i * 0.18, 0.32)

t = libre(*local(46.23470, 7.36191), 2.0)
n = Vector((p.x - t.x, p.y - t.y, 0)).normalized() if (p - t).xy.length > 0.5 else Vector((0, -1, 0))
u = Vector((-n.y, n.x, 0))
baie(t + HAUT * 2.0 + n * 0.3, u, n, 3.2, 4.0, "noir", False, "pierre")
boite(M["pierre"], t + HAUT * 2.4 - n * 0.3, u, n, 5.2, 4.8, 0.8)

g = libre(*local(46.2352, 7.3647), 5.0)
n = Vector((268 - g.x, 272 - g.y, 0)).normalized()  # face au rocher de Valère
u = Vector((-n.y, n.x, 0))
if u.dot(Vector((n.y, -n.x, 0))) > 0:
    u = -u
u = Vector((n.y, -n.x, 0)) * -1  # sens de lecture pour qui regarde les lettres
boite(M["beton"], g + HAUT * 0.25, u, n, 7.6, 0.5, 1.0)
LETTRES = {"S": ("111", "100", "111", "001", "111"), "I": ("1", "1", "1", "1", "1"),
           "O": ("111", "101", "101", "101", "111"), "N": ("10001", "11001", "10101", "10011", "10001")}
s = -3.3
for lettre in "SION":
    grille = LETTRES[lettre]
    for ligne, rang in enumerate(grille):
        for k, plein in enumerate(rang):
            if plein == "1":
                boite(M["rouge sion"], g + u * (s + 0.36 * k) + HAUT * (0.68 + 0.36 * (4 - ligne)), u, n, 0.37, 0.37, 0.4)
    s += 0.36 * len(grille[0]) + 0.6

for mat, (v, f) in sacs.items():
    maillage(col, "CORR_" + mat.name, v, f, [mat])
enregistrer()
print("SITE statue", round(p.x, 1), round(p.y, 1), round(p.z, 1))
print("SITE lettres", round(g.x, 1), round(g.y, 1), round(g.z, 1), round(n.x, 2), round(n.y, 2))
print("RAPPORT", bilan)
