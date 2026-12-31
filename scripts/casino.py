raise SystemExit("OBSOLÈTE : ce script construisait une seconde Grenette au n° 4. Utiliser casino_n4.py.")
"""Casino du Grand-Pont (1863) : portique à arcades, terrasse à balustrade, étage orné et maison voisine.
D'après la photo Rue_du_Grand-Pont_Sion_VS_02.png (Martin Thurnherr, CC BY-SA 4.0), utilisée comme référence.
Plan de façade et longueur mesurés sur le volume swissBUILDINGS3D ; toutes les autres cotes sont ESTIMÉES.
Les anciens éléments de cette façade sont déplacés dans 90_REMPLACES (masquée), rien n'est supprimé.
Relançable (collection 53_CASINO refaite). Usage : casino.py [dossier_de_rendus]"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import couleur, credit, enregistrer, maillage, sol_bvh  # noqa: E402

NOM = "53_CASINO"
Z = Vector((0, 0, 1))


def coll(nom, masquee=False):
    c = bpy.data.collections.get(nom)
    if not c:
        c = bpy.data.collections.new(nom)
        bpy.context.scene.collection.children.link(c)
        c.hide_render = c.hide_viewport = masquee
    return c


col = coll(NOM)
bpy.data.batch_remove(list(col.objects))
sol = sol_bvh()

# ---------------------------------------------------------------- mesure du mur ouest sur le volume officiel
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
assert aire > 200, f"mur du Casino introuvable ({aire:.0f} m2)"
N = Vector((normales.x, normales.y, 0)).normalized()  # vers la rue
U = Vector((N.y, -N.x, 0))                            # le long du mur, vers le nord
if U.y < 0:
    U = -U
D = sum(q.dot(N) for q in pts) / len(pts)
s0, s1 = min(q.dot(U) for q in pts), max(q.dot(U) for q in pts)
L = s1 - s0
EGOUT = max(q.z for q in pts)


def P(s, z, a=0.0):
    """s = mètres depuis l'extrémité sud, z = altitude, a = mètres devant le mur."""
    return N * (D + a) + U * (s0 + s) + Z * z


def sol_a(s, a):
    q = P(s, 0, a)
    return sol(q.x, q.y)


# ---------------------------------------------------------------- anciens éléments de la façade → 90_REMPLACES
remp = coll("90_REMPLACES", masquee=True)
deplacees = 0
for nom in ("18_FACADES", "22_RUES_VIEILLE_VILLE", "23_MAJORIE_PLANTA_CASINO", "24_APPORTS_VEILLE",
            "28_BALCONS_DRAPEAUX", "38_DETAILS_RUE"):
    source = bpy.data.collections.get(nom)
    for o in list(source.objects if source else []):
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        dedans = []
        for p in o.data.polygons:
            c = mw @ p.center
            s, a = c.dot(U) - s0, c.dot(N) - D
            loin = 9.0 if "parasol" in o.name.lower() else 6.0  # les parasols de l'ancienne façade débordent
            dedans.append(-0.3 < s < L + 0.3 and -0.6 < a < loin and 512 < c.z < 535)
        if not any(dedans):
            continue
        copie = o.copy()
        copie.data = o.data.copy()
        copie.name = "CASINO_ancien_" + o.name[:40]
        remp.objects.link(copie)
        for objet, garder in ((copie, True), (o, False)):
            bm = bmesh.new()
            bm.from_mesh(objet.data)
            bm.faces.ensure_lookup_table()
            otes = [f for f, d in zip(bm.faces, dedans) if d != garder]
            bmesh.ops.delete(bm, geom=otes, context="FACES")
            bm.to_mesh(objet.data)
            bm.free()
        deplacees += sum(dedans)

# ---------------------------------------------------------------- outils
M = {
    "enduit": couleur("Casino enduit blanc", (0.72, 0.70, 0.64), 0.85, 0.05),
    "ivoire": couleur("Casino voisin blanc", (0.76, 0.73, 0.67), 0.85, 0.05),
    "fond": couleur("Casino fond portique", (0.55, 0.36, 0.22), 0.85, 0.07),
    "moulure": couleur("Casino moulure", (0.36, 0.33, 0.24), 0.8),
    "granit": couleur("Grenette granit", (0.33, 0.33, 0.32), 0.8),
    "sombre": couleur("Grenette corniche", (0.08, 0.085, 0.09), 0.7),
    "vitre": couleur("Grenette vitre", (0.06, 0.09, 0.12), 0.08, 0.5),
    "blanc": couleur("Grenette menuiserie", (0.82, 0.82, 0.8), 0.5),
    "bois": couleur("Casino boiserie", (0.17, 0.07, 0.03), 0.7),
    "volet": couleur("Casino volet taupe", (0.20, 0.14, 0.10), 0.7),
    "or": couleur("Grenette doré", (0.65, 0.45, 0.09), 0.35, 0.3),
    "dalle": couleur("Grenette dalles", (0.20, 0.20, 0.19), 0.85, 0.2, 2.0),
}
sacs = {k: ([], []) for k in M}


