"""Contrôle les bâtiments V03 et produit un gros plan du centre."""
from pathlib import Path
import json
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "05_BLENDER" / "moderne"
bpy.ops.wm.open_mainfile(filepath=str(D / "SION_MODERNE_COMMUNE_V03_BATIMENTS.blend"))
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
meshes = [o for o in col.objects if o.type == "MESH"]
points = [o.matrix_world @ Vector(c) for o in meshes[:100] for c in o.bound_box]
info = {"objets_mesh": len(meshes), "sommets": sum(len(o.data.vertices) for o in meshes), "bbox_echantillon": [[min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]]}
(ROOT / "07_SUIVI" / "moderne" / "controle_batiments_v03.json").write_text(json.dumps(info, indent=2))
print(info)
scene = bpy.context.scene
cam = scene.camera
cam.location = (900, -1000, 1900)
cam.rotation_euler = (Vector((0, 100, 540)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.ortho_scale = 2500
scene.render.resolution_x = 1400
scene.render.resolution_y = 1400
scene.render.filepath = str(D / "SION_MODERNE_V03_CENTRE.png")
bpy.ops.render.render(write_still=True)
