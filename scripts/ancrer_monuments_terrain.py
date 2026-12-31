"""Ancre les monuments sur la pente avec des soubassements et refait les contrôles."""
from pathlib import Path
import math
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
MASTER=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
terrain=bpy.data.objects["SION_TERRAIN_MODERNE_10m"]

def ground(x,y):
    hit,loc,normal,face=terrain.ray_cast(Vector((x,y,4000)),Vector((0,0,-1)))
    return loc.z if hit else 500

def foundation(name,cx,cy,length,width,angle,top,colname,matname):
    col=bpy.data.collections[colname]
    if name in bpy.data.objects:
        return
    pts=[]
    for u in (-length/2,length/2):
        for v in (-width/2,width/2):
            pts.append((cx+u*math.cos(angle)-v*math.sin(angle),cy+u*math.sin(angle)+v*math.cos(angle)))
    bottom=min(ground(x,y) for x,y in pts)-2.5
    h=max(1,top-bottom)
    sx,sy=length/2,width/2
    verts=[]
    for z in (bottom,top):
        for u,v in [(-sx,-sy),(sx,-sy),(sx,sy),(-sx,sy)]:
            verts.append((cx+u*math.cos(angle)-v*math.sin(angle),cy+u*math.sin(angle)+v*math.cos(angle),z))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    mesh.materials.append(bpy.data.materials[matname])
    obj=bpy.data.objects.new(name,mesh)
    col.objects.link(obj)
    obj["statut"]="RECONSTRUCTION_APPROXIMATIVE_D_APRES_REFERENCES_MODERNES"
    obj["role"]="Soubassement ajusté au terrain 10 m"

foundation("Valere_soubassement_basilique",281,281,61,21,math.radians(40),bpy.data.objects["Valere_basilique_nef"].data.vertices[4].co.z-0.2,"06_VALERE_DETAILS","Valère — pierre claire")
foundation("Tourbillon_soubassement_donjon",484-12*math.cos(math.radians(12))-3*math.sin(math.radians(12)),484-484+562-12*math.sin(math.radians(12))+3*math.cos(math.radians(12)),20,19,math.radians(12),bpy.data.objects["Tourbillon_donjon"].data.vertices[4].co.z-0.2,"07_TOURBILLON_DETAILS","Tourbillon — pierre ancienne")
foundation("Majorie_soubassement",32,327,31,20,math.radians(8),bpy.data.objects["Majorie_corps_principal"].data.vertices[4].co.z-0.2,"08_MAJORIE_DETAILS","Valère — pierre claire")

scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=32
for camname,filename in [("CAMERA_VALERE","SION_VALERE_DETAILS.png"),("CAMERA_TOURBILLON","SION_TOURBILLON_DETAILS.png"),("CAMERA_MAJORIE","SION_MAJORIE_DETAILS.png")]:
    scene.camera=bpy.data.objects[camname]
    scene.camera.data.lens=66
    scene.render.filepath=str(D/filename)
    bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects["CAMERA_CENTRE"]
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
print("SOUBASEMENTS_ET_RENDUS_OK",flush=True)
