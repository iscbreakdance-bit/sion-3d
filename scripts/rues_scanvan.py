"""Collection 60_RUES_SCANVAN : objets de rue réels du parcours ScanVan 2020 (avenue Ritz, rue Mathieu-Schiner, rue de la Tour, rue de Savièse).
Positions MESURÉES dans le nuage de points (scanvan_nuage.py, scanvan_camera.py) ; hauteur mesurée pour les mâts et panneaux, ESTIMÉE pour le reste ; type reconnu sur les photos à 360°.
Source : ScanVan, EPFL et HES-SO Valais, CC BY 4.0. Diamètres et détails ESTIMÉS sur les photos. Orientation des feux et panneaux : vers le point de vue
où leur face est visible, donc approchée. Les lampadaires posés « au jugé » le long du parcours (37 et 19) sont retirés : ceux-ci les remplacent.
creneau.sh rues_scanvan.py <dossier> [vues=RS_ritz,...] : images, rien enregistré.   creneau.sh rues_scanvan.py enregistrer : enregistre."""
import csv
import gc
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, credit, enregistrer, maillage, sol_bvh, sol_chaussee  # noqa: E402

NOM = "60_RUES_SCANVAN"
CAT = ICI.parent / "07_SUIVI/catalogue_assets"
OBJ = list(csv.DictReader((CAT / "SCANVAN_OBJETS_POSITIONS_2026-12-31.csv").open()))
TRACE = [Vector((float(a), float(b))) for a, b, _ in csv.reader((CAT / "scanvan_trace_camera.csv").open())]
if NOM in bpy.data.collections:
    bpy.data.batch_remove(list(bpy.data.collections[NOM].objects))
    col = bpy.data.collections[NOM]
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)

MAT = {k: couleur("SV " + k, *v) for k, v in {
    "gris": ((0.42, 0.44, 0.45), 0.45, 0.04), "noir": ((0.03, 0.032, 0.035), 0.5, 0.05), "globe": ((0.93, 0.93, 0.9), 0.25, 0.01),
    "verre": ((0.75, 0.78, 0.76), 0.12, 0.02), "bleu": ((0.02, 0.10, 0.45), 0.4, 0.02), "blanc": ((0.9, 0.9, 0.9), 0.5, 0.02),
    "rouge": ((0.62, 0.02, 0.02), 0.4, 0.02), "jaune": ((0.9, 0.55, 0.01), 0.45, 0.02), "vert_feu": ((0.02, 0.55, 0.25), 0.3, 0.02),
    "caoutchouc": ((0.05, 0.05, 0.05), 0.95, 0.05), "pierre": ((0.52, 0.50, 0.46), 0.95, 0.10)}.items()}
NMAT = list(MAT)


class Piece:
    """Accumule des volumes simples puis en fait un maillage partagé ; axe +X = face avant."""

    def __init__(s):
        s.V, s.F, s.I = [], [], []

    def tour(s, profil, mat, n=12, c=(0, 0)):
        b0 = len(s.V)
        for z, r in profil:
            s.V += [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
        for i in range(len(profil) - 1):
            for k in range(n):
                k2 = (k + 1) % n
                s.F.append([b0 + i * n + k, b0 + i * n + k2, b0 + (i + 1) * n + k2, b0 + (i + 1) * n + k])
                s.I.append(NMAT.index(mat))
        s.F += [[b0 + k for k in reversed(range(n))], [b0 + (len(profil) - 1) * n + k for k in range(n)]]
        s.I += [NMAT.index(mat)] * 2

    def boule(s, x, y, z, r, mat, n=16):
        s.tour([(z - r * math.cos(math.pi * i / 10), max(0.004, r * math.sin(math.pi * i / 10))) for i in range(11)], mat, n, (x, y))

    def prisme(s, pts, x0, x1, mat):
        """Contour (y, z) extrudé de x0 à x1."""
        b, n = len(s.V), len(pts)
        s.V += [(x0, y, z) for y, z in pts] + [(x1, y, z) for y, z in pts]
        s.F += [[b + i for i in reversed(range(n))], [b + n + i for i in range(n)]] + [[b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i] for i in range(n)]
        s.I += [NMAT.index(mat)] * (n + 2)

    def boite(s, x, y, z, dx, dy, dz, mat):
        s.prisme([(y - dy / 2, z), (y + dy / 2, z), (y + dy / 2, z + dz), (y - dy / 2, z + dz)], x - dx / 2, x + dx / 2, mat)

    def disque(s, y, z, r, x0, x1, mat, n=24):
        s.prisme([(y + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)], x0, x1, mat)

    def tube(s, pts, r, mat, n=8):
        b0 = len(s.V)
        for i, p in enumerate(pts):
            t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
            u = t.cross(Vector((0.3, 0.95, 0.05))).normalized()
            w = t.cross(u)
            s.V += [tuple(Vector(p) + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w)) for k in range(n)]
        for i in range(len(pts) - 1):
            for k in range(n):
                k2 = (k + 1) % n
                s.F.append([b0 + i * n + k, b0 + i * n + k2, b0 + (i + 1) * n + k2, b0 + (i + 1) * n + k])
                s.I.append(NMAT.index(mat))

    def texte(s, txt, y, z, h, x, mat):
        c = bpy.data.curves.new("t", "FONT")
        c.body, c.size, c.align_x, c.align_y, c.resolution_u = txt, h * 1.35, "CENTER", "CENTER", 2
        o = bpy.data.objects.new("t", c)
        me = o.to_mesh()
        b = len(s.V)
        s.V += [(x, y + v.co.x, z + v.co.y) for v in me.vertices]
        s.F += [[b + i for i in p.vertices] for p in me.polygons]
        s.I += [NMAT.index(mat)] * len(me.polygons)
        o.to_mesh_clear()
        bpy.data.objects.remove(o)
        bpy.data.curves.remove(c)

    def maille(s, nom, lisse=("globe",)):
        o = maillage(col, nom, s.V, s.F, [MAT[k] for k in NMAT], s.I)
        me = o.data
        bpy.data.objects.remove(o)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = NMAT[p.material_index] in lisse
        return me


