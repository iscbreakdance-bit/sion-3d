"""Masque les volumes touchant l'extérieur du terrain et fige les rendus finaux."""
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
M=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(M))
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
n=0
for ob in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if ob.type!="MESH" or ob.hide_render: continue
    pts=[ob.matrix_world@Vector(v) for v in ob.bound_box]
    if any(p.x<-5000 or p.x>5500 or p.y<-6500 or p.y>3000 for p in pts):
        ob.hide_render=True; ob.hide_set(True); ob["hors_emprise_terrain"]=True; n+=1
s=bpy.context.scene
s["integration_terminee"]="Terrain, bâtiments dans emprise, routes complètes, monuments, façades et végétation"
s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=32
s.camera=bpy.data.objects["CAMERA_COMMUNE"]; s.render.filepath=str(D/"SION_INTEGRATION_COMMUNE.png")
bpy.ops.wm.save_as_mainfile(filepath=str(M),check_existing=False)
bpy.ops.render.render(write_still=True)
s.camera=bpy.data.objects["CAMERA_CENTRE"]; s.render.filepath=str(D/"SION_INTEGRATION_CENTRE.png")
bpy.ops.render.render(write_still=True)
s.camera=bpy.data.objects["CAMERA_COMMUNE"]
bpy.ops.wm.save_as_mainfile(filepath=str(M),check_existing=False)
print("VOLUMES_BORD_MASQUES",n,flush=True)
