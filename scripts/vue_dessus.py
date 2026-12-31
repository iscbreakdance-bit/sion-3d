"""Vue orthographique du dessus d'une zone (contrôle visuel). Rien n'enregistré.
Usage : vue_dessus.py x0:x1:y0:y1 fichier.jpg"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

x0, x1, y0, y1 = (float(v) for v in sys.argv[-2].split(":"))
sortie = Path(sys.argv[-1])
sc = bpy.context.scene
r = sc.render
for a in ("date", "time", "render_time", "frame", "camera", "scene", "filename", "lens", "marker", "sequencer_strip", "memory", "hostname", "frame_range"):
    if hasattr(r, f"use_stamp_{a}"):
        setattr(r, f"use_stamp_{a}", False)
r.use_stamp = r.use_stamp_note = True
r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"
r.image_settings.file_format = "JPEG"
r.resolution_x, r.resolution_y = 1200, int(1200 * (y1 - y0) / (x1 - x0))
sc.cycles.samples = 16
cam = bpy.data.cameras.new("D")
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", x1 - x0, 1e5
o = bpy.data.objects.new("D", cam)
sc.collection.objects.link(o)
o.location = ((x0 + x1) / 2, (y0 + y1) / 2, 1500)
o.rotation_euler = (0, 0, 0)
sc.camera = o
r.filepath = str(sortie)
bpy.ops.render.render(write_still=True)
print("RAPPORT vue_dessus ok")