def globes(n):
    p = Piece()
    p.tour([(0, 0.075), (0.9, 0.075), (0.92, 0.05), (4.25, 0.045), (4.36, 0.07)], "gris")
    p.tour([(4.33, 0.10), (4.42, 0.12)], "gris")
    if n == 3:
        p.boule(0, 0, 4.60, 0.21, "globe")
        bras = [math.radians(a) for a in (0, 180)]
    else:
        bras = [math.radians(a) for a in (0, 180)]
    for a in bras:  # bras en col de cygne : descend du mât puis remonte sous le globe
        ca, sa = math.cos(a), math.sin(a)
        p.tube([(ca * r, sa * r, z) for r, z in ((0.03, 3.95), (0.12, 3.72), (0.30, 3.62), (0.46, 3.72), (0.52, 3.95))], 0.022, "gris")
        p.tour([(3.93, 0.09), (4.0, 0.11)], "gris", c=(ca * 0.52, sa * 0.52))
        p.boule(ca * 0.52, sa * 0.52, 4.19, 0.21, "globe")
    return p


def lanterne():
    p = Piece()
    p.tour([(0, 0.17), (0.12, 0.17), (0.16, 0.12), (0.75, 0.11), (0.80, 0.14), (0.86, 0.09), (1.0, 0.055), (3.25, 0.04), (3.32, 0.08), (3.40, 0.05)], "noir")
    p.tour([(3.42, 0.10), (3.80, 0.19)], "verre", 6)
    for k in range(6):
        a = 2 * math.pi * k / 6
        p.tube([(0.10 * math.cos(a), 0.10 * math.sin(a), 3.40), (0.195 * math.cos(a), 0.195 * math.sin(a), 3.80)], 0.012, "noir", 4)
    p.tour([(3.80, 0.23), (3.84, 0.23), (4.0, 0.09), (4.05, 0.09), (4.12, 0.05), (4.2, 0.012)], "noir", 6)
    return p


def cone():
    p = Piece()
    p.tour([(0, 0.12), (0.6, 0.12), (0.62, 0.095), (4.1, 0.055), (4.3, 0.075)], "noir")
    p.tour([(4.3, 0.09), (4.72, 0.24)], "verre", 16)
    p.tour([(4.72, 0.25), (4.80, 0.25)], "gris", 16)
    return p


def parasol(sens_unique=False):
    p = Piece()
    p.tour([(0, 0.07), (0.8, 0.07), (0.82, 0.05), (3.45, 0.045), (3.5, 0.09)], "gris")
    p.tour([(3.5, 0.10), (4.18, 0.20)], "globe", 16)
    p.tour([(4.18, 0.42), (4.24, 0.42), (4.32, 0.20), (4.36, 0.05)], "gris", 20)
    if sens_unique:
        p.boite(0.07, 0, 1.85, 0.02, 0.60, 0.60, "blanc")
        p.boite(0.085, 0, 1.88, 0.02, 0.54, 0.54, "bleu")
        p.prisme([(-0.035, 1.95), (0.035, 1.95), (0.035, 2.20), (0.12, 2.20), (0, 2.36), (-0.12, 2.20), (-0.035, 2.20)], 0.095, 0.10, "blanc")
    return p


