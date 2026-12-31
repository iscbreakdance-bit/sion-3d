"""Collection 59_SOLS_VILLAGES : champs, gazons, prés, broussailles, cimetières, jardins familiaux, carrières, piscines
et aires de jeux d'après OpenStreetMap (03_GEODATA/OSM_commune/sol.json, ODbL © OpenStreetMap contributors).
Contours OSM (±5 à 20 m). Couleurs, margelles, profondeur et jeux d'enfants SUPPOSÉS (aucun relevé).
Les sols du secteur central (±1000 m, photo aérienne fine et détails existants) sont laissés tels quels ;
piscines et aires de jeux sont posées partout. Relançable : seule la collection 59 est vidée puis refaite.
  creneau.sh details_villages.py essai <dossier absolu> | enregistrer
Sans Blender (lecture des données, rien écrit) : python3 details_villages.py
Les sols suivent exactement les triangles du terrain 10 m ; dans l'emprise du terrain 1 m, subdivision à PAS_FIN.
Cimetières : gravier, allées et stèles instanciées, disposition entièrement SUPPOSÉE (aucun plan ni relevé)."""
import gc
import json
import math
import sys
from collections import Counter
from pathlib import Path

try:
    import bpy
except ImportError:  # essai à blanc des lectures
    bpy = None

ICI = Path(__file__).resolve().parent
OSM = ICI.parent / "03_GEODATA" / "OSM_commune"
NOM = "59_SOLS_VILLAGES"
# type : (hauteur au-dessus du terrain en m, teintes) ; hauteurs distinctes pour éviter le scintillement entre voisins
SOLS = {
    "carriere": (0.20, [(0.30, 0.27, 0.22)]),
    "champ": (0.22, [(0.23, 0.17, 0.075), (0.30, 0.24, 0.09), (0.15, 0.19, 0.05)]),
    "pre": (0.23, [(0.13, 0.20, 0.05)]),
    "broussailles": (0.24, [(0.07, 0.11, 0.035)]),
    "gazon": (0.25, [(0.09, 0.20, 0.05)]),
    "jardins_familiaux": (0.27, [(0.14, 0.13, 0.055)]),
    "cimetiere": (0.28, [(0.30, 0.28, 0.24)]),
    "aire_de_jeux": (0.32, [(0.36, 0.20, 0.09)]),
}
PAS_FIN = 4.0  # arête maximale des sols sur le terrain 1 m
CASE = 10.0  # case de recherche des triangles du terrain
BATIMENTS = ("03_BATIMENTS_OFFICIELS_3D", "17_MONUMENTS", "44_BATIMENTS_MANQUANTS", "44_BATIMENTS_OSM_MANQUANTS")
TOMBE = (1.5, 3.2)  # SUPPOSÉ : entraxe des tombes le long d'un rang, puis entre rangs (m)


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


def dans_terrain(x, y):
    return -4980 < x < 5480 and -6480 < y < 2990


def dans_secteur(x, y):
    return -1000 < x < 1000 and -1000 < y < 1000


def aire(a):
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(a, a[1:] + a[:1]))) / 2


def centre(a):
    return sum(x for x, _ in a) / len(a), sum(y for _, y in a) / len(a)


