"""Plantes Poly Haven (CC0, 05_BLENDER/assets_vegetation) au centre de Sion :
- les arbres feuillus les plus proches du centre prennent un modèle détaillé (boîtes dans la vue 3D, complets au rendu) ;
- les arbustes proches prennent le buisson détaillé ;
- touffes d'herbe et petites plantes dans les parcs et jardins OSM (collection 46_PLANTES).
Ce sont des essences génériques, pas les arbres réels de Sion. Relançable, enregistre. À relancer après nature_mobilier.py."""
import json, math, random, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer, sol_bvh

SRC = ICI.parent / "05_BLENDER/assets_vegetation/polyhaven"
NOM = "46_PLANTES"
rnd = random.Random(11)

def charger(plante, noms):
    """maillages posés à z = 0, centrés, textures incluses dans le .blend."""
    vus = {n: bpy.data.meshes.get("PH_" + n) for n in noms}
    manque = [n for n in noms if vus[n] is None]
    if manque:
        with bpy.data.libraries.load(str(SRC / plante / (plante + "_1k.blend")), link=False) as (src, dst):
            absents = [n for n in manque if n not in src.objects]
            assert not absents, absents
            dst.objects = list(manque)
        for n, o in zip(manque, dst.objects):
            me = o.data
            me.transform(o.matrix_basis.to_3x3().to_4x4())
            xs, ys, zs = zip(*(v.co for v in me.vertices))
            me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
            me.name = "PH_" + n
            vus[n] = me
            bpy.data.objects.remove(o)
    return [vus[n] for n in noms]

def hauteur(me):
    zs = [v.co.z for v in me.vertices]
    return max(zs) - min(zs)

arbres = charger("tree_small_02", ["tree_small_02_LOD1"]) + charger("island_tree_02", ["island_tree_02_LOD1"])
buissons = charger("shrub_02", ["shrub_02_%s_LOD1" % k for k in "abcd"])
petites = charger("shrub_04", ["shrub_04_%s_LOD2" % k for k in "abcd"])
herbes = charger("grass_medium_01", ["grass_medium_01_%s_LOD2" % k for k in ("small_a", "mid_b", "tall_a", "tall_b", "large_a")])
haut = {me.name: hauteur(me) for me in arbres + buissons}

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))
centre = local(46.2327, 7.3595)

# 1. arbres et arbustes existants
base = bpy.data.collections["19_NATURE_MOBILIER"]
feu, arb = [], []
for o in base.objects:
    if o.type != "MESH" or not o.name.startswith("arbre"): continue
    origine = o.get("mesh_origine", o.data.name)
    d = (o.matrix_world.translation.xy - centre).length
    if origine.startswith("Arbre_feuillu"): feu.append((d, o.name, o, origine))
    elif origine.startswith("Arbuste") and d < 600: arb.append((d, o.name, o, origine))
feu.sort();
for liste, modeles in ((feu[:220], arbres), (arb, buissons)):
    for _d, _n, o, origine in liste:
        if "mesh_origine" not in o:
            o["mesh_origine"] = origine
            o["echelle_origine"] = o.scale[0]
        ref = bpy.data.meshes[origine]
        me = rnd.choice(modeles)
        o.data = me
        k = hauteur(ref) * o["echelle_origine"] / haut[me.name]
        o.scale = (k, k, k) if modeles is arbres else (k * 0.95, k * 0.95, k * 0.75)
        if modeles is arbres: o.display_type = "BOUNDS"

# 2. herbe et petites plantes dans les parcs et jardins
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
# buissons fournis : deux pieds de plus, tournés, autour de chaque buisson
nb_b = 0
for _d, _n, o, _origine in arb:
    for _ in range(2):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.45, 0.9)
        c = bpy.data.objects.new("plante_buisson", rnd.choice(buissons))
        k = o.scale[0] * rnd.uniform(0.6, 0.85) * haut[o.data.name] / haut[c.data.name]
        c.location = o.matrix_world.translation + Vector((r * math.cos(a), r * math.sin(a), -0.05))
        c.rotation_euler.z = rnd.uniform(0, 6.28); c.scale = (k, k, k)
        col.objects.link(c); nb_b += 1
sol = sol_bvh()
def arbre_bvh(noms):
    v, f = [], []
    for c in noms:
        for o in bpy.data.collections[c].all_objects:
            if o.type != "MESH": continue
            n0 = len(v); m = o.matrix_world
            v.extend(m @ p.co for p in o.data.vertices); f.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
    return BVHTree.FromPolygons(v, f)
dur = arbre_bvh(("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS", "35_PAVAGE", "36_ROUTES_FUSION"))

def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: d = not d
    return d

zones = []
for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/sol.json").read_text())["elements"]:
    t = e.get("tags", {})
    if e["type"] != "way" or "geometry" not in e or not (t.get("leisure") in ("park", "garden") or t.get("landuse") == "grass"):
        continue
    r = [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
    if len(r) < 3 or (sum(r, Vector((0, 0))) / len(r) - centre).length > 600: continue
    aire = abs(sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1]))) / 2
    zones.append((r, aire))
total = sum(a for _, a in zones)
densite = min(1.0, 45000 / max(total, 1))  # au plus 45 000 touffes
nb = 0
for r, aire in zones:
    xs, ys = [p.x for p in r], [p.y for p in r]
    reste, essais = int(aire * densite), 0
    while reste > 0 and essais < aire * densite * 5:
        essais += 1
        p = Vector((rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))))
        if not dedans(p, r): continue
        reste -= 1
        z = sol(p.x, p.y)
        if z is None or dur.ray_cast(Vector((p.x, p.y, z + 40)), Vector((0, 0, -1)), 41)[0] is not None: continue
        fleur = rnd.random() < 0.06
        o = bpy.data.objects.new("plante", rnd.choice(petites if fleur else herbes))
        k = rnd.uniform(0.8, 1.5) * (1.6 if fleur else 1.2)
        o.matrix_world = Matrix.LocRotScale(Vector((p.x, p.y, z - 0.02)), Matrix.Rotation(rnd.uniform(0, 6.28), 3, "Z"), (k * 2.3, k * 2.3, k * 1.1))  # touffes élargies, pas plus hautes
        col.objects.link(o); nb += 1
for i in bpy.data.images:  # seules les textures des plantes sont incluses dans le fichier
    if i.name.startswith(("shrub_0", "tree_small", "island_tree", "grass_medium")) and not i.packed_file: i.pack()
print("RAPPORT arbres détaillés", min(220, len(feu)), "buissons", len(arb), "touffes", nb, "pieds ajoutés", nb_b, "zones", len(zones), "surface", round(total))
enregistrer()
print("RAPPORT enregistré")