def mat_crosse(h, tete=True):
    p = Piece()
    p.tour([(0, 0.11), (1.2, 0.10), (h - 0.9 if tete else h, 0.06)], "gris")
    if tete:
        p.tube([(0, 0, h - 0.95), (0.05, 0, h - 0.5), (0.3, 0, h - 0.15), (0.8, 0, h), (1.4, 0, h + 0.03)], 0.04, "gris")
        p.boite(1.65, 0, h - 0.05, 0.7, 0.26, 0.12, "gris")
        p.boite(1.65, 0, h - 0.065, 0.55, 0.2, 0.02, "verre")
    return p


def boitier(p, x, z, coul=("rouge", "jaune", "vert_feu")):
    p.boite(x, 0, z, 0.16, 0.30, 0.90, "noir")
    for i, c in enumerate(coul):
        p.disque(0, z + 0.73 - 0.28 * i, 0.10, x + 0.08, x + 0.09, c, 16)
        p.tube([(x + 0.08, -0.11, z + 0.77 - 0.28 * i), (x + 0.22, -0.09, z + 0.80 - 0.28 * i), (x + 0.22, 0.09, z + 0.80 - 0.28 * i), (x + 0.08, 0.11, z + 0.77 - 0.28 * i)], 0.012, "noir", 4)


def feu(h=4.0):
    p = Piece()
    p.boite(0, 0, 0, 0.35, 0.35, 0.05, "pierre")
    p.tour([(0, 0.055), (h, 0.055)], "gris")
    boitier(p, 0.17, h - 1.15)
    p.boite(0.02, 0.32, h - 1.0, 0.14, 0.22, 0.62, "noir")  # feu piéton de côté
    p.boite(0.08, 0, 1.0, 0.09, 0.10, 0.18, "jaune")  # bouton piéton
    return p


def balise(cedez=True):
    p = Piece()
    for i in range(6):
        p.tour([(0.12 + 0.15 * i, 0.10), (0.27 + 0.15 * i, 0.10)], "jaune" if i % 2 else "noir", 16)
    p.tour([(0, 0.14), (0.12, 0.13)], "noir", 16)
    p.tour([(1.02, 0.03), (3.3, 0.03)], "gris", 8)
    p.disque(0, 1.95, 0.30, 0.03, 0.045, "blanc")
    p.disque(0, 1.95, 0.275, 0.045, 0.055, "bleu")
    c = math.sqrt(0.5)  # flèche vers le bas à droite
    f = [(-0.17, -0.03), (0.05, -0.03), (0.05, -0.11), (0.2, 0), (0.05, 0.11), (0.05, 0.03), (-0.17, 0.03)]
    p.prisme([((a * c + b * c), 1.95 + (-a * c + b * c)) for a, b in f], 0.055, 0.06, "blanc")
    p.boite(0.04, 0, 2.45, 0.02, 0.55, 0.60, "blanc")
    p.boite(0.055, 0, 2.475, 0.02, 0.50, 0.55, "bleu")
    p.prisme([(-0.2, 2.53), (0.2, 2.53), (0, 2.95)], 0.065, 0.07, "blanc")
    p.prisme([(-0.05, 2.58), (0.05, 2.58), (0.03, 2.78), (-0.03, 2.78)], 0.07, 0.075, "noir")
    return p


