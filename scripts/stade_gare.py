"""Collections 50_STADE_TOURBILLON et 51_GARE_CFF : tribunes du stade, mâts ; gare (habillage des façades, marquises,
quais, abri de quai), rails et traverses, caténaire, trains à quai. Relançable (les deux collections sont vidées puis refaites).

Sources : emprises et voies OpenStreetMap (ODbL, © OpenStreetMap contributors) ; hauteurs des tribunes lues dans
swissSURFACE3D (© swisstopo) ; formes et couleurs d'après les photos de 01_REFERENCES/PHOTOS_OUVRAGES (SOURCES.csv, CC BY / CC BY-SA).
SUPPOSÉ (pas de cote publiée) : rangs de gradins, hauteur des mâts (35 m), longueur du quai central, détails de la gare,
gabarits de trains simplifiés (rame régionale, train à deux étages, locomotive, wagons couverts), sans logo.
Les volumes officiels qui remplissaient les tribunes et l'abri de quai sont déplacés dans 90_REMPLACES (masquée), pas supprimés.
Usage : creneau.sh stade_gare.py [rendus]"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

Z = Vector((0, 0, 1))
sol = sol_bvh()
RAPPORT = []
COUL = {  # nom : (rgb, rugosité)
    "beton": ((0.55, 0.53, 0.50), 0.85), "beton_clair": ((0.70, 0.69, 0.66), 0.8), "blanc": ((0.86, 0.86, 0.84), 0.6),
    "metal": ((0.27, 0.29, 0.31), 0.4), "toit_clair": ((0.66, 0.68, 0.70), 0.35), "siege_rouge": ((0.62, 0.05, 0.04), 0.5),
    "siege_gris": ((0.20, 0.21, 0.23), 0.5), "solaire": ((0.03, 0.04, 0.09), 0.2), "vitrage": ((0.03, 0.06, 0.09), 0.08),
    "pierre": ((0.52, 0.52, 0.50), 0.8), "rouge_gare": ((0.72, 0.20, 0.12), 0.8), "rose_gare": ((0.74, 0.42, 0.33), 0.8),
    "cadre": ((0.78, 0.77, 0.73), 0.6), "fleurs": ((0.16, 0.36, 0.10), 0.9), "fleurs_rouges": ((0.75, 0.10, 0.08), 0.8),
    "noir": ((0.02, 0.02, 0.02), 0.4), "cff_rouge": ((0.85, 0.02, 0.02), 0.4), "cff_bleu": ((0.05, 0.12, 0.45), 0.4),
    "quai": ((0.30, 0.30, 0.31), 0.9), "toit_quai": ((0.22, 0.23, 0.24), 0.6), "bois": ((0.40, 0.26, 0.14), 0.7),
    "rail": ((0.30, 0.25, 0.22), 0.35), "traverse": ((0.47, 0.46, 0.43), 0.9), "cable": ((0.08, 0.08, 0.08), 0.5),
    "mat_gris": ((0.36, 0.40, 0.38), 0.6), "train_blanc": ((0.88, 0.88, 0.86), 0.35), "train_toit": ((0.30, 0.31, 0.33), 0.5),
    "train_rouge": ((0.80, 0.03, 0.03), 0.35), "train_noir": ((0.03, 0.04, 0.05), 0.15), "chassis": ((0.10, 0.10, 0.11), 0.6),
    "wagon_brun": ((0.36, 0.20, 0.13), 0.8),
}


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


def zsol(p, defaut=None):
    z = sol(p[0], p[1])
    return defaut if z is None else z


class Lot:
    def __init__(self, nom, prefixe):
        if nom in bpy.data.collections:
            self.col = bpy.data.collections[nom]
            bpy.data.batch_remove(list(self.col.objects))
        else:
            self.col = bpy.data.collections.new(nom)
            bpy.context.scene.collection.children.link(self.col)
        self.prefixe, self.sacs = prefixe, {}

    def face(self, mat, pts, vers=None):
        pts = [Vector(p) for p in pts]
        if vers is not None and (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(vers) < 0:
            pts.reverse()
        v, f = self.sacs.setdefault(mat, ([], []))
        f.append(list(range(len(v), len(v) + len(pts))))
        v.extend(tuple(p) for p in pts)

    def double(self, mat, pts):
        self.face(mat, pts, Z)
        self.face(mat, [Vector(p) - Z * 0.04 for p in pts], -Z)

    def pave(self, mat, p0, a, b, c):
        p0, a, b, c = Vector(p0), Vector(a), Vector(b), Vector(c)
        if a.cross(b).dot(c) < 0:
            a, b = b, a
        for q in ((p0, p0 + b, p0 + a + b, p0 + a), (p0 + c, p0 + a + c, p0 + a + b + c, p0 + b + c),
                  (p0, p0 + a, p0 + a + c, p0 + c), (p0 + b, p0 + b + c, p0 + a + b + c, p0 + a + b),
                  (p0, p0 + c, p0 + b + c, p0 + b), (p0 + a, p0 + a + b, p0 + a + b + c, p0 + a + c)):
            self.face(mat, q)

    def barre(self, mat, a, b, r, n=6, r2=None):
        a, b = Vector(a), Vector(b)
        axe = (b - a).normalized()
        u = axe.orthogonal().normalized()
        w = axe.cross(u)
        an = [[p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * rr for k in range(n)]
              for p, rr in ((a, r), (b, r if r2 is None else r2))]
        for k in range(n):
            k2 = (k + 1) % n
            self.face(mat, [an[0][k], an[0][k2], an[1][k2], an[1][k]])
        self.face(mat, an[1])
        self.face(mat, an[0][::-1])

    def finir(self):
        n = 0
        for nom, (v, f) in self.sacs.items():
            rgb, rug = COUL[nom]
            maillage(self.col, f"{self.prefixe}_{nom}", v, f, [couleur("Ouvrage " + nom, rgb, rug, 0.05)], [0] * len(f))
            n += len(f)
        return n


def dedans_np(x, y, poly):
    r = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if y0 != y1:
            r ^= ((y0 > y) != (y1 > y)) & (x < x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return r


SAUTER = {"01_TERRAIN_PHOTO_ACTUEL", "11_TERRAIN_NAVIGATION_LEGER", "13_TERRAIN_SECTEUR_1M", "19_NATURE_MOBILIER", "46_PLANTES",
          "29_OSM_COMMUNE", "49_OUVRAGES", "50_STADE_TOURBILLON", "51_GARE_CFF", "90_REMPLACES", "10_VEGETATION_ORTHOPHOTO_APPROX"}


def retirer_volumes(polys, z_bas, quoi):
    """Déplace dans 90_REMPLACES (masquée) les faces dont le centre est dans un polygone et au-dessus de z_bas."""
    c90 = bpy.data.collections.get("90_REMPLACES")
    if c90 is None:
        c90 = bpy.data.collections.new("90_REMPLACES")
        bpy.context.scene.collection.children.link(c90)
    c90.hide_render = c90.hide_viewport = True
    xs, ys = [x for p in polys for x, _ in p], [y for p in polys for _, y in p]
    total, noms = 0, []
    for col in bpy.data.collections:
        if col.name in SAUTER:
            continue
        for o in list(col.objects):
            if o.type != "MESH" or not len(o.data.polygons):
                continue
            mw = o.matrix_world
            cs = [mw @ Vector(c) for c in o.bound_box]
            if (max(c.x for c in cs) < min(xs) or min(c.x for c in cs) > max(xs)
                    or max(c.y for c in cs) < min(ys) or min(c.y for c in cs) > max(ys)):
                continue
            me, n = o.data, len(o.data.polygons)
            cen = np.empty(n * 3)
            me.polygons.foreach_get("center", cen)
            m4 = np.array(mw)
            w = cen.reshape(-1, 3) @ m4[:3, :3].T + m4[:3, 3]
            masque = np.zeros(n, bool)
            for p in polys:
                masque |= dedans_np(w[:, 0], w[:, 1], p)
            masque &= w[:, 2] > z_bas
            k = int(masque.sum())
            if not k:
                continue
            if me.users > 1:
                RAPPORT.append(f"{quoi} : {o.name} laissé (maillage partagé)")
                continue
            d = o.copy()
            d.data = me.copy()
            d.name = "REMPLACE_" + o.name
            c90.objects.link(d)
            for obj, garder in ((d, masque), (o, ~masque)):
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~garder)[0]], context="FACES")
                bm.to_mesh(obj.data)
                bm.free()
            total += k
            noms.append(f"{col.name}/{o.name}:{k}")
    arbres = []
    for c in ("19_NATURE_MOBILIER", "46_PLANTES"):
        if c in bpy.data.collections:
            for o in bpy.data.collections[c].objects:
                x, y = o.location.x, o.location.y
                if min(xs) < x < max(xs) and min(ys) < y < max(ys) and any(
                        dedans_np(np.array([x]), np.array([y]), p)[0] for p in polys):
                    arbres.append(o)
    na = len(arbres)
    if arbres:
        bpy.data.batch_remove(arbres)
    RAPPORT.append(f"{quoi} : {total} faces déplacées dans 90_REMPLACES ({'; '.join(noms[:12])}) ; {na} arbres retirés")


# =================================================================== GARE : mesures sur la scène (avant toute modification)
O = Vector((-133.6, -437.5, 0))
T = Vector((0.9747, 0.2235, 0)).normalized()
NS = Vector((T.y, -T.x, 0))  # vers les voies (sud)
ZG = float(np.median([zsol(O + T * s) for s in range(-50, 51, 10)]))
for nom_col in ("50_STADE_TOURBILLON", "51_GARE_CFF"):
    if nom_col in bpy.data.collections:
        bpy.data.batch_remove(list(bpy.data.collections[nom_col].objects))
cr = bpy.data.collections.get("52_GARE_ROUTIERE")
if cr:
    cr.hide_viewport = True
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene


def G(s, n, h=0.0):
    r = O + T * s + NS * n
    return Vector((r.x, r.y, ZG + h))


SEG = {"ouest": (-52.0, 0.3), "centre": (0.3, 21.9), "est": (21.9, 52.7)}


def mur(s0, s1, nord, h, defaut):
    """droite n(s) du mur (ajustée sur des rayons lancés vers la façade)."""
    ss, ns = [], []
    for s in np.arange(s0 + 2.5, s1 - 2.4, 1.0):
        dep = G(s, -24.0 if nord else 13.0, h)
        ok, loc, *_ = scene.ray_cast(dg, dep, NS if nord else -NS, distance=34.0 if nord else 12.0)
        if ok:
            ss.append(s)
            ns.append((loc - O).dot(NS))
    if len(ns) >= 6:
        ns, ss = np.array(ns), np.array(ss)
        bon = np.abs(ns - np.median(ns)) < 1.5
        if bon.sum() >= 6:
            a, b = np.polyfit(ss[bon], ns[bon], 1)
            if abs(a) < 0.06 and abs(np.median(ns) - defaut) < 4:
                return (float(a), float(b)), int(bon.sum())
    return (0.0, defaut), 0


def egout(s0, s1, mn, ms, defaut):
    hs = []
    for s in np.arange(s0 + 3, s1 - 2.9, 2.0):
        for f in (0.12, 0.88):
            n = (mn[0] * s + mn[1]) * (1 - f) + (ms[0] * s + ms[1]) * f
            ok, loc, *_ = scene.ray_cast(dg, G(s, n, 60), -Z, distance=70)
            if ok:
                hs.append(loc.z - ZG)
    h = float(np.median(hs)) if len(hs) >= 4 else defaut
    return h if 5.5 < h < 20 else defaut


MURS = {}
for nom, (s0, s1) in SEG.items():
    hr = 9.0 if nom == "centre" else 5.8
    mn, kn = mur(s0, s1, True, hr, -8.5 if nom == "centre" else -5.8)
    ms, ks = mur(s0, s1, False, hr, 8.5)
    he = egout(s0, s1, mn, ms, 12.5 if nom == "centre" else 7.6)
    MURS[nom] = (mn, ms, he)
    RAPPORT.append(f"gare {nom} : mur nord n={mn[0] * (s0 + s1) / 2 + mn[1]:.1f} ({kn} rayons), sud n={ms[0] * (s0 + s1) / 2 + ms[1]:.1f} ({ks}), égout {he:.1f} m")

if cr:
    cr.hide_viewport = False
# =================================================================== STADE
stade = Lot("50_STADE_TOURBILLON", "Stade")
S = stade
CENTRE = Vector((1164, 211, 0))
TRIB = {"NO": [(1134.1, 274.6), (1117.6, 285.3), (1077.5, 223.3), (1094.1, 212.7)],
        "NE": [(1149.6, 293.6), (1139.2, 278.1), (1234.3, 214.7), (1244.7, 230.2)],
        "SE": [(1250.4, 197.5), (1234.4, 207.9), (1195.0, 146.6), (1211.0, 136.0)],
        "SO": [(1092.1, 205.9), (1082.2, 190.7), (1173.5, 131.2), (1183.5, 146.4)]}


def repere(q4):
    a4 = [Vector((x, y, 0)) for x, y in q4]
    i = max(range(4), key=lambda k: (a4[(k + 1) % 4] - a4[k]).length)
    a, b, c = a4[i], a4[(i + 1) % 4], a4[(i + 2) % 4]
    u, v = (b - a).normalized(), (c - b)
    lo, la = (b - a).length, v.length
    v.normalize()
    if (CENTRE - a).dot(v) < 0:
        a, v = a + v * la, -v
    return a, u, v, lo, la


REP = {k: repere(q) for k, q in TRIB.items()}
polys = []
for k, (a, u, v, lo, la) in REP.items():
    q0, q1 = (-1.6, la + 6.0) if k == "SO" else (-5.2, la + 1.6)
    polys.append([tuple((a + u * s + v * q).xy) for s, q in ((-1.5, q0), (lo + 1.5, q0), (lo + 1.5, q1), (-1.5, q1))])
zstade = float(np.median([zsol(Vector((x, y, 0))) for p in polys for x, y in p]))
retirer_volumes(polys, zstade + 0.6, "stade")


def gradins(P, lo, baies, qf, n, h0, cm, siege, u, v, pas=0.8):
    """rangs du bord de pelouse (qf) vers l'arrière ; rend (q, h) du haut."""
    lb = lo / baies
    for i in range(n):
        q0, q1, h = qf - i * pas, qf - (i + 1) * pas, h0 + i * cm
        S.face("beton", [P(0, q0, h), P(lo, q0, h), P(lo, q1, h), P(0, q1, h)], Z)
        S.face("beton", [P(0, q1, h), P(lo, q1, h), P(lo, q1, h + cm), P(0, q1, h + cm)], v)
        for k in range(baies):
            s0, s1 = k * lb + 0.6, (k + 1) * lb - 0.6
            S.face(siege(k, i), [P(s0, q0 - 0.12, h + 0.03), P(s1, q0 - 0.12, h + 0.03), P(s1, q1 + 0.05, h + 0.03), P(s0, q1 + 0.05, h + 0.03)], Z)
            S.face(siege(k, i), [P(s0, q1 + 0.07, h + 0.03), P(s1, q1 + 0.07, h + 0.03), P(s1, q1 + 0.07, h + 0.36), P(s0, q1 + 0.07, h + 0.36)], v)
    return qf - n * pas, h0 + n * cm


