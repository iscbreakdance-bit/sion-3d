"""Épaisseur pour les bâtiments restés sans modificateur (débordement avec Weld+Solidify).
Solidify mode simple (Extrude), sans soudure, sans épaisseur « égale » (pas de pointes aux angles vifs), 0,40 m vers l'intérieur.
Garde-fou : retiré si le résultat dépasse de plus de 1,5 m la boîte des sommets bruts. Usage : epaisseur_reste.py <dossier rendus>"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent))
from commun import enregistrer
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
def depasse(o):
    me = o.data
    xs = [v.co for v in me.vertices]
    mn0 = Vector((min(c.x for c in xs), min(c.y for c in xs), min(c.z for c in xs)))
    mx0 = Vector((max(c.x for c in xs), max(c.y for c in xs), max(c.z for c in xs)))
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    b = oe.bound_box
    mn1 = Vector((min(c[0] for c in b), min(c[1] for c in b), min(c[2] for c in b)))
    mx1 = Vector((max(c[0] for c in b), max(c[1] for c in b), max(c[2] for c in b)))
    return max(*(mn0 - mn1), *(mx1 - mx0)) > 1.5
sans = [o for o in col.objects if o.type == "MESH" and "EPAISSEUR_Solid" not in o.modifiers and len(o.data.polygons)]
ok = ko = 0
for o in sans:
    s = o.modifiers.new("EPAISSEUR_Solid", "SOLIDIFY")
    s.solidify_mode = "EXTRUDE"; s.thickness = 0.40; s.offset = -1.0; s.use_even_offset = False; s.use_rim = True
    if depasse(o): o.modifiers.remove(s); ko += 1
    else: ok += 1
print("RAPPORT reste: traites", len(sans), "epaisseur ok", ok, "toujours sans", ko)
enregistrer(); print("RAPPORT enregistre reste")
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = 1200, 700; r.image_settings.file_format = "JPEG"; sc.cycles.samples = 16
sortie = Path(sys.argv[-1]); sortie.mkdir(parents=True, exist_ok=True)
cam = bpy.data.cameras.new("R"); cam.lens, cam.clip_end = 28, 1e5
co = bpy.data.objects.new("R", cam); sc.collection.objects.link(co); sc.camera = co
cx, cy = -29.0, 370.0
dg = bpy.context.evaluated_depsgraph_get()
h = sc.ray_cast(dg, Vector((cx, cy, 3000)), Vector((0, 0, -1))); z = h[1].z if h[0] else 500
p, t = Vector((cx, cy - 90, z + 70)), Vector((cx, cy, z + 8))
co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
r.filepath = str(sortie / "MURS_reste_dessus.jpg"); bpy.ops.render.render(write_still=True)
print("RAPPORT reste rendu ok")
