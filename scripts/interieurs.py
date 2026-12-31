"""Collections 41_INTERIEURS et 43_CLOISONS : cloisons et portes (plan inventé), planchers d'étage (0,20 m) et escaliers en U dans les maisons de la vieille ville.
Empreintes OSM (batiments_tous.json, ODbL), nombre d'étages RegBL (07_SUIVI/veille/REGBL_VIEILLE_VILLE.csv),
hauteur sous toit mesurée sur les bâtiments swissBUILDINGS3D. Plan intérieur inventé (aucun relevé, pas d'après photos).
Usage : interieurs.py <test|tout> <dossier rendus>   (test : 30 maisons près du Grand-Pont, rien d'enregistré)
Relançable : ne vide que sa collection. © swisstopo, © OpenStreetMap contributors."""
import csv, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, credit, enregistrer, maillage, sol_bvh
mode = sys.argv[-2]; sortie = Path(sys.argv[-1]).resolve(); sortie.mkdir(parents=True, exist_ok=True)
NOM = "41_INTERIEURS"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
sol = sol_bvh()
BAT = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
bv, bf = [], []
for o in BAT.objects:
    b0, mw = len(bv), o.matrix_world
    bv.extend(mw @ v.co for v in o.data.vertices)
    bf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
bat = BVHTree.FromPolygons(bv, bf)

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))

def aire(r): return sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2
def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: d = not d
    return d
def croise(a, b, c, d):
    o = lambda p, q, r: (q - p).cross(r - p)
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
def dist_seg(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - a - ab * t).length

def retrait(r, d):
    """contour rentré de d (anneau antihoraire) ; None si le résultat se recoupe."""
    out = []
    n = len(r)
    for i in range(n):
        a, b, c = r[i - 1], r[i], r[(i + 1) % n]
        u, v = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        k = 1 + n1.dot(n2)
        m = (n1 + n2) / max(k, 0.25)
        out.append(b + m * d)
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1: continue
            if croise(out[i], out[(i + 1) % n], out[j], out[(j + 1) % n]): return None
    if aire(out) < 12 or any(not dedans(p, r) for p in out): return None
    return out

LARG, LONG = 2.1, 3.2
def place_escalier(r):
    """(origine, axe long u, axe large v) d'un rectangle LARG x LONG tenant dans r, contre un mur si possible."""
    aretes = sorted(zip(r, r[1:] + r[:1]), key=lambda s: -(s[1] - s[0]).length)
    repli = None
    for a, b in aretes[:6]:
        u = (b - a).normalized(); v = Vector((-u.y, u.x)); L = (b - a).length
        for dv in (0.05, 0.6, 1.5, 3.0):
            for f in (0.5, 0.25, 0.75, 0.05, 0.95):
                o = a + u * max(0.0, min(L - LONG, L * f - LONG / 2)) + v * dv
                coins = [o, o + u * LONG, o + u * LONG + v * LARG, o + v * LARG]
                if not all(dedans(c, r) for c in coins): continue
                if any(croise(coins[i], coins[(i + 1) % 4], p, q) for i in range(4) for p, q in zip(r, r[1:] + r[:1])): continue
                if any(dedans(p, coins) for p in r): continue
                if all(dedans(o - u * 0.7 + v * t, r) for t in (0.4, LARG / 2, LARG - 0.4)): return o, u, v, True
                if all(dedans(o + u * (LONG + 0.7) + v * t, r) for t in (0.4, LARG / 2, LARG - 0.4)): return o + u * LONG + v * LARG, -u, -v, True
                repli = repli or (o, u, v, False)
    return repli

def perce(r, niveaux):
    """vrai si un mur traverse la dalle ou la frôle à moins de 0,15 m, ou si un point du bord n'a rien au-dessus."""
    for a, b in zip(r, r[1:] + r[:1]):
        u = (b - a).normalized(); n = Vector((u.y, -u.x))            # normale sortante (anneau antihoraire)
        k = max(1, int((b - a).length / 0.4))
        for i in range(k + 1):
            p = a.lerp(b, i / k)
            for z in niveaux:
                for dz in (-0.02, -0.18):
                    q = Vector((p.x, p.y, z + dz))
                    if bat.ray_cast(q - Vector((n.x, n.y, 0)) * 0.8, Vector((n.x, n.y, 0)), 0.95)[0] is not None: return True
                if bat.ray_cast(Vector((p.x, p.y, z + 0.05)), Vector((0, 0, 1)))[0] is None: return True
    return False

