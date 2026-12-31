"""Collection 64_GARE_V2 : quais, marquises et accès du passage sous voies de la gare de Sion, refaits à leurs vraies cotes (point 4 du plan).
Remplace dans 51_GARE_CFF : quai central (330 m au lieu de 443), quai 1, les deux marquises et leurs poteaux, bancs et panneaux supposés.
Le reste de 51 (façades, rails, caténaire, trains) n'est pas touché. Les anciennes faces vont dans 90_REMPLACES (masquée), rien n'est perdu.
Cotes : 07_SUIVI/catalogue_assets/GARE_V2_MESURES_2026-12-31.json, chaque valeur y est dite MESURÉE (avec sa source) ou ESTIMÉE.
Sources : © swisstopo ; © OpenStreetMap contributors (ODbL) ; data.sbb.ch ; photos SBB Historic, H.-R. Berner, CC BY-SA 4.0.

  python3 gare_v2.py                                 contrôle des cotes, sans Blender
  creneau.sh gare_v2.py <dossier absolu> [vues=GA_ouest,GA_marquise,GA_sud] [percer]     images, rien enregistré (sans « -- » : le lanceur l'ajoute)
  creneau.sh gare_v2.py enregistrer [percer]         enregistre
percer : abaisse les sommets du terrain 13_TERRAIN_SECTEUR_1M sous les deux trémies du quai central et sous l'accès sud, pour voir marches et rampe.
Sans ce mot, le terrain reste intact : un fond sombre ferme les trémies juste au-dessus de lui, et le terrain à 1 m recouvre environ 14 % de l'accès sud.
Vont aussi dans 90_REMPLACES : les rubans de chemin posés dans les trémies et l'accès sud, et les plantes plantées sur les quais ou dans cet accès.
À relancer après stade_gare.py, qui refait les anciens quais (retirer d'abord la collection 64_GARE_V2)."""
import json
import math
import sys
from collections import Counter
from pathlib import Path

try:
    import bpy
except ImportError:  # essai des fonctions pures
    bpy = None

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
NOM = "64_GARE_V2"
D = json.loads((ICI.parent / "07_SUIVI/catalogue_assets/GARE_V2_MESURES_2026-12-31.json").read_text())
OX, OY = D["repere"]["O"]
_l = math.hypot(*D["repere"]["T"])
TX, TY = (c / _l for c in D["repere"]["T"])
ANGLE = math.atan2(TY, TX)
DEC = D["decalage_maquette"]["valeur"]
QC, Q1, M1, M2, TP, TO, SUD = (D[k] for k in ("quai_central", "quai_1", "marquise_1", "marquise_2", "tremie_principale", "tremie_ouest", "acces_sud"))
COUL = {  # nom : (rgb, rugosité, variation)
    "enrobe": ((0.33, 0.33, 0.33), 0.92, 0.08), "beton": ((0.52, 0.50, 0.46), 0.88, 0.08), "bordure": ((0.60, 0.57, 0.51), 0.85, 0.06),
    "ligne": ((0.82, 0.82, 0.80), 0.6, 0.03), "toit": ((0.20, 0.18, 0.155), 0.85, 0.10), "acier_brun": ((0.17, 0.11, 0.075), 0.6, 0.06),
    "sous_face": ((0.085, 0.07, 0.06), 0.85, 0.05), "dalle": ((0.36, 0.35, 0.31), 0.9, 0.10), "beige": ((0.62, 0.55, 0.43), 0.8, 0.04),
    "gris": ((0.45, 0.47, 0.48), 0.45, 0.03), "sombre": ((0.035, 0.037, 0.04), 0.6, 0.03), "bleu": ((0.012, 0.045, 0.19), 0.4, 0.02),
    "blanc": ((0.86, 0.86, 0.86), 0.45, 0.02), "lampe": ((0.90, 0.90, 0.86), 0.3, 0.01), "bois": ((0.16, 0.20, 0.17), 0.7, 0.08),
    "rouge": ((0.62, 0.02, 0.02), 0.4, 0.02), "orange": ((0.85, 0.38, 0.05), 0.5, 0.03), "verre": ((0.55, 0.62, 0.62), 0.08, 0.01)}


# =================================================================== repère et cotes (fonctions pures)
def scene(s, n):
    """Repère local (s le long des voies, n vers le sud) -> coordonnées de scène."""
    return OX + s * TX + n * TY, OY + s * TY - n * TX


def local(x, y):
    return (x - OX) * TX + (y - OY) * TY, (x - OX) * TY - (y - OY) * TX


def interp(x, table, k=1):
    """Interpolation linéaire dans une table de lignes triées par la première colonne ; bornée aux bouts."""
    if x <= table[0][0]:
        return table[0][k]
    for a, b in zip(table, table[1:]):
        if x <= b[0]:
            return a[k] + (b[k] - a[k]) * (x - a[0]) / (b[0] - a[0])
    return table[-1][k]


def pas_s(s0, s1, pas, *forces):
    """Abscisses de s0 à s1 au pas donné, avec les abscisses imposées."""
    n = max(1, round((s1 - s0) / pas))
    v = [s0 + (s1 - s0) * k / n for k in range(n + 1)]
    v = [x for x in v if all(abs(x - f) > 0.3 for f in forces)] + [f for f in forces if s0 <= f <= s1]
    r = []
    for x in sorted([s0, s1, *v]):  # sans doublon d'arrondi
        if not r or x - r[-1] > 1e-6:
            r.append(x)
    return r


def bords(s):
    return interp(s, QC["profil"], 1), interp(s, QC["profil"], 2)


def axe(s):
    a, b = bords(s)
    return (a + b) / 2


def z_quai(s, n=None):
    """Dessus du quai central, bombement compris."""
    z = interp(s, QC["profil"], 3) + DEC
    for r, bout in ((QC["rampe_ouest"], "s1"), (QC["rampe_est"], "s0")):
        autre = r["s0" if bout == "s1" else "s1"]
        if (s - r[bout]) * (autre - r[bout]) > 0:
            z += r["dz"] * (s - r[bout]) / (autre - r[bout])
    if n is None:
        return z
    a, b = bords(s)
    return z - QC["bombement"]["valeur"] * min(1.0, abs(n - (a + b) / 2) / ((b - a) / 2)) ** 2


def z_quai1(s):
    return interp(s, Q1["profil"], 2) + DEC


def z_toit2(s, n):
    f, a, b = interp(s, M2["faitage"]), interp(s, M2["bord_nord"]), interp(s, M2["bord_sud"])
    k = (f - n) / (f - a) if n < f else (n - f) / (b - f)
    return M2["z_faitage"] + (M2["z_rive"] - M2["z_faitage"]) * k + DEC


# =================================================================== volumes (fonctions pures)
class Lot:
    """Sommets et faces par matière, dans le repère local (s, n, z) ; converti en coordonnées de scène par `en_scene`."""

    def __init__(self):
        self.V, self.F, self.M = [], [], []

    def face(self, mat, pts, vers=None):
        """vers : direction (ds, dn, dz) que la face doit regarder."""
        if vers and sum(a * b for a, b in zip(normale(list(pts)), vers)) < 0:
            pts = pts[::-1]
        b = len(self.V)
        self.V += [tuple(map(float, p)) for p in pts]
        self.F.append(list(range(b, b + len(pts))))
        self.M.append(mat)

    def solide(self, mat, bas, haut, dessus=None):
        """Prisme entre deux contours de même nombre de points ; bas et haut dans le même ordre."""
        k = len(bas)
        cx, cy, cz = (sum(p[i] for p in (*bas, *haut)) / (2 * k) for i in range(3))
        for i, f in enumerate([list(bas), list(haut)] + [[bas[i], bas[(i + 1) % k], haut[(i + 1) % k], haut[i]] for i in range(k)]):
            nx, ny, nz = normale(f)
            m = [sum(p[j] for p in f) / len(f) for j in range(3)]
            if nx * (m[0] - cx) + ny * (m[1] - cy) + nz * (m[2] - cz) < 0:
                f.reverse()
            self.face(dessus if i == 1 and dessus else mat, f)

    def boite(self, mat, s0, s1, n0, n1, z0, z1, dessus=None):
        c = [(s0, n0), (s1, n0), (s1, n1), (s0, n1)]
        self.solide(mat, [(*p, z0) for p in c], [(*p, z1) for p in c], dessus)

    def tube(self, mat, a, b, r, k=8, r2=None):
        d = [b[i] - a[i] for i in range(3)]
        lg = math.sqrt(sum(c * c for c in d))
        d = [c / lg for c in d]
        h = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
        u = croix(d, h)
        lu = math.sqrt(sum(c * c for c in u))
        u = [c / lu for c in u]
        w = croix(d, u)
        rond = lambda p, q: [tuple(p[i] + q * (u[i] * math.cos(2 * math.pi * j / k) + w[i] * math.sin(2 * math.pi * j / k)) for i in range(3)) for j in range(k)]  # noqa: E731
        self.solide(mat, rond(a, r), rond(b, r if r2 is None else r2))

    def en_scene(self):
        """Le repère (s, n, z) est indirect : l'ordre des sommets est inversé pour garder les faces vers l'extérieur."""
        return [(*scene(s, n), z) for s, n, z in self.V], [f[::-1] for f in self.F], list(self.M)


