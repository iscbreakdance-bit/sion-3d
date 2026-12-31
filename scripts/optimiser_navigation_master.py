"""Ajoute un mode de navigation léger sans supprimer les données détaillées."""
from pathlib import Path
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
MASTER=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
archive=np.load(D/"terrain_commune_10m.npz")
z=archive["z"][::5,::5]
rows,cols=z.shape
xmin,ymin,xmax,ymax=2589000,1113500,2599500,1123000
xs=np.arange(cols,dtype=np.float32)*50+xmin-2594000
ys=ymax-np.arange(rows,dtype=np.float32)*50-1120000
xx,yy=np.meshgrid(xs,ys)
coords=np.column_stack((xx.ravel(),yy.ravel(),z.ravel())).astype(np.float32)
a=(np.arange(rows-1)[:,None]*cols+np.arange(cols-1)[None,:]).ravel()
faces=np.column_stack((a,a+1,a+cols+1,a+cols)).astype(np.int32)
name="SION_TERRAIN_NAVIGATION_50m"
old=bpy.data.objects.get(name)
if old: bpy.data.objects.remove(old,do_unlink=True)
mesh=bpy.data.meshes.new(name)
mesh.vertices.add(len(coords)); mesh.vertices.foreach_set("co",coords.ravel())
mesh.loops.add(faces.size); mesh.polygons.add(len(faces))
mesh.loops.foreach_set("vertex_index",faces.ravel())
mesh.polygons.foreach_set("loop_start",np.arange(len(faces),dtype=np.int32)*4)
mesh.polygons.foreach_set("loop_total",np.full(len(faces),4,dtype=np.int32))
mesh.polygons.foreach_set("use_smooth",np.ones(len(faces),dtype=bool))
uv=mesh.uv_layers.new(name="LV95_Orthophoto")
u=(coords[:,0]-(xmin-2594000))/(xmax-xmin)
v=(coords[:,1]-(ymin-1120000))/(ymax-ymin)
uvs=np.column_stack((u,v)).astype(np.float32)
indices=np.empty(len(mesh.loops),dtype=np.int32); mesh.loops.foreach_get("vertex_index",indices)
uv.data.foreach_set("uv",uvs[indices].ravel()); mesh.update()
mesh.materials.append(bpy.data.materials["Orthophoto_actuelle"])
col=bpy.data.collections.get("11_TERRAIN_NAVIGATION_LEGER")
if col is None:
    col=bpy.data.collections.new("11_TERRAIN_NAVIGATION_LEGER"); scene.collection.children.link(col)
obj=bpy.data.objects.new(name,mesh); col.objects.link(obj)
obj["role"]="Terrain de navigation 50 m ; ne remplace pas le terrain officiel 10 m"
obj["source"]="Sous-échantillonnage du terrain MASTER"
obj["sommets"]=len(coords)

full=scene.view_layers.get("01_INTEGRATION_COMPLETE") or scene.view_layers.new("01_INTEGRATION_COMPLETE")
light=scene.view_layers.get("02_NAVIGATION_LEGERE") or scene.view_layers.new("02_NAVIGATION_LEGERE")
for layer in (full,light):
    layer.layer_collection.children[col.name].exclude=(layer==full)
    layer.layer_collection.children["01_TERRAIN_PHOTO_ACTUEL"].exclude=(layer==light)
    layer.layer_collection.children["09_FACADES_CENTRE_APPROX"].exclude=(layer==light)
    layer.layer_collection.children["10_VEGETATION_ORTHOPHOTO_APPROX"].exclude=(layer==light)
full.use=True; light.use=False
scene["modes_affichage"]="01_INTEGRATION_COMPLETE = rendu ; 02_NAVIGATION_LEGERE = travail fluide"
scene["terrain_navigation"]=f"50 m, {len(coords)} sommets ; terrain 10 m conservé"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.clip_end=50000
            area.spaces.active.region_3d.view_perspective="CAMERA"
            area.spaces.active.shading.type="MATERIAL" if False else "SOLID"
            area.spaces.active.shading.color_type="MATERIAL"
if bpy.context.window:
    bpy.context.window.view_layer=light
scene.camera=bpy.data.objects["CAMERA_COMMUNE"]
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
# Contrôle visuel du mode léger, sans modifier les réglages complets sauvegardés.
full.use=False; light.use=True
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=16
scene.render.resolution_x=1400; scene.render.resolution_y=1100
scene.render.filepath=str(D/"SION_NAVIGATION_LEGERE.png")
bpy.ops.render.render(write_still=True)
full.use=True; light.use=False
if bpy.context.window: bpy.context.window.view_layer=light
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
print("NAVIGATION_LEGERE_OK",len(coords),"sommets",flush=True)