PV, PF, EV, EF = [], [], [], []
def dalle(boucles, z, ep):
    pts = [p for b in boucles for p in b]
    base = len(PV)
    PV.extend((p.x, p.y, z) for p in pts); PV.extend((p.x, p.y, z - ep) for p in pts)
    n = len(pts)
    for t in tessellate_polygon([[Vector((p.x, p.y, 0)) for p in b] for b in boucles]):
        a, b, c = (pts[i] for i in t)
        t = list(t) if (b - a).cross(c - a) > 0 else list(t)[::-1]
        PF.append([base + i for i in t]); PF.append([base + n + i for i in t[::-1]])
    k = 0
    for b in boucles:
        m = len(b)
        for i in range(m):
            a, c = base + k + i, base + k + (i + 1) % m
            PF.append([a, a + n, c + n, c])
        k += m

def bloc(o, u, v, s0, s1, t0, t1, z0, z1):
    base = len(EV)
    for z in (z0, z1):
        for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1)):
            p = o + u * s + v * t; EV.append((p.x, p.y, z))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        EF.append([base + i for i in f])

NOM2 = "43_CLOISONS"
if NOM2 in bpy.data.collections:
    col2 = bpy.data.collections[NOM2]; bpy.data.batch_remove(list(col2.objects))
else:
    col2 = bpy.data.collections.new(NOM2); bpy.context.scene.collection.children.link(col2)
CV, CF, PTV, PTF = [], [], [], []
nb_portes = [0]
def boite(V, F, o, u, v, s0, s1, t0, t1, z0, z1):
    base = len(V)
    for z in (z0, z1):
        for a, b in ((s0, t0), (s1, t0), (s1, t1), (s0, t1)):
            p = o + u * a + v * b; V.append((p.x, p.y, z))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        F.append([base + i for i in f])

def cloisons(est_sol, u, contour, z, h):
    """cloisons de 0,10 m perpendiculaires au grand axe, environ tous les 4,5 m, avec une porte de 0,90 x 2,05 m."""
    v = Vector((-u.y, u.x)); o = Vector((0, 0))
    ss = [p.dot(u) for p in contour]; tt = [p.dot(v) for p in contour]
    L = max(ss) - min(ss); n = max(1, round(L / 4.5))
    for k in range(1, n):
        s = min(ss) + L * k / n
        courses, cur = [], []
        t = min(tt)
        while t <= max(tt):
            if est_sol(u * s + v * t): cur.append(t)
            elif cur: courses.append((cur[0], cur[-1])); cur = []
            t += 0.1
        if cur: courses.append((cur[0], cur[-1]))
        for t0, t1 in courses:
            if t1 - t0 < 1.6: continue
            for sens, bout in ((-1, t0), (1, t1)):                       # prolonger jusqu'au mur extérieur
                q = u * s + v * bout
                mur = bat.ray_cast(Vector((q.x, q.y, z + 1.0)), Vector((v.x * sens, v.y * sens, 0)), 0.7)
                if mur[0] is not None:
                    if sens < 0: t0 = bout - mur[3]
                    else: t1 = bout + mur[3]
            haut = h - 0.2                                               # sous le point le plus bas du toit, sur toute la cloison
            for i in range(int((t1 - t0) / 0.25) + 2):
                tt_ = min(t1, t0 + i * 0.25)
                for ds in (-0.07, 0.07):
                    m = u * (s + ds) + v * tt_
                    toit = bat.ray_cast(Vector((m.x, m.y, z + 0.05)), Vector((0, 0, 1)))[0]
                    if toit is not None: haut = min(haut, toit.z - z - 0.12)
            if haut < 2.15: continue
            d = (t0 + t1) / 2
            boite(CV, CF, o, u, v, s - 0.05, s + 0.05, t0, d - 0.45, z, z + haut)
            boite(CV, CF, o, u, v, s - 0.05, s + 0.05, d + 0.45, t1, z, z + haut)
            boite(CV, CF, o, u, v, s - 0.05, s + 0.05, d - 0.45, d + 0.45, z + 2.05, z + haut)
            for sens in (1, -1):                                        # battant ouvert à 90°, du côté libre ; sinon omis
                if all(est_sol(u * (s + sens * k) + v * (d - 0.43)) for k in (0.3, 0.6, 0.93)):
                    a0, a1 = sorted((s + sens * 0.05, s + sens * 0.93))
                    boite(PTV, PTF, o, u, v, a0, a1, d - 0.45, d - 0.41, z + 0.01, z + 2.03)
                    break
            nb_portes[0] += 1