def tribune(nom, baies, gris=()):
    a, u, v, lo, la = REP[nom]
    zg = float(np.median([zsol(a + u * lo * s + v * la * q) for s in (0.1, 0.5, 0.9) for q in (0.1, 0.9)]))

    def P(s, q, h):
        r = a + u * s + v * q
        return Vector((r.x, r.y, zg + h))

    lb = lo / baies
    if nom != "SO":  # trois tribunes à toit en voûtes
        qf, hb, hf = la - 1.2, 10.2, 11.8
        S.face("blanc", [P(0, qf, 0), P(lo, qf, 0), P(lo, qf, 0.9), P(0, qf, 0.9)], v)
        qt, ht = gradins(P, lo, baies, qf, int((qf - 3.2) / 0.8), 0.9, 0.36,
                         lambda k, i: "siege_gris" if k in gris else "siege_rouge", u, v)
        S.face("beton", [P(0, qt, ht), P(lo, qt, ht), P(lo, 0, ht), P(0, 0, ht)], Z)
        S.pave("beton", P(0, 0, 0), u * lo, v * 0.3, Z * (ht + 1.1))
        for s, d in ((0, -u), (lo, u)):
            S.face("beton", [P(s, 0, 0), P(s, qf, 0), P(s, qf, 0.9), P(s, qt, ht), P(s, 0, ht)], d)
            S.face("beton", [P(s, 0, 0), P(s, qf, 0), P(s, qf, 0.9), P(s, qt, ht), P(s, 0, ht)], -d)

        def poutre(q):
            return hb - 0.55 + (q + 0.6) / (la + 1.2) * (hf - hb)

        for k in range(baies):
            for j in range(6):
                s0, s1 = k * lb + lb * j / 6, k * lb + lb * (j + 1) / 6
                r0, r1 = 0.9 * math.sin(math.pi * j / 6), 0.9 * math.sin(math.pi * (j + 1) / 6)
                S.double("toit_clair", [P(s0, -0.6, hb + r0), P(s1, -0.6, hb + r1), P(s1, la + 0.6, hf + r1), P(s0, la + 0.6, hf + r0)])
        for k in range(baies + 1):
            s = k * lb
            S.pave("metal", P(s - 0.15, -0.6, hb - 0.55), v * (la + 1.2) + Z * (hf - hb), u * 0.3, Z * 0.5)
            S.pave("beton", P(s - 0.25, 0.3, 0), u * 0.5, v * 0.5, Z * (poutre(0.5) - 0.0))
            S.pave("metal", P(s - 0.12, qt - 1.0, ht), u * 0.24, v * 0.24, Z * (poutre(qt - 0.9) - ht))
        if nom in ("NO", "SE"):
            S.pave("beton", P(lo * 0.08, -4.6, 0), u * lo * 0.84, v * 4.6, Z * 3.3)
        RAPPORT.append(f"tribune {nom} : {lo:.0f} x {la:.0f} m, {baies} voûtes, toit {hb} à {hf} m, sol {zg:.1f}")
        return
    # tribune principale : gradin bas découvert, gradin haut sous toit plat
    qf = la + 5.0

    def siege(k, i):
        return "siege_gris" if 4 <= k <= 7 else "siege_rouge"

    S.face("blanc", [P(0, qf, 0), P(lo, qf, 0), P(lo, qf, 0.7), P(0, qf, 0.7)], v)
    qb, hbas = gradins(P, lo, baies, qf, 8, 0.7, 0.34, lambda k, i: "siege_rouge", u, v)
    qm = qb - 1.6
    S.face("beton", [P(0, qb, hbas), P(lo, qb, hbas), P(lo, qm, hbas), P(0, qm, hbas)], Z)
    S.face("beton", [P(0, qm, hbas), P(lo, qm, hbas), P(lo, qm, 4.6), P(0, qm, 4.6)], v)
    qt, ht = gradins(P, lo, baies, qm, int((qm - 3.5) / 0.8), 4.6, 0.42, siege, u, v)
    S.face("beton", [P(0, qt, ht), P(lo, qt, ht), P(lo, 0, ht), P(0, 0, ht)], Z)
    htoit, qr = 13.9, la - 2.6
    S.pave("beton", P(0, -0.4, 0), u * lo, v * 0.4, Z * htoit)
    S.face("vitrage", [P(2, -0.43, 10.6), P(lo - 2, -0.43, 10.6), P(lo - 2, -0.43, 12.9), P(2, -0.43, 12.9)], -v)
    for s, d in ((0, -u), (lo, u)):
        for dd in (d, -d):
            S.face("beton", [P(s, 0, 0), P(s, qf, 0), P(s, qf, 0.7), P(s, qb, hbas), P(s, qm, hbas), P(s, qm, 4.6), P(s, qt, ht), P(s, 0, ht)], dd)
            S.face("beton", [P(s, 0, ht), P(s, 4.5, ht), P(s, 4.5, htoit), P(s, 0, htoit)], dd)
    S.pave("blanc", P(-0.8, -1.0, htoit), u * (lo + 1.6), v * (qr + 1.0), Z * 0.5)
    for k in range(4):
        s0, s1 = lo * k / 4 + 1.5, lo * (k + 1) / 4 - 1.5
        S.face("solaire", [P(s0, 0.6, htoit + 0.53), P(s1, 0.6, htoit + 0.53), P(s1, qr - 1.6, htoit + 0.53), P(s0, qr - 1.6, htoit + 0.53)], Z)
    for k in range(baies + 1):
        s = min(max(k * lb, 0.3), lo - 0.3)
        S.pave("beton", P(s - 0.2, -0.4, htoit - 0.7), v * (qr + 0.4), u * 0.4, Z * 0.7)
        S.pave("beton", P(s - 0.2, qt - 0.6, ht), u * 0.4, v * 0.4, Z * (htoit - 0.7 - ht))
        S.pave("beton", P(s - 0.3, -1.7, 9.4), u * 0.6, v * 1.3, Z * 1.0)
    RAPPORT.append(f"tribune SO : {lo:.0f} x {la:.0f} m, toit plat à {htoit} m, gradin bas jusqu'à {qf:.1f} m, sol {zg:.1f}")