def croix(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def normale(f):
    """Vecteur aire (méthode de Newell) d'un polygone."""
    r = [0.0, 0.0, 0.0]
    for p, q in zip(f, f[1:] + f[:1]):
        r[0] += (p[1] - q[1]) * (p[2] + q[2]) / 2
        r[1] += (p[2] - q[2]) * (p[0] + q[0]) / 2
        r[2] += (p[0] - q[0]) * (p[1] + q[1]) / 2
    return r


def tremies():
    """(s0, s1, demi-largeur, fond) des ouvertures du quai central ; l'axe est celui du quai."""
    return ((TO["escalier"]["s_haut"], TO["escalier"]["s_bas"], TO["largeur"]["valeur"] / 2, TO["fond"]),
            (TP["rampe"]["s_haut"], TP["escalier"]["s_haut"], TP["largeur"]["valeur"] / 2, TP["fond"]))


def dans_tremie(s, marge=0.0):
    return next((t for t in tremies() if t[0] - marge < s < t[1] + marge), None)


def quai_central():
    """Dalle : bordures claires, enrobé, lignes blanches, trémies ouvertes, rampes de bout."""
    L, lg, bo = Lot(), QC["ligne_blanche"], QC["bordure"]["largeur"]
    s0, s1 = QC["rampe_ouest"]["s0"], QC["rampe_est"]["s1"]
    ouv = [x for t in tremies() for x in t[:2]]
    ss = pas_s(s0, s1, 2.5, QC["rampe_ouest"]["s1"], QC["rampe_est"]["s0"], lg["s0"], lg["s0"] + lg["largeur"], lg["s1"], lg["s1"] - lg["largeur"], *ouv)
    e, w = lg["axe_depuis_bord"], lg["largeur"] / 2

    def coupes(s):
        a, b = bords(s)
        c = (a + b) / 2
        return [a, a + bo, a + e - w, a + e + w, c, c, c, b - e - w, b - e + w, b - bo, b]  # 4 et 6 : fixés par maille

    def quad(p, q, k, mat):
        n0, n1 = p[1][k], q[1][k]
        m0, m1 = p[1][k + 1], q[1][k + 1]
        L.face(mat, [(p[0], n0, z_quai(p[0], n0)), (q[0], n1, z_quai(q[0], n1)), (q[0], m1, z_quai(q[0], m1)), (p[0], m0, z_quai(p[0], m0))])

    for sa, sb in zip(ss, ss[1:]):
        m = (sa + sb) / 2
        t = dans_tremie(m)
        d = t[2] if t else None
        ca, cb = coupes(sa), coupes(sb)
        for c, s in ((ca, sa), (cb, sb)):  # bord des trémies ; resserré au bout ouest, étroit
            x = axe(s)
            v = min(d or min(tremies(), key=lambda q: abs(m - (q[0] + q[1]) / 2))[2], (c[-1] - c[0]) / 2 - e - w - 0.02)
            c[4], c[6] = x - v, x + v
        ligne = lg["s0"] < m < lg["s1"]
        bout = lg["s0"] < m < lg["s0"] + lg["largeur"] or lg["s1"] - lg["largeur"] < m < lg["s1"]
        for k in range(10):
            if d and k in (4, 5):
                continue
            mat = "bordure" if k in (0, 9) else "ligne" if ligne and (k in (2, 7) or bout and 2 < k < 7) else "enrobe"
            quad((sa, ca), (sb, cb), k, mat)
        for k, sens in ((0, 1), (10, -1)):  # flancs, 1,05 m : jusque sous le ballast de la maquette
            p, q = (sa, ca[k], z_quai(sa, ca[k])), (sb, cb[k], z_quai(sb, cb[k]))
            L.face("bordure", [p, q, (*q[:2], q[2] - 1.05), (*p[:2], p[2] - 1.05)], (0, -sens, 0))
    for s, sens in ((s0, -1), (s1, 1)):
        a, b = bords(s)
        f = [(s, a, z_quai(s, a)), (s, a, z_quai(s) - 0.6), (s, b, z_quai(s) - 0.6), (s, b, z_quai(s, b))]
        L.face("bordure", f, (sens, 0, 0))
    return L


def quai_un():
    L, lg = Lot(), Q1["ligne_blanche"]
    nord = Q1["bord_nord"]
    ss = pas_s(nord[0][0], nord[-1][0], 2.5, *[p[0] for p in nord[1:-1]], lg["s1"])
    for sa, sb in zip(ss, ss[1:]):
        m, za, zb = (sa + sb) / 2, z_quai1(sa), z_quai1(sb)
        ba, bb = interp(sa, Q1["profil"]), interp(sb, Q1["profil"])
        na, nb = interp(sa + 1e-6, nord), interp(sb - 1e-6, nord)
        e, w = lg["axe_depuis_bord"], lg["largeur"] / 2
        ca, cb = [na, ba - e - w, ba - e + w, ba - 0.35, ba], [nb, bb - e - w, bb - e + w, bb - 0.35, bb]
        if m > lg["s1"]:  # bande étroite à l'est, sans ligne
            ca, cb = [na, ba - 0.35, ba], [nb, bb - 0.35, bb]
            mats = ("enrobe", "bordure")
        else:
            mats = ("enrobe", "ligne", "enrobe", "bordure")
        for k, mat in enumerate(mats):
            L.face(mat, [(sa, ca[k], za), (sb, cb[k], zb), (sb, cb[k + 1], zb), (sa, ca[k + 1], za)])
        L.face("bordure", [(sb, bb, zb), (sa, ba, za), (sa, ba, za - 1.05), (sb, bb, zb - 1.05)], (0, 1, 0))
        L.face("bordure", [(sa, na, za), (sb, nb, zb), (sb, nb, zb - 1.05), (sa, na, za - 1.05)], (0, -1, 0))
    for s, sens in ((ss[0], -1), (ss[-1], 1)):
        a, b, z = interp(s, nord), interp(s, Q1["profil"]), z_quai1(s)
        f = [(s, a, z), (s, a, z - 1.05), (s, b, z - 1.05), (s, b, z)]
        L.face("bordure", f, (sens, 0, 0))
    return L


def marquise_deux():
    """Toit à deux pans très plats, rives claires, poutres en travers, poteaux centraux (doublés de part et d'autre de la trémie)."""
    L = Lot()
    s0, s1, rive = M2["s0"], M2["s1"], M2["rive_m"]["valeur"]
    ss = pas_s(s0, s1, 4.0, -5.0, 0.0)
    N, S, F = (lambda s, k=k: interp(s, M2[k]) for k in ("bord_nord", "bord_sud", "faitage"))
    for a, b in zip(ss, ss[1:]):
        for g0, g1 in ((N, F), (F, S)):
            h = [(a, g0(a)), (b, g0(b)), (b, g1(b)), (a, g1(a))]
            L.face("toit", [(*p, z_toit2(*p)) for p in h])
            L.face("sous_face", [(*p, z_toit2(*p) - 0.12) for p in reversed(h)])
        for g, sens in ((N, -1), (S, 1)):
            f = [(a, g(a), z_toit2(a, g(a)) + 0.01), (b, g(b), z_toit2(b, g(b)) + 0.01), (b, g(b), z_toit2(b, g(b)) - rive), (a, g(a), z_toit2(a, g(a)) - rive)]
            L.face("beige", f, (0, sens, 0))
    for s, sens in ((s0, -1), (s1, 1)):
        f = [(s, N(s), z_toit2(s, N(s)) - rive), (s, F(s), z_toit2(s, F(s)) - rive), (s, S(s), z_toit2(s, S(s)) - rive)]
        f += [(p[0], p[1], p[2] + rive + 0.01) for p in reversed(f)]
        L.face("beige", f, (sens, 0, 0))
    np_ = round((s1 - s0 - 3.0) / M2["pas_poteaux"]["valeur"])
    for k in range(np_ + 1):
        s = s0 + 1.5 + (s1 - s0 - 3.0) * k / np_
        f, h = F(s), M2["poutre_m"]["valeur"]
        for bout, sg in ((N(s) + 0.15, -1), (S(s) - 0.15, 1)):  # poutre amincie vers la rive
            zf, zb = z_toit2(s, f) - 0.12, z_toit2(s, bout) - 0.12
            L.solide("acier_brun", [(s - 0.08, f, zf - h), (s + 0.08, f, zf - h), (s + 0.08, bout, zb - 0.13), (s - 0.08, bout, zb - 0.13)],
                     [(s - 0.08, f, zf), (s + 0.08, f, zf), (s + 0.08, bout, zb), (s - 0.08, bout, zb)])
        t = dans_tremie(s, 0.6)
        pieds = [axe(s) - t[2] - 0.32, axe(s) + t[2] + 0.32] if t else [f]
        for n in pieds:
            zh = z_toit2(s, n) - 0.12 - h * 0.7
            for dn in (-0.13, 0.13):  # profilé en I : deux ailes et une âme
                L.boite("acier_brun", s - 0.12, s + 0.12, n + dn - 0.015, n + dn + 0.015, z_quai(s, n) - 0.05, zh)
            L.boite("acier_brun", s - 0.012, s + 0.012, n - 0.115, n + 0.115, z_quai(s, n) - 0.05, zh)
    k = 0
    s = s0 + 3.0
    while s < s1 - 2:  # tubes lumineux, deux files (photos) ; pas estimé
        for dn in (-2.1, 2.1):
            z = z_toit2(s, F(s) + dn) - 0.12
            L.boite("lampe", s - 0.75, s + 0.75, F(s) + dn - 0.07, F(s) + dn + 0.07, z - 0.12, z)
        k += 1
        s = s0 + 3.0 + 4.0 * k
    return L


def marquise_un():
    """Dalle plate en porte-à-faux contre le bâtiment, sans poteau."""
    L = Lot()
    ss = pas_s(M1["s0"], M1["s1"], 8.0, 0.0, *[p[0] for p in M1["bord_nord"][1:-1]])
    z1 = M1["z_dessus"] + DEC
    z0 = z1 - M1["epaisseur"]["valeur"]
    nord = M1["bord_nord"]
    for a, b in zip(ss, ss[1:]):
        na, nb, sa, sb = interp(a, nord), interp(b, nord), interp(a, M1["bord_sud"]), interp(b, M1["bord_sud"])
        L.face("dalle", [(a, na, z1), (b, nb, z1), (b, sb, z1), (a, sa, z1)])
        L.face("beige", [(a, sa, z0), (b, sb, z0), (b, nb, z0), (a, na, z0)])
        L.face("beige", [(b, sb, z1), (a, sa, z1), (a, sa, z0), (b, sb, z0)], (0, 1, 0))
        L.face("beige", [(a, na, z1), (b, nb, z1), (b, nb, z0), (a, na, z0)], (0, -1, 0))
        if b - a > 3:
            m, n = (a + b) / 2, (sa + sb) / 2 - 1.3
            L.boite("lampe", m - 0.75, m + 0.75, n - 0.08, n + 0.08, z0 - 0.12, z0)
    for s, sens in ((M1["s0"], -1), (M1["s1"], 1)):
        f = [(s, interp(s, nord), z1), (s, interp(s, nord), z0), (s, interp(s, M1["bord_sud"]), z0), (s, interp(s, M1["bord_sud"]), z1)]
        L.face("beige", f, (sens, 0, 0))
    return L


def marches(L, s_haut, s_bas, z_haut, z_bas, k, na, nb):
    """Volée de k contremarches le long de s ; le haut est au niveau de l'arrivée. na(s), nb(s) : bords."""
    g, r = (s_bas - s_haut) / k, (z_haut - z_bas) / k
    for i in range(k):
        a, b, z = s_haut + g * i, s_haut + g * (i + 1), z_haut - r * (i + 1)
        L.face("beton", dessus([(a, na(a), z), (b, na(b), z), (b, nb(b), z), (a, nb(a), z)]))
        L.face("beton", [(a, na(a), z + r), (a, nb(a), z + r), (a, nb(a), z), (a, na(a), z)], (g, 0, 0))


def dessus(f):
    return f if normale(f)[2] > 0 else f[::-1]


def garde_corps(L, pts, h=0.95, pas=2.0):
    """Lisse ronde sur potelets ; pts : (s, n, z du sol)."""
    for a, b in zip(pts, pts[1:]):
        L.tube("gris", (*a[:2], a[2] + h), (*b[:2], b[2] + h), 0.022, 6)
        k = max(1, round(math.dist(a[:2], b[:2]) / pas))
        for i in range(k + 1):
            p = [a[j] + (b[j] - a[j]) * i / k for j in range(3)]
            L.tube("gris", p, (*p[:2], p[2] + h), 0.018, 5)


def acces_quai():
    """Trémies du quai central : murs, escaliers, rampe, portails sombres du couloir, murets, toit de l'escalier ouest."""
    L = Lot()
    for (s0, s1, d, fond), ouest in zip(tremies(), (True, False)):
        na, nb = (lambda s, d=d: axe(s) - d), (lambda s, d=d: axe(s) + d)
        ss = pas_s(s0, s1, 4.0)
        ep = 0.15
        for a, b in zip(ss, ss[1:]):
            for g, sg in ((na, -1), (nb, 1)):
                f = [(a, g(a), z_quai(a) + 0.0), (b, g(b), z_quai(b)), (b, g(b), fond), (a, g(a), fond)]
                L.face("beton", f, (0, -sg, 0))
                bas = [(a, g(a), z_quai(a) - 0.12), (b, g(b), z_quai(b) - 0.12), (b, g(b) + sg * ep, z_quai(b) - 0.12), (a, g(a) + sg * ep, z_quai(a) - 0.12)]
                L.solide("beton", bas, [(p[0], p[1], p[2] + 1.12) for p in bas])
        ferme = [s1] if ouest else []  # la trémie ouest est fermée à l'est ; la principale est ouverte aux deux bouts
        for s in ferme:
            L.face("beton", [(s, na(s), z_quai(s)), (s, nb(s), z_quai(s)), (s, nb(s), fond), (s, na(s), fond)], (-1, 0, 0))
            L.boite("beton", s, s + ep, na(s) - ep, nb(s) + ep, z_quai(s) - 0.12, z_quai(s) + 1.0)
        esc = (TO if ouest else TP)["escalier"]
        zh = z_quai(esc["s_haut"])
        marches(L, esc["s_haut"], esc["s_bas"], zh, fond, esc["marches"], na, nb)
        for g, sg in ((na, 1), (nb, -1)):  # mains courantes
            L.tube("gris", (esc["s_haut"], g(esc["s_haut"]) + sg * 0.07, zh + 0.9), (esc["s_bas"], g(esc["s_bas"]) + sg * 0.07, fond + 0.9), 0.022, 6)
        if ouest:
            t = TO["toit"]
            z0, z1 = z_quai(t["s0"]) + t["h"] - 0.18, z_quai(t["s0"]) + t["h"]
            L.boite("beton", t["s0"], t["s1"], t["n0"], t["n1"], z0, z1, "toit")
            for a, b, g in ((t["s0"] + 0.1, t["s1"] - 0.1, na(-128) - ep / 2), (t["s0"] + 0.1, t["s1"] - 0.1, nb(-128) + ep / 2)):
                L.boite("verre", a, b, g - 0.01, g + 0.01, z_quai(-128) + 1.0, z0)
                for i in range(5):
                    s = a + (b - a) * i / 4
                    L.boite("gris", s - 0.04, s + 0.04, g - 0.04, g + 0.04, z_quai(s) + 0.9, z0)
            continue
        ra, (c0, c1) = TP["rampe"], TP["s_couloir"]
        for a, b in zip(ss, ss[1:]):  # rampe
            b = min(b, ra["s_bas"])
            if a < b:
                zr = lambda s: z_quai(ra["s_haut"]) + (fond - z_quai(ra["s_haut"])) * (s - ra["s_haut"]) / (ra["s_bas"] - ra["s_haut"])  # noqa: E731
                L.face("enrobe", dessus([(a, na(a), zr(a)), (b, na(b), zr(b)), (b, nb(b), zr(b)), (a, nb(a), zr(a))]))
                for g, sg in ((na, 1), (nb, -1)):
                    L.tube("gris", (a, g(a) + sg * 0.07, zr(a) + 0.9), (b, g(b) + sg * 0.07, zr(b) + 0.9), 0.022, 6)
        L.face("enrobe", dessus([(c0, na(c0), fond), (c1, na(c1), fond), (c1, nb(c1), fond), (c0, nb(c0), fond)]))
        for g, sg in ((na, 1), (nb, -1)):  # départs du couloir, vers la gare et vers le sud
            f = [(c0, g(c0) + sg * 0.02, fond), (c1, g(c1) + sg * 0.02, fond), (c1, g(c1) + sg * 0.02, fond + 2.5), (c0, g(c0) + sg * 0.02, fond + 2.5)]
            L.face("sombre", f, (0, sg, 0))
    return L


def fonds_provisoires():
    """Fermeture sombre au ras du terrain quand il n'est pas percé (le terrain est à DEC sous le quai)."""
    L = Lot()
    for s0, s1, d, _ in tremies():
        ss = pas_s(s0, s1, 4.0)
        for a, b in zip(ss, ss[1:]):
            L.face("sombre", dessus([(s, axe(s) + k * d, z_quai(s) - DEC + 0.07) for s, k in ((a, -1), (b, -1), (b, 1), (a, 1))]))
    return L


def acces_sud():
    """Rampe, palier et deux volées à ciel ouvert au sud des voies (plan orthophoto, altitudes swissALTI3D)."""
    L, r, e1, p, e2, ep = Lot(), SUD["rampe"], SUD["escalier_1"], SUD["palier"], SUD["escalier_2"], SUD["murs"]["epaisseur"]
    pose = 0.12  # au-dessus du terrain à 1 m de la maquette
    n0, n1 = r["n0"], r["n1"]
    # côté sud, des points relevés tombent dans la fosse de l'escalier : on garde l'enveloppe haute du profil (ESTIMÉ)
    haut_sud = []
    for q in SUD["terrain_sud"]:
        while len(haut_sud) > 1 and (haut_sud[-1][0] - haut_sud[-2][0]) * (q[1] - haut_sud[-2][1]) - (haut_sud[-1][1] - haut_sud[-2][1]) * (q[0] - haut_sud[-2][0]) >= 0:
            haut_sud.pop()
        haut_sud.append(q)

    def zf(s):
        if s < r["s_bas"]:
            return r["z_haut"] + (r["z_bas"] - r["z_haut"]) * (s - r["s_haut"]) / (r["s_bas"] - r["s_haut"]) + pose
        return (r["z_bas"] if s < (e1["s_bas"] + e1["s_haut"]) / 2 else p["z"]) + pose

    ss = pas_s(r["s_haut"], e1["s_bas"], 4.0, r["s_bas"])
    for a, b in zip(ss, ss[1:]):
        L.face("enrobe", dessus([(a, n0, zf(a)), (b, n0, zf(b)), (b, n1, zf(b)), (a, n1, zf(a))]))
    marches(L, e1["s_haut"], e1["s_bas"], p["z"] + pose, r["z_bas"] + pose, e1["marches"]["valeur"], lambda s: n0, lambda s: n1)
    L.face("beton", dessus([(p["s0"], n0, p["z"] + pose), (p["s1"], n0, p["z"] + pose), (p["s1"], p["n1"], p["z"] + pose), (p["s0"], p["n1"], p["z"] + pose)]))
    k = e2["marches"]["valeur"]
    g, h = (e2["n_haut"] - e2["n_bas"]) / k, (e2["z_haut"] - p["z"]) / k
    for i in range(k):
        n, z = e2["n_bas"] + g * i, p["z"] + pose + h * (i + 1)
        L.face("beton", dessus([(e2["s0"], n, z), (e2["s1"], n, z), (e2["s1"], n + g, z), (e2["s0"], n + g, z)]))
        L.face("beton", [(e2["s0"], n, z - h), (e2["s0"], n, z), (e2["s1"], n, z), (e2["s1"], n, z - h)], (0, -1, 0))

    def mur(a, b, m0, m1, haut, bas):
        c = [(a, m0), (b, m0), (b, m1), (a, m1)]
        L.solide("beton", [(*q, bas) for q in c], [(*q, haut(q[0])) for q in c], "bordure")

    nord = lambda s: max(interp(s, SUD["terrain_nord"]) + 0.12, zf(s) + 0.25)  # noqa: E731
    sud = lambda s: max(interp(s, haut_sud) + 0.12, zf(s) + 0.25)  # noqa: E731
    sn = pas_s(r["s_haut"], p["s1"] + ep, 4.0)
    for a, b in zip(sn, sn[1:]):
        mur(a, b, n0 - ep, n0, nord, 486.2)
    sm = pas_s(r["s_haut"], p["s0"], 4.0)
    for a, b in zip(sm, sm[1:]):
        mur(a, b, n1, n1 + ep, sud, 486.2)
    # « percer » creuse la maille de 1 m jusqu'à 1,2 m dehors : une bande au niveau mesuré referme ce creux le long des murs
    for prof, na, nb, ligne in (("terrain_nord", n0 - ep - 1.6, n0 - ep, sn), ("terrain_sud", n1 + ep, n1 + ep + 1.6, sm)):
        for a, b in zip(ligne, ligne[1:]):
            z = [interp(q, haut_sud if prof == "terrain_sud" else SUD[prof]) for q in (a, b)]
            da, db = (0.10, -0.03) if prof == "terrain_nord" else (-0.03, 0.10)  # le bord extérieur plonge sous le terrain
            L.face("enrobe", dessus([(a, na, z[0] - da), (b, na, z[1] - da), (b, nb, z[1] - db), (a, nb, z[0] - db)]))
            dehors, sens, d = (na, -1, da) if prof == "terrain_nord" else (nb, 1, db)  # jupe : ferme le vide sous le bord extérieur
            L.face("beton", [(a, dehors, z[0] - d - 1.5), (b, dehors, z[1] - d - 1.5), (b, dehors, z[1] - d), (a, dehors, z[0] - d)][::sens], (0, sens, 0))
    zt = e2["z_haut"] + 0.15
    mur(p["s1"], p["s1"] + ep, n0, e2["n_haut"], lambda s: zt, 488.2)
    mur(e2["s0"] - ep, e2["s0"], n1, e2["n_haut"], lambda s: zt - 0.4, 488.2)
    c0, c1 = TP["s_couloir"]
    L.face("sombre", [(c1, n0 + 0.02, zf(c0)), (c1, n0 + 0.02, zf(c0) + 2.5), (c0, n0 + 0.02, zf(c0) + 2.5), (c0, n0 + 0.02, zf(c0))], (0, 1, 0))
    garde_corps(L, [(s, n1 + ep / 2, sud(s)) for s in sm])
    garde_corps(L, [(e2["s0"] + 0.08, e2["n_bas"], p["z"] + pose), (e2["s0"] + 0.08, e2["n_haut"], e2["z_haut"] + pose)], 0.9, 1.8)
    garde_corps(L, [(e2["s1"] - 0.08, e2["n_bas"], p["z"] + pose), (e2["s1"] - 0.08, e2["n_haut"], e2["z_haut"] + pose)], 0.9, 1.8)
    return L


# ------------------------------------------------------------------- écriture au trait, sans police
TRAITS = {"S": [[(1, .82), (.8, 1), (.2, 1), (0, .8), (.2, .52), (.8, .48), (1, .2), (.8, 0), (.2, 0), (0, .18)]], "I": [[(.5, 0), (.5, 1)]],
          "O": [[(.25, 0), (0, .25), (0, .75), (.25, 1), (.75, 1), (1, .75), (1, .25), (.75, 0), (.25, 0)]], "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
          "A": [[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], "B": [[(0, 0), (0, 1), (.75, 1), (.95, .77), (.75, .53), (0, .53)], [(.75, .53), (1, .27), (.75, 0), (0, 0)]],
          "C": [[(1, .8), (.75, 1), (.25, 1), (0, .75), (0, .25), (.25, 0), (.75, 0), (1, .2)]], "D": [[(0, 0), (0, 1), (.6, 1), (1, .7), (1, .3), (.6, 0), (0, 0)]],
          "2": [[(0, .8), (.25, 1), (.75, 1), (1, .78), (.9, .5), (0, 0), (1, 0)]], "3": [[(0, .85), (.25, 1), (.75, 1), (1, .78), (.7, .53), (.35, .53)], [(.7, .53), (1, .25), (.75, 0), (.25, 0), (0, .15)]]}


def lettre(L, c, y, z, lg, h, x, sens, ep):
    """Caractère au trait dans le plan x = constante, lisible depuis +x (sens 1) ou -x (sens -1) ; repère direct (x, y, z)."""
    for trait in TRAITS[c]:
        for i, ((u0, v0), (u1, v1)) in enumerate(zip(trait, trait[1:])):
            a, b = (u0 * lg, v0 * h), (u1 * lg, v1 * h)
            d = math.dist(a, b)
            t = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
            a, b = (a[0] - t[0] * ep * .35, a[1] - t[1] * ep * .35), (b[0] + t[0] * ep * .35, b[1] + t[1] * ep * .35)
            q = (-t[1] * ep / 2, t[0] * ep / 2)
            f = [(a[0] - q[0], a[1] - q[1]), (b[0] - q[0], b[1] - q[1]), (b[0] + q[0], b[1] + q[1]), (a[0] + q[0], a[1] + q[1])]
            xx = x + sens * 0.0005 * i  # évite deux traits exactement confondus
            f = [(xx, y + sens * (u - lg / 2), z + v) for u, v in f]
            L.face("blanc", f if normale(f)[0] * sens > 0 else f[::-1])


# ------------------------------------------------------------------- modèles partagés : repère direct, x le long des voies, y vers le nord, z = 0 au sol
def mod_mat(demi, genre):
    """Mât de 6 m, deux luminaires en travers ; bras à deux pavillons pour les mâts de secteur."""
    L = Lot()
    L.boite("beton", -.2, .2, -.2, .2, -.05, .04)
    L.tube("gris", (0, 0, 0), (0, 0, 6.0), .075, 10, .05)
    if demi:
        L.boite("gris", -.04, .04, -.12, .12, 5.86, 5.94)
        for k in (-1, 1):
            y0, y1 = sorted((k * .1, k * demi))
            L.boite("lampe", -.14, .14, y0, y1, 5.84, 5.88)
            L.boite("blanc", -.15, .15, y0, y1, 5.88, 6.0)
    if genre == "secteur":
        lg, h = D["haut_parleurs"]["longueur"] / 2, D["haut_parleurs"]["h"] 
        L.tube("acier_brun", (-lg + .35, 0, h), (lg - .35, 0, h), .025, 6)
        for k in (-1, 1):
            L.tube("acier_brun", (k * .1, 0, h), (k * (lg - .3), 0, h), .05, 10)
            L.tube("acier_brun", (k * (lg - .3), 0, h), (k * lg, 0, h), .05, 12, .20)
    return L


def mod_secteur(c):
    """Panneau double « secteur, voie » de part et d'autre du mât : voie 2 au nord, voie 3 au sud."""
    L = Lot()
    for k, voie in ((1, "2"), (-1, "3")):
        y0, y1 = sorted((k * .12, k * 1.62))
        L.boite("bleu", -.06, .06, y0, y1, 3.05, 3.75)
        for sens in (1, -1):
            g, dr = (y0 + .38, y1 - .38) if sens > 0 else (y1 - .38, y0 + .38)
            lettre(L, c, g, 3.17, .27, .38, sens * .062, sens, .055)
            lettre(L, voie, dr, 3.17, .27, .38, sens * .062, sens, .055)
    return L


def mod_sion():
    L, w, h = Lot(), D["panneau_SION"]["largeur"], D["panneau_SION"]["hauteur"]
    L.boite("bleu", -.04, .04, -w / 2, w / 2, 0, h)
    for y in (-w / 2 + .2, w / 2 - .2):
        L.tube("gris", (0, y, h), (0, y, h + .62), .012, 5)
    for sens in (1, -1):
        for i, c in enumerate("SION"):
            lettre(L, c, sens * (i - 1.5) * .36, .08, .18, .20, sens * .042, sens, .04)
    return L


def mod_horloge():
    """Horloge suspendue à deux faces ; z = 0 au centre du cadran."""
    L, r = Lot(), D["horloges"]["diametre"]["valeur"] / 2
    L.tube("gris", (-.09, 0, 0), (.09, 0, 0), r + .03, 32)
    L.tube("blanc", (-.095, 0, 0), (.095, 0, 0), r, 32)
    L.tube("gris", (0, 0, r), (0, 0, r + .30), .025, 6)
    for sens in (1, -1):
        def barre(ang, a, b, ep, mat, x):
            u, v = math.sin(ang), math.cos(ang)
            f = [(sens * x, sens * (u * q + v * e), v * q - u * e) for q, e in ((a, -ep / 2), (b, -ep / 2), (b, ep / 2), (a, ep / 2))]
            L.face(mat, f if normale(f)[0] * sens > 0 else f[::-1])
        for i in range(12):
            barre(math.radians(30 * i), r * .76, r * .94, .028 if i % 3 else .036, "sombre", .097)
        barre(math.radians(305), -.06, r * .60, .036, "sombre", .100)
        barre(math.radians(60), -.06, r * .86, .030, "sombre", .102)
        barre(math.radians(180), -.08, r * .66, .010, "rouge", .104)
    return L


def mod_banc():
    """Paroi pleine et deux bancs dos à dos (forme lue d'en haut ; lattes et pieds estimés)."""
    L, a, h = Lot(), D["bancs_doubles"]["longueur"] / 2, D["bancs_doubles"]["h"]
    L.boite("sombre", -a, a, -.03, .03, .12, h)
    for x in (-a + .05, a - .05):
        L.boite("gris", x - .04, x + .04, -.05, .05, 0, h)
    for k in (-1, 1):
        for i in range(4):
            y = k * (.13 + .10 * i)
            L.boite("bois", -1.2, 1.2, y - .04, y + .04, .43, .46)
        for x in (-1.15, 1.15):
            y0, y1 = sorted((k * .05, k * .50))
            L.boite("gris", x - .025, x + .025, y0, y1, .38, .43)
            y0, y1 = sorted((k * .44, k * .50))
            L.boite("gris", x - .025, x + .025, y0, y1, 0, .64)
    return L


def mod_panneau(sureleve):
    L, w, h = Lot(), D["panneaux_info"]["largeur"] / 2, D["panneaux_info"]["h"]
    z = .75 if sureleve else .08
    L.boite("gris", -w, w, -.06, .06, z, z + h - .08)
    for sg in (-1, 1):
        f = [(-w + .06, sg * .062, z + .06), (w - .06, sg * .062, z + .06), (w - .06, sg * .062, z + h - .14), (-w + .06, sg * .062, z + h - .14)]
        L.face("blanc", f if normale(f)[1] * sg > 0 else f[::-1])
    for x in (-w + .05, w - .05):
        L.boite("gris", x - .04, x + .04, -.04, .04, 0, z)
    return L


def mod_distributeur():
    L, (a, b, h) = Lot(), D["distributeurs"]["dim"]
    L.boite("blanc", -a / 2, a / 2, -b / 2, b / 2, 0, h)
    for sg in (-1, 1):
        f = [(-a / 2 + .06, sg * (b / 2 + .004), .55), (a / 2 - .26, sg * (b / 2 + .004), .55), (a / 2 - .26, sg * (b / 2 + .004), h - .12), (-a / 2 + .06, sg * (b / 2 + .004), h - .12)]
        L.face("sombre", f if normale(f)[1] * sg > 0 else f[::-1])
    return L


def mod_caisson():
    L, (a, b, h) = Lot(), D["caisson_orange"]["dim"]
    L.boite("orange", -a / 2, a / 2, -b / 2, b / 2, 0, h)
    return L


def mod_tableau():
    """Grand tableau en travers, sur le mât de l'escalier ouest ; contenu inconnu, laissé vide."""
    L, t = Lot(), D["tableau_affichage"]
    c = (t["n0"] + t["n1"]) / 2
    a = t["n1"] - c
    L.boite("bleu", -.10, .10, -a, a, t["z0"], t["z1"])
    for sg in (-1, 1):
        f = [(sg * .102, -a + .1, t["z0"] + .1), (sg * .102, a - .1, t["z0"] + .1), (sg * .102, a - .1, t["z1"] - .1), (sg * .102, -a + .1, t["z1"] - .1)]
        L.face("sombre", f if normale(f)[0] * sg > 0 else f[::-1])
    return L


def mod_abri():
    """Abri vitré : toit et emprise mesurés, parois estimées (portes ouvertes au sud et au nord)."""
    L, q = Lot(), D["abri"]
    a, b, h = (q["s1"] - q["s0"]) / 2, (q["n1"] - q["n0"]) / 2, q["h"]
    L.boite("gris", -a, a, -b, b, h - .16, h, "blanc")
    L.boite("sombre", -a + .2, a - .2, -b + .2, b - .2, h, h + .02)
    for x in (-a + .12, -a / 3, a / 3, a - .12):
        for y in (-b + .12, b - .12):
            L.boite("gris", x - .04, x + .04, y - .04, y + .04, 0, h - .16)
    for y in (-b + .12, b - .12):
        for x0, x1 in ((-a + .16, -a / 3 - .04), (a / 3 + .04, a - .16)):
            L.boite("verre", x0, x1, y - .008, y + .008, .12, h - .2)
    for x in (-a + .12, a - .12):
        L.boite("verre", x - .008, x + .008, -b + .16, b - .16, .12, h - .2)
    L.boite("bois", a / 3, a - .3, -.2, .2, .42, .47)
    for x in (a / 3 + .15, a - .45):
        L.boite("gris", x - .03, x + .03, -.18, .18, 0, .42)
    return L


def objets():
    """Modèles partagés et poses : {nom: Lot}, [(nom du modèle, s, n, z, échelle z)]."""
    M, P = {}, []

    def poser(nom, f, s, n, z, ez=1.0):
        M.setdefault(nom, f() if nom not in M else None)
        P.append((nom, s, n, z, ez))

    for m in D["mats"]["liste"]:
        g, dl = m["genre"], m["demi_luminaire"]
        poser(f"mat_{g}_{int(dl * 100)}", lambda g=g, dl=dl: mod_mat(dl, g), m["s"], m["n"], z_quai(m["s"], m["n"]), m["h"] / 6.0)
    for m in D["mats"]["sans_luminaire"]:
        poser("mat_nu", lambda: mod_mat(0, "nu"), m["s"], m["n"], z_quai(m["s"], m["n"]))
    for c, s in D["secteurs"]["liste"]:
        n = next(m["n"] for m in D["mats"]["liste"] if m["s"] == s)
        if s != D["tableau_affichage"]["s"]:
            poser("secteur_" + c, lambda c=c: mod_secteur(c), s, n, z_quai(s, n))
        else:  # le grand tableau occupe la même hauteur : panneau de secteur au-dessus
            poser("secteur_" + c, lambda c=c: mod_secteur(c), s, n, z_quai(s, n) + 1.55)
    t = D["tableau_affichage"]
    poser("tableau", mod_tableau, t["s"], (t["n0"] + t["n1"]) / 2, z_quai(t["s"]))
    for s, n in D["bancs_doubles"]["liste"]:
        poser("banc_double", mod_banc, s, n, z_quai(s, n))
    for s, n, haut in D["panneaux_info"]["liste"]:
        poser("panneau_info" + ("_haut" if haut else ""), lambda haut=haut: mod_panneau(haut), s, n, z_quai(s, n))
    for s, n in D["distributeurs"]["liste"]:
        poser("distributeur", mod_distributeur, s, n, z_quai(s, n))
    c = D["caisson_orange"]
    poser("caisson", mod_caisson, c["s"], c["n"], z_quai(c["s"], c["n"]))
    a = D["abri"]
    s, n = (a["s0"] + a["s1"]) / 2, (a["n0"] + a["n1"]) / 2
    poser("abri", mod_abri, s, n, z_quai(s, n))
    r = D["horloges"]["diametre"]["valeur"] / 2
    for s, n, q in D["horloges"]["liste"]:
        plafond = z_toit2(s, n) - 0.12 if q == 2 else M1["z_dessus"] + DEC - M1["epaisseur"]["valeur"]
        poser("horloge", mod_horloge, s, n, plafond - r - .30)
    for s in D["panneau_SION"]["liste"]:
        n = interp(s, M2["faitage"])
        poser("panneau_SION", mod_sion, s, n, z_toit2(s, n) - 0.12 - .62 - D["panneau_SION"]["hauteur"])
    return M, P


GRANDS = {"Quai_central": quai_central, "Quai_1": quai_un, "Marquise_quai_2": marquise_deux, "Marquise_quai_1": marquise_un,
          "Acces_quai_central": acces_quai, "Acces_sud": acces_sud}


def controle():
    """Contrôles sans Blender : cotes, faces, emprise. Rend la liste des défauts."""
    faux, total, uniques = [], 0, 0
    M, P = objets()
    lots = {**{k: f() for k, f in GRANDS.items()}, "Fonds": fonds_provisoires()}
    for nom, L in lots.items():
        V, F, _ = L.en_scene()
        total += len(F)
        uniques += len(F)
        nuls = sum(math.sqrt(sum(c * c for c in normale([V[i] for i in f]))) < 1e-6 for f in F)
        s, n, z = zip(*L.V)
        print(f"RAPPORT {nom} : {len(F)} faces, s {min(s):.1f} à {max(s):.1f}, n {min(n):.1f} à {max(n):.1f}, z {min(z):.2f} à {max(z):.2f}, faces nulles {nuls}")
        if nuls:
            faux.append(f"{nom} : {nuls} faces nulles")
        if set(L.M) - set(COUL):
            faux.append(f"{nom} : matière inconnue")
    for nom, L in M.items():
        k = sum(p[0] == nom for p in P)
        nuls = sum(math.sqrt(sum(c * c for c in normale([L.V[i] for i in f]))) < 1e-7 for f in L.F)
        total += k * len(L.F)
        uniques += len(L.F)
        if nuls or set(L.M) - set(COUL):
            faux.append(f"modèle {nom} : {nuls} faces nulles")
    p = QC["profil"]
    lg = QC["rampe_est"]["s0"] - QC["rampe_ouest"]["s1"]
    aire = sum((b[0] - a[0]) * (b[2] - b[1] + a[2] - a[1]) / 2 for a, b in zip(p, p[1:]))
    print(f"RAPPORT quai central : {lg:.1f} m entre les rampes (CFF {QC['longueur_publiee_CFF_m']}), {aire:.0f} m² (CFF {QC['surface_publiee_CFF_m2']}), largeur {min(q[2] - q[1] for q in p):.2f} à {max(q[2] - q[1] for q in p):.2f} m")
    nord = Q1["bord_nord"]
    print(f"RAPPORT quai 1 : {nord[-1][0] - nord[0][0]:.1f} m (CFF {Q1['longueur_publiee_CFF_m']})")
    if abs(lg - QC["longueur_publiee_CFF_m"]) > 3 or abs(aire / QC["surface_publiee_CFF_m2"] - 1) > 0.05:
        faux.append("quai central : longueur ou surface loin des valeurs CFF")
    if any(q[2] - q[1] < 2.5 for q in p):
        faux.append("quai central : largeur anormale")
    for nom, s, n, z, _ in P:
        a, b = bords(s)
        if nom != "horloge" and not (a + .5 < n < b - .5 and QC["rampe_ouest"]["s0"] < s < QC["rampe_est"]["s1"]):
            faux.append(f"{nom} hors du quai (s {s})")
    for s0, s1, d, fond in tremies():
        libre = min(min(axe(s) - d - bords(s)[0], bords(s)[1] - axe(s) - d) for s in (s0, (s0 + s1) / 2, s1))
        print(f"RAPPORT trémie s {s0} à {s1} : passage libre de {libre:.2f} m de chaque côté, profondeur {z_quai((s0 + s1) / 2) - fond:.2f} m")
        if libre < 1.5:
            faux.append(f"trémie s {s0} : passage trop étroit")
    for nom, t in (("principale", TP), ("ouest", TO)):
        e = t["escalier"]
        print(f"RAPPORT escalier {nom} : marche {abs(e['s_haut'] - e['s_bas']) / e['marches']:.3f} x {(z_quai(e['s_haut']) - t['fond']) / e['marches']:.3f} m")
    print(f"RAPPORT hauteur sous la marquise 2 : {z_toit2(-20, axe(-20)) - .12 - M2['poutre_m']['valeur'] - z_quai(-20):.2f} m sous poutre ; dessus {z_toit2(-20, interp(-20, M2['faitage'])) - z_quai(-20):.2f} m")
    print("RAPPORT modèles", len(M), "poses", len(P), dict(Counter(q[0] for q in P)))
    print("RAPPORT faces affichées", total, "| faces uniques", uniques)
    if total >= 150000:
        faux.append("trop de faces")
    x, y = scene(12.3, 25.7)
    if math.dist(local(x, y), (12.3, 25.7)) > 1e-9:
        faux.append("repère : aller-retour faux")
    return faux


# =================================================================== doublons de l'ancienne gare
ANCIENS = ("quai", "beton_clair", "blanc", "metal", "toit_quai", "bois", "cff_bleu")


def est_ancien(mat, s, n):
    """Face de 51_GARE_CFF à remplacer : quais, marquises côté voies et leur mobilier (centre de la face dans le repère local)."""
    if mat not in ANCIENS or not -232 < s < 206:
        return False
    return (7.5 if mat in ("quai", "beton_clair", "blanc") else 11.0) < n < 33.0


def est_volume_quai(s, n, z):
    """Volume plein (bâtiment officiel ou OSM) posé sur le quai central : abri, toit de l'escalier ouest, marquise."""
    if z < z_quai(s) - DEC - 0.5:
        return False
    a, t = D["abri"], TO["toit"]
    return any(r[0] - .5 < s < r[1] + .5 and r[2] - .5 < n < r[3] + .5 for r in (
        (a["s0"], a["s1"], a["n0"], a["n1"]), (t["s0"], t["s1"], t["n0"], t["n1"]), (M2["s0"], M2["s1"], 21.6, 29.6)))


def est_distributeur(s, n):
    """Boîtes de 33_MOBILIER_OSM aux deux points OSM des distributeurs de boissons."""
    return any(math.dist((s, n), p) < .6 for p in ((32.5, 25.1), (-93.2, 26.7)))


def dans_acces_sud(s, n, marge=0.0):
    """Emprise à ciel ouvert de l'accès sud : rampe, première volée et palier, puis seconde volée."""
    r, p, e = SUD["rampe"], SUD["palier"], SUD["escalier_2"]
    return (r["s_haut"] - marge < s < p["s1"] + marge and r["n0"] - marge < n < r["n1"] + marge) or \
        (e["s0"] - marge < s < e["s1"] + marge and e["n_bas"] - marge < n < e["n_haut"])


def sol_acces_sud(s, n):
    """Altitude mesurée du sol fini de l'accès sud."""
    r, e1, p, e2 = SUD["rampe"], SUD["escalier_1"], SUD["palier"], SUD["escalier_2"]
    if n <= p["n1"] or s < p["s0"]:
        return interp(s, [(r["s_haut"], r["z_haut"]), (r["s_bas"], r["z_bas"]), (e1["s_bas"], r["z_bas"]), (e1["s_haut"], p["z"])])
    return interp(n, [(e2["n_bas"], p["z"]), (e2["n_haut"], e2["z_haut"])])


def est_ruban_gene(s, n):
    """Ruban de chemin drapé sur le terrain, à 0,14 m environ : il boucherait une trémie ou couvrirait l'accès sud."""
    t = dans_tremie(s, .5)
    return bool(t and abs(n - axe(s)) < t[2] + .5) or dans_acces_sud(s, n, .4)


def est_sur_quai(s, n):
    """Point sur le quai central, sur le quai 1 (hors arrière) ou dans l'accès sud : aucune plante n'y pousse sur l'orthophoto."""
    a, b = bords(s)
    if QC["rampe_ouest"]["s0"] < s < QC["rampe_est"]["s1"] and a < n < b:
        return True
    if Q1["bord_nord"][0][0] < s < Q1["bord_nord"][-1][0] and interp(s, Q1["profil"]) - 2.5 < n < interp(s, Q1["profil"]):
        return True
    return dans_acces_sud(s, n)


# =================================================================== Blender
def remplaces():
    """Collection masquée où vont les éléments remplacés."""
    c = bpy.data.collections.get("90_REMPLACES")
    if c is None:
        c = bpy.data.collections.new("90_REMPLACES")
        bpy.context.scene.collection.children.link(c)
    c.hide_render = c.hide_viewport = True
    return c


def deplacer(o, garder_dans_90):
    """Copie les faces désignées dans 90_REMPLACES puis les ôte de l'objet ; rend leur nombre. `garder_dans_90(s, n, z)`."""
    import bmesh
    import numpy as np

    me, k = o.data, len(o.data.polygons)
    if not k:
        return 0
    cen = np.empty(k * 3)
    me.polygons.foreach_get("center", cen)
    m4 = np.array(o.matrix_world)
    w = cen.reshape(-1, 3) @ m4[:3, :3].T + m4[:3, 3]
    s, n = local(w[:, 0], w[:, 1])
    proche = np.nonzero((s > -260) & (s < 210) & (n > 5) & (n < 62))[0]
    ote = {int(i) for i in proche if garder_dans_90(float(s[i]), float(n[i]), float(w[i, 2]))}
    if not ote:
        return 0
    if me.users > 1:
        print("RAPPORT laissé (maillage partagé)", o.name, len(ote), "faces", flush=True)
        return 0
    c90 = remplaces()
    d = o.copy()
    d.data = me.copy()
    d.name = "REMPLACE_V2_" + o.name
    c90.objects.link(d)
    for obj, jeter in ((d, set(range(k)) - ote), (o, ote)):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in jeter], context="FACES")
        bm.to_mesh(obj.data)
        bm.free()
    return len(ote)


