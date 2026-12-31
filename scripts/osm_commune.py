"""Collection 29_OSM_COMMUNE : eau, voie ferrée, ponts, aéroport, vignes, terrains de sport, forêts, arbres,
tours et clochers, d'après OpenStreetMap (03_GEODATA/OSM_commune, ODbL, © OpenStreetMap contributors).
Formes simples et positions OSM (±5 à 20 m). Relançable : la collection est vidée puis refaite. Enregistre à la fin.
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

OSM = ICI.parent / "03_GEODATA" / "OSM_commune"
NOM = "29_OSM_COMMUNE"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)

rng = random.Random(1218)
sol = sol_bvh()
RAPPORT = {}


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


def charger(nom):
    return json.loads((OSM / f"{nom}.json").read_text())["elements"]


def pts(geom):
    return [local(g["lat"], g["lon"]) for g in geom]


def dans_terrain(x, y):
    return -4980 < x < 5480 and -6480 < y < 2990


def dans_secteur(x, y):
    return -1000 < x < 1000 and -1000 < y < 1000


def anneaux(el):
    """Liste d'anneaux (extérieur d'abord) d'un chemin fermé ou d'une relation multipolygone."""
    if el["type"] == "way":
        p = pts(el["geometry"])
        return [p] if len(p) >= 4 and math.dist(p[0], p[-1]) < 0.5 and all(dans_terrain(*q) for q in p) else []
    ext, int_ = [], []
    for m in el.get("members", []):
        if m["type"] == "way" and "geometry" in m:
            (int_ if m.get("role") == "inner" else ext).append(pts(m["geometry"]))

    def recoller(morceaux):
        morceaux, fait = [list(m) for m in morceaux if len(m) > 1], []
        while morceaux:
            r = morceaux.pop()
            changed = True
            while changed and math.dist(r[0], r[-1]) > 0.5:
                changed = False
                for m in morceaux:
                    if math.dist(r[-1], m[0]) < 0.5:
                        r += m[1:]
                    elif math.dist(r[-1], m[-1]) < 0.5:
                        r += m[::-1][1:]
                    elif math.dist(r[0], m[-1]) < 0.5:
                        r = m[:-1] + r
                    elif math.dist(r[0], m[0]) < 0.5:
                        r = m[::-1][:-1] + r
                    else:
                        continue
                    morceaux.remove(m)
                    changed = True
                    break
            if len(r) >= 4 and math.dist(r[0], r[-1]) < 0.5 and all(dans_terrain(*q) for q in r):
                fait.append(r)
        return fait
    return recoller(ext) + recoller(int_)


def triangles(ann):
    """Triangulation d'un polygone avec trous : (points 2D, triangles)."""
    liste = [[Vector((x, y, 0)) for x, y in a[:-1]] for a in ann]
    flat = [p for a in liste for p in a]
    try:
        tris = tessellate_polygon(liste)
    except Exception:
        return [], []
    return [(p.x, p.y) for p in flat], tris


def aire(a):
    return abs(sum(a[i][0] * a[i + 1][1] - a[i + 1][0] * a[i][1] for i in range(len(a) - 1))) / 2


def rassembler(lots):
    V, F = [], []
    for v, f in lots:
        b = len(V)
        V += v
        F += [[b + i for i in t] for t in f]
    return V, F


def sur_sol(v, dz):
    out, dernier = [], None
    for x, y, *_ in v:
        z = sol(x, y)
        if z is None:
            z = dernier if dernier is not None else 0.0
        dernier = z
        out.append((x, y, z + dz))
    return out


def lisser(zs, n=2):
    a = np.array(zs, float)
    for _ in range(3):
        a = np.convolve(np.pad(a, n, mode="edge"), np.ones(2 * n + 1) / (2 * n + 1), mode="valid")
    return a