tribune("NO", 8)
tribune("NE", 12, gris=(0, 1, 2, 3))
tribune("SE", 8)
tribune("SO", 12)
# cylindre clair et quatre mâts d'éclairage (positions lues sur la photo aérienne, hauteurs supposées)
c = Vector((1155.0, 136.0, 0))
zc = zsol(c, zstade)
an = [[Vector((c.x + 2.6 * math.cos(2 * math.pi * k / 16), c.y + 2.6 * math.sin(2 * math.pi * k / 16), z)) for k in range(16)] for z in (zc, zc + 14.0)]
for k in range(16):
    S.face("blanc", [an[0][k], an[0][(k + 1) % 16], an[1][(k + 1) % 16], an[1][k]])
S.face("blanc", an[1], Z)
for x, y in ((1135.4, 289.0), (1245.3, 216.2), (1087.5, 207.1), (1190.0, 140.6)):
    pied = Vector((x, y, zsol((x, y), zstade)))
    haut = pied + Z * 35.0
    S.barre("metal", pied, haut, 0.45, 8, 0.22)
    vers = (CENTRE - Vector((x, y, 0))).normalized()
    cote = Z.cross(vers)
    S.pave("metal", haut - cote * 2.2 - Z * 0.3, cote * 4.4, vers * 0.3, Z * 3.0)
    for i in range(4):
        for j in range(3):
            p = haut - cote * 2.2 + cote * (0.35 + i * 1.1) + Z * (j * 0.95 - 0.1) + vers * 0.32
            S.face("blanc", [p, p + cote * 0.8, p + cote * 0.8 + Z * 0.7, p + Z * 0.7], vers)
