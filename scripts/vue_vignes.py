"""Contrôle : la plus grande concentration de vigne près du centre, vue large et proche. Rien n'est enregistré."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import credit
sortie = Path(sys.argv[-1]).resolve(); sortie.mkdir(parents=True, exist_ok=True)
for c in ("41_INTERIEURS", "43_CLOISONS"):
    if c in bpy.data.collections: bpy.data.batch_remove(list(bpy.data.collections[c].objects))
sc = bpy.context.scene; rd = sc.render; sc.cycles.debug_use_compact_bvh = True
cam = bpy.data.cameras.new("V"); cam.clip_end = 1e5
co = bpy.data.objects.new("V", cam); sc.collection.objects.link(co); sc.camera = co
rd.resolution_x, rd.resolution_y = 1600, 900; rd.image_settings.file_format = "JPEG"; sc.cycles.samples = 24; credit(sc)
q = max((q for q in json.loads((ICI.parent / "07_SUIVI/vignes_parcelles.json").read_text()) if math.hypot(*q["c"]) < 1800 and "angle" in q), key=lambda q: q["aire"])
x, y = q["c"]
o = bpy.data.objects["VIGNES"]
z = min(o.data.vertices, key=lambda p: (p.co.x - x) ** 2 + (p.co.y - y) ** 2).co.z
def vue(nom, d, lens):
    t = Vector((x, y, z)); co.location = t + Vector(d); cam.lens = lens
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    rd.filepath = str(sortie / (nom + ".jpg")); bpy.ops.render.render(write_still=True)
vue("VIGNES_large", (120, -380, 260), 40)
vue("VIGNES_pres", (15, -55, 40), 35)
print("RAPPORT vues vignes ok", round(x), round(y))