def reechantillonner(p, pas=15.0):
    out = [p[0]]
    for a, b in zip(p, p[1:]):
        d = math.dist(a, b)
        k = max(1, int(d // pas))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
    return out


def ruban(p, larg, dz=0.2, zs=None, epaisseur=0.0):
    """Bande de largeur larg le long d'une ligne ; zs imposés (pont) ou posée au sol (lissée)."""
    p = [q for q in p if dans_terrain(*q)]
    p = reechantillonner(p) if len(p) >= 2 else p
    if len(p) < 2:
        return [], []
    if zs is None:
        zs = lisser([z for *_, z in sur_sol([(x, y) for x, y in p], 0)]) + dz
    V, F = [], []
    n = len(p)
    for i, (x, y) in enumerate(p):
        a, b = p[max(0, i - 1)], p[min(n - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1], 0))
        if d.length < 1e-6:
            d = Vector((1, 0, 0))
        d.normalize()
        nx, ny = -d.y * larg / 2, d.x * larg / 2
        V += [(x + nx, y + ny, zs[i]), (x - nx, y - ny, zs[i])]
        if epaisseur:
            V += [(x + nx, y + ny, zs[i] - epaisseur), (x - nx, y - ny, zs[i] - epaisseur)]
    k = 4 if epaisseur else 2
    for i in range(n - 1):
        a = i * k
        b = a + k
        F.append([a, a + 1, b + 1, b])
        if epaisseur:
            F += [[a + 2, b + 2, b + 3, a + 3], [a, b, b + 2, a + 2], [a + 1, a + 3, b + 3, b + 1]]
    return V, F


def objet(nom, lots, mat, ombre=True):
    V, F = rassembler(lots)
    if not F:
        RAPPORT[nom] = 0
        return None
    RAPPORT[nom] = len(F)
    return maillage(col, nom, V, F, [mat], ombre=ombre)


# ------------------------------------------------------------------ matériaux
M = {
    "eau": None, "ballast": couleur("OSM ballast", (0.16, 0.15, 0.14), 0.95), "pont": couleur("OSM pont béton", (0.42, 0.41, 0.39), 0.9),
    "asphalte": couleur("OSM asphalte", (0.07, 0.07, 0.075), 0.85), "gazon": couleur("OSM gazon sport v2", (0.09, 0.22, 0.06), 0.9, variation=0.3, echelle=1.5),
    "vigne": couleur("OSM vigne v2", (0.20, 0.21, 0.075), 0.95, variation=0.5, echelle=1.2),
    "conifere": couleur("OSM conifère", (0.035, 0.11, 0.05), 0.95, variation=0.3, echelle=0.2),
    "feuillu": couleur("OSM feuillu", (0.12, 0.24, 0.05), 0.95, variation=0.3, echelle=0.2),
    "tour": couleur("OSM tour", (0.5, 0.5, 0.48), 0.8), "clocher": couleur("OSM clocher", (0.19, 0.22, 0.24), 0.8),
}
m = bpy.data.materials.get("OSM eau")
if m is None:
    m = bpy.data.materials.new("OSM eau")
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.03, 0.14, 0.17, 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Specular IOR Level"].default_value = 0.8
M["eau"] = m

# ------------------------------------------------------------------ eau
surf, lignes = [], []
for el in charger("eau"):
    t = el.get("tags", {})
    if t.get("tunnel"):
        continue
    if el["type"] == "way" and t.get("waterway") in ("canal", "river", "stream", "drain") and not t.get("natural"):
        larg = {"river": 30, "canal": 8, "stream": 2.6, "drain": 1.6}[t["waterway"]]
        try:
            larg = float(t["width"]) if "width" in t else larg
        except ValueError:
            pass
        lignes.append(ruban(pts(el["geometry"]), max(larg, 1.5), 0.12))
        continue
    ann = anneaux(el)
    if not ann:
        continue
    p2, tris = triangles(ann)
    if not tris:
        continue
    v3 = sur_sol([(x, y) for x, y in p2], 0.15)
    if aire(ann[0]) < 2.5e5:  # petit plan d'eau : surface plane au point le plus bas du bord
        zmin = min(z for *_, z in v3)
        v3 = [(x, y, zmin + 0.1) for x, y, _ in v3]
    surf.append((v3, [list(t) for t in tris]))
objet("OSM_eau_surfaces", surf, M["eau"], False)
objet("OSM_eau_lignes", lignes, M["eau"], False)

# ------------------------------------------------------------------ voie ferrée
rails, quais, gares = [], [], []
for el in charger("rail"):
    t = el.get("tags", {})
    if el["type"] != "way" or t.get("tunnel"):
        continue
    p = [q for q in pts(el["geometry"]) if dans_terrain(*q)]
    if len(p) < 2:
        continue
    if t.get("railway") == "platform":
        quais.append(ruban(p, 4.0, 0.35))
    elif t.get("railway") in ("rail", "light_rail", "narrow_gauge", "siding", "funicular"):
        if t.get("bridge"):
            z0, z1 = sol(*p[0]), sol(*p[-1])
            if z0 is not None and z1 is not None:
                zs = np.linspace(z0, z1, len(reechantillonner(p))) + 0.5
                rails.append(ruban(p, 3.4, 0, zs=zs, epaisseur=1.0))
                continue
        rails.append(ruban(p, 3.2, 0.3))
objet("OSM_voie_ferree", rails + quais, M["ballast"])

# ------------------------------------------------------------------ ponts
LARG = {"motorway": 22, "motorway_link": 9, "trunk": 14, "primary": 12, "secondary": 9, "tertiary": 8, "residential": 6,
        "pedestrian": 4, "footway": 2.6, "cycleway": 3, "track": 4}
ponts, piles = [], []
for el in charger("ponts_tunnels"):
    t = el.get("tags", {})
    if el["type"] != "way" or t.get("tunnel") or not t.get("bridge"):
        continue
    p = [q for q in pts(el["geometry"]) if dans_terrain(*q)]
    if len(p) < 2 or math.dist(p[0], p[-1]) < 8:
        continue
    z0, z1 = sol(*p[0]), sol(*p[-1])
    if z0 is None or z1 is None:
        continue
    pp = reechantillonner(p, 12)
    zs = np.linspace(z0, z1, len(pp)) + 0.25
    larg = LARG.get(t.get("highway", ""), 6)
    ponts.append(ruban(pp, larg, 0, zs=zs, epaisseur=0.9))
    for i in range(2, len(pp) - 2, 3):
        zg = sol(*pp[i])
        if zg is not None and zs[i] - zg > 3.0:
            x, y = pp[i]
            r = max(0.7, larg * 0.07)
            v = [(x + a * r, y + b * r, c) for c in (zg, zs[i] - 0.9) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            piles.append((v, [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]))
objet("OSM_ponts", ponts, M["pont"])
objet("OSM_piles_ponts", piles, M["pont"])

# ------------------------------------------------------------------ sol : aéroport, sport, vignes, forêts, vergers
piste, patchs_sport, patchs_asph, patchs_vigne = [], [], [], []
foret, verger = [], []
for el in charger("sol"):
    t = el.get("tags", {})
    if t.get("aeroway") in ("runway", "taxiway", "taxilane") and el["type"] == "way":
        larg = {"runway": 45, "taxiway": 18, "taxilane": 12}[t["aeroway"]]
        piste.append(ruban(pts(el["geometry"]), larg, 0.25))
        continue
    ann = anneaux(el)
    if not ann:
        continue
    cl = t.get("landuse"), t.get("natural"), t.get("leisure"), t.get("aeroway")
    if t.get("aeroway") == "apron":
        patchs_asph.append(ann)
    elif t.get("leisure") in ("pitch", "stadium", "sports_centre", "golf_course") and aire(ann[0]) < 6e5:
        patchs_sport.append(ann)
    elif t.get("landuse") == "vineyard":
        patchs_vigne.append(ann)
    elif t.get("landuse") == "forest" or t.get("natural") in ("wood",):
        foret.append(ann)
    elif t.get("landuse") == "orchard":
        verger.append(ann)
objet("OSM_pistes_aeroport", piste, M["asphalte"])


def patch(nom, liste, mat, dz, pas=30.0):
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    n = 0
    for ann in liste:
        p2, tris = triangles(ann)
        if not tris:
            continue
        vs = [bm.verts.new((x, y, 0)) for x, y in p2]
        for t in tris:
            try:
                bm.faces.new([vs[i] for i in t])
                n += 1
            except ValueError:
                pass
    if not bm.faces:
        bm.free()
        RAPPORT[nom] = 0
        return
    for _ in range(7):
        longues = [e for e in bm.edges if e.calc_length() > pas]
        if not longues or len(bm.edges) > 250000:
            break
        bmesh.ops.subdivide_edges(bm, edges=longues, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        z = sol(v.co.x, v.co.y)
        v.co.z = (z if z is not None else 0.0) + dz
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(nom, me)
    ob.visible_shadow = False
    col.objects.link(ob)
    RAPPORT[nom] = n


patch("OSM_terrains_sport", patchs_sport, M["gazon"], 0.25, 20)
patch("OSM_aire_aeroport", patchs_asph, M["asphalte"], 0.2, 40)
patch("OSM_vignes", patchs_vigne, M["vigne"], 0.6, 22)


def semer(ann_liste, espacement_min, maxi, hors_secteur=True):
    """Points aléatoires dans des polygones, pondérés par la surface."""
    tri_liste, tot = [], 0.0
    for ann in ann_liste:
        p2, tris = triangles(ann)
        for t in tris:
            a, b, c = (p2[i] for i in t)
            s = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
            if s > 0.5:
                tri_liste.append((a, b, c, s))
                tot += s
    if not tri_liste:
        return [], 0.0
    esp = max(espacement_min, math.sqrt(tot / maxi))
    sortie = []
    for a, b, c, s in tri_liste:
        k = s / (esp * esp)
        n = int(k) + (1 if rng.random() < k - int(k) else 0)
        for _ in range(n):
            u, v = rng.random(), rng.random()
            if u + v > 1:
                u, v = 1 - u, 1 - v
            x = a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0])
            y = a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])
            if hors_secteur and dans_secteur(x, y):
                continue
            sortie.append((x, y))
    return sortie, esp


