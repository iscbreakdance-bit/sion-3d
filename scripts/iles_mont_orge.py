"""Collections 62_ALAIA_BAY et 63_MONT_ORGE : bassin à vagues des Îles et ruines du château de Mont d'Orge (état actuel).
Cotes, tracés et sources, avec ce qui est MESURÉ ou ESTIMÉ : 07_SUIVI/catalogue_assets/ILES_MONT_ORGE_MESURES_2026-12-31.json
(SWISSIMAGE 2023, swissSURFACE3D 2022, swissALTI3D 2024, © swisstopo ; © OpenStreetMap contributors, ODbL).
Sol de la maquette = trame de 10 m : à Mont d'Orge elle s'écarte de plusieurs mètres du vrai sol. Les murs gardent donc leur altitude réelle, descendent
sous le sol de la maquette ; la cour et le relief proche sont ajoutés (swissALTI3D), fondus dans ce sol sur 8 m. Au bassin, rien ne passe sous le sol : l'eau est relevée si besoin.
Doublons retirés (comptés) : piscine OSM 936238389 (59), volume OSM 936238388 posé sur la jetée (44), mur OSM 279958628 (31),
pelouse de sport OSM 966220130 (29) : elle couvrait tout Alaïa Bay 25 cm au-dessus du sol, donc une partie du bassin et des abords.
creneau.sh iles_mont_orge.py <dossier> [vues=IB_ensemble,...] : images, rien enregistré.   creneau.sh iles_mont_orge.py enregistrer : enregistre.
Sans Blender : python3 iles_mont_orge.py = contrôle de la géométrie seule (numpy), rien écrit."""
import json
import math
import sys
from pathlib import Path

try:
    import bpy
except ImportError:  # géométrie seule
    bpy = None

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
MESURES = ICI.parent / "07_SUIVI/catalogue_assets/ILES_MONT_ORGE_MESURES_2026-12-31.json"
NOMS = ("62_ALAIA_BAY", "63_MONT_ORGE")
MARGE = 0.10  # au-dessus du sol de la maquette, pour ne jamais être traversé


# ---------------------------------------------------------------- outils purs
class Lot:
    """Sommets, faces, matériaux (et teinte par sommet) en coordonnées de scène ; plein = volume fermé, faces vers l'extérieur."""

    def __init__(s, nom, plein=True, lisse=False, ombre=True):
        s.nom, s.plein, s.lisse, s.ombre = nom, plein, lisse, ombre
        s.V, s.F, s.M, s.C, s.cle = [], [], [], [], {}

    def pt(s, x, y, z, teinte=None):
        k = (round(x, 4), round(y, 4), round(z, 4))
        if k not in s.cle:
            s.cle[k] = len(s.V)
            s.V.append(k)
            s.C.append(teinte)
        return s.cle[k]

    def face(s, pts, mat):
        i = [s.pt(*p) for p in pts]
        i = [a for a, b in zip(i, i[1:] + i[:1]) if a != b]
        if len(set(i)) >= 3 and aire3([s.V[k] for k in i]) > 1e-5:
            s.F.append(i)
            s.M.append(mat)

    def prisme(s, contour, z0, z1, mat, dessus=None):
        """Contour en plan (sens indifférent) monté de z0 à z1 ; z1 peut être une liste (un par sommet)."""
        c = list(contour)
        hauts = list(z1) if isinstance(z1, (list, tuple)) else [z1] * len(c)
        if aire(c) < 0:
            c.reverse()
            hauts.reverse()
        n = len(c)
        s.face([(*c[i], z0) for i in reversed(range(n))], mat)
        s.face([(*c[i], hauts[i]) for i in range(n)], dessus or mat)
        for i in range(n):
            j = (i + 1) % n
            s.face([(*c[i], z0), (*c[j], z0), (*c[j], hauts[j]), (*c[i], hauts[i])], mat)

    def tube(s, a, b, r, mat, n=8, r2=None):
        """Barre ronde de a à b."""
        d = [q - p for p, q in zip(a, b)]
        lo = math.sqrt(sum(v * v for v in d))
        d = [v / lo for v in d]
        ref = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
        u = croix(ref, d)
        lu = math.sqrt(sum(v * v for v in u))
        u = [v / lu for v in u]
        w = croix(d, u)
        ang = [2 * math.pi * k / n for k in range(n)]
        cercles = [[tuple(c[i] + q * (math.cos(t) * u[i] + math.sin(t) * w[i]) for i in range(3)) for t in ang] for c, q in ((a, r), (b, r if r2 is None else r2))]
        for k in range(n):
            j = (k + 1) % n
            s.face([cercles[0][k], cercles[0][j], cercles[1][j], cercles[1][k]], mat)
        s.face(cercles[0][::-1], mat)
        s.face(cercles[1], mat)


