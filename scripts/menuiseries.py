"""Zone pilote : encadrements, appuis et meneaux des fenêtres, menuiseries des devantures, drapeaux de la Planta,
dalles du Grand-Pont adoucies. Cotes ESTIMÉES d'après Rue_du_Grand-Pont_Sion_VS_01.jpg (référence).
Relançable (collection 54_MENUISERIES refaite). Les anciens drapeaux vont dans 90_REMPLACES."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import couleur, enregistrer, maillage  # noqa: E402
from materiau_pave_grand_pont import pave_grand_pont  # noqa: E402

Z = Vector((0, 0, 1))
ZONE = (-260, 30, 90, 390)  # x min, x max, y min, y max (90 : rue de Lausanne comprise, 26.12)
NOM = "54_MENUISERIES"
col = bpy.data.collections.get(NOM)
if not col:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
bpy.data.batch_remove(list(col.objects))

M = {
    "pierre": couleur("Menuiserie encadrement pierre", (0.40, 0.34, 0.26), 0.85, 0.1),
    "blanc": couleur("Grenette menuiserie", (0.82, 0.82, 0.8), 0.5),
    "bois": couleur("Devanture bois", (0.10, 0.055, 0.035), 0.55, 0.1),
    "granit": couleur("Grenette granit", (0.33, 0.33, 0.32), 0.8),
    "laiton": couleur("Devanture laiton", (0.55, 0.40, 0.12), 0.3, 0.1),
    "f_rouge": couleur("Drapeau rouge", (0.55, 0.005, 0.005), 0.9, 0.0),
    "f_blanc": couleur("Drapeau blanc", (0.80, 0.80, 0.78), 0.9, 0.0),
}
sacs = {k: ([], []) for k in M}


def poly(mat, pts):
    v, f = sacs[mat]
    b = len(v)
    v.extend(pts)
    f.append(list(range(b, len(v))))


def quads(prefixe, materiau):
    """(centre, axe horizontal, normale, largeur, z0, z1) des panneaux verticaux de la zone."""
    for o in bpy.data.objects:
        if not o.name.startswith(prefixe) or o.users_collection[0].name == "90_REMPLACES":
            continue
        me, mw = o.data, o.matrix_world
        for p in me.polygons:
            m = me.materials[p.material_index]
            if m is None or m.name != materiau or len(p.vertices) != 4:
                continue
            pts = [mw @ me.vertices[i].co for i in p.vertices]
            c = sum(pts, Vector()) / 4
            if not (ZONE[0] < c.x < ZONE[1] and ZONE[2] < c.y < ZONE[3]):
                continue
            n = (mw.to_3x3() @ p.normal).normalized()
            if abs(n.z) > 0.2:
                continue
            n = Vector((n.x, n.y, 0)).normalized()
            u = Z.cross(n)
            us = [(q - c).dot(u) for q in pts]
            zs = [q.z for q in pts]
            yield c, u, n, max(us) - min(us), min(zs), max(zs)


def barre(mat, c, u, n, x0, x1, z0, z1, ep):
    """Barre centrée sur le plan du panneau (de -ep à +ep) : visible quel que soit le sens de la normale."""
    q = [Vector((c.x, c.y, z)) + u * x + n * a for a in (-ep, ep) for z in (z0, z1) for x in (x0, x1)]
    for f in ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4)):
        poly(mat, [q[i] for i in f])


nf = 0
for c, u, n, L, z0, z1 in [*quads("Facades_fenetres", "Fenetre vitre"), *quads("IMMEUBLES_MANQUANTS", "NEUF vitre")]:
    H = z1 - z0
    if not (0.4 < L < 2.5 and 0.5 < H < 3.2):
        continue
    d = L / 2
    for x0, x1 in ((-d - 0.11, -d), (d, d + 0.11)):
        barre("pierre", c, u, n, x0, x1, z0, z1, 0.075)
    barre("pierre", c, u, n, -d - 0.13, d + 0.13, z1, z1 + 0.15, 0.095)
    barre("pierre", c, u, n, -d - 0.17, d + 0.17, z0 - 0.09, z0, 0.13)  # appui
    barre("blanc", c, u, n, -0.028, 0.028, z0, z1, 0.035)
    for x0, x1 in ((-d, -d + 0.05), (d - 0.05, d)):
        barre("blanc", c, u, n, x0, x1, z0, z1, 0.03)
    for z in (z0, z0 + H * 0.68, z1 - 0.05):
        barre("blanc", c, u, n, -d, d, z, z + 0.05, 0.033)
    nf += 1

nv = 0
for c, u, n, L, z0, z1 in quads("Rues_vitrines", "Rue vitrine"):
    H = z1 - z0
    if not (0.6 < L < 8 and 1.2 < H < 5):
        continue
    d = L / 2
    nb = max(1, round(L / 1.15))
    pas = L / nb
    porte = nv % nb  # la porte change de travée d'une devanture à l'autre
    for i in range(nb + 1):
        x = -d + pas * i
        barre("bois", c, u, n, x - 0.045, x + 0.045, z0, z1, 0.08)
    barre("bois", c, u, n, -d - 0.05, d + 0.05, z1 - 0.09, z1 + 0.05, 0.11)
    barre("bois", c, u, n, -d, d, z0 + H * 0.74, z0 + H * 0.74 + 0.07, 0.07)  # imposte
    for i in range(nb):
        a, b = -d + pas * i + 0.045, -d + pas * (i + 1) - 0.045
        if i == porte:
            barre("bois", c, u, n, a, b, z0, z0 + 0.22, 0.06)
            for x0, x1 in ((a, a + 0.09), (b - 0.09, b)):
                barre("bois", c, u, n, x0, x1, z0, z0 + H * 0.74, 0.065)
            barre("laiton", c, u, n, b - 0.2, b - 0.14, z0 + 0.95, z0 + 1.2, 0.1)
        else:
            barre("granit", c, u, n, a, b, z0, z0 + 0.32, 0.09)  # allège
    nv += 1

# vitrines un peu moins noires : elles renvoient le ciel
vit = bpy.data.materials.get("Rue vitrine")
for noeud in vit.node_tree.nodes:
    if noeud.type == "VALTORGB":
        noeud.color_ramp.elements[0].color = (0.030, 0.042, 0.052, 1)
        noeud.color_ramp.elements[1].color = (0.075, 0.095, 0.11, 1)

# ---------------------------------------------------------------- drapeaux devant le Palais
remp = bpy.data.collections["90_REMPLACES"]
anciens = []
for o in list(bpy.data.collections["23_MAJORIE_PLANTA_CASINO"].objects):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    vus, otes = set(), []
    for f in bm.faces:
        if f in vus:
            continue
        ile, pile = [], [f]
        vus.add(f)
        while pile:
            g = pile.pop()
            ile.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in vus:
                        vus.add(h)
                        pile.append(h)
        # les boîtes ont des faces séparées : on reconnaît la grande face de 1,9 × 1,9 m
        for g in ile:
            if abs(g.calc_area() - 3.61) < 0.02 and abs(g.normal.z) < 0.1:
                anciens.append((g.calc_center_median().copy(), g.normal.copy()))
    for f in bm.faces:
        centre = f.calc_center_median()
        if any((centre - a).length < 1.4 and f.calc_area() < 3.7 and max((v.co - a).length for v in f.verts) < 1.36
               for a, _ in anciens):
            otes.append(f)
    if otes:
        copie = o.copy()
        copie.data = o.data.copy()
        copie.name = "DRAPEAU_ancien_" + o.name[:40]
        remp.objects.link(copie)
        garder = {f.index for f in otes}
        bm2 = bmesh.new()
        bm2.from_mesh(copie.data)
        bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f.index not in garder], context="FACES")
        bm2.to_mesh(copie.data)
        bm2.free()
        bmesh.ops.delete(bm, geom=otes, context="FACES")
        bm.to_mesh(o.data)
    bm.free()

# un drapeau par mât (les deux grandes faces d'une même boîte donnent le même centre)
centres = []
for a, n in anciens:
    if all((a - b).length > 0.5 for b, _ in centres):
        centres.append((a, n))
memoire = bpy.context.scene.get("drapeaux_planta")
if centres:
    bpy.context.scene["drapeaux_planta"] = [v for a, n in centres for v in (*a, *n)]
elif memoire:  # relance : positions notées au premier passage
    m_ = list(memoire)
    centres = [(Vector(m_[i:i + 3]), Vector(m_[i + 3:i + 6])) for i in range(0, len(m_), 6)]


def etoile(c, u, n, r, mat):
    for cote in (-0.03, 0.03):
        pts = [c + n * cote + u * math.sin(k * math.pi / 5) * (r if k % 2 == 0 else r * 0.42)
               + Z * math.cos(k * math.pi / 5) * (r if k % 2 == 0 else r * 0.42) for k in range(10)]
        for k in range(10):
            poly(mat, [c + n * cote, pts[k], pts[(k + 1) % 10]])


for i, (c, n) in enumerate(sorted(centres, key=lambda t: t[0].y)):
    n = Vector((n.x, n.y, 0)).normalized()
    u = Z.cross(n)

    def onde(x, z, c=c, u=u, n=n):
        return c + u * x + Z * z + n * (0.09 * math.sin((x + 0.95) * 4.2) * (x + 0.95) / 1.9)

    suisse = i % 2 == 1
    for k in range(12):
        x0, x1 = -0.95 + 1.9 * k / 12, -0.95 + 1.9 * (k + 1) / 12
        mat = "f_rouge" if suisse or k >= 6 else "f_blanc"
        poly(mat, [onde(x0, -0.95), onde(x1, -0.95), onde(x1, 0.95), onde(x0, 0.95)])
    if suisse:  # croix blanche, des deux côtés
        for s in (-0.11, 0.11):
            for dx, dz in ((0.6, 0.19), (0.19, 0.6)):
                poly("f_blanc", [c + n * s + u * a + Z * b for a, b in ((-dx, -dz), (dx, -dz), (dx, dz), (-dx, dz))])
    else:  # Valais : parti blanc et rouge, 13 étoiles (4, 5, 4) aux émaux échangés
        for x, nb, dz in ((-0.55, 4, 0.38), (0.0, 5, 0.34), (0.55, 4, 0.38)):
            for k in range(nb):
                z = (k - (nb - 1) / 2) * dz
                p = c + u * x + Z * z
                if x == 0:  # colonne centrale : sur la ligne de partage
                    etoile(p, u, n * 4, 0.11, "f_rouge" if k % 2 else "f_blanc")
                else:
                    etoile(p, u, n * 4, 0.11, "f_rouge" if x < 0 else "f_blanc")

for nom, (v, f) in sacs.items():
    if f:
        maillage(col, "MENUIS_" + nom, v, f, [M[nom]])

pave_grand_pont("Pavé Grand-Pont Sion")  # reconstruit les nœuds avec les nouveaux réglages de dalles
pave_grand_pont()
enregistrer()
print("RAPPORT menuiseries fenetres %d devantures %d drapeaux %d faces %d" %
      (nf, nv, len(centres), sum(len(f) for _, f in sacs.values())))