def construire(percer):
    from commun import collection, couleur, maillage, sol_bvh

    if NOM in bpy.data.collections:
        raise SystemExit(f"RAPPORT {NOM} existe déjà : rien refait")
    if "51_GARE_CFF" not in bpy.data.collections:
        raise SystemExit("RAPPORT 51_GARE_CFF absente : mauvais fichier, rien fait")
    sol = sol_bvh()
    # le terrain de la scène doit être celui des mesures : écart médian sur l'axe du quai
    ec = sorted(z - (z_quai(s) - DEC) for s in range(-240, 191, 10) for z in [sol(*scene(s, axe(s)))] if z is not None)
    if len(ec) < 20:
        raise SystemExit("RAPPORT terrain introuvable sous le quai, rien fait")
    dz = ec[len(ec) // 2]
    print(f"RAPPORT sol de la maquette moins sol mesuré : min {ec[0]:.2f}, médiane {dz:.2f}, max {ec[-1]:.2f} m ; tout est posé avec {dz:.2f} m", flush=True)
    if abs(dz) > 0.6:
        raise SystemExit("RAPPORT écart de terrain trop grand, rien fait")

    n51 = Counter()
    for o in list(bpy.data.collections["51_GARE_CFF"].objects):
        if o.type == "MESH" and o.name.startswith("Gare_"):
            mat = o.name[5:].split(".")[0]
            n51[mat] += deplacer(o, lambda s, n, z, mat=mat: est_ancien(mat, s, n))
    print("RAPPORT 51_GARE_CFF, faces remplacées :", sum(n51.values()), {k: v for k, v in n51.items() if v}, flush=True)
    for nom, test in ((("03_BATIMENTS_OFFICIELS_3D", "17_MONUMENTS", "44_BATIMENTS_MANQUANTS", "44_BATIMENTS_OSM_MANQUANTS", "60_MURS_COUVERTS_MO"), est_volume_quai),
                      (("33_MOBILIER_OSM",), lambda s, n, z: est_distributeur(s, n))):
        for c in nom:
            if c not in bpy.data.collections:
                continue
            k = 0
            for o in list(bpy.data.collections[c].all_objects):
                if o.type != "MESH":
                    continue
                pts = [local(*(o.matrix_world @ mathutils_vecteur(q)).xy) for q in o.bound_box]
                if min(p[0] for p in pts) < 60 and max(p[0] for p in pts) > -140 and min(p[1] for p in pts) < 31 and max(p[1] for p in pts) > 21:
                    k += deplacer(o, test)
            print("RAPPORT", c, ": doublons sur le quai central", k, "faces", flush=True)

    for c in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION"):
        if c in bpy.data.collections:
            k = sum(deplacer(o, lambda s, n, z: est_ruban_gene(s, n)) for o in list(bpy.data.collections[c].all_objects) if o.type == "MESH")
            print("RAPPORT", c, ": rubans dans les trémies et l'accès sud", k, "faces", flush=True)
    for c in ("19_NATURE_MOBILIER", "46_PLANTES"):
        if c not in bpy.data.collections:
            continue
        cc = bpy.data.collections[c]
        gene = [o for o in cc.objects if o.parent is None and est_sur_quai(*local(o.location.x, o.location.y))]
        for o in gene:
            remplaces().objects.link(o)
            cc.objects.unlink(o)
        print("RAPPORT", c, ": plantes sur les quais ou l'accès sud", len(gene), [o.name for o in gene[:12]], flush=True)

    col = collection(NOM)
    noms = list(COUL)
    mats = [couleur("Gare2 " + k, *v) for k, v in COUL.items()]
    verre = next(x for x in mats[noms.index("verre")].node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    verre.inputs["Alpha"].default_value = 0.28
    grands = dict(GRANDS)
    if not percer:
        grands["Fonds_tremies"] = fonds_provisoires

    def objet(nom, V, F, M):
        util = sorted(set(M), key=noms.index)
        return maillage(col, nom, V, F, [mats[noms.index(k)] for k in util], [util.index(k) for k in M])

    for nom, f in grands.items():
        V, F, M = f().en_scene()
        objet("GA2_" + nom, [(x, y, z + dz) for x, y, z in V], F, M)
    modeles, poses = objets()
    supports = {nom: objet("GA2m_" + nom, L.V, L.F, L.M) for nom, L in modeles.items()}
    me = {nom: o.data for nom, o in supports.items()}
    for i, (nom, s, n, z, ez) in enumerate(poses):
        o = bpy.data.objects.new(f"GA2_{nom}_{i:02d}", me[nom])
        o.location, o.rotation_euler, o.scale = (*scene(s, n), z + dz), (0, 0, ANGLE), (1, 1, ez)
        col.objects.link(o)
    bpy.data.batch_remove(list(supports.values()))  # en une fois : une suppression par objet est lente dans cette scène
    print("RAPPORT", NOM, ":", len(col.objects), "objets,", sum(len(o.data.polygons) for o in col.objects), "faces affichées,", len({o.data.name for o in col.objects}), "maillages", flush=True)

    if percer:
        import numpy as np
        bas = Counter()
        for o in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects:
            if o.type != "MESH":
                continue
            mw, inv, V = o.matrix_world.copy(), o.matrix_world.inverted(), o.data.vertices
            co = np.empty(len(V) * 3, np.float32)
            V.foreach_get("co", co)
            m4 = np.array(mw)
            w = co.reshape(-1, 3) @ m4[:3, :3].T + m4[:3, 3]
            ls, ln = local(w[:, 0], w[:, 1])
            touche = False
            for i in np.nonzero((ls > -140) & (ls < 5) & (ln > 20) & (ln < 62))[0]:
                s, n = float(ls[i]), float(ln[i])
                t = dans_tremie(s, .8)
                if t and abs(n - axe(s)) < t[2] + .8:
                    cible, lieu = t[3] + dz - .4, "trémies"
                elif dans_acces_sud(s, n, .35):
                    cible, lieu = sol_acces_sud(s, n) + dz - .35, "accès sud"
                else:
                    continue
                if w[i, 2] > cible:
                    p = mw @ V[int(i)].co
                    p.z = cible
                    V[int(i)].co, touche = inv @ p, True
                    bas[lieu] += 1
            if touche:
                o.data.update()
        bpy.context.view_layer.update()
        sol2, reste = sol_bvh(), 0
        for s0, s1, d, fond in tremies():
            for k in range(9):
                s = s0 + .5 + (s1 - s0 - 1) * k / 8
                h = sol2(*scene(s, axe(s)))
                reste += h is not None and h > fond + dz
        print("RAPPORT terrain percé : sommets abaissés", dict(bas), "| points encore bouchés", reste, "sur 18", flush=True)
    return dz


def mathutils_vecteur(q):
    from mathutils import Vector
    return Vector(q)


VUES = {"GA_ouest": ((-150, 27.0, 1.75), (-90, 26.0, 1.9), 24), "GA_marquise": ((41, 27.2, 1.75), (0, 24.6, 2.4), 22), "GA_sud": ((-20, 64.5, 6.5), (-9, 54.5, -1.5), 24),
        "GA_haut": ((-85, 75.0, 45), (-20, 24.0, 0), 28), "GA_tremie": ((3.5, 25.2, 1.75), (-9, 25.5, -1.2), 20)}


def images(sortie, choix, dz):
    from commun import credit
    from mathutils import Vector
    import details_villages as dv

    sortie.mkdir(parents=True, exist_ok=True)
    dv.NOM = NOM
    dv.BATIMENTS = (*dv.BATIMENTS, "51_GARE_CFF", "52_GARE_ROUTIERE")
    dv.alleger({n: (scene(*VUES[n][1][:2]), 45) for n in choix})
    dv.vider()
    sc = bpy.context.scene
    credit(sc)
    sc.render.stamp_note_text += " · data.sbb.ch"
    cam = bpy.data.cameras.new("V_gare2")
    cam.clip_end = 20000
    oc = bpy.data.objects.new("V_gare2", cam)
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
        (s, n, h), (bs, bn, bh), lens = VUES[nom]
        z = z_quai(0) + dz
        p, b = Vector((*scene(s, n), z + h)), Vector((*scene(bs, bn), z + bh))
        oc.location, cam.lens = p, lens
        oc.rotation_euler = (b - p).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(sortie / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", sc.render.filepath, flush=True)
    print("RAPPORT contrôle terminé, rien enregistré", flush=True)


def principal():
    defauts = controle()
    for d in defauts:
        print("RAPPORT DÉFAUT", d)
    if defauts:
        raise SystemExit("RESULTAT=ECHEC")
    if bpy is None:
        print("RESULTAT=OK")
        return
    arg = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"] if "--" in sys.argv else [a for a in sys.argv[1:] if a in ("enregistrer", "percer")]
    percer, garde = "percer" in arg, "enregistrer" in arg
    dossier = next((a for a in arg if a not in ("percer", "enregistrer") and not a.startswith("vues=")), None)
    if not garde and not dossier:
        raise SystemExit("RAPPORT il faut un dossier d'images ou le mot enregistrer")
    choix = next((a[5:].split(",") for a in arg if a.startswith("vues=")), ["GA_ouest", "GA_marquise", "GA_sud"])
    if set(choix) - set(VUES):
        raise SystemExit("RAPPORT vues connues : " + ", ".join(VUES))
    dz = construire(percer)
    if garde:
        from commun import enregistrer
        enregistrer()
        print("RAPPORT enregistré", flush=True)
    else:
        images(Path(dossier), choix, dz)
    print("RESULTAT=OK", flush=True)


if __name__ == "__main__":
    principal()