def hors_cage(est_sol, cage):
    """est_sol sans la cage d'escalier (0,1 m de marge) ni les 0,75 m devant le pied et l'arrivée : pas de cloison ni de battant là."""
    if cage is None: return est_sol
    o, u, v = cage
    def f(p):
        s, t = (p - o).dot(u), (p - o).dot(v)
        return not (-0.75 < s < LONG + 0.25 and -0.1 < t < LARG + 0.1) and est_sol(p)
    return f

nb_rez = [0]
pentes = []
nb_rez_enterre = [0]
def niveau_rez(pts, z0, z1):
    """niveau du sol fini du rez : au-dessus du terrain le plus haut sous la maison, mais à 2,35 m au moins sous le 1er étage
    (en forte pente, le terrain dépasse alors ce sol côté amont)."""
    zt = [z for z in (sol(p.x, p.y) for p in pts) if z is not None]
    bas, haut = min(zt + [z0]), max(zt + [z0 - 0.03])
    pentes.append(max(zt) - min(zt) if zt else 0.0)
    zr = max(z0, min(haut + 0.03, z1 - 2.35))
    if haut > zr: nb_rez_enterre[0] += 1
    return zr, bas
def cloisons_rez(est_sol, u, contour, z, h):
    """rez-de-chaussée : mêmes cloisons que le 1er étage, au niveau z, seulement là où aucun mur n'est à moins de 0,25 m."""
    dirs = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    def libre(p):
        return est_sol(p) and all(bat.ray_cast(Vector((p.x, p.y, z + 1.0)), d, 0.25)[0] is None for d in dirs)
    avant = nb_portes[0]
    cloisons(libre, u, contour, z, h)
    nb_rez[0] += nb_portes[0] - avant

def escalier(o, u, v, z, h):
    r = h / 16; g = 0.27
    for i in range(8):                                   # volée aller
        bloc(o, u, v, i * g, (i + 1) * g, 0.02, 1.0, z + i * r - 0.12, z + (i + 1) * r)
    bloc(o, u, v, 8 * g, LONG - 0.02, 0.02, LARG - 0.02, z + 8 * r - 0.18, z + 8 * r)   # palier
    for i in range(8):                                   # volée retour
        bloc(o, u, v, (7 - i) * g, (8 - i) * g, 1.1, LARG - 0.02, z + (8 + i) * r - 0.12, z + (9 + i) * r)

def plaque(c, z, ep, a, u, v, s0, t0):
    """dalle d'épaisseur ep sur un ensemble de cellules, faces regroupées en bandes."""
    coins = {}
    def coin(i, j, bas):
        if (i, j, bas) not in coins:
            p = a + u * (s0 + i * CEL) + v * (t0 + j * CEL)
            coins[(i, j, bas)] = len(PV); PV.append((p.x, p.y, z - ep if bas else z))
        return coins[(i, j, bas)]
    def suites(cellules):
        """regroupe des (ligne, position) en suites continues (ligne, début, fin)."""
        res = []
        for l, x in sorted(cellules):
            if res and res[-1][0] == l and res[-1][2] == x: res[-1][2] = x + 1
            else: res.append([l, x, x + 1])
        return res
    for j, i1, i2 in suites((j, i) for i, j in c):                     # dessus et dessous par bandes
        q = ((i1, j), (i2, j), (i2, j + 1), (i1, j + 1))
        PF.append([coin(*k, False) for k in q]); PF.append([coin(*k, True) for k in q[::-1]])
    def flanc(k1, k2): PF.append([coin(*k1, False), coin(*k1, True), coin(*k2, True), coin(*k2, False)])
    for j, i1, i2 in suites((j, i) for i, j in c if (i, j - 1) not in c): flanc((i1, j), (i2, j))
    for j, i1, i2 in suites((j, i) for i, j in c if (i, j + 1) not in c): flanc((i2, j + 1), (i1, j + 1))
    for i, j1, j2 in suites((i, j) for i, j in c if (i + 1, j) not in c): flanc((i + 1, j1), (i + 1, j2))
    for i, j1, j2 in suites((i, j) for i, j in c if (i - 1, j) not in c): flanc((i, j2), (i, j1))