def dedans(x, y, a):
    d = False
    for (x0, y0), (x1, y1) in zip(a, a[1:] + a[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0):
            d = not d
    return d


def genre(t):
    if t.get("leisure") == "swimming_pool":
        return "piscine"
    if t.get("leisure") == "playground":
        return "aire_de_jeux"
    return {"farmland": "champ", "grass": "gazon", "meadow": "pre", "cemetery": "cimetiere",
            "allotments": "jardins_familiaux", "quarry": "carriere"}.get(t.get("landuse")) or \
        {"grassland": "pre", "scrub": "broussailles", "heath": "broussailles"}.get(t.get("natural"))


def signe(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def couper(poly, a, b):
    """Partie du polygone convexe à gauche de la droite a -> b."""
    ex, ey = b[0] - a[0], b[1] - a[1]
    d = [ex * (y - a[1]) - ey * (x - a[0]) for x, y in poly]
    r = []
    for i, p in enumerate(poly):
        j = (i + 1) % len(poly)
        if d[i] >= 0:
            r.append(p)
        if d[i] * d[j] < 0:
            t = d[i] / (d[i] - d[j])
            r.append((p[0] + t * (poly[j][0] - p[0]), p[1] + t * (poly[j][1] - p[1])))
    return r


def cases(p, marge=0.0):
    xs, ys = [x for x, _ in p], [y for _, y in p]
    for i in range(math.floor((min(xs) - marge) / CASE), math.floor((max(xs) + marge) / CASE) + 1):
        for j in range(math.floor((min(ys) - marge) / CASE), math.floor((max(ys) + marge) / CASE) + 1):
            yield i, j


def fins(tri):
    """Bissection de la plus longue arête jusqu'à PAS_FIN (mêmes milieux chez les voisins)."""
    pile = [tri]
    while pile:
        t = pile.pop()
        longueurs = [math.dist(t[i], t[(i + 1) % 3]) for i in range(3)]
        i = longueurs.index(max(longueurs))
        if longueurs[i] <= PAS_FIN:
            yield t
            continue
        a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        pile += [[a, m, c], [m, b, c]]


class Terrain:
    """Triangles rendus (loop_triangles) d'une collection, limités aux cases utiles : bien plus léger qu'un BVH entier."""

    def __init__(self, collection, utiles):
        import numpy as np

        self.tris, self.grille = [], {}
        bornes = []
        cles = np.array([i * 100000 + j for i, j in utiles], dtype=np.int64)
        for o in bpy.data.collections[collection].objects:
            if o.type != "MESH":
                continue
            me, mw = o.data, np.array(o.matrix_world)
            me.calc_loop_triangles()
            co = np.empty(len(me.vertices) * 3, dtype=np.float32)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3) @ mw[:3, :3].T.astype(np.float32) + mw[:3, 3].astype(np.float32)
            bornes.append((co[:, 0].min(), co[:, 1].min(), co[:, 0].max(), co[:, 1].max()))
            idx = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
            me.loop_triangles.foreach_get("vertices", idx)
            idx = idx.reshape(-1, 3)
            x, y = co[:, 0][idx], co[:, 1][idx]
            i0, j0 = (np.floor((v.min(1) + 1e-3) / CASE).astype(np.int64) for v in (x, y))
            i1, j1 = (np.floor((v.max(1) - 1e-3) / CASE).astype(np.int64) for v in (x, y))
            garde = np.zeros(len(idx), dtype=bool)
            for i in (i0, i1):
                for j in (j0, j1):
                    garde |= np.isin(i * 100000 + j, cles)
            for t, a, b, c, d in zip(co[idx[garde]].tolist(), i0[garde].tolist(), i1[garde].tolist(),
                                     j0[garde].tolist(), j1[garde].tolist()):
                s = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1])
                if abs(s) < 1e-9:
                    continue
                if s < 0:
                    t = [t[0], t[2], t[1]]
                for i in range(a, b + 1):
                    for j in range(c, d + 1):
                        self.grille.setdefault((i, j), []).append(len(self.tris))
                self.tris.append(t)
        self.emprise = (float(min(b[0] for b in bornes)), float(min(b[1] for b in bornes)),
                        float(max(b[2] for b in bornes)), float(max(b[3] for b in bornes))) if bornes else None

    @staticmethod
    def plan(t, x, y):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
        det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / det
        v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / det
        return az + u * (bz - az) + v * (cz - az), min(u, v, 1 - u - v)

    def z(self, x, y):
        haut = None
        for k in self.grille.get((math.floor(x / CASE), math.floor(y / CASE)), ()):
            z, dans = self.plan(self.tris[k], x, y)
            if dans >= -1e-6 and (haut is None or z > haut):
                haut = z
        return haut


def cibles_de(donnees):
    """{vue : (point visé, recul)} des images de contrôle."""
    cibles = {}
    for nom, g, recul in (("CHAMPS", "champ", 320), ("CIMETIERE", "cimetiere", 130)):
        if donnees[g]:
            cibles[nom] = (centre(max((p for _, p in donnees[g]), key=aire)), recul)
    cp = [centre(p) for _, p in donnees["piscine"]]
    if cp:
        cibles["PISCINES"] = (max(cp, key=lambda a: sum(math.dist(a, b) < 120 for b in cp)), 150)
    return cibles