def poly(mat, points):
    v, f = sacs[mat]
    b = len(v)
    v.extend(points)
    f.append(list(range(b, len(v))))


def bloc(mat, sa, sb, z0, z1, a0, a1):
    c = [P(s, z, a) for a in (a0, a1) for z in (z0, z1) for s in (sa, sb)]
    for f in ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4)):
        poly(mat, [c[i] for i in f])


def tour(mat, s, a, profil, n=12):
    """Solide de révolution d'axe vertical : profil = [(rayon, z)]."""
    c = P(s, 0, a)
    for (r0, z0), (r1, z1) in zip(profil, profil[1:]):
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            poly(mat, [c + U * math.cos(t) * r + N * math.sin(t) * r + Z * z
                       for t, r, z in ((t0, r0, z0), (t1, r0, z0), (t1, r1, z1), (t0, r1, z1))])


def courbe(sa, sb, zn, fleche, n=16):
    cx, rx = (sa + sb) / 2, (sb - sa) / 2
    return [(cx - rx * math.cos(math.pi * i / n), zn + fleche * math.sin(math.pi * i / n)) for i in range(n + 1)]


def archivolte(mat, sa, sb, zn, fleche, ep, a0, a1):
    dedans = courbe(sa, sb, zn, fleche)
    dehors = courbe(sa - ep, sb + ep, zn, fleche + ep)
    for (p, q, r, t) in zip(dedans, dedans[1:], dehors[1:], dehors):
        poly(mat, [P(p[0], p[1], a1), P(q[0], q[1], a1), P(r[0], r[1], a1), P(t[0], t[1], a1)])
        poly(mat, [P(p[0], p[1], a0), P(q[0], q[1], a0), P(q[0], q[1], a1), P(p[0], p[1], a1)])


def baie_cintree(sa, sb, z0, zn, a=0.04, cadre="granit", carreaux=True):
    haut = courbe(sa, sb, zn, (sb - sa) / 2)
    poly("vitre", [P(sa, z0, a)] + [P(s, z, a) for s, z in haut] + [P(sb, z0, a)])
    archivolte(cadre, sa, sb, zn, (sb - sa) / 2, 0.16, a - 0.02, a + 0.12)
    for s in (sa - 0.16, sb):
        bloc(cadre, s, s + 0.16, z0, zn, a - 0.02, a + 0.12)
    bloc(cadre, sa - 0.22, sb + 0.22, z0 - 0.16, z0, a - 0.02, a + 0.18)
    if carreaux:
        cx = (sa + sb) / 2
        bloc("blanc", cx - 0.04, cx + 0.04, z0, zn, a, a + 0.04)
        for z in (z0, z0 + (zn - z0) * 0.35, z0 + (zn - z0) * 0.68, zn):
            bloc("blanc", sa, sb, z - 0.03, z + 0.03, a, a + 0.04)


# ---------------------------------------------------------------- portique
NB = 10
PAS = L / NB
FOND = max(sol_a(s, 3.0) for s in (0, L / 2, L)) + 0.35  # sol du portique
CHAPITEAU = FOND + 3.35
FLECHE = 0.95
TERRASSE = FOND + 5.0
AV = 3.0  # profondeur du portique


def colonne(s, a):
    bloc("granit", s - 0.3, s + 0.3, FOND, FOND + 0.55, a - 0.3, a + 0.3)
    tour("granit", s, a, [(0.27, FOND + 0.55), (0.23, FOND + 0.72), (0.2, CHAPITEAU - 0.3), (0.26, CHAPITEAU - 0.14)])
    bloc("granit", s - 0.3, s + 0.3, CHAPITEAU - 0.14, CHAPITEAU + 0.04, a - 0.3, a + 0.3)