def panneau(genre, h):
    p = Piece()
    p.tour([(0, 0.03), (h, 0.03)], "gris", 8)
    z = h - 0.35
    if genre == "parking":
        p.boite(0.04, 0, h - 0.62, 0.02, 0.5, 0.6, "blanc")
        p.boite(0.055, 0, h - 0.60, 0.02, 0.46, 0.56, "bleu")
        p.texte("P", 0, h - 0.32, 0.36, 0.068, "blanc")
        p.boite(0.04, 0, h - 1.05, 0.02, 0.5, 0.36, "blanc")
    elif genre == "stationnement":
        p.boite(0.04, 0, h - 0.85, 0.02, 0.5, 0.8, "blanc")
        p.disque(0, h - 0.40, 0.2, 0.05, 0.06, "rouge")
        p.disque(0, h - 0.40, 0.155, 0.06, 0.065, "bleu")
        p.prisme([(-0.14, h - 0.29), (-0.11, h - 0.26), (0.14, h - 0.51), (0.11, h - 0.54)], 0.065, 0.07, "rouge")
    elif genre == "obligation":
        p.disque(0, z, 0.30, 0.04, 0.05, "blanc")
        p.disque(0, z, 0.275, 0.05, 0.06, "bleu")
        p.prisme([(-0.16, z - 0.04), (0.04, z - 0.04), (0.04, z - 0.13), (0.2, z), (0.04, z + 0.13), (0.04, z + 0.04), (-0.16, z + 0.04)], 0.06, 0.065, "blanc")
    else:  # interdiction (cercle rouge, fond blanc)
        p.disque(0, z, 0.30, 0.04, 0.05, "rouge")
        p.disque(0, z, 0.22, 0.05, 0.06, "blanc")
        if genre == "tourner":
            p.prisme([(-0.12, z + 0.02), (-0.02, z + 0.12), (-0.02, z + 0.05), (0.09, z + 0.05), (0.09, z - 0.13), (0.03, z - 0.13), (0.03, z - 0.01), (-0.02, z - 0.01), (-0.02, z - 0.08)], 0.06, 0.065, "noir")
            p.prisme([(-0.18, z + 0.14), (-0.14, z + 0.18), (0.18, z - 0.14), (0.14, z - 0.18)], 0.065, 0.07, "rouge")
    return p


def fleches():
    """Panneaux directionnels du n° 5, lus sur la photo : « Lausanne » et « La Planta »."""
    p = Piece()
    for z, txt, fond, encre, l in ((3.15, "Lausanne", "bleu", "blanc", 1.15), (2.78, "La Planta  P", "blanc", "noir", 1.15)):
        c = [(-l, z), (-l + 0.18, z - 0.16), (-0.02, z - 0.16), (-0.02, z + 0.16), (-l + 0.18, z + 0.16)]
        p.prisme(c, 0.05, 0.07, "blanc" if fond == "bleu" else "noir")
        m = (-0.55, z)
        p.prisme([(m[0] + (a - m[0]) * 0.965, m[1] + (b - m[1]) * 0.87) for a, b in c], 0.07, 0.075, fond)
        p.texte(txt, -0.52, z, 0.15, 0.078, encre)
    return p


def arret():
    p = Piece()
    for y in (-0.33, 0.33):
        p.tour([(0, 0.20), (0.1, 0.20), (0.11, 0.05)], "caoutchouc", 16, (0, y))
        p.tour([(0.1, 0.022), (2.9, 0.022)], "gris", 8, (0, y))
    p.boite(0, 0, 2.88, 0.05, 0.70, 0.05, "gris")
    for z0, dz in ((2.35, 0.5), (0.95, 1.05)):
        p.boite(0, 0, z0, 0.03, 0.62, dz, "jaune")
        p.boite(0.018, 0, z0 + dz * 0.08, 0.01, 0.56, dz * (0.45 if dz < 0.6 else 0.80), "blanc")
    return p


def monument():
    """Socle à quatre marches, piédestal et figure debout (volume simplifié : la statue est à reprendre sur photo)."""
    p = Piece()
    for i in range(4):
        c = 3.3 - 0.55 * i
        p.boite(0, 0, 0.17 * i, c, c, 0.17, "pierre")
    p.boite(0, 0, 0.68, 1.25, 1.25, 0.25, "pierre")
    p.boite(0, 0, 0.93, 0.95, 0.95, 1.05, "pierre")
    p.boite(0, 0, 1.98, 1.15, 1.15, 0.14, "pierre")
    p.tour([(2.12, 0.34), (2.4, 0.33), (3.0, 0.24), (3.25, 0.27), (3.5, 0.25), (3.6, 0.10), (3.66, 0.09)], "pierre", 14)
    p.boule(0, 0, 3.80, 0.14, "pierre")
    return p


def borne():
    p = Piece()
    p.tour([(0, 0.17), (0.62, 0.13), (0.70, 0.10), (0.73, 0.04)], "pierre", 14)
    return p


def conteneur_noir():
    p = Piece()
    p.tour([(0, 0.75), (0.03, 0.75)], "pierre", 24)
    p.tour([(0.03, 0.36), (1.12, 0.36), (1.18, 0.30)], "noir", 24)
    p.boite(0.36, 0, 0.72, 0.06, 0.42, 0.22, "gris")
    return p


