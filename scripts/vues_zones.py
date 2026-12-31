"""Vues du dessus (orthographiques) de toute la commune en 3 x 3 tuiles, pour voir ce qui est représenté ou vide.
Lecture seule : rien n'est enregistré dans le .blend. Usage : vues_zones.py <dossier_sortie>"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sortie = Path(sys.argv[-1])
sortie.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
r = sc.render
for a in ("date", "time", "render_time", "frame", "camera", "scene", "filename", "lens", "marker", "sequencer_strip", "memory", "hostname", "frame_range"):
    if hasattr(r, f"use_stamp_{a}"):
        setattr(r, f"use_stamp_{a}", False)
r.use_stamp = r.use_stamp_note = True
r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"
r.image_settings.file_format = "JPEG"
r.resolution_x, r.resolution_y = 1600, 1070
sc.cycles.samples = 8
cam = bpy.data.cameras.new("Z")
cam.type = "ORTHO"
cam.clip_start, cam.clip_end = 1, 1e5
o = bpy.data.objects.new("Z", cam)
sc.collection.objects.link(o)
sc.camera = o
X0, X1, Y0, Y1 = -5200, 5700, -6600, 3200
nx, ny = 3, 3
w, h = (X1 - X0) / nx, (Y1 - Y0) / ny
cam.ortho_scale = max(w, h * 1600 / 1070)
for j in range(ny):
    for i in range(nx):
        cx, cy = X0 + (i + .5) * w, Y0 + (j + .5) * h
        o.location = (cx, cy, 3000)
        o.rotation_euler = (0, 0, 0)
        r.filepath = str(sortie / f"ZONE_{i}{j}_x{int(cx)}_y{int(cy)}.jpg")
        bpy.ops.render.render(write_still=True)
print("RAPPORT vues_zones ok")