def lire():
    """{type: [(identifiant OSM, anneau sans point répété)]} et motifs d'écart."""
    sortie, ecartes = {k: [] for k in (*SOLS, "piscine")}, Counter()
    for el in json.loads((OSM / "sol.json").read_text())["elements"]:
        t = el.get("tags", {})
        g = genre(t)
        if not g:
            continue
        if el["type"] != "way" or len(el.get("geometry") or ()) < 4:
            ecartes[g + " : pas un chemin"] += 1
            continue
        p = [local(q["lat"], q["lon"]) for q in el["geometry"]]
        if math.dist(p[0], p[-1]) > 0.5 or not all(dans_terrain(*q) for q in p):
            ecartes[g + " : ouvert ou hors terrain"] += 1
            continue
        p = p[:-1]
        if g not in ("piscine", "aire_de_jeux") and dans_secteur(*centre(p)):
            ecartes[g + " : secteur central"] += 1
            continue
        if t.get("indoor") == "yes" or t.get("location") in ("indoor", "underground", "rooftop", "roof"):
            ecartes[g + " : intérieur ou toit"] += 1
            continue
        sortie[g].append((el["id"], p))
    return sortie, ecartes


def bilan(donnees, ecartes):
    print("RAPPORT lu", json.dumps({k: [len(v), round(sum(aire(p) for _, p in v) / 1e4, 2)] for k, v in donnees.items()}),
          "([nombre, hectares])")
    print("RAPPORT écartés", json.dumps(dict(ecartes), ensure_ascii=False), flush=True)