# anciens mâts de 49_OUVRAGES (posés aux coins de la pelouse) : retirés
p4 = [Vector((x, y, 0)) for x, y in ((1138.0, 272.6), (1097.6, 211.1), (1190.8, 150.2), (1231.3, 211.7))]
ct = sum(p4, Vector()) / 4
ea, eb = p4[2] - p4[1], p4[0] - p4[1]
lo4, la4 = min(ea.length - 4, 105.0), min(eb.length - 4, 68.0)
vieux = [ct + ea.normalized() * cs * (lo4 / 2 + 9) + eb.normalized() * cq * (la4 / 2 + 9) for cs in (-1, 1) for cq in (-1, 1)]
nv = 0
for nom in ("Ouvrage_metal", "Ouvrage_blanc"):
    o = bpy.data.objects.get(nom)
    if o is None:
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    mw = o.matrix_world
    morts = [f for f in bm.faces if any(((mw @ f.calc_center_median()).xy - q.xy).length < 6.0 for q in vieux)]
    nv += len(morts)
    bmesh.ops.delete(bm, geom=morts, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
RAPPORT.append(f"anciens mâts : {nv} faces retirées de 49_OUVRAGES")

# =================================================================== GARE
gare = Lot("51_GARE_CFF", "Gare")
S = gare
OSM = ICI.parent / "03_GEODATA" / "OSM_commune"
ELS = json.loads((OSM / "rail.json").read_text())["elements"]
VOIES, TAGS = {}, {}
for e in ELS:
    if e["type"] == "way" and "geometry" in e:
        VOIES[e["id"]] = [Vector((*local(g["lat"], g["lon"]), 0)) for g in e["geometry"]]
        TAGS[e["id"]] = e.get("tags", {})
RAILS = [i for i in VOIES if TAGS[i].get("railway") == "rail" and not TAGS[i].get("tunnel")]


def sn(p):
    d = Vector((p.x, p.y, 0)) - O
    return d.dot(T), d.dot(NS)


def sur_voie(pts, s):
    for a, b in zip(pts, pts[1:]):
        sa, sb = (a - O).dot(T), (b - O).dot(T)
        if sa != sb and (sa - s) * (sb - s) <= 0:
            return a + (b - a) * ((s - sa) / (sb - sa))
    return None


# ---- habillage du bâtiment
def W(nom, s, d, h, nord=True):
    """point à la distance d devant le mur (nord ou sud) du corps nom."""
    mn, ms, _ = MURS[nom]
    return G(s, mn[0] * s + mn[1] - d, h) if nord else G(s, ms[0] * s + ms[1] + d, h)


for nom, (s0, s1) in SEG.items():
    he = MURS[nom][2]
    for nord, prof, hd in ((True, 3.6, 3.9), (False, 5.2, 4.3)):
        dehors = -NS if nord else NS
        p0, p1 = W(nom, s0, 0, hd, nord), W(nom, s1, 0, hd, nord)
        S.pave("beton_clair", p0, p1 - p0, dehors * prof, Z * 0.35)  # dalle-auvent / marquise
        if nord:
            S.pave("fleurs", p0 + dehors * (prof - 0.4) + Z * 0.35, p1 - p0, dehors * 0.4, Z * 0.3)
            S.pave("fleurs_rouges", p0 + dehors * (prof - 0.4) + Z * 0.65, p1 - p0, dehors * 0.4, Z * 0.1)
        for s in np.arange(s0 + 2.0, s1 - 1.0, 8.0):  # poteaux
            q = W(nom, s, prof - 0.7, 0.0, nord)
            S.pave("metal", q, T * 0.22, dehors * 0.22, Z * hd)
        # rez-de-chaussée : mur de pierre plein, vitrines et portes (rythme SUPPOSÉ d'après la photo côté ville)
        m0, m1 = W(nom, s0, -0.3, 0.0, nord), W(nom, s1, -0.3, 0.0, nord)
        S.pave("pierre", m0, m1 - m0, dehors * 0.35, Z * hd)
        for j, s in enumerate(np.arange(s0 + 1.8, s1 - 1.5, 3.3)):
            bas_v = 0.05 if j % 3 == 1 else 0.9
            for lg, b0, h1, d, m in ((1.2, bas_v, 3.1, 0.08, "cadre"), (1.08, bas_v + 0.08, 3.0, 0.10, "vitrage")):
                c0 = W(nom, s, d, 0.0, nord)
                S.face(m, [c0 - T * lg + Z * b0, c0 + T * lg + Z * b0, c0 + T * lg + Z * h1, c0 - T * lg + Z * h1], dehors)
            c0 = W(nom, s, 0.11, 0.0, nord)
            S.face("cadre", [c0 - T * 0.04 + Z * bas_v, c0 + T * 0.04 + Z * bas_v, c0 + T * 0.04 + Z * 3.0, c0 - T * 0.04 + Z * 3.0], dehors)
        if nom == "centre":
            continue
        mat, bas = ("rouge_gare" if nord else "rose_gare"), hd + 0.35
        q0, q1 = W(nom, s0 + 0.3, 0.02, bas, nord), W(nom, s1 - 0.3, 0.02, bas, nord)
        S.pave(mat, q0, q1 - q0, dehors * 0.2, Z * (he - bas - 0.15))
        hm = bas + (he - bas - 0.15) / 2
        for s in np.arange(s0 + 1.6, s1 - 1.4, 2.25):
            for lg, ht_, d, m in ((0.62, 0.85, 0.24, "cadre"), (0.50, 0.72, 0.26, "vitrage")):
                c0 = W(nom, s, d, hm, nord)
                S.face(m, [c0 - T * lg - Z * ht_, c0 + T * lg - Z * ht_, c0 + T * lg + Z * ht_, c0 - T * lg + Z * ht_], dehors)
# corps central côté ville : cinq grandes baies, pilastres, horloge, enseigne
s0, s1 = SEG["centre"]
he, sm = MURS["centre"][2], (SEG["centre"][0] + SEG["centre"][1]) / 2
hb0, hb1 = 4.9, he - 1.5
q0, q1 = W("centre", s0 + 0.05, 0.02, 4.25), W("centre", s1 - 0.05, 0.02, 4.25)
S.pave("pierre", q0, q1 - q0, -NS * 0.08, Z * (he - 4.25 - 0.1))
for i in range(5):
    sc = sm + (i - 2) * 3.3
    S.face("vitrage", [W("centre", sc - 1.15, 0.12, hb0), W("centre", sc + 1.15, 0.12, hb0), W("centre", sc + 1.15, 0.12, hb1), W("centre", sc - 1.15, 0.12, hb1)], -NS)
    for ds in (-0.4, 0.4):
        S.face("cadre", [W("centre", sc + ds - 0.04, 0.15, hb0), W("centre", sc + ds + 0.04, 0.15, hb0), W("centre", sc + ds + 0.04, 0.15, hb1), W("centre", sc + ds - 0.04, 0.15, hb1)], -NS)
    nb = max(2, int((hb1 - hb0) / 1.1))
    for j in range(1, nb):
        h = hb0 + (hb1 - hb0) * j / nb
        ep = 0.22 if j == nb // 2 else 0.04
        S.face("cadre", [W("centre", sc - 1.15, 0.16, h - ep), W("centre", sc + 1.15, 0.16, h - ep), W("centre", sc + 1.15, 0.16, h + ep), W("centre", sc - 1.15, 0.16, h + ep)], -NS)
for i in range(6):
    sc = sm + (i - 2.5) * 3.3
    S.pave("pierre", W("centre", sc - 0.42, 0.0, 4.25), T * 0.84, -NS * 0.28, Z * (he - 4.25 - 0.6))
ch = W("centre", sm, 0.34, hb0 + (hb1 - hb0) * 0.72)
S.face("noir", [ch + T * 0.9 * math.cos(2 * math.pi * k / 20) + Z * 0.9 * math.sin(2 * math.pi * k / 20) for k in range(20)], -NS)
for ang, lg in ((math.radians(60), 0.5), (math.radians(-20), 0.72)):
    d = T * math.cos(ang) + Z * math.sin(ang)
    e = d.cross(NS).normalized()
    q = ch - NS * 0.03
    S.face("blanc", [q - e * 0.04, q + e * 0.04, q + e * 0.04 + d * lg, q - e * 0.04 + d * lg], -NS)
S.pave("cff_rouge", W("centre", sm + 4.2, 3.25, 4.6), T * 1.4, NS * 0.15, Z * 0.9)
S.pave("cff_bleu", W("centre", sm + 5.6, 3.25, 4.6), T * 2.0, NS * 0.15, Z * 0.9)
for s in (-30.0, 36.0):  # panneaux bleus côté voies
    nom = "ouest" if s < 0 else "est"
    S.pave("cff_bleu", W(nom, s, 5.25, 3.7, False), T * 2.4, NS * 0.08, Z * 0.55)

# ---- quais
HQ = 0.85
q1 = VOIES.get(236858112)
if q1:
    pts = q1[:-1] if (q1[0] - q1[-1]).length < 0.1 else q1
    p3 = [Vector((p.x, p.y, zsol(p, ZG) + HQ)) for p in pts]
    for tri in tessellate_polygon([[Vector((p.x, p.y, 0)) for p in pts]]):
        S.face("quai", [p3[i] for i in tri], Z)
    for a, b in zip(p3, p3[1:] + p3[:1]):
        S.face("beton_clair", [a, b, b - Z * HQ, a - Z * HQ])
        S.face("beton_clair", [b, a, a - Z * HQ, b - Z * HQ])
        m = (a + b) / 2
        if sn(m)[1] > 10.5 and (a - b).length > 3:  # bord côté voie : ligne blanche
            d = (b - a).normalized()
            n = Z.cross(d)
            n = n if n.dot(NS) < 0 else -n
            S.face("blanc", [a + n * 0.45 + Z * 0.012, b + n * 0.45 + Z * 0.012, b + n * 0.6 + Z * 0.012, a + n * 0.6 + Z * 0.012], Z)
tb, tc = VOIES.get(282336605), VOIES.get(282336606)
axe = []  # (s, centre, travers, demi-largeur, z)
if tb and tc:
    for s in np.arange(-130.0, 200.1, 10.0):
        a, b = sur_voie(tb, s), sur_voie(tc, s)
        if a is None or b is None or not 6.5 < (b - a).length < 16:
            continue
        d = (b - a).normalized()
        cen = (a + b) / 2
        axe.append((s, cen, d, (b - a).length / 2 - 1.7, zsol(cen, ZG) + HQ))
for (s0, c0, d0, w0, z0), (s1, c1, d1, w1, z1) in zip(axe, axe[1:]):
    a0, b0 = c0 - d0 * w0 + Z * z0, c0 + d0 * w0 + Z * z0
    a1, b1 = c1 - d1 * w1 + Z * z1, c1 + d1 * w1 + Z * z1
    S.face("quai", [a0, b0, b1, a1], Z)
    for p, q, dd in ((a0, a1, -d0), (b0, b1, d0)):
        S.face("beton_clair", [p, q, q - Z * HQ, p - Z * HQ], dd)
        S.face("blanc", [p - dd * 0.45 + Z * 0.012, q - dd * 0.45 + Z * 0.012, q - dd * 0.6 + Z * 0.012, p - dd * 0.6 + Z * 0.012], Z)
if axe:
    for (s, cen, d, w, z), sens in ((axe[0], -1), (axe[-1], 1)):
        S.face("beton_clair", [cen - d * w + Z * z, cen + d * w + Z * z, cen + d * w + Z * (z - HQ), cen - d * w + Z * (z - HQ)], T * sens)
    RAPPORT.append(f"quai central : s de {axe[0][0]:.0f} à {axe[-1][0]:.0f} m, largeur {2 * min(a[3] for a in axe):.1f} à {2 * max(a[3] for a in axe):.1f} m")


def quai_central(s):
    """centre, travers, z du quai central à l'abscisse s (interpolé)."""
    for (s0, c0, d0, w0, z0), (s1, c1, d1, w1, z1) in zip(axe, axe[1:]):
        if s0 <= s <= s1:
            k = (s - s0) / (s1 - s0)
            return c0.lerp(c1, k), d0.lerp(d1, k).normalized(), z0 + (z1 - z0) * k
    return None


# abri du quai central (emprise OSM 642566761)
ABRI = [(-99.0, -459.4), (-177.2, -477.8), (-179.0, -470.4), (-100.8, -452.0)]
retirer_volumes([[(x + dx, y + dy) for (x, y), (dx, dy) in zip(ABRI, ((1.5, -1.5), (-1.5, -1.5), (-1.5, 1.5), (1.5, 1.5)))]], ZG + 1.2, "abri de quai")
sa = sorted(sn(Vector((x, y, 0)))[0] for x, y in ABRI)
sa0, sa1 = sa[0], sa[-1]
HA, DL = 4.3, 4.0
pas_a = (sa1 - sa0) / max(1, round((sa1 - sa0) / 8.5))
prec = None
for k, s in enumerate(np.arange(sa0, sa1 + 0.01, pas_a)):
    r = quai_central(s)
    if r is None:
        continue
    cen, d, z = r
    tg = Z.cross(d)
    haut = cen + Z * (z + HA)
    for cote in (-0.9, 0.9):
        S.pave("metal", cen + d * cote - d * 0.1 - tg * 0.1 + Z * z, d * 0.2, tg * 0.2, Z * (HA - 0.3))
    S.pave("metal", haut - d * DL - tg * 0.1 - Z * 0.3, d * 2 * DL, tg * 0.2, Z * 0.25)
    if prec is not None:
        ph, pd = prec
        for cote in (-1, 1):
            S.double("toit_quai", [ph + Z * 0.0, haut + Z * 0.0, haut + d * cote * DL + Z * 0.35, ph + pd * cote * DL + Z * 0.35])
            S.face("metal", [ph + pd * cote * DL + Z * 0.35, haut + d * cote * DL + Z * 0.35, haut + d * cote * DL + Z * 0.1, ph + pd * cote * DL + Z * 0.1], d * cote)
        mil = (ph + haut) / 2 - Z * HA
        if k % 2:
            S.pave("bois", mil - tg * 0.9 - d * 0.22 + Z * 0.0, tg * 1.8, d * 0.44, Z * 0.45)
            S.pave("bois", mil - tg * 0.9 - d * 0.03 + Z * 0.45, tg * 1.8, d * 0.06, Z * 0.4)
        if k % 3 == 1:
            S.pave("cff_bleu", mil - d * 0.9 + Z * 2.7, d * 1.8, tg * 0.06, Z * 0.45)
    prec = (haut, d)

# ---- rails (toute la commune), traverses et fil de contact (autour de la gare)
def decouper(pts, pas=8.0):
    r = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, math.ceil((b - a).length / pas))
        r += [a + (b - a) * (k / n) for k in range(1, n + 1)]
    return r


