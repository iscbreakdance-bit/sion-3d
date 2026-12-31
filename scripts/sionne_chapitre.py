"""Sionne à ciel ouvert (place des Tanneries, tracé swissTLM3D) et Maison du Chapitre (Place de la Cathédrale 1).
Relançable : la hauteur d'origine du terrain est gardée dans l'attribut « z_origine ».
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

NOM = "25_SIONNE_CHAPITRE"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection(NOM)

source = (Path(__file__).resolve().parent / "details_monuments.py").read_text()
exec(source[source.index('BAT = bpy.data.collections'):source.index('# ---------------------------------------------------------------- Cathédrale')])
M.update({
    "eau": couleur("Sionne eau", (0.025, 0.12, 0.11), 0.12, 0.25, 1.2),
    "quai": couleur("Sionne quai", (0.23, 0.215, 0.19), variation=0.4, echelle=1.5),
    "dalle": couleur("Sionne dalle", (0.42, 0.39, 0.33), variation=0.15),
    "jaune": couleur("Chapitre jaune pâle", (0.76, 0.62, 0.30), variation=0.05),
    "volet_bleu": couleur("Chapitre volet gris-bleu", (0.12, 0.17, 0.23), variation=0.05),
})

# ---------------------------------------------------------------- Canal de la Sionne
AXE = [Vector((x, y)) for x, y in ((36, 134), (46, 127), (57, 119), (64, 115), (76, 109), (89, 106), (100, 103))]
terrains = [o for o in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects if o.type == "MESH"]
for o in terrains:
    me = o.data
    attr = me.attributes.get("z_origine")
    if attr is None:
        attr = me.attributes.new("z_origine", "FLOAT", "POINT")
        for i, v in enumerate(me.vertices):
            attr.data[i].value = v.co.z
    else:
        for i, v in enumerate(me.vertices):
            v.co.z = attr.data[i].value
    me.update()
sol = sol_bvh()


def dist_axe(p):
    best = 1e9
    for a, b in zip(AXE, AXE[1:]):
        t = max(0.0, min(1.0, (p - a).dot(b - a) / (b - a).length_squared))
        best = min(best, (p - a - (b - a) * t).length)
    return best


# Points tous les 2 m, avec normale et hauteur du quai.
pts = []
for a, b in zip(AXE, AXE[1:]):
    n_pas = max(1, round((b - a).length / 2))
    pts += [a.lerp(b, i / n_pas) for i in range(n_pas)]
pts.append(AXE[-1])
prof = []
for i, p in enumerate(pts):
    d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
    n = Vector((-d.y, d.x))
    zs = [sol(*(p + n * s)) for s in (-4.0, 4.0)]
    prof.append((p, n, min(z for z in zs if z is not None)))
quai = [sum(q[2] for q in prof[max(0, i - 3):i + 4]) / len(prof[max(0, i - 3):i + 4]) for i in range(len(prof))]
FOND = 2.6
creuses = 0
for o in terrains:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        if not (30 < w.x < 106 and 96 < w.y < 142):
            continue
        p = Vector((w.x, w.y))
        if dist_axe(p) <= 2.2:
            k = min(range(len(prof)), key=lambda i: (prof[i][0] - p).length_squared)
            v.co.z = min(v.co.z, quai[k] - FOND)
            creuses += 1
    o.data.update()


def v3(p, z):
    return Vector((p.x, p.y, z))


for i in range(len(prof) - 1):
    (p0, n0, _), (p1, n1, _), z0, z1 = prof[i], prof[i + 1], quai[i], quai[i + 1]
    poly(M["eau"], [v3(p0 - n0 * 1.7, z0 - FOND + 0.45), v3(p1 - n1 * 1.7, z1 - FOND + 0.45),
                    v3(p1 + n1 * 1.7, z1 - FOND + 0.45), v3(p0 + n0 * 1.7, z0 - FOND + 0.45)])
    for s in (-1, 1):
        a0, a1 = p0 + n0 * 1.7 * s, p1 + n1 * 1.7 * s
        b0, b1 = p0 + n0 * 3.7 * s, p1 + n1 * 3.7 * s
        poly(M["quai"], [v3(a0, z0 - FOND), v3(a1, z1 - FOND), v3(a1, z1 + 0.12), v3(a0, z0 + 0.12)])
        h0, h1 = sol(*b0), sol(*b1)
        poly(M["dalle"], [v3(a0, z0 + 0.12), v3(a1, z1 + 0.12),
                          v3(b1, h1 + 0.05 if h1 is not None else z1), v3(b0, h0 + 0.05 if h0 is not None else z0)])
        d = v3(a1, z1) - v3(a0, z0)
        u = Vector((d.x, d.y, 0)).normalized()
        n3 = Vector((-u.y, u.x, 0))
        boite(M["gris"], (v3(a0, z0) + v3(a1, z1)) / 2 + HAUT * 1.15, u, n3, d.length, 0.07, 0.07)
        boite(M["gris"], v3(a0, z0) + HAUT * 0.63, u, n3, 0.07, 1.05, 0.07)
# Passerelle métallique au milieu du tronçon ouvert.
k = len(prof) // 2
p, n, _ = prof[k]
u = Vector((n.x, n.y, 0))
t = Vector((-u.y, u.x, 0))
c = v3(p, quai[k] + 0.2)
boite(M["bois"], c, u, t, 4.2, 0.16, 1.8)
for s in (-0.85, 0.85):
    boite(M["gris"], c + t * s + HAUT * 1.0, u, t, 4.2, 0.08, 0.08)
    for q in (-1.9, -0.6, 0.6, 1.9):
        boite(M["gris"], c + t * s + u * q + HAUT * 0.55, u, t, 0.06, 0.95, 0.06)

# ---------------------------------------------------------------- Maison du Chapitre
sol = sol_bvh()
ouest = Vector((-1, 0, 0))
cands = [m for m in murs(-94, 267, 16, 505)
         if m[1].dot(ouest) > 0.75 and m[5] - m[4] > 7 and m[7] - m[6] > 8
         and degage(m[1] * m[3] + m[2] * ((m[4] + m[5]) / 2) + HAUT * (m[7] - 3), m[1], 4)]
chapitre = None
if cands:
    aire, n, u, d, s0, s1, z0, z1 = min(cands, key=lambda m: (m[1] * m[3] + m[2] * ((m[4] + m[5]) / 2)
                                                             - Vector((-100, 267, 0))).xy.length)
    large, milieu = s1 - s0, n * d + u * ((s0 + s1) / 2)
    pied = max(z0, sol(*(milieu + n * 2).xy) or z0)
    repeindre([(o, p) for o, p in faces_pres(milieu.x, milieu.y, large / 2 + 1, 505)
               if p.normal.dot(n) > 0.95 and abs(n.dot(p.center) - d) < 0.8], M["jaune"])
    retirer_fenetres(milieu.xy, large / 2 + 0.5)
    colonnes = max(3, int(large / 2.6)) | 1  # nombre impair : façade symétrique
    haut = min(z1 - pied, 14.0)
    etages = 4
    pas_z = (haut - 0.8) / etages
    for e in range(etages):
        z = pied + 0.6 + pas_z * e + pas_z / 2
        for i in range(colonnes):
            s = -large / 2 + large * (i + 0.5) / colonnes
            if e == 0 and i == colonnes // 2:
                continue
            c = milieu + u * s + HAUT * z
            boite(M["pierre"], c, u, n, 1.2, pas_z * 0.66, 0.09)
            boite(M["noir"], c + n * 0.1, u, n, 0.85, pas_z * 0.52, 0.02)
            if e:
                for cote in (-1, 1):
                    boite(M["volet_bleu"], c + u * (cote * 0.85) + n * 0.08, u, n, 0.4, pas_z * 0.54, 0.05)
    porte = milieu + HAUT * (pied + 1.55) + n * 0.12
    boite(M["gris"], porte, u, n, 2.3, 3.3, 0.14)
    boite(M["bois"], porte + n * 0.12 - HAUT * 0.15, u, n, 1.55, 2.8, 0.04)
    poly(M["gris"], [porte + u * a + HAUT * b + n * 0.2 for a, b in ((-1.5, 1.65), (1.5, 1.65), (0, 2.5))])
    disque("or", porte + HAUT * 1.95 + n * 0.08, u, n, 0.28, 0.2)
    balcon = milieu + HAUT * (pied + 0.6 + pas_z + 0.25) + n * 0.45
    boite(M["pierre"], balcon, u, n, 3.2, 0.2, 0.9)
    for i in range(13):
        boite(M["noir"], balcon + u * (-1.55 + 3.1 * i / 12) + n * 0.42 + HAUT * 0.55, u, n, 0.05, 0.9, 0.05)
    boite(M["noir"], balcon + n * 0.42 + HAUT * 1.02, u, n, 3.2, 0.07, 0.07)
    cime = pied + haut
    pignon = [milieu + u * a + HAUT * b + n * 0.25 for a, b in ((-3.4, cime), (3.4, cime), (0, cime + 2.2))]
    poly(M["jaune"], pignon)
    for a, b in zip(pignon, pignon[1:] + pignon[:1]):
        poly(M["pierre"], [a + n * 0.08, b + n * 0.08, b + n * 0.08 + HAUT * 0.25, a + n * 0.08 + HAUT * 0.25])
    disque("noir", milieu + HAUT * (cime + 0.8) + n * 0.2, u, n, 0.45, 0.33)
    chapitre = (milieu, n, pied)

for mat, (v, f) in sacs.items():
    maillage(col, "SC_" + mat.name, v, f, [mat])
enregistrer()
print("CANAL", len(prof), "creuses", creuses, "quai", round(quai[0], 1), round(quai[-1], 1))
if chapitre:
    m, n, z = chapitre
    print("CHAPITRE", round(m.x, 1), round(m.y, 1), round(z, 1), round(n.x, 2), round(n.y, 2))
p = prof[len(prof) // 2][0]
print("MILIEU", round(p.x, 1), round(p.y, 1), round(quai[len(prof) // 2], 1))
print("RAPPORT chapitre", chapitre is not None)