def conteneur_rond():
    p = Piece()
    p.tour([(0, 0.80), (0.95, 0.80)], "gris", 28)
    p.tour([(0.95, 0.84), (1.05, 0.84), (1.28, 0.30), (1.30, 0.10)], "caoutchouc", 28)
    p.tour([(1.30, 0.03), (1.52, 0.03)], "gris", 8)
    return p


def banc_pierre():
    p = Piece()
    for y in (-0.6, 0.6):
        p.boite(0, y, 0, 0.38, 0.22, 0.38, "pierre")
    p.boite(0, 0, 0.38, 0.48, 1.9, 0.13, "pierre")
    return p


def arceau_velo():
    p = Piece()
    p.tube([(-0.32, 0, 0), (-0.32, 0, 0.74), (-0.27, 0, 0.80), (0.27, 0, 0.80), (0.32, 0, 0.74), (0.32, 0, 0)], 0.022, "gris")
    p.tube([(-0.32, 0, 0.42), (0.32, 0, 0.42)], 0.016, "gris")
    return p


SIMPLES = {"borne": borne, "conteneur_noir": conteneur_noir, "conteneur_rond": conteneur_rond, "banc_pierre": banc_pierre, "arceau_velo": arceau_velo}
GENRE = {98: "parking", 173: "obligation", 176: "stationnement", 184: "tourner", 266: "obligation", 282: "interdiction"}
MODELE = {"globes3": lambda n, h: globes(3), "globes2": lambda n, h: globes(2), "lanterne": lambda n, h: lanterne(), "cone": lambda n, h: cone(),
          "parasol": lambda n, h: parasol(n == 171), "balise_ilot": lambda n, h: balise(), "feu": lambda n, h: feu(), "arret_bus": lambda n, h: arret(),
          "monument": lambda n, h: monument(), "mat_crosse": lambda n, h: mat_crosse(h, h > 8 and n not in (276,)), "panneau": lambda n, h: panneau(GENRE[n], h)}

MODELE.update({k: (lambda n, h, f=f: f()) for k, f in SIMPLES.items()})

# 1) lampadaires posés au jugé le long du parcours : retirés
pres = lambda x, y, r: any((x - t.x) ** 2 + (y - t.y) ** 2 < r * r for t in TRACE)  # noqa: E731
retires = 0
for o in [o for n in ("37_LAMPADAIRES", "19_NATURE_MOBILIER") for o in bpy.data.collections[n].objects if o.name.startswith("Lampadaire")]:
    if o.name.startswith("Lampadaire_"):
        if pres(o.location.x, o.location.y, 14):
            bpy.data.objects.remove(o)
            retires += 1
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    vu, blocs = set(), []
    for v0 in bm.verts:
        if v0.index in vu:
            continue
        pile, bloc = [v0], []
        vu.add(v0.index)
        while pile:
            v = pile.pop()
            bloc.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in vu:
                    vu.add(w.index)
                    pile.append(w)
        zs = [v.co.z for v in bloc]
        blocs.append((sum(v.co.x for v in bloc) / len(bloc), sum(v.co.y for v in bloc) / len(bloc), max(zs) - min(zs), bloc))
    mats_ = [(x, y) for x, y, h, _ in blocs if h > 3.0 and pres(x, y, 14)]
    oter = [v for x, y, _, b in blocs if any(math.hypot(x - a, y - c) < 1.2 for a, c in mats_) for v in b]
    if oter:
        bmesh.ops.delete(bm, geom=oter, context="VERTS")
        bm.to_mesh(o.data)
        retires += len(mats_)
    bm.free()
print("RAPPORT lampadaires au jugé retirés", retires, flush=True)

# 2) objets relevés
sol = sol_chaussee(sol_bvh())
mailles, ecarts = {}, []


def poser(me, nom, x, y, z, cap):
    o = bpy.data.objects.new(nom, me)
    o.location, o.rotation_euler = (x, y, z), (0, 0, math.radians(cap))
    col.objects.link(o)