PRINC = []
n_rail = n_trav = 0
ZRAIL = {}
for i in RAILS:
    p = decouper(VOIES[i])
    if TAGS[i].get("bridge"):
        z0, z1 = zsol(p[0]), zsol(p[-1])
        if z0 is None or z1 is None:
            continue
        zs = list(np.linspace(z0, z1, len(p)) + 0.68)
    else:
        zs, dernier = [], None
        for q in p:
            z = zsol(q)
            dernier = z + 0.48 if z is not None else dernier
            zs.append(dernier)
        if zs[-1] is None:
            continue
        premier = next(z for z in zs if z is not None)
        zs = [premier if z is None else z for z in zs]
    p3 = [Vector((q.x, q.y, z)) for q, z in zip(p, zs)]
    ZRAIL[i] = p3
    nor = []
    for k in range(len(p3)):
        d = (p3[min(k + 1, len(p3) - 1)] - p3[max(k - 1, 0)])
        d.z = 0
        nor.append(Z.cross(d.normalized()) if d.length > 1e-6 else Vector((1, 0, 0)))
    for k in range(len(p3) - 1):
        a, b, na, nb = p3[k], p3[k + 1], nor[k], nor[k + 1]
        for c in (-0.7175, 0.7175):
            a0, a1, b0, b1 = a + na * (c - 0.035), a + na * (c + 0.035), b + nb * (c - 0.035), b + nb * (c + 0.035)
            S.face("rail", [a0, a1, b1, b0], Z)
            S.face("rail", [a0, b0, b0 - Z * 0.15, a0 - Z * 0.15], -na)
            S.face("rail", [a1, b1, b1 - Z * 0.15, a1 - Z * 0.15], na)
            n_rail += 1
        sa_, na_ = sn(a)
        if abs(sa_) < 700 and -20 < na_ < 130:
            lg = (b - a).length
            for x in np.arange(0.3, lg, 0.65):
                c0 = a + (b - a) * (x / lg) - Z * 0.14
                nn, dd = na, (b - a).normalized()
                S.face("traverse", [c0 - nn * 1.25 - dd * 0.13, c0 + nn * 1.25 - dd * 0.13, c0 + nn * 1.25 + dd * 0.13, c0 - nn * 1.25 + dd * 0.13], Z)
                n_trav += 1
            if abs(sa_) < 650:
                fa, fb = a + Z * 5.5, b + Z * 5.5
                S.face("cable", [fa + na * 0.03, fb + nb * 0.03, fb - nb * 0.03, fa - na * 0.03], Z)
                S.face("cable", [fa + na * 0.03, fb + nb * 0.03, fb - nb * 0.03, fa - na * 0.03], -Z)
    if TAGS[i].get("usage") == "main":
        PRINC.append((p3, nor))
