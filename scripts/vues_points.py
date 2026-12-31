"""Vues obliques de points de la scène (contrôle visuel). Rien n'enregistré. Usage : vues_points.py nom:x:y:dist ... <dossier>"""
import math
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
r.resolution_x, r.resolution_y = 1200, 800
sc.cycles.samples = 16
cam = bpy.data.cameras.new("P")
cam.lens, cam.clip_end = 28, 1e5
o = bpy.data.objects.new("P", cam)
sc.collection.objects.link(o)
sc.camera = o
for arg in sys.argv[sys.argv.index("--") + 1:-1]:
    nom, x, y, d = arg.split(":")
    x, y, d = float(x), float(y), float(d)
    dg = bpy.context.evaluated_depsgraph_get()
    hit = sc.ray_cast(dg, Vector((x, y, 3000)), Vector((0, 0, -1)))
    z = hit[1].z if hit[0] else 500.0
    but = Vector((x, y, z + 3))
    o.location = but + Vector((0, -d, d * 0.8))
    o.rotation_euler = (but - o.location).to_track_quat("-Z", "Y").to_euler()
    r.filepath = str(sortie / f"PT_{nom}.jpg")
    bpy.ops.render.render(write_still=True)
print("RAPPORT vues_points ok")