def arbres(nom, points, haut, rayon, mat_c, mat_f, part_conifere):
    """Un objet fusionné : conifères (cône à 5 pans) et feuillus (crâne à 6 sommets)."""
    C, Fc, D, Fd = [], [], [], []
    for x, y in points:
        z = sol(x, y)
        if z is None:
            continue
        h = haut * (0.7 + 0.6 * rng.random())
        r = rayon * (0.7 + 0.6 * rng.random())
        if rng.random() < (part_conifere if z < 1100 else 0.95):
            b = len(C)
            C += [(x, y, z + h)] + [(x + r * math.cos(a * 1.2566), y + r * math.sin(a * 1.2566), z + 0.3) for a in range(5)]
            Fc += [[b, b + 1 + i, b + 1 + (i + 1) % 5] for i in range(5)]
        else:
            b = len(D)
            zc, hr = z + h * 0.55, h * 0.45
            D += [(x, y, z + h), (x, y, z + h * 0.2), (x + r, y, zc), (x, y + r, zc), (x - r, y, zc), (x, y - r, zc)]
            Fd += [[b, b + 2 + i, b + 2 + (i + 1) % 4] for i in range(4)] + [[b + 1, b + 2 + (i + 1) % 4, b + 2 + i] for i in range(4)]
    for suffixe, V, F, mat in (("_conifères", C, Fc, mat_c), ("_feuillus", D, Fd, mat_f)):
        if F:
            maillage(col, nom + suffixe, V, F, [mat], ombre=False)
        RAPPORT[nom + suffixe] = len(F)