RAPPORT.append(f"rails : {len(ZRAIL)} voies, {n_rail // 2} tronçons, {n_trav} traverses")

# portiques de caténaire dans la gare, mâts le long des voies principales ailleurs
n_port = n_mat = 0
for s in np.arange(-300.0, 300.1, 55.0):
    ns_ = sorted(sn(q)[1] for q in (sur_voie(ZRAIL[i], s) for i in ZRAIL) if q is not None and 8 < sn(q)[1] < 75)
    if len(ns_) < 2:
        continue
    n0, n1 = ns_[0] - 3.0, ns_[-1] + 3.0
    if abs(s) < 60:
        n0 = ns_[0] + 2.2 if len(ns_) > 1 else n0  # pas de poteau sur le quai 1 devant le bâtiment
    zb = zsol(G(s, (n0 + n1) / 2), ZG) - ZG
    for n in (n0, n1):
        S.pave("mat_gris", G(s - 0.2, n - 0.2, zb), T * 0.4, NS * 0.4, Z * 8.3)
    S.pave("mat_gris", G(s - 0.22, n0, zb + 7.7), NS * (n1 - n0), T * 0.44, Z * 0.55)
    for n in ns_:
        S.pave("mat_gris", G(s - 0.05, n - 0.05, zb + 6.2), T * 0.1, NS * 0.1, Z * 1.5)
    n_port += 1