def croix(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def aire(c):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2


def aire3(p):
    """Aire d'une face plane ou presque (vecteur de Newell)."""
    n = [0.0, 0.0, 0.0]
    for a, b in zip(p, p[1:] + p[:1]):
        for i, v in enumerate(croix(a, b)):
            n[i] += v
    return math.sqrt(sum(v * v for v in n)) / 2


def dedans(x, y, c):
    r = False
    for (a, b), (d, e) in zip(c, c[1:] + c[:1]):
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
            r = not r
    return r


def distance(x, y, ligne):
    """Distance d'un point à une ligne brisée."""
    m = 1e9
    for (a, b), (c, d) in zip(ligne, ligne[1:]):
        l2 = (c - a) ** 2 + (d - b) ** 2
        t = max(0.0, min(1.0, ((x - a) * (c - a) + (y - b) * (d - b)) / l2)) if l2 else 0.0
        m = min(m, math.hypot(a + t * (c - a) - x, b + t * (d - b) - y))
    return m


def adoucir(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def hasard(*k):
    """Nombre fixe entre -1 et 1 pour une position (toujours le même résultat)."""
    v = math.sin(sum(a * b for a, b in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453
    return 2 * (v - math.floor(v)) - 1


def lineaire(rgb):
    return tuple(round((v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4, 4) for v in rgb)


def couper(c, axe, v, garde_plus):
    """Partie d'un contour d'un côté de x = v (axe 0) ou y = v (axe 1)."""
    r = []
    for a, b in zip(c, c[1:] + c[:1]):
        da, db = (a[axe] - v, b[axe] - v) if garde_plus else (v - a[axe], v - b[axe])
        if da >= 0:
            r.append(a)
        if da * db < 0:
            t = da / (da - db)
            q = [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
            q[axe] = v
            r.append(tuple(q))
    return r


def triangles(c):
    """Découpe d'un contour simple en triangles (oreilles)."""
    c = [p for p, q in zip(c, c[1:] + c[:1]) if math.dist(p, q) > 1e-6]
    if aire(c) < 0:
        c.reverse()
    while len(c) > 3:
        for i in range(len(c)):
            a, b, d = c[i - 1], c[i], c[(i + 1) % len(c)]
            if aire([a, b, d]) > 1e-9 and not any(p not in (a, b, d) and all(aire([u, v, p]) >= -1e-9 for u, v in ((a, b), (b, d), (d, a))) for p in c):
                yield [a, b, d]
                del c[i]
                break
        else:
            i = min(range(len(c)), key=lambda k: abs(aire([c[k - 1], c[k], c[(k + 1) % len(c)]])))
            del c[i]  # points alignés
    if aire(c) > 1e-9:
        yield c


def nappe(lot, contour, pas, z, mat, teinte=None, jupe=None):
    """Sol découpé en carreaux de « pas » ; z(x, y) ; jupe(x, y) = bas des bords, si voulu."""
    for tri in triangles([tuple(p) for p in contour]):
        xs, ys = [p[0] for p in tri], [p[1] for p in tri]
        for i in range(math.floor(min(xs) / pas), math.floor(max(xs) / pas) + 1):
            col = couper(couper(tri, 0, i * pas, True), 0, (i + 1) * pas, False)
            for j in range(math.floor(min(ys) / pas), math.floor(max(ys) / pas) + 1):
                q = couper(couper(col, 1, j * pas, True), 1, (j + 1) * pas, False) if len(col) > 2 else []
                if len(q) > 2 and aire(q) > 1e-4:
                    lot.face([(x, y, z(x, y), teinte(x, y) if teinte else None) for x, y in q], mat)
    if jupe:
        c = [tuple(p) for p in contour]
        if aire(c) < 0:
            c.reverse()
        for a, b in zip(c, c[1:] + c[:1]):
            t = sorted({0.0, 1.0, *(((k * pas) - a[ax]) / (b[ax] - a[ax]) for ax in (0, 1) if abs(b[ax] - a[ax]) > 1e-6
                                   for k in range(math.ceil(min(a[ax], b[ax]) / pas), math.floor(max(a[ax], b[ax]) / pas) + 1))})
            p = [(a[0] + v * (b[0] - a[0]), a[1] + v * (b[1] - a[1])) for v in t if 0 <= v <= 1]
            for u, v in zip(p, p[1:]):
                lot.face([(*u, jupe(*u)), (*v, jupe(*v)), (*v, z(*v)), (*u, z(*u))], mat)


def decaler(ligne, d, ferme=False):
    """Ligne décalée de d vers la gauche, angles en onglet."""
    n, r = len(ligne), []
    for i, p in enumerate(ligne):
        a = ligne[i - 1] if i or ferme else None
        b = ligne[(i + 1) % n] if i < n - 1 or ferme else None
        nor = []
        for u, v in ((a, p), (p, b)):
            if u is not None and v is not None:
                lo = math.dist(u, v)
                nor.append((-(v[1] - u[1]) / lo, (v[0] - u[0]) / lo))
        mx, my = sum(q[0] for q in nor) / len(nor), sum(q[1] for q in nor) / len(nor)
        k = min(2.0, 1 / max(1e-6, mx * mx + my * my))
        r.append((p[0] + mx * d * k, p[1] + my * d * k))
    return r


def ruban(lot, bord_a, bord_b, bas, haut, mat, ferme=False):
    """Volume entre deux bords parallèles (a à gauche de b) ; bas et haut : une altitude ou une fonction de l'indice."""
    fb, fh = (f if callable(f) else (lambda i, f=f: f) for f in (bas, haut))
    n = len(bord_a)
    for i in range(n if ferme else n - 1):
        j = (i + 1) % n
        a0, a1, b0, b1 = bord_a[i], bord_a[j], bord_b[i], bord_b[j]
        lot.face([(*b0, fh(i)), (*b1, fh(j)), (*a1, fh(j)), (*a0, fh(i))], mat)
        lot.face([(*a0, fb(i)), (*a1, fb(j)), (*b1, fb(j)), (*b0, fb(i))], mat)
        lot.face([(*b0, fb(i)), (*b1, fb(j)), (*b1, fh(j)), (*b0, fh(i))], mat)
        lot.face([(*a1, fb(j)), (*a0, fb(i)), (*a0, fh(i)), (*a1, fh(j))], mat)
    if not ferme:
        for i, (p, q) in ((0, (bord_a[0], bord_b[0])), (n - 1, (bord_b[-1], bord_a[-1]))):
            lot.face([(*p, fb(i)), (*q, fb(i)), (*q, fh(i)), (*p, fh(i))], mat)


def garde_corps(lot, ligne, z, h, mat, pas=1.5, r=0.025):
    """Poteaux et trois lisses le long d'une ligne ; z(i) = altitude du sol à chaque sommet."""
    for i, (a, b) in enumerate(zip(ligne, ligne[1:])):
        n = max(1, round(math.dist(a, b) / pas))
        P = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, z(i) + (z(i + 1) - z(i)) * k / n) for k in range(n + 1)]
        for k, p in enumerate(P):
            if k or not i:
                lot.tube(p, (p[0], p[1], p[2] + h), r, mat, 6)
        for f in (0.35, 0.68, 1.0):
            lot.tube((*P[0][:2], P[0][2] + h * f), (*P[-1][:2], P[-1][2] + h * f), r * 0.8, mat, 6)


def densifier(ligne, pas):
    r = []
    for a, b in zip(ligne, ligne[1:]):
        n = max(1, math.ceil(math.dist(a, b) / pas))
        r += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return r + [tuple(ligne[-1])]


# ---------------------------------------------------------------- Alaïa Bay
def tour_surveillance(h):
    """Plateforme de surveillance, repère local : sol à 0, +X le long du bord du bassin. Détails ESTIMÉS."""
    s = Lot("ALAIA_tour_surveillance")
    s.prisme([(-1.2, -1.12), (1.2, -1.12), (1.2, 1.12), (-1.2, 1.12)], h - 0.14, h, "blanc")
    for x in (-1.05, 1.05):
        for y in (-0.97, 0.97):
            s.tube((x, y, -0.4), (x, y, h - 0.14), 0.05, "acier", 8)
    for y in (-0.2, 0.2):
        s.tube((-1.9, y, 0), (-1.24, y, h), 0.03, "acier", 6)
    for k in range(1, 9):
        x, z = -1.9 + 0.66 * k / 9, h * k / 9
        s.tube((x, -0.2, z), (x, 0.2, z), 0.02, "acier", 6)
    return s


def mat_eclairage(h):
    """Mât conique et quatre projecteurs, repère local. Hauteur mesurée à l'ombre, tête ESTIMÉE."""
    s = Lot(f"ALAIA_mat_{h:.0f}m")
    s.prisme([(-0.6, -0.6), (0.6, -0.6), (0.6, 0.6), (-0.6, 0.6)], -0.6, 0.15, "beton")
    s.tube((0, 0, 0.15), (0, 0, h), 0.22, "acier", 12, 0.10)
    s.tube((-1.3, 0, h - 0.3), (1.3, 0, h - 0.3), 0.06, "acier", 8)
    for x in (-1.1, -0.4, 0.4, 1.1):
        s.prisme([(x - 0.25, 0.08), (x + 0.25, 0.08), (x + 0.25, 0.34), (x - 0.25, 0.34)], h - 0.62, h - 0.12, "blanc")
    return s


def alaia(m, sol):
    """({nom: Lot}, [(nom du modèle partagé, x, y, z, cap en degrés)], cotes) du bassin."""
    alt, T = m["altitudes"], {k: lineaire(v) for k, v in m["teintes_srgb"].items()}
    bassin = [tuple(p) for p in m["bassin"]]
    arc = bassin[m["indice_debut_arc"]:] + bassin[:1]  # du sud-est au nord-ouest, par le sud : bassin à droite
    if aire(bassin) < 0:
        bassin.reverse()
    points = [(x + 1.0 * i, y + 1.0 * j) for x, y in [(min(p[0] for p in bassin), min(p[1] for p in bassin))]
              for i in range(110) for j in range(115) if dedans(x + i, y + j, bassin)]
    zmax = max(sol(*p) for p in points + densifier(bassin + bassin[:1], 1.0))
    zeau = max(alt["eau"], zmax + 0.05)
    zmarg = max(alt["margelle"], zeau + 0.5)
    zprom = lambda x, y: max(alt["promenade"], sol(x, y) + MARGE)  # noqa: E731
    bas = lambda x, y: min(alt["promenade"], sol(x, y)) - 0.5  # noqa: E731
    L = {}

    # eau : teinte par sommet (zones lues sur l'orthophoto ; profondeur inconnue)
    profond = [tuple(p) for p in m["zone_profonde"]]

    def teinte(x, y):
        d = distance(x, y, profond + profond[:1]) * (1 if dedans(x, y, profond) else -1)
        f, p = adoucir((d + 4) / 6), adoucir((13 - distance(x, y, arc)) / 7)
        c = [a + (b - a) * f for a, b in zip(T["eau_claire"], T["eau_profonde"])]
        return tuple(round(a + (b - a) * p * 0.8, 4) for a, b in zip(c, T["plage"]))

    eau = L["eau"] = Lot("ALAIA_eau", plein=False, lisse=True, ombre=False)
    nappe(eau, bassin, 1.5, lambda x, y: zeau, "eau", teinte)

    # plage : bande inclinée derrière la rigole, interrompue sous la passerelle (pente ESTIMÉE)
    plage = L["plage"] = Lot("ALAIA_plage")
    fin = densifier(arc, 2.0)
    pied = m["passerelle"]["axe"][0]
    bouts, cour = [], []
    for p in fin[1:-1]:
        if math.dist(p, pied) < 4.5:
            if len(cour) > 1:
                bouts.append(cour)
            cour = []
        else:
            cour.append(p)
    bouts.append(cour)
    for b in bouts:
        ext, inte = decaler(b, -3.0), decaler(b, -7.5)
        for i in range(len(b) - 1):
            a0, a1, b0, b1 = ext[i], ext[i + 1], inte[i], inte[i + 1]
            h, f = zeau + 0.22, zeau - 0.35
            plage.face([(*b0, zeau - 0.03), (*b1, zeau - 0.03), (*a1, h), (*a0, h)], "plage")
            plage.face([(*a1, f), (*a0, f), (*a0, h), (*a1, h)], "plage")
            plage.face([(*b0, f), (*b1, f), (*b1, zeau - 0.03), (*b0, zeau - 0.03)], "plage")
            plage.face([(*a0, f), (*a1, f), (*b1, f), (*b0, f)], "plage")
        for (p, q, sens) in ((ext[0], inte[0], 1), (ext[-1], inte[-1], -1)):
            c = [(*p, zeau - 0.35), (*q, zeau - 0.35), (*q, zeau - 0.03), (*p, zeau + 0.22)]
            plage.face(c[::sens], "plage")

    # margelle blanche : mur continu qui dépasse la promenade
    marg = L["margelle"] = Lot("ALAIA_margelle")
    tour = densifier(bassin + bassin[:1], 5.0)[:-1]
    ruban(marg, tour, decaler(tour, -0.4, True), lambda i: bas(*tour[i]), zmarg, "blanc", True)

    # abords : sols fins posés à leur altitude réelle, jamais sous le sol de la maquette
    sols = L["abords"] = Lot("ALAIA_abords", plein=False)
    for cle, mat, plus in (("promenade_sable_nord", "sable", 0.0), ("promenade_sable_est", "sable", 0.0), ("dalle_beton_nord", "beton", 0.01),
                           ("dalle_beton_est", "beton", 0.01), ("terrasse_bois", "bois", 0.02), ("gazon_ouest", "gazon", 0.0), ("gazon_sud", "gazon", 0.0)):
        nappe(sols, m[cle], 1.5, lambda x, y, d=plus: zprom(x, y) + d, mat, None, bas)

    # jetée : toit cintré sur poteaux
    jet = L["jetee"] = Lot("ALAIA_jetee")
    toit = L["toit"] = Lot("ALAIA_jetee_toit", lisse=True)
    o, e = m["jetee"]["axe_sud_ouest"], m["jetee"]["axe_nord_est"]
    lon, la = math.dist(o, e), m["jetee"]["largeur"]
    u = ((e[0] - o[0]) / lon, (e[1] - o[1]) / lon)
    J = lambda s, q: (o[0] + u[0] * s - u[1] * q, o[1] + u[1] * s + u[0] * q)  # noqa: E731
    zr = max(alt["rive_toit_jetee"], zeau + 3.8)
    fleche, demi, nq = 1.2, la / 2, 16
    ray = (demi ** 2 + fleche ** 2) / (2 * fleche)
    voute = [(q, math.sqrt(ray ** 2 - q ** 2) - ray + fleche) for q in (demi - la * k / nq for k in range(nq + 1))]
    coupes = [lon * k / 12 for k in range(13)]
    for s0, s1 in zip(coupes, coupes[1:]):
        for (q0, h0), (q1, h1) in zip(voute, voute[1:]):
            toit.face([(*J(s0, q0), zr + h0), (*J(s0, q1), zr + h1), (*J(s1, q1), zr + h1), (*J(s1, q0), zr + h0)], "toit")
            toit.face([(*J(s0, q1), zr + h1 - 0.12), (*J(s0, q0), zr + h0 - 0.12), (*J(s1, q0), zr + h0 - 0.12), (*J(s1, q1), zr + h1 - 0.12)], "acier")
        for q, sens in ((demi, 1), (-demi, -1)):
            toit.face([(*J(s, q), zr + d) for s, d in ((s1, -0.12), (s0, -0.12), (s0, 0), (s1, 0))][::sens], "blanc")
    for s, sens in ((0, 1), (lon, -1)):
        for (q0, h0), (q1, h1) in zip(voute, voute[1:]):
            toit.face([(*J(s, q0), zr + h0 - 0.12), (*J(s, q1), zr + h1 - 0.12), (*J(s, q1), zr + h1), (*J(s, q0), zr + h0)][::sens], "blanc")
    for q in (demi - 0.02, -demi - 0.28):  # poutres de rive blanches
        jet.prisme([J(-0.2, q), J(lon + 0.2, q), J(lon + 0.2, q + 0.30), J(-0.2, q + 0.30)], zr - 0.45, zr + 0.03, "blanc")
    for s0 in (-0.2, lon - 0.1):  # arcs blancs des deux bouts
        for (q0, h0), (q1, h1) in zip(voute, voute[1:]):
            c = [(s0, q0), (s0, q1), (s0 + 0.3, q1), (s0 + 0.3, q0)]
            P = [J(*k) for k in c]
            for dz, sens in ((0.05, 1), (-0.35, -1)):
                jet.face([(*p, zr + h + dz) for p, h in zip(P, (h0, h1, h1, h0))][::sens], "blanc")
            for (p, hp), (r, hr) in (((P[1], h1), (P[0], h0)), ((P[3], h0), (P[2], h1))):
                jet.face([(*r, zr + hr - 0.35), (*p, zr + hp - 0.35), (*p, zr + hp + 0.05), (*r, zr + hr + 0.05)], "blanc")
        for (q, h), sens in ((voute[0], -1), (voute[-1], 1)):
            c = [J(s0, q), J(s0 + 0.3, q)]
            jet.face([(*c[0], zr + h - 0.35), (*c[1], zr + h - 0.35), (*c[1], zr + h + 0.05), (*c[0], zr + h + 0.05)][::sens], "blanc")
    zfond = min(sol(*J(lon * k / 20, 0)) for k in range(21)) - 1.0
    n = round(lon / m["jetee"]["poteaux_pas"])
    for k in range(n + 1):
        s = 0.2 + (lon - 0.4) * k / n
        for q in (demi - 0.25, -demi + 0.25):
            jet.tube((*J(s, q), zfond), (*J(s, q), zr - 0.4), 0.09, "acier", 8)
    jet.prisme([J(0, -demi + 0.5), J(lon, -demi + 0.5), J(lon, demi - 0.5), J(0, demi - 0.5)], zfond, zeau + 0.9, "beton")

    # passerelle en bois
    pas = L["passerelle"] = Lot("ALAIA_passerelle")
    axe = [tuple(p) for p in m["passerelle"]["axe"]]
    lon_p = [0.0]
    for a, b in zip(axe, axe[1:]):
        lon_p.append(lon_p[-1] + math.dist(a, b))
    zp0 = max(alt["passerelle_rive"], zmarg + 0.05)
    zt = [zp0 + (alt["passerelle_jetee"] - alt["passerelle_rive"]) * v / lon_p[-1] for v in lon_p]
    demi_p = m["passerelle"]["largeur"] / 2
    g, d = decaler(axe, demi_p), decaler(axe, -demi_p)
    ruban(pas, g, d, lambda i: zt[i] - 0.35, lambda i: zt[i], "bois")
    for ligne in (decaler(axe, demi_p - 0.08), decaler(axe, -demi_p + 0.08)):
        garde_corps(pas, ligne, lambda i: zt[i], alt["garde_corps"], "noir")
    for a, b, za, zb in zip(axe, axe[1:], zt, zt[1:]):
        for f in (0.2, 0.5, 0.8):
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            pas.tube((x, y, sol(x, y) - 1), (x, y, za + (zb - za) * f - 0.3), 0.15, "beton", 10)

    # accès de plage : dalles inclinées par-dessus la rigole
    for x, y in m["acces_plage"]:
        k = min(range(len(fin) - 1), key=lambda i: math.dist(((fin[i][0] + fin[i + 1][0]) / 2, (fin[i][1] + fin[i + 1][1]) / 2), (x, y)))
        a, b = fin[k], fin[k + 1]
        lo = math.dist(a, b)
        t, v = ((b[0] - a[0]) / lo, (b[1] - a[1]) / lo), None
        v = (t[1], -t[0])  # vers l'intérieur du bassin
        f = (x - a[0]) * t[0] + (y - a[1]) * t[1]
        c = (a[0] + t[0] * f, a[1] + t[1] * f)
        q = [(c[0] + t[0] * i + v[0] * j, c[1] + t[1] * i + v[1] * j) for i, j in ((-1.35, -0.4), (1.35, -0.4), (1.35, 3.3), (-1.35, 3.3))]
        pas.prisme(q, zeau - 0.3, [zmarg + 0.04, zmarg + 0.04, zeau + 0.3, zeau + 0.3], "sable")

    # locaux techniques (volumes simples)
    loc = L["locaux"] = Lot("ALAIA_locaux")
    for c, h, sol_bas in [(m[k], alt[k], None) for k in ("local_pompes_bas", "local_pompes_haut")] + [(q["contour"], None, q["hauteur"]) for q in m["locaux_est"]]:
        zs = [sol(*p) for p in densifier([*map(tuple, c), tuple(c[0])], 1.0)]
        haut = max(h, max(zs) + 1.0) if h else sorted(zs)[len(zs) // 2] + sol_bas
        loc.prisme([tuple(p) for p in c], min(zs) - 0.5, haut - 0.15, "gris")
        loc.prisme(decaler_ferme(c, 0.12), haut - 0.15, haut, "blanc")

    L["mod_tour"] = tour_surveillance(alt["plateforme_tour"])
    poses = [("mod_tour", *t["xy"], zprom(*t["xy"]), t["cap"]) for t in m["tours_surveillance"]]
    for k in m["mats"]:
        cle = f"mod_mat_{k['hauteur']:.0f}"
        L.setdefault(cle, mat_eclairage(k["hauteur"]))
        poses.append((cle, *k["xy"], sol(*k["xy"]), 0.0))
    cotes = {"eau": round(zeau, 2), "margelle": round(zmarg, 2), "rive du toit": round(zr, 2), "faîte": round(zr + fleche, 2), "jetée longueur": round(lon, 1),
             "sol maquette max sous l'eau": round(zmax, 2), "surface d'eau m2": round(abs(aire(bassin)))}
    return L, poses, cotes


def decaler_ferme(c, d):
    """Contour agrandi de d."""
    c = [tuple(p) for p in c]
    if aire(c) < 0:
        c.reverse()
    return decaler(c, -d, True)


# ---------------------------------------------------------------- Mont d'Orge
def mur_ruine(lot, stations, sol, mat="pierre", niveaux=12):
    """Mur mesuré station par station : axe, épaisseur, altitude du haut. Pierre et arête irrégulières (ESTIMÉ, ±0,1 m)."""
    brut = [(s[0], s[1]) for s in stations]
    axe = []
    for i, s in enumerate(stations):
        q = decaler(brut, s[2])[i]
        axe.append((*q, s[3], s[4]))
    fin = []
    for a, b in zip(axe, axe[1:]):
        n = max(1, round(math.dist(a[:2], b[:2]) / 0.5))
        fin += [tuple(p + (q - p) * k / n for p, q in zip(a, b)) for k in range(n)]
    fin.append(axe[-1])
    xy = [p[:2] for p in fin]
    anneaux = []
    for i, (x, y, demi, zh) in enumerate(fin):
        g, d = decaler(xy, demi)[i], decaler(xy, -demi)[i]
        zb = min(sol(*g), sol(*d), sol(x, y), min(stations[min(len(stations) - 1, i * len(stations) // len(fin))][5:7])) - 1.0
        nx, ny = (g[0] - d[0]) / (2 * demi), (g[1] - d[1]) / (2 * demi)
        a = []
        for (px, py), sens in ((d, -1), (g, 1)):
            cote = []
            for k in range(niveaux + 1):
                e = 0.07 * hasard(px, py, k)
                h = zh - 0.12 + 0.10 * hasard(px, py, 99) if k == niveaux else zb + (zh - 0.12 - zb) * k / niveaux
                cote.append((px + nx * e, py + ny * e, h))
            a += cote if sens < 0 else [(x + 0.1 * hasard(x, y, 5), y + 0.1 * hasard(x, y, 6), zh + 0.08 * hasard(x, y, 7))] + cote[::-1]
        anneaux.append(a)
    m = len(anneaux[0])
    for a, b in zip(anneaux, anneaux[1:]):
        for k in range(m):
            j = (k + 1) % m
            for tri in ((a[k], b[k], b[j]), (a[k], b[j], a[j])):  # triangles : pierres non planes
                lot.face(list(tri), mat)
    for a, sens in ((anneaux[0], 1), (anneaux[-1], -1)):
        for k in range(niveaux):
            lot.face([a[k], a[k + 1], a[m - 2 - k], a[m - 1 - k]][::sens], mat)
        lot.face([a[niveaux], a[niveaux + 1], a[niveaux + 2]][::sens], mat)


def altitude(g, libres, fondu, sol):
    """z(x, y) d'une grille swissALTI3D, fondue vers sol sur « fondu » mètres le long des lignes « libres », jamais sous sol + MARGE."""

    def z(x, y):
        c = max(0.0, min(len(g["z"][0]) - 1.001, (x - g["x0"]) / g["pas"]))
        k = max(0.0, min(len(g["z"]) - 1.001, (g["y0"] - y) / g["pas"]))
        i, j, u, v = int(c), int(k), c - int(c), k - int(k)
        a, b = g["z"][j], g["z"][j + 1]
        reel = (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v
        s = sol(x, y) + MARGE
        f = adoucir(min(distance(x, y, b) for b in libres) / fondu)
        return max(s, s + (reel - s) * f)
    return z


def mont_orge(m, sol):
    """({nom: Lot}, cotes) des ruines."""
    g = m["site"]
    bord = [tuple(p) for p in g["contour"]]
    zs = altitude(g, [bord + bord[:1]], g["fondu"], sol)  # relief réel autour des murs
    L, zc = {}, altitude(m["cour_grille"], [[tuple(p) for p in b] for b in m["bords_libres"]], 6, zs)
    site = L["site"] = Lot("ORGE_relief", plein=False, lisse=True)
    nappe(site, bord, 1.0, zs, "cour", None, lambda x, y: sol(x, y) - 0.5)
    murs = L["murs"] = Lot("ORGE_murs")
    for st in m["murs"].values():
        mur_ruine(murs, st, sol)
    cour = L["cour"] = Lot("ORGE_cour", plein=False, lisse=True)
    nappe(cour, m["cour"], 1.0, zc, "cour", None, lambda x, y: min(sol(x, y), zc(x, y)) - 0.5)
    div = L["divers"] = Lot("ORGE_ruines_basses")
    q = m["massif"]
    c = [tuple(p) for p in q["contour"]]
    div.prisme(c, min(zc(*p) for p in c) - 0.5, [q["z_haut"] + 0.25 * hasard(*p, 1) for p in c], "pierre")
    a = densifier(m["eperon"]["axe"], 0.8)
    e = m["eperon"]["epaisseur"] / 2
    ruban(div, decaler(a, e), decaler(a, -e), lambda i: zc(*a[i]) - 0.5, lambda i: m["eperon"]["z_haut"] + 0.1 * hasard(*a[i], 2), "pierre")
    a = densifier(m["muret_interieur"]["axe"], 0.8)
    e = m["muret_interieur"]["epaisseur"] / 2
    ruban(div, decaler(a, e), decaler(a, -e), lambda i: zc(*a[i]) - 0.5, lambda i: zc(*a[i]) + m["muret_interieur"]["hauteur"] + 0.06 * hasard(*a[i], 3), "pierre")
    p = L["passerelle"] = Lot("ORGE_passerelle")
    a = [tuple(k) for k in m["passerelle"]["axe"]]
    e, z = m["passerelle"]["largeur"] / 2, m["passerelle"]["z"]
    ruban(p, decaler(a, e), decaler(a, -e), lambda i: z[i] - 0.2, lambda i: z[i], "bois")
    for d in (e - 0.05, 0.05 - e):
        garde_corps(p, decaler(a, d), lambda i: z[i], m["passerelle"]["garde_corps"], "acier")
    hauts = [s[4] - s[5] for k in ("mur_sud", "mur_nord", "tour_sud", "tour_est") for s in m["murs"][k]]
    return L, {"murs m": round(sum(math.dist(a[:2], b[:2]) for st in m["murs"].values() for a, b in zip(st, st[1:])), 1),
               "hauteur sur cour, max": round(max(hauts), 1), "altitude max": max(s[4] for st in m["murs"].values() for s in st), "cour m2": round(abs(aire(m["cour"])))}


# ---------------------------------------------------------------- contrôle sans Blender
def sol_trame():
    """Sol de la maquette refait depuis sa trame de 10 m (creer_scene_moderne_commune.py), pour les essais hors Blender."""
    import numpy as np

    g = np.load(ICI.parent / "05_BLENDER/moderne/terrain_commune_10m.npz")["z"]

    def z(x, y):
        c, k = (x + 5000) / 10, (3000 - y) / 10
        i, j = int(c), int(k)
        u, v = c - i, k - j
        return float((g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v)
    return z


def volume(lot):
    """Volume signé : positif si les faces regardent vers l'extérieur."""
    x0, y0, z0 = lot.V[0]
    V, t = [(x - x0, y - y0, z - z0) for x, y, z in lot.V], 0.0
    for f in lot.F:
        for i in range(1, len(f) - 1):
            a, b, c = V[f[0]], V[f[i]], V[f[i + 1]]
            t += sum(p * q for p, q in zip(a, croix(b, c))) / 6
    return t


def controler(L):
    """Nombre de faces, aires nulles, bords ouverts et volume de chaque lot."""
    for lot in L.values():
        petites = sum(aire3([lot.V[i] for i in f]) < 1e-5 for f in lot.F)
        aretes = {}
        for f in lot.F:
            for a, b in zip(f, f[1:] + f[:1]):
                aretes[(a, b)] = aretes.get((a, b), 0) + 1
        ouvertes = sum(n != aretes.get((b, a), 0) for (a, b), n in aretes.items())
        ok = not petites and all(math.isfinite(v) for p in lot.V for v in p) and (not lot.plein or (volume(lot) > 0 and not ouvertes))
        print(f"RAPPORT {lot.nom} : {len(lot.F)} faces, nulles {petites}, arêtes ouvertes {ouvertes}, volume {volume(lot):.1f}", "OK" if ok else "À REVOIR")
        yield ok


# ---------------------------------------------------------------- Blender
def materiaux(m):
    from commun import couleur

    T = {k: lineaire(v) for k, v in m["alaia_bay"]["teintes_srgb"].items()}
    M = {"blanc": couleur("IM blanc", (0.80, 0.80, 0.78), 0.5, 0.03), "plage": couleur("IM plage", T["plage"], 0.7, 0.04), "sable": couleur("IM sol sable", T["sable"], 0.9, 0.08),
         "beton": couleur("IM béton", T["beton"], 0.9, 0.08), "bois": couleur("IM bois", (0.22, 0.17, 0.13), 0.85, 0.25, 3.0), "gazon": couleur("IM gazon synthétique", T["gazon"], 0.95, 0.10),
         "toit": couleur("IM tôle claire", (0.55, 0.57, 0.58), 0.35, 0.03), "acier": couleur("IM acier", (0.40, 0.41, 0.42), 0.45, 0.05), "noir": couleur("IM noir", (0.03, 0.03, 0.03), 0.5, 0.05),
         "gris": couleur("IM façade grise", (0.35, 0.36, 0.37), 0.8, 0.05), "pierre": couleur("IM pierre Mont d'Orge", (0.36, 0.33, 0.27), 0.95, 0.35, 2.2)}
    eau = bpy.data.materials.get("IM eau bassin")
    if not eau:
        eau = bpy.data.materials.new("IM eau bassin")
        eau.use_nodes = True
        n, lien = eau.node_tree.nodes, eau.node_tree.links
        b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = 0.08
        att = n.new("ShaderNodeAttribute")
        att.attribute_name = "teinte"
        lien.new(att.outputs["Color"], b.inputs["Base Color"])
        geo, bruit, bosse = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        bruit.inputs["Scale"].default_value = 1.2
        bosse.inputs["Strength"].default_value, bosse.inputs["Distance"].default_value = 0.25, 0.05
        lien.new(geo.outputs["Position"], bruit.inputs["Vector"])
        lien.new(bruit.outputs["Fac"], bosse.inputs["Height"])
        lien.new(bosse.outputs["Normal"], b.inputs["Normal"])
    M["eau"] = eau
    M["cour"] = bpy.data.materials.get("Orthophoto_actuelle") or couleur("IM herbe sèche", (0.16, 0.15, 0.08), 0.95, 0.2)
    return M


def poser(col, lot, M):
    """Un objet par lot, dans le repère de la scène."""
    from commun import maillage

    noms = sorted(set(lot.M))
    o = maillage(col, lot.nom, lot.V, lot.F, [M[k] for k in noms], [noms.index(k) for k in lot.M], ombre=lot.ombre)
    me = o.data
    if lot.lisse:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(60))  # rives et bords verticaux nets
    if any(c is not None for c in lot.C):
        att = me.color_attributes.new("teinte", "FLOAT_COLOR", "POINT")
        att.data.foreach_set("color", [v for c in lot.C for v in (*(c or (0.5, 0.5, 0.5)), 1.0)])
    if "cour" in noms:  # même photo aérienne que le terrain voisin
        uv = me.uv_layers.new(name="LV95_Orthophoto")
        for b in me.loops:
            x, y, _ = lot.V[b.vertex_index]
            uv.data[b.index].uv = ((x + 5000) / 10500, (y + 6500) / 9500)
    return o


def oter_faces(nom_col, prefixe, dans):
    """Retire d'objets communs les seules faces dont le centre répond à dans(x, y) ; rend leur nombre."""
    import bmesh

    total, c = 0, bpy.data.collections.get(nom_col)
    for o in (c.all_objects if c else []):
        if o.type != "MESH" or not o.name.startswith(prefixe) or o.data.users > 1:
            continue
        mw = o.matrix_world
        vises = [p.index for p in o.data.polygons if dans(*(mw @ p.center)[:2])]
        if not vises:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in vises], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        total += len(vises)
    return total


def doublons(m):
    """Anciennes versions des mêmes objets, tirées d'OpenStreetMap."""
    b = decaler_ferme(m["alaia_bay"]["bassin"], 2.5)
    j = m["alaia_bay"]["jetee"]
    axe_jetee = [j["axe_sud_ouest"], j["axe_nord_est"]]
    n = {"piscine OSM (59)": oter_faces("59_SOLS_VILLAGES", "VILLAGE_piscines", lambda x, y: dedans(x, y, b)),
         "volume sur la jetée (44)": oter_faces("44_BATIMENTS_OSM_MANQUANTS", "IMMEUBLES_MANQUANTS", lambda x, y: distance(x, y, axe_jetee) < 5.0)}
    from details_villages import OSM, local

    lire = lambda nom, i: next((e for e in json.loads((OSM / nom).read_text())["elements"] if e["id"] == i), None)  # noqa: E731
    centre = lire("sol.json", 966220130)
    if centre:
        pelouse = [local(g["lat"], g["lon"]) for g in centre["geometry"]][:-1]
        n["pelouse de sport OSM sur Alaïa Bay (29)"] = oter_faces("29_OSM_COMMUNE", "OSM_terrains_sport", lambda x, y: dedans(x, y, pelouse))
    mur = lire("murs.json", 279958628)
    if mur:
        ligne = [local(g["lat"], g["lon"]) for g in mur["geometry"]]
        n["mur OSM du château (31)"] = oter_faces("31_MURS_OSM", "OSM_murs", lambda x, y: distance(x, y, ligne) < 1.0)
    # volumes officiels et fenêtres génériques plaqués sur les ruines (aucun bâtiment OSM à moins de 8 m)
    cour = [tuple(q) for q in m["mont_orge"]["cour"]]
    murs = [[(q[0], q[1]) for q in v] for v in m["mont_orge"]["murs"].values()]
    pres = lambda x, y: -2075 < x < -1995 and -120 < y < -55 and (dedans(x, y, cour) or any(distance(x, y, l) < 3.0 for l in murs))  # noqa: E731
    for col in ("03_BATIMENTS_OFFICIELS_3D", "18_FACADES", "54_MENUISERIES"):
        n[f"volumes et fenêtres sur les ruines ({col[:2]})"] = oter_faces(col, "", pres)
    for k, v in n.items():
        print("RAPPORT doublon retiré :", k, v, "faces", "" if v else "ATTENTION : rien trouvé, à regarder", flush=True)
    # signalés, pas retirés
    a, c = [tuple(p) for p in m["alaia_bay"]["bassin"]], [tuple(p) for p in m["mont_orge"]["cour"]]
    for nom, zone in (("bassin", a), ("cour du château", c)):
        gene = [o.name for o in bpy.context.scene.objects if o.name.split(".")[0].lower().startswith(("arbre", "plante", "buisson")) and dedans(*o.matrix_world.translation[:2], zone)]
        print("RAPPORT arbres ou plantes présents dans", nom, ":", len(gene), gene[:8], "(laissés en place)", flush=True)


def vues(sortie, choix, m, zeau):
    from mathutils import Vector

    import details_villages as dv
    from commun import credit

    A, B = (-2857.0, -1925.0), (-2030.0, -88.0)
    V = {"IB_ensemble": ((-2935, -2040, zeau + 62), (-2856, -1928, zeau), 30, A), "IB_passerelle": ((-2891.5, -1973.5, zeau + 4.6), (-2850, -1915, zeau + 2.0), 24, A),
         "MO_ensemble": ((-2075, -165, 806), (-2030, -88, 781), 32, B), "MO_cour": ((-2052, -96, 785.2), (-2022, -86, 782), 22, B)}
    choix = [c for c in choix if c in V] or list(V)[:3]
    sc = bpy.context.scene
    dv.NOM = NOMS[0]
    dv.BATIMENTS = (*dv.BATIMENTS, NOMS[1], "31_MURS_OSM", "59_SOLS_VILLAGES", "19_NATURE_MOBILIER")
    sport = bpy.data.objects.get("OSM_terrains_sport")
    if sport:  # montré aussi, pour vérifier que la pelouse ne couvre plus le bassin
        bpy.data.collections[NOMS[0]].objects.link(sport)
    dv.alleger({n: (V[n][3], 60) for n in choix})
    dv.vider()
    credit(sc)
    cam = bpy.data.cameras.new("V_iles_orge")
    cam.clip_end = 20000
    oc = bpy.data.objects.new("V_iles_orge", cam)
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
        pos, but, cam.lens, _ = V[nom]
        oc.location = pos
        oc.rotation_euler = (Vector(but) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(sortie / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", sc.render.filepath, flush=True)
    print("RAPPORT contrôle terminé, rien enregistré", flush=True)


def principal():
    from commun import collection, enregistrer, sol_bvh

    args = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"] if "--" in sys.argv else []
    enreg = "enregistrer" in args
    if not enreg and not (args and Path(args[0]).is_absolute()):
        raise SystemExit("RAPPORT usage : <dossier absolu> [vues=…] ou enregistrer")
    faits = [n for n in NOMS if n in bpy.data.collections]
    if faits:
        raise SystemExit(f"RAPPORT déjà construit : {faits}, rien fait")
    m = json.loads(MESURES.read_text())
    sol = sol_bvh()
    LA, poses, ca = alaia(m["alaia_bay"], sol)
    LO, co = mont_orge(m["mont_orge"], sol)
    if not all([*controler(LA), *controler(LO)]):
        raise SystemExit("RAPPORT géométrie à revoir, rien posé")
    doublons(m)
    M = materiaux(m)
    total = 0
    for nom, L in zip(NOMS, (LA, LO)):
        col = collection(nom)
        modeles = {}
        for cle, lot in L.items():
            o = poser(col, lot, M)
            if cle.startswith("mod_"):
                modeles[cle] = o.data
                bpy.data.objects.remove(o)
            else:
                total += len(lot.F)
        for i, (cle, x, y, z, cap) in enumerate(poses if L is LA else []):
            o = bpy.data.objects.new(f"{modeles[cle].name}_{i + 1}", modeles[cle])
            o.location, o.rotation_euler = (x, y, z), (0, 0, math.radians(cap))
            col.objects.link(o)
            total += len(modeles[cle].polygons)
        print("RAPPORT", nom, len(col.objects), "objets", ca if L is LA else co, flush=True)
    print("RAPPORT faces ajoutées", total, flush=True)
    if enreg:
        enregistrer()
        print("RAPPORT enregistré", flush=True)
    else:
        sortie = Path(args[0])
        sortie.mkdir(parents=True, exist_ok=True)
        vues(sortie, next((a[5:].split(",") for a in args if a.startswith("vues=")), []), m, ca["eau"])
    print("RESULTAT=OK", flush=True)


def essai():
    """Contrôle hors Blender : rien n'est écrit."""
    m, sol = json.loads(MESURES.read_text()), sol_trame()
    LA, poses, ca = alaia(m["alaia_bay"], sol)
    LO, co = mont_orge(m["mont_orge"], sol)
    ok = [*controler(LA), *controler(LO)]
    print("RAPPORT Alaïa Bay", ca, "| Mont d'Orge", co)
    print("RAPPORT faces", sum(len(l.F) for k, l in (*LA.items(), *LO.items()) if not k.startswith("mod_")) + sum(len(LA[p[0]].F) for p in poses))
    print("RESULTAT=OK" if all(ok) else "RESULTAT=À REVOIR")


if __name__ == "__main__":
    principal() if bpy else essai()