for r in OBJ:
    n, t, x, y, h, cap = int(r["n"]), r["type"], float(r["x_scene"]), float(r["y_scene"]), float(r["hauteur_mesuree_m"]), float(r["cap_vers_camera_deg"])
    z = sol(x, y)
    if z is None:
        print("RAPPORT sans sol", n, t)
        continue
    ecarts.append((round(z - float(r["z_sol"]), 2), n))
    # Le relevé ScanVan penche (jusqu'à 7,4 m d'écart avec swissALTI3D, vérifié le 31.12) : seule la position en plan sert, la hauteur vient du sol de la maquette.
    cle = t if t in ("globes3", "globes2", "lanterne", "cone", "balise_ilot", "feu", *SIMPLES) else f"{t}_{n}"
    if cle not in mailles:
        mailles[cle] = MODELE[t](n, h).maille("SV_" + cle)
    # bras des globes le long de la rue (perpendiculaire au regard) ; crosses vers la chaussée, donc vers la caméra
    poser(mailles[cle], f"SV_{cle}_{n}", x, y, z, cap + (90 if t.startswith("globes") else 0))
    if n == 5:
        poser(fleches().maille("SV_fleches"), "SV_fleches_5", x, y, z, cap)
    if n in (123, 161):  # interdiction de tourner fixée au mât
        poser(panneau("tourner", 3.2).maille(f"SV_tourner_{n}"), f"SV_tourner_{n}", x + 0.09 * math.cos(math.radians(cap)), y + 0.09 * math.sin(math.radians(cap)), z, cap)
    if n in (255, 276):  # mât qui porte aussi un feu
        p = Piece()
        boitier(p, 0.2, 2.75)
        poser(p.maille(f"SV_feu_mat_{n}"), f"SV_feu_mat_{n}", x, y, z, cap)
ecarts.sort()
print("RAPPORT", len(col.objects), "objets,", sum(len(o.data.polygons) for o in col.objects), "faces affichées,", len({o.data.name for o in col.objects}), "maillages", flush=True)
print("RAPPORT sol de la scène moins sol mesuré (m) : min", ecarts[0], "médiane", ecarts[len(ecarts) // 2], "max", ecarts[-1], flush=True)
if "enregistrer" in sys.argv:
    enregistrer()
    print("RAPPORT enregistré", flush=True)
    sys.exit(0)

arg = sys.argv[sys.argv.index("--") + 1:]
sortie = Path(arg[0])
sortie.mkdir(parents=True, exist_ok=True)
VUES = {"RS_ritz": ((-182.5, 419.5), (-200, 411), 2.0, 20), "RS_savoie": ((-352, 338), (-372, 342), 2.0, 20), "RS_lanternes": ((-222, 345), (-227, 366), 1.8, 22),
        "RS_schiner": ((-162, 391), (-178, 409), 1.8, 22), "RS_monument": ((-172, 310), (-182, 299.4), 1.9, 24)}
choix = next((a[5:].split(",") for a in arg if a.startswith("vues=")), list(VUES)[:3])
import details_villages as dv  # noqa: E402

dv.NOM = NOM
dv.BATIMENTS = (*dv.BATIMENTS, "37_LAMPADAIRES", "19_NATURE_MOBILIER", "33_MOBILIER_OSM", "38_DETAILS_RUE",
                "18_FACADES", "54_MENUISERIES", "35_PAVAGE", "34_MARQUAGES", "39_BORDURES_LIGNES", "31_MURS_OSM")
HAUT = {n: (sol(*VUES[n][0]), sol(*VUES[n][1])) for n in choix}
del sol  # deux arbres de recherche de plusieurs millions de faces, inutiles au rendu
gc.collect()
dv.alleger({n: (VUES[n][1], 30) for n in choix})  # 120 m autour de chaque cible (680 m avant : 17,4 Go)
dv.vider()
sc = bpy.context.scene
credit(sc)
sc.render.stamp_note_text += " · ScanVan, EPFL et HES-SO Valais, CC BY 4.0"
cam = bpy.data.cameras.new("V_sv")
cam.clip_end = 20000
oc = bpy.data.objects.new("V_sv", cam)
sc.collection.objects.link(oc)
sc.camera = oc
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples = "CPU", 16
sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "512"
sc.view_settings.exposure += 0.6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 640, 100
sc.render.image_settings.file_format = "JPEG"
for nom in choix:
    (x, y), (bx, by), h, lens = VUES[nom]
    p, b = Vector((x, y, HAUT[nom][0] + h)), Vector((bx, by, HAUT[nom][1] + 2.3))
    oc.location, cam.lens = p, lens
    oc.rotation_euler = (b - p).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(sortie / f"{nom}.jpg")
    bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", sc.render.filepath, flush=True)
print("RAPPORT contrôle terminé, rien enregistré", flush=True)
print("RESULTAT=OK", flush=True)
