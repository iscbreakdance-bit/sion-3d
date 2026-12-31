"""Vérifie le parcours animé et les états sauvegardés après réouverture."""
from pathlib import Path
import json
import bpy
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
M=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(M))
s=bpy.context.scene
cam=bpy.data.objects["CAMERA_VISITE_SION"]
target=bpy.data.objects["CIBLE_VISITE_SION"]
positions=[]
for frame in [1,145,265,385,505,625,720]:
    s.frame_set(frame)
    positions.append({"image":frame,"camera":[round(v,2) for v in cam.location],"cible":[round(v,2) for v in target.location]})
assert s.frame_start==1 and s.frame_end==720 and s.render.fps==24
assert cam.animation_data and target.animation_data and cam.data.animation_data
assert any(c.type=="TRACK_TO" and c.target==target for c in cam.constraints)
assert len({tuple(p["camera"]) for p in positions})==7
assert len(s.timeline_markers)>=7
assert s.camera==cam
assert bpy.context.view_layer.name=="02_NAVIGATION_LEGERE"
result={"duree_secondes":30,"images_par_seconde":24,"images":720,"points":positions,"mode_ouverture":bpy.context.view_layer.name,"video_complete_rendue":False,"fichier_octets":M.stat().st_size}
(D/"verification_visite.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print("VISITE_VERIFIEE",json.dumps(result,ensure_ascii=False),flush=True)
