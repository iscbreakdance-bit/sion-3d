"""Masque les bâtiments hors du terrain dans l'unique fichier MASTER."""
from pathlib import Path
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "05_BLENDER" / "moderne"
MASTER = D / "SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
compte = 0
for obj in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if obj.type != "MESH":
        continue
    centre = obj.matrix_world @ (sum((Vector(c) for c in obj.bound_box), Vector()) / 8)
    hors = not (-5100 <= centre.x <= 5600 and -6600 <= centre.y <= 2600)
    obj.hide_render = hors
    obj.hide_viewport = hors
    compte += int(hors)
scene = bpy.context.scene
scene["batiments_hors_zone_masques"] = compte
scene.render.filepath = str(D / "SION_MODERNE_MASTER_CENTRE.png")
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), check_existing=False)
bpy.ops.render.render(write_still=True)
print("HORS_ZONE_MASQUES", compte)
