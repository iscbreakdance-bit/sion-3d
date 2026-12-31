"""Ajoute une visite animée de 30 s au MASTER, sans rendre toute la vidéo."""
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
M=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(M))
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
name="12_ANIMATION_VISITE"
col=bpy.data.collections.get(name)
if col is None:
    col=bpy.data.collections.new(name); s.collection.children.link(col)
for n in ("CAMERA_VISITE_SION","CIBLE_VISITE_SION"):
    old=bpy.data.objects.get(n)
    if old: bpy.data.objects.remove(old,do_unlink=True)
camdata=bpy.data.cameras.new("CAMERA_VISITE_SION")
cam=bpy.data.objects.new("CAMERA_VISITE_SION",camdata); col.objects.link(cam)
target=bpy.data.objects.new("CIBLE_VISITE_SION",None); col.objects.link(target)
target.empty_display_type="SPHERE"; target.empty_display_size=12
camdata.lens=43; camdata.clip_start=2; camdata.clip_end=50000
track=cam.constraints.new("TRACK_TO"); track.target=target; track.track_axis="TRACK_NEGATIVE_Z"; track.up_axis="UP_Y"
# Positions surélevées pour éviter le terrain ; cibles géoréférencées en coordonnées locales.
steps=[
 (1,"Commune",(-10500,-14000,10500),(0,-1750,800),43),
 (145,"Approche du centre",(1600,-2800,2500),(100,250,540),45),
 (265,"Centre historique",(650,-900,1250),(50,250,550),50),
 (385,"Valère",(650,-160,820),(281,281,635),58),
 (505,"Tourbillon",(850,210,840),(484,562,680),58),
 (625,"Majorie",(190,100,650),(32,327,565),58),
 (720,"Retour au centre",(1100,-1400,1500),(100,150,540),45),
]
for frame,label,pos,look,lens in steps:
    cam.location=pos; cam.keyframe_insert(data_path="location",frame=frame)
    target.location=look; target.keyframe_insert(data_path="location",frame=frame)
    camdata.lens=lens; camdata.keyframe_insert(data_path="lens",frame=frame)
    marker=s.timeline_markers.get(label) or s.timeline_markers.new(label)
    marker.frame=frame
# Courbes douces, sans dépassement brutal aux points de passage.
for datablock in (cam,target,camdata):
    ad=datablock.animation_data
    if not ad or not ad.action: continue
    action=ad.action
    curves=[]
    if hasattr(action,"fcurves"):
        curves=list(action.fcurves)
    else:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves.extend(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation="BEZIER"; kp.handle_left_type="AUTO_CLAMPED"; kp.handle_right_type="AUTO_CLAMPED"
s.frame_start=1; s.frame_end=720; s.render.fps=24; s.render.fps_base=1
s.camera=cam
s["visite_animee"]="30 secondes, 24 images/s, 720 images ; parcours moderne"
s["visite_points"]="Commune > centre > Valère > Tourbillon > Majorie > centre"
s["visite_video_complete"]="Non rendue ; animation Blender complète et images de contrôle"
s.frame_set(1)
if bpy.context.window: bpy.context.window.view_layer=s.view_layers["01_INTEGRATION_COMPLETE"]
bpy.ops.wm.save_as_mainfile(filepath=str(M),check_existing=False)
# Trois images de contrôle représentatives.
s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=16
s.render.resolution_x=1200; s.render.resolution_y=800; s.render.resolution_percentage=100
for frame,filename in [(1,"VISITE_01_COMMUNE.png"),(385,"VISITE_03_VALERE.png"),(505,"VISITE_04_TOURBILLON.png")]:
    s.frame_set(frame); s.render.filepath=str(D/filename); bpy.ops.render.render(write_still=True)
# Ouvre le fichier en navigation légère, au début de la visite.
s.frame_set(1); s.camera=cam
if bpy.context.window: bpy.context.window.view_layer=s.view_layers["02_NAVIGATION_LEGERE"]
s.view_layers["01_INTEGRATION_COMPLETE"].use=True
s.view_layers["02_NAVIGATION_LEGERE"].use=False
bpy.ops.wm.save_as_mainfile(filepath=str(M),check_existing=False)
print("VISITE_ANIMEE_CREEE",len(steps),"points",flush=True)