def arcade(point, sa, sb, a0, a1):
    """Tympans blancs et archivolte entre sa et sb ; `point(s, z, a)` choisit le plan."""
    pts_ = courbe(sa, sb, CHAPITEAU, FLECHE)
    for (x0, z0), (x1, z1) in zip(pts_, pts_[1:]):
        for a in (a0, a1):
            poly("enduit", [point(x0, z0, a), point(x1, z1, a), point(x1, TERRASSE - 0.3, a), point(x0, TERRASSE - 0.3, a)])
        poly("enduit", [point(x0, z0, a0), point(x1, z1, a0), point(x1, z1, a1), point(x0, z0, a1)])
    ext = courbe(sa - 0.13, sb + 0.13, CHAPITEAU, FLECHE + 0.13)
    for p, q, r, t in zip(pts_, pts_[1:], ext[1:], ext):
        poly("moulure", [point(p[0], p[1], a1 + 0.04), point(q[0], q[1], a1 + 0.04),
                         point(r[0], r[1], a1 + 0.04), point(t[0], t[1], a1 + 0.04)])


for i in range(NB + 1):
    s = min(max(PAS * i, 0.3), L - 0.3)
    colonne(s, AV - 0.3)
    bloc("granit", s - 0.2, s + 0.2, FOND, CHAPITEAU, -0.02, 0.18)  # pilastre contre le mur
    bloc("granit", s - 0.09, s + 0.09, TERRASSE - 0.62, TERRASSE - 0.3, AV - 0.1, AV + 0.22)  # console
for i in range(NB):
    sa, sb = PAS * i + 0.22, PAS * (i + 1) - 0.22
    arcade(P, sa, sb, AV - 0.5, AV - 0.1)
for s in (0.3, L - 0.3):  # arcs d'extrémité, perpendiculaires au mur

    def bout(a_, z, ep, s=s):
        return P(s + ep, z, a_)

    arcade(bout, 0.3, AV - 0.52, -0.2, 0.2)
# mur de fond : rez peint et portes ou vitrines, une travée sur deux en boiserie
poly("fond", [P(0, FOND, 0.03), P(L, FOND, 0.03), P(L, TERRASSE - 0.3, 0.03), P(0, TERRASSE - 0.3, 0.03)])
for i in range(NB):
    cx = PAS * (i + 0.5)
    large, hautp = (1.7, 2.7) if i % 2 == 0 else (1.15, 2.5)
    bloc("blanc" if i % 2 == 0 else "bois", cx - large / 2 - 0.1, cx + large / 2 + 0.1, FOND, FOND + hautp + 0.1, 0.02, 0.09)
    bloc("vitre", cx - large / 2, cx + large / 2, FOND + 0.08, FOND + hautp, 0.02, 0.11)
    bloc("sombre", cx - 0.03, cx + 0.03, FOND + 0.08, FOND + hautp, 0.1, 0.13)
# sol du portique, marches, plafond, terrasse et corniche
bloc("dalle", 0, L, min(sol_a(0, AV), sol_a(L, AV)) - 0.4, FOND, -0.02, AV + 0.05)
for k in range(1, 5):
    for i in range(20):
        sa, sb = L * i / 20, L * (i + 1) / 20
        bas = min(sol_a(sa, AV + 0.3 * k), sol_a(sb, AV + 0.3 * k))
        z = FOND - 0.17 * k
        if z > bas - 0.02:
            bloc("granit", sa, sb, bas - 0.3, z, AV + 0.3 * (k - 1), AV + 0.3 * k)
bloc("enduit", 0, L, TERRASSE - 0.3, TERRASSE, -0.02, AV - 0.05)
bloc("moulure", -0.06, L + 0.06, TERRASSE - 0.3, TERRASSE - 0.2, AV - 0.12, AV + 0.14)
bloc("granit", -0.12, L + 0.12, TERRASSE - 0.2, TERRASSE + 0.08, AV - 0.35, AV + 0.3)


def balustrade(point, long_):
    n_poteaux = max(1, round(long_ / PAS))
    for i in range(n_poteaux + 1):
        x = min(max(long_ * i / n_poteaux, 0.12), long_ - 0.12)
        point("granit", x - 0.12, x + 0.12, TERRASSE + 0.08, TERRASSE + 1.12, -0.12, 0.12)
    point("granit", 0, long_, TERRASSE + 0.95, TERRASSE + 1.05, -0.08, 0.08)
    point("granit", 0, long_, TERRASSE + 0.14, TERRASSE + 0.22, -0.06, 0.06)
    x = 0.2
    while x < long_ - 0.15:
        point("granit", x - 0.025, x + 0.025, TERRASSE + 0.2, TERRASSE + 0.96, -0.025, 0.025)
        x += 0.17


balustrade(lambda m, x0, x1, z0, z1, a0, a1: bloc(m, x0, x1, z0, z1, AV + a0, AV + a1), L)
for bord in (0.12, L - 0.12):
    balustrade(lambda m, x0, x1, z0, z1, a0, a1, b=bord: bloc(m, b + a0, b + a1, z0, z1, x0, x1), AV)