pf, esp = semer(foret, 11.0, 420000)
RAPPORT["foret_espacement_m"] = round(esp, 1)
arbres("OSM_foret", pf, 16.0, 5.5, M["conifere"], M["feuillu"], 0.45)
pv, _ = semer(verger, 7.0, 12000)
arbres("OSM_vergers", pv, 4.0, 1.8, M["feuillu"], M["feuillu"], 0.0)

# ------------------------------------------------------------------ arbres isolés, tours, cheminées
ar, tours = [], []
for el in charger("arbres_points"):
    t = el.get("tags", {})
    x, y = local(el["lat"], el["lon"])
    if not dans_terrain(x, y):
        continue
    if t.get("natural") == "tree" and not dans_secteur(x, y):
        ar.append((x, y))
    elif t.get("man_made"):
        z = sol(x, y)
        if z is not None:
            try:
                h = float(str(t.get("height", "")).replace("m", "")) if t.get("height") else {"chimney": 40, "tower": 25, "water_tower": 22, "mast": 30}.get(t["man_made"], 12)
            except ValueError:
                h = 15
            r = 1.2 if t["man_made"] in ("chimney", "mast") else 2.5
            v = [(x + r * math.cos(a * 0.7854), y + r * math.sin(a * 0.7854), zz) for zz in (z - 1, z + h) for a in range(8)]
            f = [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)] + [[8, 9, 10, 11, 12, 13, 14, 15]]
            tours.append((v, f))
arbres("OSM_arbres_isoles", ar, 7.0, 3.0, M["feuillu"], M["feuillu"], 0.0)
objet("OSM_tours_cheminees", tours, M["tour"])

# ------------------------------------------------------------------ clochers sur les églises (hors vieille ville déjà détaillée)
bat = {o.name: o for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects}
boites = []
for o in bat.values():
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    boites.append((o, min(p.x for p in bb), min(p.y for p in bb), max(p.x for p in bb), max(p.y for p in bb)))
clochers, noms_cl = [], []
for el in charger("batiments_publics"):
    t = el.get("tags", {})
    if el["type"] != "way" or not (t.get("building") in ("church", "chapel", "cathedral") or t.get("amenity") == "place_of_worship"):
        continue
    p = pts(el["geometry"])
    cx, cy = sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)
    if -350 < cx < 350 and 100 < cy < 500:
        continue
    cand = [(o, x0, y0, x1, y1) for o, x0, y0, x1, y1 in boites if x0 <= cx <= x1 and y0 <= cy <= y1]
    if not cand:
        continue
    o = min(cand, key=lambda c: (c[3] - c[1]) * (c[4] - c[2]))[0]
    me = o.data
    bvh = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [list(q.vertices) for q in me.polygons])
    hit = bvh.ray_cast(Vector((cx, cy, 3000)), Vector((0, 0, -1)))[0]
    if hit is None:
        continue
    r, h = 2.4, 9.0 if t.get("building") != "chapel" else 5.0
    base = hit.z
    v = [(cx + r * math.cos(a * 1.5708 + 0.785), cy + r * math.sin(a * 1.5708 + 0.785), base) for a in range(4)] + [(cx, cy, base + h)]
    clochers.append((v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]))
objet("OSM_clochers", clochers, M["clocher"])

RAPPORT["total_objets"] = len(col.objects)
print("RAPPORT osm", json.dumps(RAPPORT, ensure_ascii=False))
enregistrer()
print("RAPPORT enregistré")
