"""Planchers des bâtiments officiels restés ouverts, d'après les empreintes OpenStreetMap (03_GEODATA/OSM_commune/batiments_tous.json,
ODbL, © OpenStreetMap contributors). Pour chaque empreinte : on cherche les sommets de murs des objets sans plancher le long de son contour
(à moins de 3 m) ; si au moins 50 % du contour est couvert, l'empreinte devient un plancher (triangulé, tourné vers le bas) ajouté à
l'objet le plus touché, à l'altitude des bas de murs trouvés. Garde-fou et réversibilité comme planchers.py.
Usage : planchers_osm.py <test|tout> <dossier rendus>   (test : rien d'enregistré)"""
import json, math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, kdtree
from mathutils.geometry import tessellate_polygon
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import credit, enregistrer, sol_bvh
mode = sys.argv[-2]; sortie = Path(sys.argv[-1]); sortie.mkdir(parents=True, exist_ok=True)
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
if mode == "tout" and any("plancher_osm" in o.keys() for o in col.objects):
    sys.exit("REFUS : des planchers OSM existent déjà ; un second passage les doublerait.")
cibles = [o for o in col.objects if o.type == "MESH" and "plancher_nv" not in o.keys() and len(o.data.polygons)]
print("RAPPORT cibles", len(cibles))

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000

# tous les sommets des objets cibles (les toits dominent : les murs sont rares dans ces morceaux)
pts = []
for k, o in enumerate(cibles):
    for v in o.data.vertices: pts.append((v.co.x, v.co.y, v.co.z, k))
kd = kdtree.KDTree(len(pts))
for i, (x, y, z, k) in enumerate(pts): kd.insert(Vector((x, y, 0)), i)
kd.balance(); print("RAPPORT sommets", len(pts))

def boite_brute(o):
    cs = [v.co for v in o.data.vertices]
    return (Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))), Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))))
def depasse(o):
    mn0, mx0 = boite_brute(o)
    b = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box
    mn1 = Vector((min(c[0] for c in b), min(c[1] for c in b), min(c[2] for c in b)))
    mx1 = Vector((max(c[0] for c in b), max(c[1] for c in b), max(c[2] for c in b)))
    return max(*(mn0 - mn1), *(mx1 - mx0)) > 1.5

def dans_poly(x, y, ring):
    dedans = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: dedans = not dedans
    return dedans

elements = json.loads((ICI.parent / "03_GEODATA" / "OSM_commune" / "batiments_tous.json").read_text())["elements"]
RAYON, COUV, PAS = 4.0, 0.6, 3.0
sol = sol_bvh()
choix = {}   # k -> liste de polygones 3D
st = dict(empreintes=0, relations_ignorees=0, petites=0, couvertes=0, assignees=0)
for e in elements:
    if e["type"] != "way" or "geometry" not in e: st["relations_ignorees"] += 1; continue
    ring = [local(g["lat"], g["lon"]) for g in e["geometry"]]
    if len(ring) < 4 or ring[0] != ring[-1]: continue
    ring = ring[:-1]; st["empreintes"] += 1
    aire = abs(sum(ring[i][0] * ring[(i + 1) % len(ring)][1] - ring[(i + 1) % len(ring)][0] * ring[i][1] for i in range(len(ring)))) / 2
    if aire < 8: st["petites"] += 1; continue
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    ech = []
    gx = min(xs) + PAS / 2
    while gx < max(xs):
        gy = min(ys) + PAS / 2
        while gy < max(ys):
            if dans_poly(gx, gy, ring): ech.append((gx, gy))
            gy += PAS
        gx += PAS
    if not ech: ech = [(sum(xs) / len(xs), sum(ys) / len(ys))]
    if len(ech) > 400: ech = ech[::len(ech) // 400 + 1]
    hits = 0; votes = {}
    for (x, y) in ech:
        pr = kd.find_range(Vector((x, y, 0)), RAYON)
        if pr:
            hits += 1
            for k2 in {pts[i][3] for co, i, d in pr}: votes[k2] = votes.get(k2, 0) + 1
    if hits / len(ech) < COUV or not votes: continue
    st["couvertes"] += 1
    k = max(votes, key=votes.get)
    poly = []
    for (x, y) in ring:
        z = sol(x, y)
        poly.append([x, y, z])
    zs = [p[2] for p in poly if p[2] is not None]
    if not zs: continue
    zm = sum(zs) / len(zs)
    for p in poly:
        if p[2] is None: p[2] = zm
    choix.setdefault(k, []).append([Vector(p) for p in poly]); st["assignees"] += 1
print("RAPPORT empreintes", st)

res = dict(objets=0, faces=0, simple=0, retires=0)
cible_obj = None
for k, polys in choix.items():
    o = cibles[k]; me = o.data
    o["plancher_nv"] = len(me.vertices); o["plancher_nf"] = len(me.polygons); o["plancher_osm"] = 1
    bm = bmesh.new(); bm.from_mesh(me); nf = 0
    for poly in polys:
        tri = tessellate_polygon([[Vector((p.x, p.y, 0)) for p in poly]])
        for t in tri:
            v = [poly[i] for i in t]
            n = (v[1] - v[0]).cross(v[2] - v[0])
            if n.z > 0: v = [v[0], v[2], v[1]]
            try: bm.faces.new([bm.verts.new(c) for c in v]); nf += 1
            except ValueError: pass
    bm.to_mesh(me); bm.free(); me.update()
    s = o.modifiers.get("EPAISSEUR_Solid")
    if depasse(o):
        if s is not None and s.solidify_mode != "EXTRUDE": s.solidify_mode = "EXTRUDE"; res["simple"] += 1
        if depasse(o):
            nv = int(o["plancher_nv"]); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index >= nv], context="VERTS"); bm.to_mesh(me); bm.free(); me.update()
            del o["plancher_nv"]; del o["plancher_nf"]; del o["plancher_osm"]; res["retires"] += 1; continue
    res["objets"] += 1; res["faces"] += nf
    if cible_obj is None: cible_obj = o; cible_obj_k = k
print("RAPPORT planchers osm", mode, res)
if mode == "tout": enregistrer(); print("RAPPORT enregistre planchers osm")

sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = 1200, 700; r.image_settings.file_format = "JPEG"; sc.cycles.samples = 16; credit(sc)
cam = bpy.data.cameras.new("R"); cam.lens, cam.clip_end = 28, 1e5
co = bpy.data.objects.new("R", cam); sc.collection.objects.link(co); sc.camera = co
for nom in ("01_TERRAIN_PHOTO_ACTUEL", "13_TERRAIN_SECTEUR_1M", "42_SOCLE_TERRAIN"):
    c = bpy.data.collections.get(nom)
    if c:
        for ob in c.all_objects: ob.hide_render = True
# vue de dessous centrée sur l'amas de planchers OSM le plus dense (moyenne des empreintes du premier objet traité)
pp = [q for poly in choix[cible_obj_k] for q in poly]
ce = Vector((sum(q.x for q in pp) / len(pp), sum(q.y for q in pp) / len(pp), sum(q.z for q in pp) / len(pp)))
p, t = Vector((ce.x, ce.y - 40, ce.z - 25)), Vector((ce.x, ce.y, ce.z + 2))
co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
print("RAPPORT camera osm", tuple(round(x, 1) for x in p))
r.filepath = str(sortie / ("PLANCHERS_osm_dessous_%s.jpg" % mode)); bpy.ops.render.render(write_still=True)
print("RAPPORT rendu osm ok")