tous = [q for p3, _ in PRINC for q in p3]
for p3, nor in PRINC:
    reste = 30.0
    for k in range(len(p3) - 1):
        lg = (p3[k + 1] - p3[k]).length
        reste += lg
        if reste < 60:
            continue
        reste = 0.0
        a, n = p3[k], nor[k]
        s_, n_ = sn(a)
        if abs(s_) < 330 and -20 < n_ < 130:
            continue
        cote = 1.0
        cand = a + n * 3.0
        if any((q.xy - cand.xy).length < 2.7 for q in tous):
            cote = -1.0
        pied = a + n * 3.0 * cote - Z * 0.48
        S.barre("mat_gris", pied, pied + Z * 8.0, 0.14, 6)
        S.barre("mat_gris", pied + Z * 6.9, a + Z * 6.4, 0.05, 4)
        n_mat += 1
RAPPORT.append(f"caténaire : {n_port} portiques en gare, {n_mat} mâts sur les voies principales")

# ---- trains (gabarits simplifiés, sans logo)
PROFIL = lambda H: [(-1.45, 1.0), (1.45, 1.0), (1.45, H - 0.6), (1.1, H - 0.15), (0.5, H), (-0.5, H), (-1.1, H - 0.15), (-1.45, H - 0.6)]
N_TRAIN = [0]


