"""Collection 61_PLANTA_V2 : place de la Planta dans son état d'aujourd'hui (le réaménagement voté n'est pas construit).
Îlot octogonal planté et son jeu en bois, îlot est à gradins, deux bassins de pelouse, arbres, neuf couverts à pyramides de verre,
verrière en éventail du pavillon côté avenue, bancs, bacs, candélabres et poteaux de guirlande.
Toutes les cotes sont dans 07_SUIVI/catalogue_assets/PLANTA_V2_RELEVE.json, chacune marquée MESURÉE (avec la source) ou ESTIMÉE.
Le pavillon lui-même existe déjà dans la maquette (swissBUILDINGS3D) et n'est pas refait. Le dallage de 57_PLANTA est gardé, sauf sous les pelouses.
Sources : © swisstopo (orthophoto 2023, swissSURFACE3D 2022, swissALTI3D 2024), © OpenStreetMap contributors ; photos RdA-CH (CC BY 2.0) et Navanh (CC BY-SA 4.0) en référence.
  creneau.sh planta_v2.py <dossier> [vues=PL_ilot,PL_couvert,PL_haut] : images, rien enregistré   |   creneau.sh planta_v2.py enregistrer
Sans Blender : importer le module et appeler construire(sol, D) ; sol(x, y) rend l'altitude du terrain."""
import json
import math
import random
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
NOM = "61_PLANTA_V2"
RELEVE = ICI.parent / "07_SUIVI/catalogue_assets/PLANTA_V2_RELEVE.json"
MATS = {  # couleurs ESTIMÉES sur les photos : (rvb, rugosité, variation, échelle du bruit)
    "herbe": ((0.075, 0.17, 0.028), 0.95, 0.30, 2.5), "gazon_synth": ((0.035, 0.17, 0.035), 0.9, 0.06, 3.0), "sable": ((0.46, 0.38, 0.24), 0.95, 0.10, 3.0),
    "bois_gris": ((0.24, 0.20, 0.16), 0.9, 0.30, 3.0), "bois_clair": ((0.42, 0.27, 0.14), 0.75, 0.15, 5.0), "terre": ((0.07, 0.045, 0.03), 0.95, 0.2, 4.0),
    "beton_rose": ((0.27, 0.205, 0.195), 0.9, 0.18, 22.0), "pierre": ((0.50, 0.48, 0.44), 0.95, 0.10, 3.0), "metal_clair": ((0.62, 0.61, 0.55), 0.45, 0.06, 2.0),
    "blanc": ((0.82, 0.83, 0.82), 0.4, 0.02, 1.0), "gris": ((0.30, 0.32, 0.33), 0.45, 0.04, 1.0), "noir": ((0.03, 0.032, 0.035), 0.55, 0.05, 1.0),
    "globe": ((0.93, 0.93, 0.90), 0.25, 0.01, 1.0), "verre": ((0.45, 0.60, 0.60), 0.08, 0.02, 1.0), "tronc": ((0.13, 0.095, 0.065), 0.95, 0.25, 6.0),
    "feuille_clair": ((0.13, 0.25, 0.035), 0.7, 0.35, 1.5), "feuille_sombre": ((0.035, 0.085, 0.022), 0.6, 0.35, 1.5), "feuille_pourpre": ((0.085, 0.018, 0.028), 0.6, 0.35, 1.5)}
NMAT = list(MATS)
LEVEE = 0.10  # m : pelouse au-dessus du terrain (le dallage de 57_PLANTA est à 0,05)
MUR = 0.35  # m, ESTIMÉ : largeur des poutres de bois en bordure (photo f053)
MODULE = 2.575  # m, MESURÉ : entraxe des pyramides de verre


# ------------------------------------------------------------------ géométrie pure
def aire(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def ccw(p):
    p = [tuple(q) for q in p]
    return p if aire(p) > 0 else p[::-1]


def dedans(x, y, p):
    d = False
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0):
            d = not d
    return d


