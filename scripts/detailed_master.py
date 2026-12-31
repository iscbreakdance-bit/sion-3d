"""Ajoute des caméras de détail au MASTER et produit deux vues rapprochées."""
from pathlib import Path
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "05_BLENDER" / "moderne"
MASTER = D / "SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
col = bpy.data.collections.get("04_CAMERAS_DETAILS")
if col is None:
    col = bpy.data.collections.new("04_CAMERAS_DETAILS")
    scene.collection.children.link(col)

def camera(nom, position, cible, echelle):
    obj = bpy.data.objects.get(nom)
    if obj is None:
        donnees = bpy.data.cameras.new(nom)
        obj = bpy.data.objects.new(nom, donnees)
        col.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(cible) - obj.location).to_track_quat("-Z", "Y").to_euler()
    obj.data.type = "ORTHO"
    obj.data.ortho_scale = echelle
    obj.data.clip_end = 20000
    return obj

centre = camera("CAMERA_DETAIL_RUELLES", (450, -750, 1250), (0, 180, 530), 1250)
chateaux = camera("CAMERA_DETAIL_CHATEAUX", (1250, -250, 1350), (350, 400, 610), 1150)
scene.cycles.samples = 32
scene.render.resolution_x = 1800
scene.render.resolution_y = 1800
scene.camera = centre
scene.render.filepath = str(D / "SION_DETAIL_RUELLES.png")
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), check_existing=False)
bpy.ops.render.render(write_still=True)
scene.camera = chateaux
scene.render.filepath = str(D / "SION_DETAIL_CHATEAUX.png")
bpy.ops.render.render(write_still=True)
scene.camera = centre
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), check_existing=False)
print("DETAILS_CREES")