def voiture(voie, s, style, tete=0):
    """style : regio, duplex, loco, wagon ; tete : -1/+1 = cabine de conduite à ce bout."""
    pts = ZRAIL.get(voie)
    a, b = (sur_voie(pts, s - 1.0), sur_voie(pts, s + 1.0)) if pts else (None, None)
    if a is None or b is None:
        RAPPORT.append(f"train : voie {voie} absente à s={s:.0f}")
        return
    cen, tg = (a + b) / 2, (b - a).normalized()
    lat = Z.cross(tg)
    L, H, corps, toit = {"regio": (25.0, 3.9, "train_blanc", "train_toit"), "duplex": (26.8, 4.6, "train_blanc", "train_toit"),
                         "loco": (18.5, 4.3, "train_rouge", "train_toit"), "wagon": (15.5, 4.0, "wagon_brun", "wagon_brun")}[style]

    def X(x, y, zz):
        return cen + tg * x + lat * y + Z * zz

    S.pave("chassis", X(-L / 2 + 0.3, -1.25, 0.18), tg * (L - 0.6), lat * 2.5, Z * 0.84)
    pr, x0, x1 = PROFIL(H), -L / 2 + 0.15, L / 2 - 0.15
    for j in range(8):
        (ya, za), (yb, zb) = pr[j], pr[(j + 1) % 8]
        m = "chassis" if j == 0 else corps if j in (1, 7) else toit
        S.face(m, [X(x0, ya, za), X(x1, ya, za), X(x1, yb, zb), X(x0, yb, zb)], lat * (ya + yb) + Z * (za + zb - 2.0 - H))
    for x, sens in ((x0, -1), (x1, 1)):
        cab = tete == sens or style == "loco"
        S.face("train_rouge" if cab and style == "regio" else corps, [X(x, y, zz) for y, zz in pr], tg * sens)
        if cab:
            S.face("train_noir", [X(x + sens * 0.02, -1.05, 2.25), X(x + sens * 0.02, 1.05, 2.25), X(x + sens * 0.02, 0.95, 3.2), X(x + sens * 0.02, -0.95, 3.2)], tg * sens)
    for cote in (-1, 1):
        y = cote * 1.47
        if style == "regio":
            bandes, portes, hp = [(1.95, 2.85)], [L / 2 - 3.2], 2.95
        elif style == "duplex":
            bandes, portes, hp = [(1.4, 2.3), (3.0, 3.9)], [L / 2 - 4.0], 3.2
        elif style == "loco":
            bandes, portes, hp = [], [], 0
            S.face("train_noir", [X(-L / 2 + 0.6, y, 2.3), X(-L / 2 + 1.7, y, 2.3), X(-L / 2 + 1.7, y, 3.1), X(-L / 2 + 0.6, y, 3.1)], lat * cote)
            S.face("train_noir", [X(L / 2 - 1.7, y, 2.3), X(L / 2 - 0.6, y, 2.3), X(L / 2 - 0.6, y, 3.1), X(L / 2 - 1.7, y, 3.1)], lat * cote)
        else:
            bandes, portes, hp = [], [], 0
            S.face("chassis", [X(-1.3, y, 1.1), X(1.3, y, 1.1), X(1.3, y, 3.4), X(-1.3, y, 3.4)], lat * cote)
        for zb0, zb1 in bandes:
            S.face("train_noir", [X(-L / 2 + 1.2, y, zb0), X(L / 2 - 1.2, y, zb0), X(L / 2 - 1.2, y, zb1), X(-L / 2 + 1.2, y, zb1)], lat * cote)
        for xp in portes:
            for sg in (-1, 1):
                S.face("train_rouge", [X(sg * xp - 0.55, y + cote * 0.02, 1.05), X(sg * xp + 0.55, y + cote * 0.02, 1.05), X(sg * xp + 0.55, y + cote * 0.02, hp), X(sg * xp - 0.55, y + cote * 0.02, hp)], lat * cote)
    if style == "loco":
        S.barre("chassis", X(3.0, 0, H), X(1.6, 0, 5.47), 0.04, 4)
        S.pave("chassis", X(1.5, -0.8, 5.44), tg * 0.2, lat * 1.6, Z * 0.05)
    N_TRAIN[0] += 1


for k, s in enumerate((-38.0, -12.5, 13.0)):  # rame régionale au quai 1
    voiture(282336604, s, "regio", (-1, 0, 1)[k])
voiture(282336605, 95.0, "loco")  # train à deux étages au quai central
for k in range(6):
    voiture(282336605, 71.75 - 27.4 * k, "duplex")
for k, s in enumerate((40.0, 65.5, 91.0)):  # deuxième rame régionale de l'autre côté du quai central
    voiture(282336606, s, "regio", (-1, 0, 1)[k])
for k in range(7):  # wagons couverts sur une voie de service
    voiture(260165655, -60.0 + 16.2 * k, "wagon")
RAPPORT.append(f"trains : {N_TRAIN[0]} véhicules posés")

ns_, ng = stade.finir(), gare.finir()
print("RAPPORT 50_STADE_TOURBILLON", ns_, "faces | 51_GARE_CFF", ng, "faces")
for l in RAPPORT:
    print("RAPPORT", l)
enregistrer()
print("RAPPORT enregistré")

# =================================================================== images de contrôle (rien n'est enregistré ensuite)
if "rendus" in sys.argv:
    sortie = ICI.parent / "07_SUIVI" / "rendus_2026-12-24"
    r = scene.render
    for a in dir(r):
        if a.startswith("use_stamp_"):
            setattr(r, a, False)
    r.use_stamp = r.use_stamp_note = True
    r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"
    r.image_settings.file_format = "JPEG"
    r.resolution_x, r.resolution_y = 1000, 700
    scene.cycles.samples = 20
    cam = bpy.data.cameras.new("V")
    oc = bpy.data.objects.new("V", cam)
    scene.collection.objects.link(oc)
    scene.camera, cam.clip_end = oc, 1e5
    a, u, v, lo, la = REP["NE"]
    vues = [("STADE_haut", (1010, 395, zstade + 125), (1164, 211, zstade + 2), 45),
            ("STADE_tribunes", tuple(a + u * lo * 0.75 + v * 8 + Z * (zstade + 7.5)), (1135, 172, zstade + 5), 22),
            ("GARE_ville", (-110.2, -405.5, ZG + 1.8), (-129.5, -428.4, ZG + 6.0), 20),
            ("STADE_sieges", tuple(a + u * lo * 0.5 + v * (la + 22) + Z * (zstade + 4)), tuple(a + u * lo * 0.5 + v * 6 + Z * (zstade + 4)), 30),
            ("GARE_quais", tuple(G(150, 30, 14)), tuple(G(0, 18, 3)), 35),
            ("GARE_quai_pieton", tuple(G(62, 25.6, 2.6)), tuple(G(0, 25.0, 3.0)), 22),
            ("GARE_haut", tuple(G(70, 125, 110)), tuple(G(0, 15, 0)), 35)]
    for nom, pos, but, lens in vues:
        oc.location, cam.lens = pos, lens
        oc.rotation_euler = (Vector(but) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        r.filepath = str(sortie / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RAPPORT image", nom)