def construire(donnees):
    """Construit la collection 59 et renvoie l'altitude des points visés par les vues."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import tessellate_polygon

    sys.path.insert(0, str(ICI))
    from commun import couleur, maillage

    # échoue ici, avant toute modification, si le terrain manque
    cibles = cibles_de(donnees)
    utiles = {c for v in donnees.values() for _, p in v for c in cases(p, 2.0)}
    utiles |= {c for p, _ in cibles.values() for c in cases([p])}
    grossier = Terrain("01_TERRAIN_PHOTO_ACTUEL", utiles)
    fin = Terrain("13_TERRAIN_SECTEUR_1M", utiles)
    fx0, fy0, fx1, fy1 = fin.emprise

    def sol(x, y):
        return max((z for z in (grossier.z(x, y), fin.z(x, y)) if z is not None), default=None)

    if NOM in bpy.data.collections:
        col = bpy.data.collections[NOM]
        bpy.data.batch_remove(list(col.objects))
    else:
        col = bpy.data.collections.new(NOM)
        bpy.context.scene.collection.children.link(col)

    def arbre_de(objets):
        V, F = [], []
        for o in objets:
            if o.type != "MESH":
                continue
            b, mw = len(V), o.matrix_world
            V.extend(mw @ v.co for v in o.data.vertices)
            F.extend([b + i for i in p.vertices] for p in o.data.polygons)
        return BVHTree.FromPolygons(V, F) if F else None

    routes = arbre_de([o for n in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION")
                       if (c := bpy.data.collections.get(n)) for o in c.objects])
    bas = Vector((0, 0, -1))
    compte = Counter()

    def triangles(p):
        try:
            return tessellate_polygon([[Vector((x, y, 0)) for x, y in p]])
        except Exception:
            return []

    # ---------------------------------------------------------- sols drapés
    for nom, (dz, teintes) in SOLS.items():
        V, F, mats, numeros = [], [], [], {}

        def sommet(x, y, z):
            cle = (round(x, 3), round(y, 3))
            if cle not in numeros:
                haut = z + dz
                if routes:  # le sol passe sous les routes et chemins existants, jamais sous le terrain
                    h = routes.ray_cast(Vector((x, y, z + 1.5)), bas, 3.0)[0]
                    if h is not None:
                        haut = min(haut, max(h.z - 0.05, z + 0.03))
                numeros[cle] = len(V)
                V.append((x, y, haut))
            return numeros[cle]

        def face(points, mat):
            """points : (x, y, altitude du terrain), sens direct."""
            if len(points) < 3 or signe([q[:2] for q in points]) < 0.01:
                return
            f = list(dict.fromkeys(sommet(*q) for q in points))
            if len(f) < 3:
                return
            F.append(f)
            mats.append(mat)
            cx, cy, cz = (sum(V[i][k] for i in f) / len(f) for k in range(3))
            z = sol(cx, cy)
            if z is not None and z > cz + 1e-3:
                compte[nom + " : faces sous le terrain"] += 1

        for ident, p in donnees[nom]:
            mat = ident % len(teintes)
            for t in triangles(p):
                tri = [p[i] for i in t]
                if signe(tri) < 0:
                    tri.reverse()
                # hors de l'emprise 1 m : découpe suivant les triangles du terrain 10 m (aucune face dessous)
                gauche = couper(tri, (fx0, fy0), (fx0, fy1))
                droite = couper(tri, (fx1, fy1), (fx1, fy0))
                bande = couper(couper(tri, (fx0, fy1), (fx0, fy0)), (fx1, fy0), (fx1, fy1))
                dessous = couper(bande, (fx1, fy0), (fx0, fy0))
                dessus = couper(bande, (fx0, fy1), (fx1, fy1))
                for piece in (gauche, droite, dessous, dessus):
                    if len(piece) < 3:
                        continue
                    for k in {k for c in cases(piece) for k in grossier.grille.get(c, ())}:
                        s = grossier.tris[k]
                        q = piece
                        for i in range(3):
                            q = couper(q, s[i][:2], s[(i + 1) % 3][:2]) if q else q
                        face([(x, y, grossier.plan(s, x, y)[0]) for x, y in q], mat)
                # dans l'emprise 1 m
                dedans_fin = couper(couper(bande, (fx0, fy0), (fx1, fy0)), (fx1, fy1), (fx0, fy1))
                for i in range(1, len(dedans_fin) - 1):
                    for petit in fins([dedans_fin[0], dedans_fin[i], dedans_fin[i + 1]]):
                        points = [(x, y, sol(x, y)) for x, y in petit]
                        if all(q[2] is not None for q in points):
                            face(points, mat)
        if not F:
            continue
        cim = nom == "cimetiere"
        materiaux = [couleur("Village cimetiere gravier", rgb, 0.95, 0.04, 0.4) if cim
                     else couleur(f"Village {nom} {i}", rgb, 0.95, 0.3, 0.4) for i, rgb in enumerate(teintes)]
        o = maillage(col, "VILLAGE_" + nom, V, F, materiaux, mats, ombre=False)
        o.data.shade_smooth()  # lissé comme le terrain : relief inchangé, facettes invisibles
        compte[nom + " : faces"] = len(F)

    # ---------------------------------------------------------- piscines : eau plane et margelle supposée
    bati = []
    batiments = [o for n in BATIMENTS if (c := bpy.data.collections.get(n)) for o in c.objects if o.type == "MESH"]
    centres = [centre(p) for _, p in donnees["piscine"]]
    centres_cim = [p for _, p in donnees["cimetiere"]]
    for o in batiments:
        bb = [o.matrix_world @ Vector(q) for q in o.bound_box]
        x0, x1 = min(q.x for q in bb), max(q.x for q in bb)
        y0, y1 = min(q.y for q in bb), max(q.y for q in bb)
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in centres) or any(
                x0 <= max(x for x, _ in p) and x1 >= min(x for x, _ in p) and y0 <= max(y for _, y in p)
                and y1 >= min(y for _, y in p) for p in centres_cim):
            bati.append(o)
    bati = arbre_de(bati)
    EV, EF, MV, MF = [], [], [], []
    for _, p in donnees["piscine"]:
        cx, cy = centre(p)
        zs = [sol(x, y) for x, y in p]
        tris = triangles(p)
        if None in zs or not tris:
            compte["piscine : sans terrain ou contour invalide"] += 1
            continue
        if bati and bati.ray_cast(Vector((cx, cy, 3000)), bas)[0] is not None:
            compte["piscine : sous un bâtiment, non posée"] += 1
            continue
        haut, pied = max(zs) + 0.45, min(zs) - 0.1
        n, b = len(p), len(EV)
        EV += [(x, y, haut - 0.08) for x, y in p]
        for t in tris:
            a, d, e = (p[i] for i in t)
            sens = (d[0] - a[0]) * (e[1] - a[1]) - (e[0] - a[0]) * (d[1] - a[1])
            EF.append([b + i for i in (t if sens > 0 else t[::-1])])
        b = len(MV)
        ext = []
        for x, y in p:
            d = math.hypot(x - cx, y - cy) or 1.0
            ext.append((x + (x - cx) / d * 0.4, y + (y - cy) / d * 0.4))
        MV += [(x, y, haut) for x, y in p] + [(x, y, haut) for x, y in ext] + [(x, y, pied) for x, y in ext]
        direct = sum(a[0] * q[1] - q[0] * a[1] for a, q in zip(p, p[1:] + p[:1])) > 0
        for i in range(n):
            j = (i + 1) % n
            for f in ([i, n + i, n + j, j], [n + i, 2 * n + i, 2 * n + j, n + j]):
                MF.append([b + k for k in (f if direct else f[::-1])])
        compte["piscine : posées"] += 1
    if EF:
        maillage(col, "VILLAGE_piscines_eau", EV, EF, [couleur("Village eau piscine", (0.03, 0.32, 0.42), 0.08, 0.05, 1.0)], ombre=False)
        maillage(col, "VILLAGE_piscines_margelles", MV, MF, [couleur("Village margelle", (0.52, 0.50, 0.46), 0.85)])

    # ---------------------------------------------------------- stèles : disposition SUPPOSÉE, un seul maillage instancié
    pierre = bpy.data.meshes.new("VILLAGE_tombe")
    TV, TF = [], []
    for x0, x1, y0, y1, z0, z1 in ((-0.4, 0.4, -0.9, 0.7, -0.8, 0.12), (-0.35, 0.35, 0.72, 0.88, -0.8, 1.0)):
        b = len(TV)
        TV += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        TF += [[b + i for i in f] for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    pierre.from_pydata(TV, [], TF)
    pierre.materials.append(couleur("Village tombe dalle", (0.045, 0.04, 0.035), 0.6, 0.05))
    pierre.materials.append(couleur("Village tombe stele", (0.72, 0.70, 0.66), 0.7, 0.05))
    pierre.polygons.foreach_set("material_index", [0] * 6 + [1] * 6)
    for _, p in donnees["cimetiere"]:
        a, b = max(zip(p, p[1:] + p[:1]), key=lambda s: math.dist(*s))  # rangs parallèles au plus long côté
        angle = math.atan2(b[1] - a[1], b[0] - a[0])
        ca, sa = math.cos(angle), math.sin(angle)
        uv = [(x * ca + y * sa, -x * sa + y * ca) for x, y in p]
        u0, u1 = min(u for u, _ in uv), max(u for u, _ in uv)
        v0, v1 = min(v for _, v in uv), max(v for _, v in uv)
        for i in range(int((u1 - u0) / TOMBE[0])):
            u = u0 + (i + 0.5) * TOMBE[0]
            if abs(u - (u0 + u1) / 2) < 1.6:  # allée centrale
                continue
            for j in range(int((v1 - v0) / TOMBE[1])):
                v = v0 + (j + 0.5) * TOMBE[1]
                if abs(v - (v0 + v1) / 2) < 2.0:  # allée transversale
                    continue
                pts = [((u + du) * ca - (v + dv) * sa, (u + du) * sa + (v + dv) * ca)
                       for du, dv in ((0, 0), (-0.6, -1.2), (0.6, -1.2), (0.6, 1.2), (-0.6, 1.2))]
                if not all(dedans(x, y, p) for x, y in pts):
                    continue
                if any(t and t.ray_cast(Vector((x, y, 3000)), bas)[0] is not None for t in (bati, routes) for x, y in pts):
                    compte["cimetiere : tombes écartées (bâtiment ou route)"] += 1
                    continue
                zs = [sol(x, y) for x, y in pts]
                if None in zs:
                    continue
                if max(zs) - min(zs) > 0.8:  # trop raide : la tombe flotterait
                    compte["cimetiere : tombes écartées (pente)"] += 1
                    continue
                o = bpy.data.objects.new("VILLAGE_tombe", pierre)
                o.location = (*pts[0], max(zs) + SOLS["cimetiere"][0])
                o.rotation_euler.z = angle
                col.objects.link(o)
                compte["cimetiere : tombes supposées (instances)"] += 1

    # ---------------------------------------------------------- jeux SUPPOSÉS : un toboggan et un portique par aire >= 80 m²
    V, F, idx = [], [], []

    def boite(x, y, z, sx, sy, sz, mat):
        b = len(V)
        V.extend((x + i * sx / 2, y + j * sy / 2, z + k * sz) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
        F.extend([b + i for i in f] for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))
        idx.extend([mat] * 6)

    for _, p in donnees["aire_de_jeux"]:
        cx, cy = centre(p)
        z = sol(cx, cy)
        if z is None or aire(p) < 80 or not all(dedans(cx + dx, cy, p) for dx in (-2.5, 0, 2.5)):
            compte["jeux supposés : aire sans équipement"] += 1
            continue
        z += 0.32
        for dx in (-0.55, 0.55):  # toboggan : 4 poteaux, plateforme, rampe
            for dy in (-0.55, 0.55):
                boite(cx - 2 + dx, cy + dy, z - 0.3, 0.1, 0.1, 1.5, 0)
        boite(cx - 2, cy, z + 1.2, 1.3, 1.3, 0.1, 0)
        b = len(V)
        V.extend([(cx - 1.35, cy - 0.3, z + 1.3), (cx - 1.35, cy + 0.3, z + 1.3), (cx + 0.6, cy + 0.3, z + 0.15),
                  (cx + 0.6, cy - 0.3, z + 0.15)])
        F.append([b + 3, b + 2, b + 1, b])
        idx.append(1)
        for dy in (-1.4, 1.4):  # portique à balançoire
            boite(cx + 2, cy + dy, z - 0.3, 0.12, 0.12, 2.5, 0)
        boite(cx + 2, cy, z + 2.2, 0.12, 2.92, 0.12, 0)
        for dy in (-0.6, 0.6):
            boite(cx + 2, cy + dy, z + 0.5, 0.25, 0.45, 0.06, 1)
            for e in (-0.2, 0.2):
                boite(cx + 2, cy + dy + e, z + 0.55, 0.03, 0.03, 1.65, 0)
        compte["jeux supposés : aires équipées"] += 1
    if F:
        maillage(col, "VILLAGE_jeux_supposes", V, F, [couleur("Village jeux bois", (0.22, 0.11, 0.04), 0.8),
                                                      couleur("Village jeux rouge", (0.40, 0.04, 0.02), 0.5)], idx)
    compte["total faces (maillages uniques)"] = sum(len(m.polygons) for m in {o.data for o in col.objects})
    print("RAPPORT construit", json.dumps(dict(compte), ensure_ascii=False), flush=True)
    return {nom: sol(*p) for nom, (p, _) in cibles.items()}


def alleger(cibles):
    """Essai seulement (rien n'est enregistré) : ne garde au rendu que ce que les vues montrent."""
    from mathutils import Vector

    sc = bpy.context.scene
    actif = bpy.context.view_layer
    print("RAPPORT calques (nom, rendu)", [(v.name, v.use) for v in sc.view_layers], "actif", actif.name, flush=True)
    for v in sc.view_layers:  # le calque rendu n'était pas celui qu'on allège : tout partait au rendu
        v.use = v == actif
    garde = {NOM, "01_TERRAIN_PHOTO_ACTUEL", *BATIMENTS, "05_ROUTES_SWISSTLM3D", "36_ROUTES_FUSION", "14_CHEMINS_SECTEUR"}
    if any(abs(x) < 1500 and abs(y) < 1500 for (x, y), _ in cibles.values()):
        garde.add("13_TERRAIN_SECTEUR_1M")
    for o in [o for o in sc.objects if o.type == "LIGHT" and o.name not in sc.collection.objects]:
        sc.collection.objects.link(o)  # la lumière survit à l'exclusion de sa collection
    exclues = []

    def trier(lc):
        utile = False
        for enfant in lc.children:
            if enfant.collection.name in garde:
                enfant.exclude = False  # le calque léger exclut le grand terrain
                utile = True
            elif trier(enfant):
                utile = True
            else:
                enfant.exclude = True
                exclues.append(enfant.collection.name)
        return utile

    trier(bpy.context.view_layer.layer_collection)
    a_cacher = set()
    bpy.context.view_layer.update()  # sinon matrix_world des objets neufs (tombes) reste à l'origine
    neufs = {o.name for o in bpy.data.collections[NOM].objects}
    presents = set(bpy.context.view_layer.objects.keys())
    if not any(o.name in presents for o in bpy.data.collections["01_TERRAIN_PHOTO_ACTUEL"].all_objects):
        raise RuntimeError("grand terrain absent du calque rendu")
    for o in bpy.context.view_layer.objects:
        if o.type in ("LIGHT", "CAMERA") or o.name in neufs:
            continue
        bb = [o.matrix_world @ Vector(q) for q in o.bound_box]
        x0, x1 = min(q.x for q in bb), max(q.x for q in bb)
        y0, y1 = min(q.y for q in bb), max(q.y for q in bb)
        if not any(math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) < 4 * d for (x, y), d in cibles.values()):
            a_cacher.add(o.name)
    # masquer d'un seul coup : un hide_render objet par objet resynchronise toute la scène à chaque fois (plus de 15 min le 31.12)
    objets = bpy.data.objects
    etat = [False] * len(objets)
    objets.foreach_get("hide_render", etat)
    noms = [o.name for o in objets]
    etat = [e or n in a_cacher for e, n in zip(etat, noms)]
    objets.foreach_set("hide_render", etat)
    if a_cacher:
        objets[next(iter(a_cacher))].hide_render = True  # une seule mise à jour pour tous
    bpy.context.view_layer.update()
    verif = [False] * len(objets)  # jamais objets[nom] en boucle : la recherche par nom relit toute la liste
    objets.foreach_get("hide_render", verif)
    caches = sum(1 for v, n in zip(verif, noms) if v and n in a_cacher)
    print("RAPPORT objets dans le fichier", len(objets), "à masquer", len(a_cacher), "masqués", caches, flush=True)
    print("RAPPORT allègement : collections exclues", json.dumps(exclues, ensure_ascii=False),
          "; objets hors champ masqués", caches, flush=True)