def distance(x, y, p):
    """Distance au contour."""
    r = 1e9
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        dx, dy = x1 - x0, y1 - y0
        t = min(1, max(0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        r = min(r, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return r


def decaler(p, d):
    """Contour CCW rentré de d (coins en onglet)."""
    r = []
    for i, b in enumerate(p):
        a, c = p[i - 1], p[(i + 1) % len(p)]
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        n1, n2 = (-u[1] / lu, u[0] / lu), (-v[1] / lv, v[0] / lv)
        k = d / (1 + n1[0] * n2[0] + n1[1] * n2[1])
        r.append((b[0] + (n1[0] + n2[0]) * k, b[1] + (n1[1] + n2[1]) * k))
    return r


def couper(p, axe, val, signe):
    """Partie du contour du côté signe * (coordonnée - val) >= 0."""
    r = []
    for a, b in zip(p, p[1:] + p[:1]):
        da, db = signe * (a[axe] - val), signe * (b[axe] - val)
        if da >= 0:
            r.append(a)
        if (da > 0 > db) or (da < 0 < db):
            t = da / (da - db)
            r.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return r


def trianguler(p):
    """Oreilles ; p CCW, concave permis."""
    p, r = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 1e-6], []
    while len(p) > 3:
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            s = aire([a, b, c])
            if s <= 1e-9:
                if abs(s) <= 1e-9:  # point aligné : retiré sans triangle
                    p.pop(i)
                    break
                continue
            if any(q not in (a, b, c) and aire([a, b, q]) >= -1e-9 and aire([b, c, q]) >= -1e-9 and aire([c, a, q]) >= -1e-9 for q in p):
                continue
            r.append([a, b, c])
            p.pop(i)
            break
        else:
            return r
    if len(p) == 3 and aire(p) > 1e-9:
        r.append(p)
    return r


class Lot:
    """Sommets, faces et matériaux ; toutes les faces tournent vers l'extérieur."""

    def __init__(s):
        s.V, s.F, s.I = [], [], []

    def face(s, mat, pts):
        b = len(s.V)
        s.V += [tuple(p) for p in pts]
        s.F.append(list(range(b, len(s.V))))
        s.I.append(NMAT.index(mat))

    def prisme(s, mat, bas, haut):
        """Deux contours de même taille, CCW vus de dessus."""
        b, n = len(s.V), len(bas)
        s.V += [tuple(p) for p in bas] + [tuple(p) for p in haut]
        s.F += [[b + i for i in reversed(range(n))], [b + n + i for i in range(n)]]
        s.F += [[b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i] for i in range(n)]
        s.I += [NMAT.index(mat)] * (n + 2)

    def boite(s, mat, x, y, z, dx, dy, dz, cap=0.0):
        """Centre du dessous (x, y, z), cap en degrés."""
        c, t = math.cos(math.radians(cap)), math.sin(math.radians(cap))
        q = [(x + a * dx / 2 * c - b * dy / 2 * t, y + a * dx / 2 * t + b * dy / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s.prisme(mat, [(*p, z) for p in q], [(*p, z + dz) for p in q])

    def tour(s, mat, profil, x=0.0, y=0.0, n=10):
        b = len(s.V)
        s.V += [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z) for z, r in profil for k in range(n)]
        m = len(profil)
        s.F += [[b + i * n + k, b + i * n + (k + 1) % n, b + (i + 1) * n + (k + 1) % n, b + (i + 1) * n + k] for i in range(m - 1) for k in range(n)]
        s.F += [[b + k for k in reversed(range(n))], [b + (m - 1) * n + k for k in range(n)]]
        s.I += [NMAT.index(mat)] * ((m - 1) * n + 2)

    def boule(s, mat, x, y, z, r, n=14):
        s.tour(mat, [(z - r * math.cos(math.pi * i / 8), max(0.012, r * math.sin(math.pi * i / 8))) for i in range(9)], x, y, n)

    def tube(s, mat, pts, r, n=6, r1=None):
        b, m, u = len(s.V), len(pts), None
        for i, p in enumerate(pts):
            a, c = pts[max(i - 1, 0)], pts[min(i + 1, m - 1)]
            t = [c[k] - a[k] for k in range(3)]
            lt = math.sqrt(sum(k * k for k in t))
            t = [k / lt for k in t]
            if u is None:
                ref = (0, 0, 1) if abs(t[2]) < 0.9 else (1, 0, 0)
                u = [ref[1] * t[2] - ref[2] * t[1], ref[2] * t[0] - ref[0] * t[2], ref[0] * t[1] - ref[1] * t[0]]
            else:  # repère transporté le long du tube : pas de vrille
                ut = sum(k * q for k, q in zip(u, t))
                u = [k - ut * q for k, q in zip(u, t)]
            lu = math.sqrt(sum(k * k for k in u))
            u = [k / lu for k in u]
            w = [t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0]]
            ri = r if r1 is None else r + (r1 - r) * i / (m - 1)
            s.V += [tuple(p[k] + ri * (math.cos(2 * math.pi * j / n) * u[k] + math.sin(2 * math.pi * j / n) * w[k]) for k in range(3)) for j in range(n)]
        s.F += [[b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j] for i in range(m - 1) for j in range(n)]
        s.F += [[b + j for j in reversed(range(n))], [b + (m - 1) * n + j for j in range(n)]]
        s.I += [NMAT.index(mat)] * ((m - 1) * n + 2)

    def nappe(s, mat, contour, z, pas=0.5):
        """Surface posée sur le terrain, découpée à 0,5 m (le terrain de la scène est à 1 m : il ne perce pas) ; sommets partagés."""
        p, idx = ccw(contour), {}

        def som(q):
            c = (round(q[0], 3), round(q[1], 3))
            if c not in idx:
                idx[c] = len(s.V)
                s.V.append((*c, z(*c)))
            return idx[c]

        xs, ys = [q[0] for q in p], [q[1] for q in p]
        for i in range(math.floor(min(xs) / pas), math.ceil(max(xs) / pas)):
            for j in range(math.floor(min(ys) / pas), math.ceil(max(ys) / pas)):
                q = p
                for axe, val, sg in ((0, i * pas, 1), (0, (i + 1) * pas, -1), (1, j * pas, 1), (1, (j + 1) * pas, -1)):
                    q = couper(q, axe, val, sg) if q else q
                if len(q) < 3:
                    continue
                for t in trianguler(q):
                    if aire(t) > 2e-3:
                        f = [som(k) for k in t]
                        if len(set(f)) == 3:
                            s.F.append(f)
                            s.I.append(NMAT.index(mat))


def lerp(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def niveau_mur(sol, a, b, t):
    """Dessus de la poutre et pied : le terrain mesuré juste derrière, jamais moins de 6 cm au-dessus de la place."""
    x, y = lerp(a, b, t)
    lg = math.dist(a, b)
    nx, ny = (b[1] - a[1]) / lg, -(b[0] - a[0]) / lg  # vers l'extérieur
    dehors = sol(x + 0.6 * nx, y + 0.6 * ny)
    return max(sol(x, y), sol(x - 0.8 * nx, y - 0.8 * ny), dehors - 0.04) + LEVEE + 0.03, dehors


def mur(s, sol, contour, sans=(), gradins=None):
    """Poutres de bois autour d'une pelouse. gradins : arête remplacée en partie par trois marches."""
    p = ccw(contour)
    inverse = p[0] != tuple(contour[0])
    q, n = decaler(p, MUR), len(p)
    for i in range(n):
        origine = (n - 2 - i) % n if inverse else i  # numéro de l'arête dans le relevé
        if origine in sans:
            continue
        a, b, c, d = p[i], p[(i + 1) % n], q[i], q[(i + 1) % n]
        bornes = [(0.0, 1.0)]
        if gradins and gradins["arete"] == origine:
            g0, g1 = (1 - gradins["a"], 1 - gradins["de"]) if inverse else (gradins["de"], gradins["a"])
            bornes = [(0.0, g0), (g1, 1.0)]
            for k in range(gradins["n"]):  # de la marche basse, sur la place, à la haute, au bord de la pelouse
                e0, e1 = decaler(p, MUR * (k + 1 - gradins["n"])), decaler(p, MUR * (k + 2 - gradins["n"]))
                poutres(s, sol, a, b, (e0[i], e0[(i + 1) % n]), (e1[i], e1[(i + 1) % n]), g0, g1, (k + 1) / gradins["n"])
        for t0, t1 in bornes:
            poutres(s, sol, a, b, (a, b), (c, d), t0, t1, 1.0)


def poutres(s, sol, a, b, ext, inn, t0, t1, part):
    m = max(1, math.ceil(math.dist(a, b) * (t1 - t0) / 2.5))
    jeu = 0.006 / math.dist(a, b)
    for k in range(m):
        u0, u1 = t0 + (t1 - t0) * k / m + jeu, t0 + (t1 - t0) * (k + 1) / m - jeu
        (h0, z0), (h1, z1) = niveau_mur(sol, a, b, u0), niveau_mur(sol, a, b, u1)
        h0, h1 = z0 + (h0 - z0) * part, z1 + (h1 - z1) * part
        bas = min(z0, z1) - 0.4
        pl = [lerp(*ext, u0), lerp(*ext, u1), lerp(*inn, u1), lerp(*inn, u0)]
        s.prisme("bois_gris", [(*e, bas) for e in pl], [(*e, h) for e, h in zip(pl, (h0, h1, h1, h0))])


def gradins_est(s, sol, d):
    """Trois hautes marches de bois à dessus de gazon synthétique, vers la place."""
    lignes = [d["gradin_bas"], d["gradin_milieu"], d["gradin_haut"]]
    pts = [[], [], []]
    for i in range(3):
        n = max(2, math.ceil(math.dist(lignes[0][i], lignes[0][i + 1]) / 2.0))
        for k in range(n + (i == 2)):
            for j in range(3):
                pts[j].append(lerp(lignes[j][i], lignes[j][i + 1], k / n))
    haut, bas = [], []
    for a, c in zip(pts[0], pts[2]):
        lg = math.dist(a, c)
        u = ((c[0] - a[0]) / lg, (c[1] - a[1]) / lg)
        bas.append(sol(a[0] - 0.7 * u[0], a[1] - 0.7 * u[1]))
        haut.append(max(sol(*c), sol(c[0] + 0.7 * u[0], c[1] + 0.7 * u[1])) + LEVEE + 0.03)
    haut[0], haut[-1] = max(haut[:2]), max(haut[-2:])
    haut = [max(h, max(sol(*lerp(b, c, t)) for t in (0.3, 0.6, 0.9)) + 0.18) for h, b, c in zip(haut, pts[1], pts[2])]
    # Le terrain à 0,5 m arrondit les marches : chaque giron est relevé si le terrain dépasse.
    niv = []
    for j in (0, 1):
        niv.append([])
        for a, b, h, z in zip(pts[j], pts[j + 1], haut, bas):
            terrain = max(sol(*lerp(a, b, t)) for t in (0.0, 0.25, 0.5, 0.75, 0.97))
            if j:
                terrain = max(terrain, niv[0][len(niv[1])] + 0.12)
            niv[j].append(min(h - 0.12 * (2 - j), max(z + (h - z) * (j + 1) / 3, terrain + 0.06)))
    niv.append(haut)
    for j in range(3):
        for k in range(len(haut) - 1):
            a, b = pts[j][k], pts[j][k + 1]
            if j < 2:
                c, e = pts[j + 1][k], pts[j + 1][k + 1]
                s.face("gazon_synth", [(*a, niv[j][k] - 0.02), (*b, niv[j][k + 1] - 0.02), (*e, niv[j][k + 1] - 0.02), (*c, niv[j][k] - 0.02)][::-1])
                dirs = [(c[0] - a[0], c[1] - a[1]), (e[0] - b[0], e[1] - b[1])]
            else:
                p0, p1 = pts[0][k], pts[0][k + 1]
                dirs = [(a[0] - p0[0], a[1] - p0[1]), (b[0] - p1[0], b[1] - p1[1])]
            ai, bi = [(q[0] + v[0] / math.hypot(*v) * MUR, q[1] + v[1] / math.hypot(*v) * MUR) for q, v in zip((a, b), dirs)]
            pied = min(bas[k], bas[k + 1]) - 0.4
            pl, hs = [a, b, bi, ai], [niv[j][k], niv[j][k + 1], niv[j][k + 1], niv[j][k]]
            if aire(pl) < 0:
                pl, hs = pl[::-1], hs[::-1]
            s.prisme("bois_gris", [(*q, pied) for q in pl], [(*q, h) for q, h in zip(pl, hs)])


def jardiniere(s, sol, j, poser):
    (ax, ay), (bx, by) = j["a"], j["b"]
    lg, cap = math.dist(j["a"], j["b"]), math.degrees(math.atan2(by - ay, bx - ax))
    zs = [sol(*lerp(j["a"], j["b"], t)) for t in (0, 0.5, 1)]
    x, y, z0, z1 = (ax + bx) / 2, (ay + by) / 2, min(zs) - 0.3, sum(zs) / 3 + j["hauteur"]
    if j["nom"].startswith("est"):  # posée au pied des gradins, sur la place
        z1 = min(zs) + j["hauteur"]
    s.boite("pierre" if j.get("pierre") else "bois_gris", x, y, z0, lg, j["largeur"], z1 - z0, cap)
    s.boite("terre", x, y, z1, lg - 0.25, j["largeur"] - 0.25, 0.02, cap)
    n = max(2, round(lg / 0.7))
    for k in range(n):
        px, py = lerp(j["a"], j["b"], (k + 0.5) / n)
        poser("touffe", px, py, z1, 67 * k, 0.8 + 0.25 * (k % 3))


def couvert(sans=None, poteaux=8):
    """Origine au centre, z = 0 au-dessus de la poutre. sans : quart (sx, sy) qui manque (couverts en L du pavillon)."""
    s = Lot()
    quarts = [(a, b) for a in (-1, 1) for b in (-1, 1) if (a, b) != (tuple(sans) if sans else None)]
    lb, hb = 0.35, 0.55  # section des poutres ESTIMÉE
    m = MODULE
    aretes = set()
    for a, b in quarts:
        for t in (0, a):
            aretes.add(("y", t, b))
        for t in (0, b):
            aretes.add(("x", t, a))
    for sens, t, c in sorted(aretes):
        if sens == "x":  # poutre le long de x, à y = t ; elle va jusqu'à l'extérieur du nœud
            s.boite("beton_rose", c * (m / 2 + lb / 4), t * m, -hb, m + lb / 2, lb, hb)
        else:
            s.boite("beton_rose", t * m, c * m / 2, -hb + 0.003, lb, m - lb, hb - 0.006)
    for a, b in quarts:
        cx, cy, r, h = a * m / 2, b * m / 2, m / 2 - 0.09, 1.2
        coins = [(cx - r, cy - r, 0.05), (cx + r, cy - r, 0.05), (cx + r, cy + r, 0.05), (cx - r, cy + r, 0.05)]
        som = (cx, cy, h)
        for k in range(4):
            p, q = coins[k], coins[(k + 1) % 4]
            s.face("verre", [p, q, som])
            s.tube("blanc", [p, som], 0.035, 4)
            s.tube("blanc", [p, q], 0.035, 4)
        ri = m / 2 - lb / 2
        bas = [(cx - ri, cy - ri, -hb + 0.05), (cx + ri, cy - ri, -hb + 0.05), (cx + ri, cy + ri, -hb + 0.05), (cx - ri, cy + ri, -hb + 0.05)]
        for k in range(4):  # pyramide de tubes tournée vers le bas (photos f044, f053)
            s.tube("metal_clair", [bas[k], (cx, cy, -hb - 0.85)], 0.035, 6)
            s.tube("metal_clair", [bas[k], bas[(k + 1) % 4]], 0.03, 6)
        s.boule("globe", cx, cy, -hb - 0.10, 0.22, 12)
    lieux = [(a * m, b * m * 0.5) for a in (-1, 1) for b in (-1, 1)]
    if poteaux == 8:
        lieux += [(a * m * 0.5, b * m) for a in (-1, 1) for b in (-1, 1)]
    for x, y in lieux:
        if sans and x * sans[0] > 0 and y * sans[1] > 0:
            continue
        s.boite("beton_rose", x, y, -5.8, 0.36, 0.36, 5.8 - hb + 0.002)
    return s


def garde_corps(s, sol, c, z_haut):
    """Sortie du passage sous le couvert nord-est : barrière sur trois côtés (photo f052), hauteur 1 m et emprise ESTIMÉES."""
    cap = math.radians(c["cap"])

    def P(u, v):
        return c["x"] + u * math.cos(cap) - v * math.sin(cap), c["y"] + u * math.sin(cap) + v * math.cos(cap)

    pts = [P(-1.9, 1.9), P(-1.9, -1.9), P(1.9, -1.9), P(1.9, 1.9)]
    z = max(sol(*p) for p in pts)
    for a, b in zip(pts, pts[1:]):
        for h in (0.1, 1.0):
            s.tube("noir", [(*a, z + h), (*b, z + h)], 0.022, 6)
        for k in range(28):
            q = lerp(a, b, k / 28)
            s.tube("noir", [(*q, z - 0.2 if k % 14 == 0 else z + 0.1), (*q, z + 1.0)], 0.018 if k % 14 == 0 else 0.008, 4)


def verriere(s, v):
    """Éventail vitré posé 10 cm au-dessus des trois plans mesurés, avec ses façades vitrées au nord."""
    P = {k: (v[k][0], v[k][1], v[k][2] + 0.10) for k in ("W", "NO", "N", "E", "S")}
    S = P["S"]
    for a, b in (("NO", "W"), ("N", "NO"), ("E", "N")):  # CCW vu de dessus avec S
        A, B = P[a], P[b]
        f = [S, A, B]
        s.face("verre", f if aire([q[:2] for q in f]) > 0 else f[::-1])
        for q in (A, B):
            s.tube("blanc", [S, q], 0.07, 6)
        for k in range(1, 7):  # traverses parallèles au bord haut
            s.tube("blanc", [lerp(S, A, k / 6), lerp(S, B, k / 6)], 0.07 if k == 6 else 0.035, 6)
        cotes = (("N", A, B) if a == "N" else ("N", B, A)) if "N" in (a, b) else ("NO", A, B)
        R, Q = cotes[1], cotes[2]  # chevrons parallèles à l'arête S-R, partant du bord haut
        for k in range(1, 5):
            s.tube("blanc", [lerp(R, Q, k / 5), lerp(S, Q, k / 5)], 0.035, 6)
        zt = v["z_toit"]
        n = math.dist(A[:2], B[:2])
        nx, ny = (A[1] - B[1]) / n * -1, (A[0] - B[0]) / n * 1
        mx, my = (A[0] + B[0]) / 2 - S[0], (A[1] + B[1]) / 2 - S[1]
        if nx * mx + ny * my < 0:
            nx, ny = -nx, -ny
        o = [(q[0] + 0.08 * nx, q[1] + 0.08 * ny) for q in (A, B)]
        f = [(*o[0], zt), (*o[1], zt), (*o[1], B[2]), (*o[0], A[2])]
        ux, uy = o[1][0] - o[0][0], o[1][1] - o[0][1]
        s.face("verre", f if uy * nx - ux * ny > 0 else f[::-1])
        for k in range(6):
            q, h = lerp(o[0], o[1], k / 5), A[2] + (B[2] - A[2]) * k / 5
            s.tube("blanc", [(*q, zt), (*q, h)], 0.035, 6)
        for h in (0.02, 0.5):
            s.tube("blanc", [(*o[0], zt + (A[2] - zt) * h), (*o[1], zt + (B[2] - zt) * h)], 0.035, 6)


def jeu(s, sol, d):
    """Château et bateau de bois dans le sable : volumes simplifiés aux emprises et hauteurs mesurées."""
    def z(p):
        return sol(*p[:2]) + LEVEE + 0.04

    for t in d["tours"]:
        b = ccw(t["base"])
        zb = min(z(p) for p in b)
        for i, p in enumerate(b):
            q = b[(i + 1) % len(b)]
            s.tube("bois_gris", [(*p, zb - 0.3), (*p, zb + t["h"])], 0.09, 7, 0.07)
            lg, cap = math.dist(p, q), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            n = max(3, int(lg / 0.17))
            for k in range(n):  # palissade irrégulière, une ouverture au milieu d'un côté sur deux
                if i % 2 and abs((k + 0.5) / n - 0.5) < 0.22:
                    continue
                c = lerp(p, q, (k + 0.5) / n)
                s.boite("bois_clair" if (k * 7 + i) % 3 else "bois_gris", *c, zb + 0.02, lg / n - 0.02, 0.035, t["h"] * (0.62 + 0.10 * ((k * 5 + i) % 4) / 3), cap)
        s.prisme("bois_clair", [(*p, zb + 0.95) for p in b], [(*p, zb + 1.02) for p in b])

    def pont(a, b, larg, h, barriere):
        cap, lg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), math.dist(a, b)
        n = int(lg / 0.2)
        nx, ny = -(b[1] - a[1]) / lg, (b[0] - a[0]) / lg
        zb = z(lerp(a, b, 0.5))
        for k in range(n):
            t = (k + 0.5) / n
            s.boite("bois_clair", *lerp(a, b, t), zb + h - 0.25 * math.sin(math.pi * t) * (not barriere), 0.17, larg, 0.05, cap)
        for c in (-1, 1):
            e = [(p[0] + c * nx * larg / 2, p[1] + c * ny * larg / 2) for p in (a, b)]
            for p in e:
                s.tube("bois_gris", [(*p, zb - 0.3), (*p, zb + h + 0.95)], 0.07, 6)
            for dh in (0.45, 0.9):
                s.tube("bois_gris", [(*e[0], zb + h + dh), (*lerp(*e, 0.5), zb + h + dh - 0.12), (*e[1], zb + h + dh)], 0.03, 5)

    pont(*d["passerelle"], 1.5, 0.95, True)
    pont(*d["pont"], 0.9, 0.95, False)
    a, b, c = ccw(d["proue"])
    zb = z(a)
    s.prisme("bois_gris", [(*p, zb - 0.1) for p in (a, b, c)], [(*p, zb + 1.0) for p in (a, b, c)])
    e = d["echelle"]
    for i, j in ((0, 3), (1, 2)):
        s.tube("bois_gris", [(*e[i], z(e[i]) + 0.12), (*e[j], z(e[j]) + 0.30)], 0.09, 6)
    for k in range(6):
        p, q = lerp(e[0], e[3], k / 5), lerp(e[1], e[2], k / 5)
        s.tube("bois_clair", [(*p, z(p) + 0.12 + 0.036 * k), (*q, z(q) + 0.12 + 0.036 * k)], 0.07, 6)
    for x0, y0, x1, y1, h in d["perches"]:
        s.tube("bois_gris", [(x0, y0, z((x0, y0)) - 0.2), (x1, y1, z((x0, y0)) + h)], 0.07, 6, 0.045)


def candelabre(n, verre="globe"):
    """Mât gris, bras en U et globes (photos Navanh, f052 et 13.01.2025). 3 ou 2 globes : hauteur 4,0 m et entraxe des bras 0,60 m MESURÉS.
    1 globe : hauteur 3,5 m MESURÉE sur deux lampes (ombre). Globe de 0,5 m d'après l'ortho ; le reste ESTIMÉ."""
    s = Lot()
    haut = 3.0 if n == 1 else 3.5
    s.tour("gris", [(-0.3, 0.075), (0.9, 0.075), (0.92, 0.05), (haut - 0.02, 0.042), (haut, 0.09)])
    if n != 2:
        s.boule(verre, 0, 0, haut + 0.25, 0.25)
    for c in (-1, 1) if n > 1 else ():
        s.tube("gris", [(c * r, 0, z) for r, z in ((0.05, 3.40), (0.07, 3.00), (0.20, 2.80), (0.42, 2.80), (0.57, 2.94), (0.60, 3.12))], 0.02, 6)
        s.tour("gris", [(3.11, 0.06), (3.16, 0.09)], c * 0.60, 0)
        s.boule(verre, c * 0.60, 0, 3.39, 0.25)
    return s


def banc():
    """Lattes de bois et pieds noirs, le long de x, dossier du côté +y (photos f052 et Navanh). 1,8 m ESTIMÉ."""
    s = Lot()
    for k in range(5):
        s.boite("bois_clair", 0, -0.24 + 0.115 * k, 0.43, 1.8, 0.095, 0.035)
    for k in range(4):
        s.boite("bois_clair", 0, 0.29 + 0.025 * k, 0.52 + 0.095 * k, 1.8, 0.03, 0.08)
    for x in (-0.72, 0.72):
        s.boite("noir", x, 0, 0.39, 0.05, 0.56, 0.04)
        s.boite("noir", x, -0.24, -0.1, 0.05, 0.05, 0.49)
        s.tube("noir", [(x, 0.18, -0.1), (x, 0.27, 0.43), (x, 0.40, 0.88)], 0.025, 5)
    return s


def feuilles(s, mat, centre, rayon, n, taille, rnd, plat=0.8):
    for _ in range(n):
        while True:
            q = [rnd.uniform(-1, 1) for _ in range(3)]
            l2 = sum(k * k for k in q)
            if 0.12 < l2 < 1:
                break
        c = (centre[0] + q[0] * rayon, centre[1] + q[1] * rayon, centre[2] + q[2] * rayon * plat)
        a, b = rnd.uniform(0, 2 * math.pi), rnd.uniform(-0.8, 0.8)
        u = (math.cos(a), math.sin(a), 0)
        w = (-math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b))
        t = taille * rnd.uniform(0.7, 1.3)
        s.face(mat, [tuple(c[k] + t * (i * 0.5 * u[k] + j * 0.72 * w[k]) for k in range(3)) for i, j in ((-1, -0.3), (0, -1), (1, -0.3), (0, 1))])


def arbre(modele, graine):
    """Arbre de hauteur 1 et de rayon de houppier 1 environ (mis à l'échelle en pose) : tronc, branches et feuilles."""
    s, rnd = Lot(), random.Random(graine)
    sombre = modele == "sombre"
    base = 0.24 if sombre else 0.30
    s.tube("tronc", [(0, 0, -0.06), (0.02, 0.01, base), (-0.02, 0.02, 0.62), (0, 0, 0.88)], 0.075, 7, 0.015)
    amas = [((0, 0, 0.86), 0.50)]
    for k in range(13):
        t = k / 12
        a = k * 2.4 + rnd.uniform(-0.3, 0.3)
        z = base + 0.10 + t * 0.44
        r = (0.62 - 0.30 * t if sombre else 0.70 - 0.55 * abs(t - 0.35)) * rnd.uniform(0.85, 1.1)
        p = (r * math.cos(a), r * math.sin(a), z + 0.05)
        s.tube("tronc", [(0, 0, z - 0.12), (p[0] * 0.5, p[1] * 0.5, z - 0.03), p], 0.028, 5, 0.008)
        amas.append((p, 0.42))
    for c, r in amas:
        n0 = len(s.F)
        feuilles(s, "feuille_" + modele, c, r, 105 if sombre else 90, 0.13, rnd, 0.32)
        assert len(s.F) > n0
    h = max(v[2] for v in s.V)
    s.V = [(x, y, z / h if z > 0 else z) for x, y, z in s.V]
    return s


def touffe():
    s, rnd = Lot(), random.Random(7)
    feuilles(s, "feuille_clair", (0, 0, 0.32), 0.42, 70, 0.17, rnd, 0.8)
    feuilles(s, "feuille_sombre", (0, 0, 0.22), 0.36, 40, 0.17, rnd, 0.7)
    s.V = [(x, y, max(z, 0.0)) for x, y, z in s.V]
    return s


def bac():
    s = Lot()
    s.boite("noir", 0, 0, -0.1, 1.0, 1.0, 0.7)
    s.boite("terre", 0, 0, 0.6, 0.9, 0.9, 0.01)
    return s


def borne():
    s = Lot()
    for k in range(4):
        s.boite("bois_gris", -0.3 + 0.2 * k, 0, -0.1, 0.19, 0.5, 1.7)
    return s


def guirlandes(s, sol, d):
    hauts = []
    for x, y, h in d["liste"]:
        z = sol(x, y)
        s.boite("bois_clair", x, y, z - 0.3, 0.16, 0.16, h + 0.3, 20)
        hauts.append((x, y, z + h - 0.06))
    for i, j in d["fils"]:
        a, b = hauts[i], hauts[j]
        lg = math.dist(a, b)
        n = max(6, round(lg / 1.2))
        pts = [(*lerp(a[:2], b[:2], k / n), a[2] + (b[2] - a[2]) * k / n - 0.05 * lg * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
        s.tube("noir", pts, 0.008, 3)
        for p in pts[1:-1]:
            s.tour("globe", [(p[2] - 0.10, 0.012), (p[2] - 0.07, 0.03), (p[2] - 0.03, 0.02), (p[2], 0.01)], p[0], p[1], 5)


def contours(D):
    est = D["ilot_est"]
    return [D["octogone"]["contour"], est["contour"], est["gradin_bas"] + est["gradin_haut"][::-1], *[b["contour"] for b in D["bassins"]]]


def construire(sol, D):
    """Rend (uniques, modeles, poses) : lots en coordonnées de scène, maillages partagés, et poses (modèle, x, y, z, cap, (ex, ey, ez))."""
    uniques, modeles, poses = {}, {}, []

    def poser(nom, x, y, z, cap=0.0, ech=1.0):
        poses.append((nom, x, y, z, cap, ech if isinstance(ech, tuple) else (ech,) * 3))

    herbe, bois, tubes, toit = (uniques.setdefault(n, Lot()) for n in ("pelouses", "bois", "tubes", "verriere"))
    oc, est = D["octogone"], D["ilot_est"]
    for c in (oc["contour"], est["contour"], *[b["contour"] for b in D["bassins"]]):
        herbe.nappe("herbe", c, lambda x, y: sol(x, y) + LEVEE)
    for k in ("sable", "entree_sud"):
        herbe.nappe("sable", D[k]["contour"], lambda x, y: sol(x, y) + LEVEE + 0.04)
    mur(bois, sol, oc["contour"], gradins=oc["gradins"])
    mur(bois, sol, est["contour"], sans=est["sans_mur"])
    for b in D["bassins"]:
        mur(bois, sol, b["contour"])
    gradins_est(bois, sol, est)
    for j in D["jardinieres"]:
        jardiniere(bois, sol, j, poser)
    jeu(bois, sol, D["jeu"])
    guirlandes(tubes, sol, D["poteaux_guirlande"])
    verriere(toit, D["verriere"])
    for x, y, h in D["mats_toit"]["liste"]:
        toit.tour("gris", [(D["verriere"]["z_toit"], 0.09), (h - 0.3, 0.06), (h - 0.28, 0.16), (h, 0.16)], x, y)

    for c in D["couverts"]["liste"]:
        cle = "couvert" + ("_L%+d%+d" % tuple(c["sans"]) if "sans" in c else "") + ("_4" if c.get("poteaux") == 4 else "")
        if cle not in modeles:
            modeles[cle] = couvert(c.get("sans"), c.get("poteaux", 8))
        z = c["z_poutre"] + 0.05 if "z_poutre" in c else sol(c["x"], c["y"]) + c["h"]
        if c["nom"] == "sud_ouest":  # au-dessus d'une descente : le niveau vient du sol haut autour
            z = max(sol(c["x"] + a, c["y"] + b) for a in (-2.6, 0, 2.6) for b in (-2.6, 0, 2.6)) + c["h"]
        poser(cle, c["x"], c["y"], z, c["cap"])
        if c["nom"] == "nord_est":
            garde_corps(tubes, sol, c, z)

    for x, y, h, mod, r, _ in D["arbres"]["liste"]:
        g = int(abs(x * 10 + y * 7)) % 2
        cle = f"arbre_{mod}_{g}"
        if cle not in modeles:
            modeles[cle] = arbre(mod, cle)
        dans = any(dedans(x, y, c) for c in contours(D))
        poser(cle, x, y, sol(x, y) + LEVEE * dans, (x * 37 + y * 11) % 360, (r, r, h))
    modeles.update(touffe=touffe(), banc=banc(), bac=bac(), borne=borne(), candelabre3=candelabre(3), candelabre3v=candelabre(3, "verre"),
                   candelabre2=candelabre(2), candelabre1=candelabre(1))

    def pied(x, y):
        return sol(x, y) + LEVEE * any(dedans(x, y, c) for c in contours(D))

    for x, y, cap, _ in D["bancs"]["liste"]:
        poser("banc", x, y, pied(x, y), cap)
    for x, y, cap in D["bacs"]["liste"]:
        poser("bac", x, y, pied(x, y), cap)
        poser("touffe", x, y, pied(x, y) + 0.6, cap, 1.0)
    for x, y, cap in D["bornes_bois"]["liste"]:
        poser("borne", x, y, pied(x, y), cap)
    for n in ("3", "3v", "2", "1"):
        for x, y, cap in D["candelabres"]["globes" + n]:
            poser("candelabre" + n, x, y, sol(x, y), cap)
    return uniques, modeles, poses


def compter(uniques, modeles, poses):
    return sum(len(s.F) for s in uniques.values()) + sum(len(modeles[p[0]].F) for p in poses)


# ------------------------------------------------------------------ Blender
def ilots_sommets(bm):
    """Groupes de sommets reliés."""
    vu = set()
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
        yield bloc


def retirer_doublons(D, sol):
    """Retire seulement ce que cette collection remplace, posé auparavant au jugé sur la place ; imprime les nombres."""
    import bmesh
    import bpy

    zone, pel = [tuple(p) for p in D["zone_retrait"]], [ccw(c) for c in contours(D)]
    libre = [tuple(p) for p in D["sol_sans_arbre"]["contour"]]
    arbres = [(a[0], a[1]) for a in D["arbres"]["liste"]]
    couverts = [(c["x"], c["y"]) for c in D["couverts"]["liste"]]
    lampes = [(q[0], q[1]) for k, v in D["candelabres"].items() if k.startswith("globes") for q in v]
    nus = [ccw(D[k]["contour"]) for k in ("sable", "entree_sud")] + [ccw(D["ilot_est"]["gradin_bas"] + D["ilot_est"]["gradin_haut"][::-1])]
    remplaces = {o.name for o in bpy.data.collections["90_REMPLACES"].all_objects} if "90_REMPLACES" in bpy.data.collections else set()

    def matrice(o):  # matrix_world n'est pas calculée pour un objet d'une collection exclue du calque
        return o.matrix_world if o.parent else o.matrix_basis

    def au_sol(o):
        p = matrice(o).translation
        return p.x, p.y

    def pres(x, y, pts, d):
        return any(math.hypot(x - a, y - b) < d for a, b in pts)

    oter, nb_herbe = [], 0
    for o in bpy.data.objects:  # arbres et buissons génériques dans les pelouses, sur la place sans arbre, sous un couvert ou au même endroit que les vrais
        nom = o.name.lower()
        if o.type != "MESH" or o.name in remplaces or not nom.startswith(("arbre", "detail_arbre", "arbuste", "detail_arbuste", "plante")):
            continue
        x, y = au_sol(o)
        if not (-290 < x < -165 and 80 < y < 220):
            continue
        if nom.startswith("plante") and not nom.startswith("plante_buisson"):  # touffes d'herbe : gardées, sauf sur le sable, les gradins et les poutres
            if any(dedans(x, y, c) for c in nus) or any(distance(x, y, c) < 0.5 for c in pel):
                oter.append(o)
                nb_herbe += 1
        elif any(dedans(x, y, c) or distance(x, y, c) < 0.5 for c in pel) or dedans(x, y, libre) or pres(x, y, arbres, 2.5) or pres(x, y, couverts, 3.3):
            oter.append(o)
    print("RAPPORT doublons : arbres et buissons génériques retirés", len(oter) - nb_herbe, "touffes d'herbe", nb_herbe, flush=True)
    bpy.data.batch_remove(oter)  # en une fois : un par un, chaque retrait parcourt les 211 000 objets

    def vider_blocs(o, choisir):
        if o.data.users > 1:
            return 0
        mw = matrice(o)
        bb = [mw @ v.co for v in o.data.vertices]
        if not any(-285 < p.x < -168 and 85 < p.y < 218 for p in bb):
            return 0
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.index_update()
        blocs = []
        for b in ilots_sommets(bm):
            q = [mw @ v.co for v in b]
            xs, ys, zs = [p.x for p in q], [p.y for p in q], [p.z for p in q]
            blocs.append((sum(xs) / len(q), sum(ys) / len(q), max(max(xs) - min(xs), max(ys) - min(ys)), max(zs) - min(zs), min(zs), b))
        nb, oter = choisir(blocs)
        if oter:
            bmesh.ops.delete(bm, geom=list({v for b in oter for v in b}), context="VERTS")
            bm.to_mesh(o.data)
        bm.free()
        return nb

    mats = []  # pieds des candélabres au jugé, relevés d'abord dans toutes les collections (mât et globes sont parfois séparés)
    objets = {o.name: o for c in ("37_LAMPADAIRES", "19_NATURE_MOBILIER", "23_MAJORIE_PLANTA_CASINO") if c in bpy.data.collections
              for o in bpy.data.collections[c].objects if o.type == "MESH"}
    seuls = [o for n, o in objets.items() if n.startswith("Lampadaire_") and (dedans(*au_sol(o), zone) or pres(*au_sol(o), lampes, 6))]
    isoles = len(seuls)
    for o in seuls:
        del objets[o.name]
    bpy.data.batch_remove(seuls)
    # users_collection relit toute la scène (211 000 objets) à chaque appel : on prend les noms une seule fois
    majorie = {o.name for o in bpy.data.collections["23_MAJORIE_PLANTA_CASINO"].objects} if "23_MAJORIE_PLANTA_CASINO" in bpy.data.collections else set()
    objets = [o for o in objets.values() if o.name.startswith("Lampadaire") or o.name in majorie]

    def reperer(blocs):
        mats.extend((x, y) for x, y, l, h, _, _ in blocs if 3.5 < h < 6 and l < 0.7 and (dedans(x, y, zone) or pres(x, y, lampes, 6)))
        return 0, []

    def oter_mats(blocs):
        return 0, [b for x, y, l, h, _, b in blocs if l < 1.6 and h < 6 and any(math.hypot(x - a, y - c) < 1.0 for a, c in mats)]

    for f in (reperer, oter_mats):
        for o in objets:
            vider_blocs(o, f)
    pieds = []  # un candélabre fait de plusieurs blocs ne compte qu'une fois
    for q in mats:
        if all(math.dist(q, r) > 1.0 for r in pieds):
            pieds.append(q)
    print("RAPPORT doublons : candélabres au jugé retirés", len(pieds) + isoles, "dont isolés", isoles, "blocs de mât", len(mats), flush=True)

    # bancs et bacs posés « au jugé » sur un cercle de 24 m (26, lieux_vieille_ville.py) et bancs OSM (33) déjà relevés ici
    def cercle(x, y):
        return 22 < math.hypot(x - -175.0, y - 145.3) < 27

    touffes = [o for o in bpy.data.objects if o.name.startswith("DETAIL_touffe") and cercle(*au_sol(o))]  # posées après coup dans ces bacs (details_pietons.py)
    print("RAPPORT doublons : touffes des bacs au jugé retirées", len(touffes), flush=True)
    bpy.data.batch_remove(touffes)

    def petits(blocs):
        r = [b for x, y, l, h, z, b in blocs if l < 2.6 and h < 1.6 and cercle(x, y) and z - sol(x, y) < 0.9]
        return len(r), r

    n = sum(vider_blocs(o, petits) for o in bpy.data.collections["26_LIEUX_VIEILLE_VILLE"].objects if o.type == "MESH") if "26_LIEUX_VIEILLE_VILLE" in bpy.data.collections else 0
    print("RAPPORT doublons : morceaux de bancs et bacs au jugé retirés (26)", n, flush=True)
    osm = [(-216.9, 146.5), (-228.7, 149.3), (-230.8, 140.8), (-220.2, 138.3)]

    def bancs_osm(blocs):
        r = [b for x, y, l, h, _, b in blocs if l < 2.6 and h < 1.6 and any(math.hypot(x - a, y - c) < 1.3 for a, c in osm)]
        return len(r), r

    n = sum(vider_blocs(o, bancs_osm) for o in bpy.data.collections["33_MOBILIER_OSM"].objects if o.type == "MESH") if "33_MOBILIER_OSM" in bpy.data.collections else 0
    print("RAPPORT doublons : morceaux de bancs OSM retirés (33)", n, flush=True)

    n = 0
    for o in (bpy.data.collections["57_PLANTA"].objects if "57_PLANTA" in bpy.data.collections else []):
        if o.name.startswith(("PLANTA_pave", "PLANTA_bande")):  # dallage sous les pelouses
            bm = bmesh.new()
            bm.from_mesh(o.data)
            f = [f for f in bm.faces if any(dedans(f.calc_center_median().x, f.calc_center_median().y, c) for c in pel) and f.normal.z > 0.5]
            n += len(f)
            bmesh.ops.delete(bm, geom=f, context="FACES")
            bm.to_mesh(o.data)
            bm.free()
    print("RAPPORT doublons : cases de dallage sous les pelouses retirées (57)", n, flush=True)


def principal():
    import bpy
    from mathutils import Vector

    sys.path.insert(0, str(ICI))
    from commun import collection, couleur, credit, enregistrer, maillage, sol_bvh

    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[-1:]
    if not args or args[0].endswith(".py"):
        raise SystemExit("usage : planta_v2.py <dossier> [vues=…] | enregistrer")
    D = json.loads(RELEVE.read_text())
    col = collection(NOM)  # refuse de construire deux fois
    bpy.context.scene.collection.children.unlink(col)  # reliée à la fin : sinon chaque objet lié resynchronise toute la scène
    brut = sol_bvh()

    def sol(x, y):
        z = brut(x, y)
        if z is None:
            raise RuntimeError(f"pas de terrain en {x:.1f}, {y:.1f}")
        return z

    uniques, modeles, poses = construire(sol, D)
    retirer_doublons(D, sol)
    mats = {k: couleur("PL " + k, *v) for k, v in MATS.items()}
    b = next(n for n in mats["verre"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Alpha"].default_value = 0.35

    def creer(nom, s):
        utiles = sorted(set(s.I))
        o = maillage(col, "PL_" + nom, s.V, s.F, [mats[NMAT[i]] for i in utiles], [utiles.index(i) for i in s.I])
        lisse = [NMAT[i] in ("globe", "herbe", "sable", "tronc") for i in s.I]
        o.data.polygons.foreach_set("use_smooth", lisse)
        return o

    for nom, s in uniques.items():
        creer(nom, s)
    mailles, modeles_vides = {}, []
    for nom, s in modeles.items():
        o = creer("M_" + nom, s)
        mailles[nom] = o.data
        modeles_vides.append(o)
    bpy.data.batch_remove(modeles_vides)  # les maillages restent
    for i, (nom, x, y, z, cap, ech) in enumerate(poses):
        o = bpy.data.objects.new(f"PL_{nom}_{i:03d}", mailles[nom])
        o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, math.radians(cap)), ech
        col.objects.link(o)
    bpy.context.scene.collection.children.link(col)
    print("RAPPORT", NOM, ":", len(col.objects), "objets,", compter(uniques, modeles, poses), "faces affichées,", len(modeles), "maillages partagés", flush=True)
    if args[0] == "enregistrer":
        enregistrer()
        print("RAPPORT enregistré", flush=True)
        print("RESULTAT=OK", flush=True)
        return

    sortie = Path(args[0])
    sortie.mkdir(parents=True, exist_ok=True)
    VUES = {"PL_ilot": ((-206, 178), (-236, 156), 2.0, 1.6, 24), "PL_couvert": ((-205, 146), (-216, 122), 2.0, 3.0, 20), "PL_haut": ((-190, 205), (-232, 146), 34.0, 0.0, 28),
            "PL_ouest": ((-272, 172), (-248, 150), 2.0, 2.0, 22)}
    choix = next((a[5:].split(",") for a in args if a.startswith("vues=")), list(VUES)[:3])
    import details_villages as dv

    dv.NOM = NOM
    dv.BATIMENTS = (*dv.BATIMENTS, "19_NATURE_MOBILIER", "37_LAMPADAIRES", "33_MOBILIER_OSM", "57_PLANTA", "18_FACADES", "23_MAJORIE_PLANTA_CASINO", "24_APPORTS_VEILLE")
    dv.alleger({n: (VUES[n][1], 30) for n in choix})
    dv.vider()
    sc = bpy.context.scene
    credit(sc)
    cam = bpy.data.cameras.new("V_planta")
    cam.clip_end = 20000
    oc = bpy.data.objects.new("V_planta", cam)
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
        (x, y), (bx, by), h, hb, lens = VUES[nom]
        p, c = Vector((x, y, sol(x, y) + h)), Vector((bx, by, sol(bx, by) + hb))
        oc.location, cam.lens = p, lens
        oc.rotation_euler = (c - p).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(sortie / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", sc.render.filepath, flush=True)
    print("RAPPORT contrôle terminé, rien enregistré", flush=True)
    print("RESULTAT=OK", flush=True)


if __name__ == "__main__":
    principal()
