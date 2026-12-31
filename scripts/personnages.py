"""Collection 45_PERSONNAGES : passants FICTIFS (formes originales, aucune personne réelle) sur les rues piétonnes et trottoirs
du centre. 8 maillages partagés, instances liées. Tirage fixe (graine 7). Relançable, enregistre."""
import json, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, sol_bvh

NOM = "45_PERSONNAGES"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
for me in [m for m in bpy.data.meshes if m.name.startswith("PASSANT_") and not m.users]:
    bpy.data.meshes.remove(me)
sol = sol_bvh()
rnd = random.Random(7)

def arbre(noms):
    v, f = [], []
    for c in noms:
        for o in bpy.data.collections[c].all_objects:
            if o.type != "MESH": continue
            n0 = len(v); m = o.matrix_world
            v.extend(m @ p.co for p in o.data.vertices); f.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
    return BVHTree.FromPolygons(v, f)
rues = arbre(("35_PAVAGE", "36_ROUTES_FUSION"))
bat = arbre(("03_BATIMENTS_OFFICIELS_3D",))

def teinte(nom, c): return couleur(nom, c, 0.85, 0.02)
PEAU = [teinte("PASSANT peau %d" % i, c) for i, c in enumerate(((0.55, 0.32, 0.22), (0.35, 0.18, 0.10), (0.68, 0.45, 0.32)))]
HAUT = [teinte("PASSANT haut %d" % i, c) for i, c in enumerate(((0.5, 0.05, 0.04), (0.04, 0.12, 0.35), (0.6, 0.55, 0.45), (0.05, 0.2, 0.1), (0.7, 0.45, 0.05), (0.03, 0.03, 0.04), (0.65, 0.65, 0.68), (0.3, 0.1, 0.3)))]
BAS = [teinte("PASSANT bas %d" % i, c) for i, c in enumerate(((0.03, 0.05, 0.12), (0.06, 0.05, 0.04), (0.18, 0.16, 0.13)))]

def modele(k):
    V, F, I = [], [], []
    def tronc(cx, z0, z1, r0, r1, m, n=8, ey=0.7, dx1=0.0, dy1=0.0):
        b = len(V)
        for z, r, ox, oy in ((z0, r0, 0, 0), (z1, r1, dx1, dy1)):
            V.extend((cx + ox + r * math.cos(2 * math.pi * i / n), oy + r * ey * math.sin(2 * math.pi * i / n), z) for i in range(n))
        for i in range(n):
            j = (i + 1) % n
            F.append([b + i, b + j, b + n + j, b + n + i]); I.append(m)
        F.append([b + i for i in range(n)][::-1]); I.append(m); F.append([b + n + i for i in range(n)]); I.append(m)
    pas = 0.14 if k % 2 else 0.04
    for s in (-1, 1):
        tronc(s * 0.11, 0.0, 0.85, 0.07, 0.10, 2, ey=1.0, dy1=-s * pas)      # jambes
        tronc(s * 0.27, 0.80, 1.42, 0.04, 0.065, 1, ey=1.0, dx1=-s * 0.05)   # bras
    tronc(0, 0.82, 1.45, 0.17, 0.22, 1)                                       # buste
    tronc(0, 1.45, 1.52, 0.055, 0.055, 0, ey=1.0)
    tronc(0, 1.52, 1.63, 0.07, 0.11, 0, ey=1.0)
    tronc(0, 1.63, 1.75, 0.11, 0.06, 0, ey=1.0)
    me = bpy.data.meshes.new("PASSANT_%d" % k); me.from_pydata(V, [], F); me.update()
    for mat in (PEAU[k % 3], HAUT[k], BAS[k % 3]): me.materials.append(mat)
    me.polygons.foreach_set("material_index", I)
    return me
modeles = [modele(k) for k in range(8)]

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))

centre = local(46.2327, 7.3595)
segs = []
for e in json.loads((ICI.parent / "03_GEODATA/Routes_fusion/osm_highway.json").read_text())["elements"]:
    t = e.get("tags", {}); g = e.get("geometry")
    if not g or t.get("highway") not in ("pedestrian", "footway") or t.get("tunnel") or t.get("bridge"): continue
    p = [local(x["lat"], x["lon"]) for x in g]
    for a, b in zip(p, p[1:]):
        if (a - centre).length < 550:
            segs.append((a, b, (b - a).length * (4 if t["highway"] == "pedestrian" else 1)))
pose = []
essais = 0
poids = [s[2] for s in segs]
while len(pose) < 350 and essais < 4000 and segs:
    essais += 1
    a, b, _ = rnd.choices(segs, weights=poids)[0]
    u = (b - a).normalized()
    p = a.lerp(b, rnd.random()) + Vector((-u.y, u.x)) * rnd.uniform(-1.6, 1.6)
    if any((p - q).length < 1.2 for q in pose): continue
    z = sol(p.x, p.y)
    if z is None or bat.ray_cast(Vector((p.x, p.y, z + 0.3)), Vector((0, 0, 1)), 60)[0] is not None: continue
    h = rues.ray_cast(Vector((p.x, p.y, z + 2)), Vector((0, 0, -1)), 4)[0]
    o = bpy.data.objects.new("Passant", rnd.choice(modeles))
    o.location = (p.x, p.y, h.z if h is not None else z)
    o.rotation_euler.z = math.atan2(u.y, u.x) + rnd.choice((-1, 1)) * math.pi / 2 + rnd.uniform(-0.3, 0.3)
    k = rnd.uniform(0.9, 1.06) * (0.65 if rnd.random() < 0.08 else 1.0)
    o.scale = (k, k, k)
    col.objects.link(o); pose.append(p)
print("RAPPORT passants", len(pose))
enregistrer()
print("RAPPORT enregistré")