# ---------------------------------------------------------------- étage orné du Casino (partie nord)
C0, C1 = L - 15.0, L
poly("enduit", [P(C0, TERRASSE, 0.02), P(C1, TERRASSE, 0.02), P(C1, EGOUT, 0.02), P(C0, EGOUT, 0.02)])
TRAVEES = 6
lt = (C1 - C0) / TRAVEES
ZN = TERRASSE + 3.6
for i in range(TRAVEES + 1):
    s = min(max(C0 + lt * i, C0 + 0.2), C1 - 0.2)
    bloc("granit", s - 0.16, s + 0.16, TERRASSE, ZN, 0.0, 0.22)
    bloc("granit", s - 0.24, s + 0.24, ZN, ZN + 0.2, 0.0, 0.3)
for i in range(TRAVEES):
    sa, sb = C0 + lt * i + 0.55, C0 + lt * (i + 1) - 0.55
    baie_cintree(sa, sb, TERRASSE + 0.45, ZN - 0.15)
    archivolte("moulure", sa - 0.3, sb + 0.3, ZN + 0.2, (sb - sa) / 2 + 0.3, 0.14, 0.0, 0.2)
    haut_ = courbe(sa, sb, ZN - 0.15, (sb - sa) / 2)  # tympan orné au-dessus des vantaux
    poly("moulure", [P(s, z, 0.07) for s, z in haut_])
    cx = (sa + sb) / 2
    tour("or", cx, 0.07, [(0.02, ZN + 0.05), (0.17, ZN + 0.22), (0.02, ZN + 0.39)], 8)
CORNICHE = min(ZN + 2.0, EGOUT - 1.3)
bloc("moulure", C0, C1, CORNICHE - 0.14, CORNICHE, 0.0, 0.2)
bloc("granit", C0 - 0.1, C1 + 0.1, CORNICHE, CORNICHE + 0.24, 0.0, 0.42)
z_oculus = (CORNICHE + 0.24 + EGOUT) / 2
for i in range(TRAVEES):
    cx = C0 + lt * (i + 0.5)
    bloc("granit", cx - 0.5, cx + 0.5, z_oculus - 0.34, z_oculus + 0.34, 0.0, 0.08)
    bloc("vitre", cx - 0.38, cx + 0.38, z_oculus - 0.23, z_oculus + 0.23, 0.0, 0.1)
bloc("sombre", C0 - 0.1, C1 + 0.1, EGOUT - 0.12, EGOUT + 0.08, 0.0, 0.5)

# fronton central avec l'année, lanternon et girouette
MIL = (C0 + C1) / 2
gable = [(-2.3, CORNICHE + 0.24), (-2.3, EGOUT + 0.2), (-1.2, EGOUT + 0.9), (-0.8, EGOUT + 2.0),
         (0.8, EGOUT + 2.0), (1.2, EGOUT + 0.9), (2.3, EGOUT + 0.2), (2.3, CORNICHE + 0.24)]
for a in (0.26, -0.15):
    poly("enduit", [P(MIL + x, z, a) for x, z in gable])
for (xa, za), (xb, zb) in zip(gable, gable[1:]):
    poly("moulure", [P(MIL + xa, za, 0.34), P(MIL + xb, zb, 0.34), P(MIL + xb, zb + 0.18, 0.34), P(MIL + xa, za + 0.18, 0.34)])
    poly("moulure", [P(MIL + xa, za + 0.18, -0.15), P(MIL + xb, zb + 0.18, -0.15), P(MIL + xb, zb + 0.18, 0.34), P(MIL + xa, za + 0.18, 0.34)])
for dx in (-0.55, 0.55):
    baie_cintree(MIL + dx - 0.25, MIL + dx + 0.25, EGOUT + 0.35, EGOUT + 1.05, 0.29, carreaux=False)
for x in (-2.3, 2.3):
    bloc("granit", MIL + x - 0.2, MIL + x + 0.2, CORNICHE + 0.24, EGOUT + 0.6, 0.0, 0.42)
    tour("granit", MIL + x, 0.21, [(0.22, EGOUT + 0.6), (0.02, EGOUT + 1.15)], 6)
bloc("granit", MIL - 0.95, MIL + 0.95, EGOUT + 2.0, EGOUT + 2.2, -0.35, 0.45)
tour("blanc", MIL, 0.05, [(0.5, EGOUT + 2.2), (0.5, EGOUT + 3.35), (0.66, EGOUT + 3.45), (0.5, EGOUT + 3.55)], 8)
for k in range(8):
    t = 2 * math.pi * (k + 0.5) / 8
    c = MIL + math.cos(t) * 0.48
    bloc("sombre", c - 0.08, c + 0.08, EGOUT + 2.45, EGOUT + 3.15, 0.05 + math.sin(t) * 0.48 - 0.04, 0.05 + math.sin(t) * 0.48 + 0.04)