def vider():
    """Essai seulement, après alleger() : supprime de la mémoire tout ce qui n'est pas rendu (le garde a coupé à 17,4 Go le 31.12).
    Après cet appel, enregistrer() est interdit : la scène n'est plus complète."""
    vus = set(bpy.context.view_layer.objects.keys())
    ote = {o for o in bpy.data.objects if o.name not in vus or o.hide_render}
    # garder ce qui sert encore : modèles des collections instanciées, objets lus par des nœuds, parents
    utiles = set()
    for o in bpy.data.objects:
        if o not in ote:
            if o.instance_collection:
                utiles.update(o.instance_collection.all_objects)
            while o.parent:
                o = o.parent
                utiles.add(o)
    for o, usagers in bpy.data.user_map(subset=ote).items():
        if any(isinstance(u, bpy.types.NodeTree) or (isinstance(u, bpy.types.Object) and u not in ote) for u in usagers):
            utiles.add(o)
    ote = list(ote - utiles)
    n = len(ote)
    bpy.data.batch_remove(ote)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.context.scene["ESSAI_VIDE"] = True
    gc.collect()
    print("RAPPORT mémoire vidée : objets retirés", n, "restants", len(bpy.data.objects), flush=True)


def vues(donnees, dossier, hauteurs):
    """3 images de contrôle obliques : plus grand champ, plus grand cimetière, groupe de piscines."""
    from mathutils import Vector

    from commun import credit

    sc = bpy.context.scene
    cibles = cibles_de(donnees)
    alleger(cibles)
    gc.collect()
    credit(sc)
    cam = bpy.data.cameras.new("V_villages")
    cam.lens, cam.clip_end = 35, 20000
    oc = bpy.data.objects.new("V_villages", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 6
    sc.cycles.use_denoising = False
    sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
    sc.render.use_simplify = True
    sc.cycles.texture_limit_render = "1024"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 800, 536, 100
    sc.render.image_settings.file_format = "JPEG"
    for nom, ((x, y), d) in cibles.items():
        z = hauteurs.get(nom) or 500.0
        oc.location = (x, y - d, z + d * 0.9)
        oc.rotation_euler = (Vector((x, y, z)) - oc.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{dossier}/{nom}.jpg"
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", sc.render.filepath, flush=True)


def principal():
    if bpy is None:
        bilan(*lire())
        return
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not (args[:1] == ["enregistrer"] or (args[:1] == ["essai"] and len(args) == 2 and Path(args[1]).is_absolute())):
        raise SystemExit("usage : details_villages.py essai <dossier absolu> | enregistrer")
    donnees, ecartes = lire()
    bilan(donnees, ecartes)
    hauteurs = construire(donnees)
    if args[0] == "enregistrer":
        from commun import enregistrer
        enregistrer()
        print("RAPPORT enregistré", flush=True)
    else:
        Path(args[1]).mkdir(parents=True, exist_ok=True)
        vues(donnees, args[1], hauteurs)
        print("RAPPORT essai terminé, rien enregistré", flush=True)


if __name__ == "__main__":
    principal()
