"""Planchers : ferme le dessous des bâtiments officiels (03_BATIMENTS_OFFICIELS_3D).
Pour chaque bâtiment : copie soudée (0,01 m) -> arêtes de bord -> remplissage des trous -> on garde les faces
horizontales (|nz|>0.7) situées sous le centre du bâtiment, tournées vers le bas, et on les ajoute au vrai maillage.
Le modificateur d'épaisseur (0,40 m vers l'intérieur) épaissit donc aussi le plancher vers le haut.
Garde-fou : si le résultat dépasse de plus de 1,5 m la boîte des sommets bruts, essai en mode simple, sinon plancher retiré.
Réversible : propriétés plancher_nv / plancher_nf notent le maillage d'avant.
Usage : planchers.py <test|tout> <dossier rendus>   (test = 25 bâtiments, rien d'enregistré)"""
import sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent))
from commun import enregistrer
mode = sys.argv[-2]
sortie = Path(sys.argv[-1]); sortie.mkdir(parents=True, exist_ok=True)
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]

def boite_brute(o):
    cs = [v.co for v in o.data.vertices]
    return (Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))),
            Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))))

def depasse(o):
    mn0, mx0 = boite_brute(o)
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    b = oe.bound_box
    mn1 = Vector((min(c[0] for c in b), min(c[1] for c in b), min(c[2] for c in b)))
    mx1 = Vector((max(c[0] for c in b), max(c[1] for c in b), max(c[2] for c in b)))
    return max(*(mn0 - mn1), *(mx1 - mx0)) > 1.5

def trous_restants(me):
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.01)
    n = sum(1 for e in bm.edges if e.is_boundary); bm.free(); return n

def planchers_faces(me):
    """polygones (listes de Vector) à ajouter, orientés vers le bas.
    Les bâtiments officiels sont des morceaux de murs/toits mal reliés : on ne remplit pas « les trous »,
    on part des arêtes basses des murs (bord libre, horizontales, face au-dessus), on garde les boucles fermées."""
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.01)
    bm.faces.ensure_normal_update() if hasattr(bm.faces, "ensure_normal_update") else None
    bas = []
    for e in bm.edges:
        if not e.is_boundary: continue
        f = e.link_faces[0]
        if abs(f.normal.z) > 0.5: continue
        a, b = e.verts[0].co, e.verts[1].co
        if abs(a.z - b.z) > 0.35 * (a - b).length: continue
        if f.calc_center_median().z < (a.z + b.z) / 2 + 0.01: continue
        bas.append(e)
    ok = True
    while ok:
        deg = {}
        for e in bas:
            for v in e.verts: deg[v.index] = deg.get(v.index, 0) + 1
        garde = [e for e in bas if deg[e.verts[0].index] >= 2 and deg[e.verts[1].index] >= 2]
        ok = len(garde) != len(bas); bas = garde
    if not bas: bm.free(); return []
    try: res = bmesh.ops.holes_fill(bm, edges=bas, sides=2000)
    except Exception: bm.free(); return []
    sortie_polys = []
    for f in res["faces"]:
        f.normal_update()
        if abs(f.normal.z) < 0.7: continue
        pts = [v.co.copy() for v in f.verts]
        if f.normal.z > 0: pts.reverse()
        sortie_polys.append(pts)
    bm.free(); return sortie_polys

def ajouter(o, polys):
    me = o.data
    o["plancher_nv"] = len(me.vertices); o["plancher_nf"] = len(me.polygons)
    bm = bmesh.new(); bm.from_mesh(me)
    for pts in polys:
        vs = [bm.verts.new(p) for p in pts]
        try: bm.faces.new(vs)
        except ValueError: pass
    bm.to_mesh(me); bm.free(); me.update()

def retirer(o):
    me = o.data; nv = int(o["plancher_nv"])
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index >= nv], context="VERTS")
    bm.to_mesh(me); bm.free(); me.update()
    del o["plancher_nv"]; del o["plancher_nf"]

objs = [o for o in col.objects if o.type == "MESH" and len(o.data.polygons)]
def dist_gp(o):
    mn, mx = boite_brute(o); c = (mn + mx) / 2
    return (c.x + 29.0) ** 2 + (c.y - 370.0) ** 2
if mode == "test": objs = sorted(objs, key=dist_gp)[:25]
cible = None
st = dict(traites=0, avec=0, sans_trou=0, simple=0, retires=0, faces=0, deja=0, ferme=0, ouvert=0)
for o in objs:
    if "plancher_nv" in o: st["deja"] += 1; continue
    st["traites"] += 1
    polys = planchers_faces(o.data)
    if not polys: st["sans_trou"] += 1; continue
    ajouter(o, polys)
    s = o.modifiers.get("EPAISSEUR_Solid")
    if depasse(o):
        if s is not None and s.solidify_mode != "EXTRUDE":
            s.solidify_mode = "EXTRUDE"; st["simple"] += 1
        if depasse(o): retirer(o); st["retires"] += 1; continue
    st["avec"] += 1; st["faces"] += len(polys)
    if cible is None: cible = o
    if trous_restants(o.data) == 0: st["ferme"] += 1
    else: st["ouvert"] += 1
print("RAPPORT planchers", mode, st)

if mode == "tout":
    enregistrer(); print("RAPPORT enregistre planchers")

# rendus de contrôle : vue de dessous, terrain et socle masqués (rendu seulement)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = 1200, 700; r.image_settings.file_format = "JPEG"; sc.cycles.samples = 16
cam = bpy.data.cameras.new("R"); cam.lens, cam.clip_end = 28, 1e5
co = bpy.data.objects.new("R", cam); sc.collection.objects.link(co); sc.camera = co
for nom in ("01_TERRAIN_PHOTO_ACTUEL", "13_TERRAIN_SECTEUR_1M", "42_SOCLE_TERRAIN"):
    c = bpy.data.collections.get(nom)
    if c:
        for ob in c.all_objects: ob.hide_render = True
ce = Vector((-29.0, 370.0, 0)); mn = Vector((0, 0, 0))
zt = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((ce.x, ce.y, 3000)), Vector((0, 0, -1)))
zg = zt[1].z if zt[0] else 480.0
p, t = Vector((ce.x, ce.y - 45, zg - 25)), Vector((ce.x, ce.y, zg + 6))
co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
print("RAPPORT camera", tuple(round(x, 1) for x in p), "sol", round(zg, 1))
r.filepath = str(sortie / ("PLANCHERS_dessous_%s.jpg" % mode)); bpy.ops.render.render(write_still=True)
print("RAPPORT rendu planchers ok")