tour("sombre", MIL, 0.05, [(0.55, EGOUT + 3.55), (0.4, EGOUT + 3.95), (0.14, EGOUT + 4.2), (0.04, EGOUT + 4.35),
                           (0.03, EGOUT + 5.3)], 8)
bloc("sombre", MIL - 0.4, MIL + 0.35, EGOUT + 4.95, EGOUT + 5.02, 0.035, 0.065)
poly("sombre", [P(MIL + 0.35, EGOUT + 4.85, 0.05), P(MIL + 0.6, EGOUT + 4.99, 0.05), P(MIL + 0.35, EGOUT + 5.12, 0.05)])

# ---------------------------------------------------------------- maison voisine (partie sud), volets taupe
poly("ivoire", [P(0, TERRASSE, 0.02), P(C0, TERRASSE, 0.02), P(C0, EGOUT, 0.02), P(0, EGOUT, 0.02)])
etages = max(2, int((EGOUT - TERRASSE - 0.3) / 2.75))
he = (EGOUT - TERRASSE - 0.2) / etages
for e in range(etages):
    z0 = TERRASSE + he * e + (0.2 if e == 0 else 0.75)
    z1 = min(z0 + 1.6, TERRASSE + he * (e + 1) - 0.3)
    for k in range(4):
        cx = C0 * (k + 0.5) / 4
        bloc("granit", cx - 0.55, cx + 0.55, z0 - 0.1, z1 + 0.14, 0.0, 0.07)
        bloc("vitre", cx - 0.43, cx + 0.43, z0, z1, 0.0, 0.09)
        bloc("bois", cx - 0.03, cx + 0.03, z0, z1, 0.08, 0.11)
        bloc("bois", cx - 0.43, cx + 0.43, z1 - 0.42, z1 - 0.36, 0.08, 0.11)
        for cote in (-1, 1):
            c = cx + cote * 0.78
            bloc("volet", c - 0.21, c + 0.21, z0, z1, 0.04, 0.1)
bloc("sombre", -0.1, C0, EGOUT - 0.1, EGOUT + 0.08, 0.0, 0.4)
bloc("granit", C0 - 0.08, C0 + 0.08, TERRASSE, EGOUT, 0.0, 0.14)

for nom, (v, f) in sacs.items():
    if f:
        maillage(col, "CASINO_" + nom, v, f, [M[nom]])

# année en façade (lue sur la photo)
cu = bpy.data.curves.new("CASINO_annee", "FONT")
cu.body, cu.size, cu.align_x, cu.extrude = "MDCCCLXIII", 0.34, "CENTER", 0.01
texte = bpy.data.objects.new("CASINO_annee", cu)
col.objects.link(texte)
texte.location = P(MIL, CORNICHE + 0.55, 0.29)
texte.rotation_euler = (math.pi / 2, 0, math.atan2(N.x, -N.y))  # face vers la rue
cu.materials.append(M["or"])

enregistrer()
print("RAPPORT casino longueur %.1f egout %.1f portique %.1f terrasse %.1f deplacees %d faces %d" %
      (L, EGOUT, FOND, TERRASSE, deplacees, sum(len(f) for _, f in sacs.values())))

# ---------------------------------------------------------------- vues de contrôle (après l'enregistrement)
sortie = sys.argv[sys.argv.index("--") + 1] if len(sys.argv) > sys.argv.index("--") + 1 else None
if sortie:
    scene = bpy.context.scene
    credit(scene)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.render.resolution_x, scene.render.resolution_y = 1280, 860
    cam = bpy.data.cameras.new("V")
    cam.lens = 24
    oc = bpy.data.objects.new("V", cam)
    scene.collection.objects.link(oc)
    scene.camera = oc

    def vue(nom, pos, cible):
        oc.location = pos
        oc.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        scene.render.image_settings.file_format = "JPEG"
        scene.render.filepath = f"{sortie}/{nom}.jpg"
        bpy.ops.render.render(write_still=True)

    vue("CASINO_photo", P(-5.0, FOND + 1.3, 11.0), P(14.0, FOND + 5.4, 0.0))
    vue("CASINO_face", P(L / 2, FOND + 6.0, 21.0), P(L / 2, FOND + 6.2, 0.0))
    vue("CASINO_sous", P(1.6, FOND + 1.6, 1.7), P(14.0, FOND + 2.4, 1.5))
