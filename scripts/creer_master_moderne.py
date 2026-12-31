"""Crée l'unique fichier de travail moderne à partir de V03."""
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "05_BLENDER" / "moderne"
SOURCE = D / "SION_MODERNE_COMMUNE_V03_BATIMENTS.blend"
MASTER = D / "SION_MODERNE_MASTER.blend"
if MASTER.exists():
    raise FileExistsError(f"Refus d'écraser : {MASTER}")
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
scene = bpy.context.scene
scene.name = "SION_MODERNE_MASTER"
scene["fichier_de_travail"] = "SION_MODERNE_MASTER.blend"
scene["contenu"] = "Map moderne : terrain, orthophoto et bâtiments officiels"

mat = bpy.data.materials.new("Batiments — pierre claire")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.62, 0.58, 0.50, 1)
bsdf.inputs["Roughness"].default_value = 0.85
for obj in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if obj.type == "MESH":
        obj.data.materials.clear()
        obj.data.materials.append(mat)

cam = scene.camera
cam.name = "CAMERA_COMMUNE"
cam.location = (-10500, -14000, 10500)
cam.rotation_euler = (Vector((0, -1750, 800)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.ortho_scale = 14500

bpy.ops.object.camera_add(location=(1100, -1400, 1500))
centre = bpy.context.object
centre.name = "CAMERA_CENTRE"
centre.rotation_euler = (Vector((100, 150, 540)) - centre.location).to_track_quat("-Z", "Y").to_euler()
centre.data.type = "ORTHO"
centre.data.ortho_scale = 2200
centre.data.clip_end = 20000
scene.camera = centre
scene.render.resolution_x = 1600
scene.render.resolution_y = 1600
scene.cycles.samples = 24
scene.render.filepath = str(D / "SION_MODERNE_MASTER.png")
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), check_existing=False)
bpy.ops.render.render(write_still=True)
print("MASTER", MASTER)