CEL = 0.35
def recuperer(r, et, zs):
    """Découpe au ras des murs : grille alignée sur la plus longue arête ; à chaque niveau, cellules sous un toit, à plus de 0,15 m
    d'un mur, reliées entre elles sans traverser de mur (plus grand morceau). Renvoie le nombre de niveaux ou None."""
    a, b = max(zip(r, r[1:] + r[:1]), key=lambda q: (q[1] - q[0]).length)
    u = (b - a).normalized(); v = Vector((-u.y, u.x))
    ss = [(p - a).dot(u) for p in r]; tt = [(p - a).dot(v) for p in r]
    s0, t0 = min(ss), min(tt)
    centre = lambda i, j: a + u * (s0 + (i + 0.5) * CEL) + v * (t0 + (j + 0.5) * CEL)
    ni, nj = int((max(ss) - s0) / CEL), int((max(tt) - t0) / CEL)
    cel = {(i, j): centre(i, j) for i in range(ni) for j in range(nj)}
    cel = {k: p for k, p in cel.items() if dedans(p, r)}
    toits = []
    for p in list(cel.values())[::4]:
        hit = bat.ray_cast(Vector((p.x, p.y, 3000)), Vector((0, 0, -1)))[0]
        if hit is not None: toits.append(hit.z)
    if not zs or len(toits) < 3: return None
    z0 = sorted(zs)[len(zs) // 2]
    limite = sorted(toits)[len(toits) // 4] - 0.3
    h = max(2.5, min(3.2, (limite - z0) / et))
    niveaux = [z0 + k * h for k in range(1, et) if z0 + k * h + 1.8 <= limite]
    if not niveaux: return None
    dirs = [Vector((d.x, d.y, 0)) for d in (u, -u, v, -v)]
    def libre(p, z):
        q = Vector((p.x, p.y, z - 0.1))
        if bat.ray_cast(Vector((p.x, p.y, z + 0.05)), Vector((0, 0, 1)))[0] is None: return False
        return all(bat.ray_cast(q, d, CEL / 2 + 0.15)[0] is None for d in dirs)
    plans = []
    for z in niveaux:
        ok = {k for k, p in cel.items() if libre(p, z)}
        meilleur = set()
        while ok:
            pile = [ok.pop()]; bloc_ = set(pile)
            while pile:
                i, j = pile.pop()
                for k in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if k not in ok: continue
                    d = cel[k] - cel[(i, j)]
                    if bat.ray_cast(Vector((cel[(i, j)].x, cel[(i, j)].y, z - 0.1)), Vector((d.x, d.y, 0)).normalized(), d.length)[0] is not None: continue
                    ok.discard(k); bloc_.add(k); pile.append(k)
            if len(bloc_) > len(meilleur): meilleur = bloc_
        if len(meilleur) * CEL * CEL < 12: break
        plans.append((z, meilleur))
    if not plans: return None
    commun_ = set.intersection(*[c for _, c in plans])
    trou = set(); NS, NT = 10, 6
    cible = sum((cel[k] for k in commun_), Vector((0, 0))) / max(len(commun_), 1)
    # escalier : bloc de cellules libre à tous les niveaux, le plus loin du centre (contre un mur)
    blocs = []
    for i, j in commun_:
        ens = {(i + x, j + y) for x in range(NS) for y in range(NT)}
        if ens <= commun_: blocs.append(((cel[(i, j)] - cible).length, i, j, ens))
    acces = lambda i, j, x: all((i + k, j + y) in commun_ for k in x for y in range(NT))
    if blocs:
        avec = [q for q in blocs if acces(q[1], q[2], (-1, -2)) or acces(q[1], q[2], (NS, NS + 1))]
        _, i, j, trou = max(avec or blocs, key=lambda q: q[:3])
    z1 = plans[0][0]
    zr, bas = niveau_rez([cel[k] for k in plans[0][1]], z0, z1)
    plaque(plans[0][1], zr, zr - bas + 0.05, a, u, v, s0, t0)
    c1 = plans[0][1] - trou
    cage = None
    if trou:
        o = a + u * (s0 + i * CEL) + v * (t0 + j * CEL)
        eu, ev = u, v
        if acces(i, j, (-1, -2)): st["pied_libre"] += 1
        elif acces(i, j, (NS, NS + 1)):
            o, eu, ev = o + u * (LONG + 0.3) + v * LARG, -u, -v; st["pied_libre"] += 1
        cage = (o, eu, ev)
        zz = zr
        for z, _c in plans:
            escalier(o, eu, ev, zz, z - zz); zz = z
    cloisons_rez(hors_cage(lambda p: (int(((p - a).dot(u) - s0) // CEL), int(((p - a).dot(v) - t0) // CEL)) in c1, cage), u, r, zr, z1 - zr)
    for z, c in plans:
        c = c - trou
        cloisons(hors_cage(lambda p, c=c: (int(((p - a).dot(u) - s0) // CEL), int(((p - a).dot(v) - t0) // CEL)) in c, cage), u, r, z, h)
        plaque(c, z, 0.2, a, u, v, s0, t0)
    st["recuperees"] += 1; st["etages"] += len(plans); st["avec_escalier"] += bool(trou)
    faites.append(sum(r, Vector((0, 0))) / len(r))
    return len(plans)

gens = []
for l in csv.DictReader(open(ICI.parent / "07_SUIVI/veille/REGBL_VIEILLE_VILLE.csv", encoding="utf-8")):
    try: gens.append((Vector((float(l["E_LV95"]) - 2594000, float(l["N_LV95"]) - 1120000)), int(l["etages_gastw"])))
    except ValueError: pass
mn = Vector((min(p.x for p, _ in gens), min(p.y for p, _ in gens))); mx = Vector((max(p.x for p, _ in gens), max(p.y for p, _ in gens)))
maisons = []
for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
    if e["type"] != "way" or "geometry" not in e: continue
    r = [local(g["lat"], g["lon"]) for g in e["geometry"]]
    if len(r) < 4: continue
    r = r[:-1]
    if not (mn.x <= r[0].x <= mx.x and mn.y <= r[0].y <= mx.y): continue
    if aire(r) < 0: r.reverse()
    et = [n for p, n in gens if dedans(p, r)]
    if et: maisons.append((r, max(et), e["id"]))
if mode == "test":
    maisons = sorted(maisons, key=lambda m: (m[0][0] - Vector((-29, 370))).length)[:30]
st = dict(candidates=len(maisons), faites=0, avec_escalier=0, etages=0, contour_impossible=0, sans_toit=0, depasse=0, un_niveau=0, recuperees=0, pied_libre=0)
faites = []
for r, et, ident in maisons:
    if et < 2: st["un_niveau"] += 1; continue
    # retrait sur un contour sans points quasi confondus
    s = [p for i, p in enumerate(r) if (p - r[i - 1]).length > 0.3]
    zs = [z for z in (sol(p.x, p.y) for p in r) if z is not None]
    int_ = None; raison = "contour_impossible"
    for d in (0.55, 0.9, 1.4):
        cand = retrait(s, d) if len(s) >= 3 else None
        if cand is None: continue
        c = sum(cand, Vector((0, 0))) / len(cand)
        ech = [p.lerp(c, t) for p in cand for t in (0.05, 0.4, 0.75) if dedans(p.lerp(c, t), cand)]
        toits = []
        for p in ech:
            hit = bat.ray_cast(Vector((p.x, p.y, 3000)), Vector((0, 0, -1)))[0]
            if hit is not None: toits.append(hit.z)
        if not zs or len(toits) < 0.85 * len(ech): raison = "sans_toit"; continue
        z0 = sorted(zs)[len(zs) // 2]
        limite = sorted(toits)[len(toits) // 5] - 0.3
        h = max(2.5, min(3.2, (limite - z0) / et))
        niveaux = [z0 + k * h for k in range(1, et) if z0 + k * h + 1.8 <= limite]
        if not niveaux: raison = "sans_toit"; continue
        if perce(cand, niveaux): raison = "depasse"; continue
        int_ = cand; break
    if int_ is None:
        if recuperer(r, et, zs) is None: st[raison] += 1
        continue
    esc = place_escalier(int_)
    trou = None
    if esc:
        o, u, v, acces = esc
        st["pied_libre"] += acces
        trou = [o, o + v * LARG, o + u * LONG + v * LARG, o + u * LONG]
        st["avec_escalier"] += 1
    a_, b_ = max(zip(int_, int_[1:] + int_[:1]), key=lambda q: (q[1] - q[0]).length)
    centre_ = sum(int_, Vector((0, 0))) / len(int_)
    ech_ = [p.lerp(q, k / 8).lerp(centre_, t) for p, q in zip(int_, int_[1:] + int_[:1]) for k in range(8) for t in (0.0, 0.5)]
    zr, bas = niveau_rez(ech_ + [centre_], z0, niveaux[0])
    dalle([int_], zr, zr - bas + 0.05)
    cloisons_rez(hors_cage(lambda p: dedans(p, int_), (o, u, v) if trou else None), (b_ - a_).normalized(), int_, zr, niveaux[0] - zr)
    if trou:
        zz = zr
        for z in niveaux:
            escalier(o, u, v, zz, z - zz); zz = z
    for z in niveaux:
        dalle([int_, trou] if trou else [int_], z, 0.2)
        cloisons(hors_cage(lambda p: dedans(p, int_), (o, u, v) if trou else None), (b_ - a_).normalized(), int_, z, h)
    st["faites"] += 1; st["etages"] += len(niveaux); faites.append(c)
mat_p = couleur("INT_PLANCHER_BOIS", (0.36, 0.23, 0.12), rugosite=0.8, variation=0.10)
mat_e = couleur("INT_ESCALIER", (0.55, 0.52, 0.47), rugosite=0.9, variation=0.06)
if PF: maillage(col, "INT_PLANCHERS", PV, PF, [mat_p], [0] * len(PF), ombre=False)
if EF: maillage(col, "INT_ESCALIERS", EV, EF, [mat_e], [0] * len(EF), ombre=False)
print("RAPPORT interieurs", mode, st, "faces", len(PF), len(EF))
mat_c = couleur("INT_CLOISON", (0.78, 0.74, 0.66), rugosite=0.9, variation=0.04)
mat_po = couleur("INT_PORTE", (0.22, 0.12, 0.06), rugosite=0.6, variation=0.10)
if CF: maillage(col2, "INT_CLOISONS", CV, CF, [mat_c], [0] * len(CF), ombre=False)
if PTF: maillage(col2, "INT_PORTES", PTV, PTF, [mat_po], [0] * len(PTF), ombre=False)
print("RAPPORT portes au rez", nb_rez[0])
print("RAPPORT terrain sous les maisons : dénivelé médian %.2f m, >0,3 m : %d, >1 m : %d, terrain au-dessus du sol du rez : %d / %d" % (
    sorted(pentes)[len(pentes) // 2], sum(d > 0.3 for d in pentes), sum(d > 1 for d in pentes), nb_rez_enterre[0], len(pentes)))
print("RAPPORT cloisons portes", nb_portes[0], "faces", len(CF), len(PTF))
if mode == "tout": enregistrer(); print("RAPPORT enregistre 41_INTERIEURS")

# contrôle : A = vue normale (rien ne doit percer), B = intérieurs seuls (bâtiments et façades masqués au rendu)
sc = bpy.context.scene; rd = sc.render
rd.resolution_x, rd.resolution_y = 1200, 800; rd.image_settings.file_format = "JPEG"; sc.cycles.samples = 16; credit(sc)
cam = bpy.data.cameras.new("R"); cam.lens, cam.clip_end = 35, 1e5
co = bpy.data.objects.new("R", cam); sc.collection.objects.link(co); sc.camera = co
c = min(faites, key=lambda p: (p - Vector((-29, 370))).length)
zc = sol(c.x, c.y)
def vue(nom, dist, haut):
    p, t = Vector((c.x, c.y - dist, zc + haut)), Vector((c.x, c.y, zc + 6))
    co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    rd.filepath = str(sortie / ("INT_%s_%s.jpg" % (nom, mode))); bpy.ops.render.render(write_still=True)
vue("A_normal", 70, 60)
# vue B : seule la collection des intérieurs reste dans la scène (après l'enregistrement : rien de tout ça n'est sauvegardé)
print("RAPPORT collections", [k.name for k in sc.collection.children])
for k in list(sc.collection.children):
    if k not in (col, col2): sc.collection.children.unlink(k)
for ob in list(sc.collection.objects):
    if ob != co: sc.collection.objects.unlink(ob)
soleil = bpy.data.lights.new("S", "SUN"); soleil.energy = 3.0
so = bpy.data.objects.new("S", soleil); so.rotation_euler = (0.8, 0.2, 0.6); sc.collection.objects.link(so)
vue("B_interieurs", 45, 40)
print("RAPPORT rendus interieurs ok")
