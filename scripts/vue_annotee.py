"""Vue d'ensemble annotée (toponymes) de la commune, depuis le sud. Rien n'est enregistré. Usage : vue_annotee.py <fichier.jpg>"""
import sys
import bpy
from mathutils import Vector

sc = bpy.context.scene
r = sc.render
for a in ("date", "time", "render_time", "frame", "camera", "scene", "filename", "lens", "marker", "sequencer_strip", "memory", "hostname", "frame_range"):
    if hasattr(r, f"use_stamp_{a}"):
        setattr(r, f"use_stamp_{a}", False)
r.use_stamp = r.use_stamp_note = True
r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"
r.image_settings.file_format = "JPEG"
r.resolution_x, r.resolution_y = 2000, 1100
sc.cycles.samples = 12
bpy.data.collections["30_TOPONYMES"].hide_render = False
cam = bpy.data.cameras.new("A")
cam.lens, cam.clip_end = 22, 1e5
o = bpy.data.objects.new("A", cam)
sc.collection.objects.link(o)
sc.camera = o
o.location = Vector((-300, -6300, 3600))
o.rotation_euler = (Vector((300, 400, 500)) - o.location).to_track_quat("-Z", "Y").to_euler()
r.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
print("RAPPORT vue annotée")
