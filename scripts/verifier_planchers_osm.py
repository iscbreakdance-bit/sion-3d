"""Lecture seule : vérifie les planchers OSM (objets avec propriété plancher_osm).
1) test chiffré : pour un échantillon de 3000 triangles de plancher, un rayon vers le haut (départ +1 m) touche-t-il un bâtiment
   de 03_BATIMENTS_OFFICIELS_3D à moins de 80 m ? sinon le plancher « flotte » sans bâtiment au-dessus (faux positif probable).
2) six rendus de dessous (terrain et socle masqués en rendu seulement) dans les six cases de 300 m les plus riches en planchers.
Usage : verifier_planchers_osm.py <dossier rendus>"""
import random, sys
from pathlib import Path
import bpy
from mathutils import Vector
sortie = Path(sys.argv[-1]); sortie.mkdir(parents=True, exist_ok=True)
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
noms = {o.name for o in col.objects}
rng = random.Random(7)
tris = []   # (x, y, z, nom)
cases = {}
for o in col.objects:
    if o.type != "MESH" or "plancher_osm" not in o.keys(): continue
    me = o.data; nv = int(o["plancher_nv"]); nf = int(o["plancher_nf"])
    for f in list(me.polygons)[nf:]:
        c = f.center
        tris.append((c.x, c.y, c.z, o.name))
        cl = (int(c.x // 300), int(c.y // 300)); cases.setdefault(cl, []).append((c.x, c.y, c.z))
print("RAPPORT triangles de plancher OSM", len(tris), "cases", len(cases))
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
ech = rng.sample(tris, min(3000, len(tris)))
bat = vide = 0; autre = {}
for (x, y, z, nom) in ech:
    h = sc.ray_cast(dg, Vector((x, y, z + 1.0)), Vector((0, 0, 1)), distance=80.0)
    if h[0] and h[4].name in noms: bat += 1
    elif h[0]: autre[h[4].name[:25]] = autre.get(h[4].name[:25], 0) + 1
    else: vide += 1
print("RAPPORT echantillon", len(ech), "batiment_au_dessus", bat, "autre_objet", sum(autre.values()), "rien_au_dessus", vide)
print("RAPPORT autres", sorted(autre.items(), key=lambda a: -a[1])[:5])

r = sc.render; r.resolution_x, r.resolution_y = 1200, 700; r.image_settings.file_format = "JPEG"; sc.cycles.samples = 16
cam = bpy.data.cameras.new("R"); cam.lens, cam.clip_end = 28, 1e5
co = bpy.data.objects.new("R", cam); sc.collection.objects.link(co); sc.camera = co
for nom in ("01_TERRAIN_PHOTO_ACTUEL", "13_TERRAIN_SECTEUR_1M", "42_SOCLE_TERRAIN"):
    c = bpy.data.collections.get(nom)
    if c:
        for ob in c.all_objects: ob.hide_render = True
top = sorted(cases.items(), key=lambda a: -len(a[1]))[:6]
for i, (cl, L) in enumerate(top):
    ce = Vector((sum(a[0] for a in L) / len(L), sum(a[1] for a in L) / len(L), sum(a[2] for a in L) / len(L)))
    p, t = Vector((ce.x, ce.y - 60, ce.z - 30)), Vector((ce.x, ce.y, ce.z + 4))
    co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    r.filepath = str(sortie / ("VERIF_%d.jpg" % (i + 1))); bpy.ops.render.render(write_still=True)
    print("RAPPORT secteur", i + 1, "case", cl, "triangles", len(L), "centre", tuple(round(v, 1) for v in ce))
print("RAPPORT verification terminee")
