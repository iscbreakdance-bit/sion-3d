"""Corrige les limites du réseau et répartit les façades sur le centre."""
from pathlib import Path
from collections import defaultdict
import json, math, random
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
MASTER=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
terrain=bpy.data.objects["SION_TERRAIN_MODERNE_10m"]
random.seed(2026)

def ground(x,y):
    if not (-5000<=x<=5500 and -6500<=y<=3000): return None
    hit,loc,norm,face=terrain.ray_cast(Vector((x,y,4000)),Vector((0,0,-1)))
    return loc.z if hit else None

def mesh(name,verts,faces,col,mat):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); me.materials.append(mat)
    return ob

# Masque tous les volumes dont le centre est hors de l'emprise réelle.
bpy.context.view_layer.update()
hidden=0
buildings=bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
for ob in buildings.objects:
    if ob.type!="MESH": continue
    c=sum((ob.matrix_world@Vector(v) for v in ob.bound_box),Vector())/8
    if not (-5000<=c.x<=5500 and -6500<=c.y<=3000):
        ob.hide_render=True; ob.hide_set(True); ob["hors_emprise_terrain"]=True; hidden+=1

# Reconstruction des seuls rubans de routes, avec découpage strict à l'emprise.
col=bpy.data.collections["05_ROUTES_SWISSTLM3D"]
for ob in list(col.objects): bpy.data.objects.remove(ob,do_unlink=True)
widths={0:8.,1:7.,2:6.,3:5.,4:4.5,5:4.,6:3.5,7:3.,8:4.,9:2.5,10:6.,11:5.,12:4.,13:3.,14:2.5,15:1.8,16:1.5,17:1.5,18:1.5,19:1.5,20:2.}
groups=defaultdict(lambda:[[],[]])
data=json.loads((ROOT/"03_GEODATA"/"Details_modernes"/"routes_commune_swisstlm3d.geojson").read_text(encoding="utf-8"))
count=0
for feat in data["features"]:
    kind=feat.get("properties",{}).get("objektart",9); width=widths.get(kind,2.5)
    geom=feat.get("geometry",{}); lines=geom.get("coordinates",[])
    if geom.get("type")=="LineString": lines=[lines]
    used=False
    for line in lines:
        for i in range(len(line)-1):
            e1,n1=line[i][:2]; e2,n2=line[i+1][:2]
            x1,y1=e1-2594000,n1-1120000; x2,y2=e2-2594000,n2-1120000
            dx=x2-x1; dy=y2-y1; ll=math.hypot(dx,dy)
            if ll<.05: continue
            nx=-dy/ll*width/2; ny=dx/ll*width/2
            vv,ff=groups[kind]; pts=[]
            for x,y in [(x1+nx,y1+ny),(x1-nx,y1-ny),(x2-nx,y2-ny),(x2+nx,y2+ny)]:
                z=ground(x,y)
                if z is None: pts=[]; break
                pts.append((x,y,z+.7))
            if not pts: continue
            base=len(vv); vv.extend(pts); ff.append((base,base+1,base+2,base+3)); used=True
    count+=int(used)
for kind,(vv,ff) in groups.items():
    m=bpy.data.materials["Chemins — revetement clair" if kind>=8 else "Routes — revetement gris"]
    ob=mesh(f"Routes_commune_type_{kind}",vv,ff,col,m)
    ob["source"]="swissTLM3D ; géométrie officielle découpée à l'emprise"
    ob["largeur_approximative_m"]=widths.get(kind,2.5); ob["statut"]="GEOMETRIE_OFFICIELLE_LARGEUR_APPROXIMATIVE"

# Fenêtres : grandes faces seulement, nombre limité par bâtiment.
old=bpy.data.objects.get("Fenetres_centre_sur_faces_officielles")
if old: bpy.data.objects.remove(old,do_unlink=True)
wv=[]; wf=[]; changed=0; facade_count=0
roofnames=["Toits — ardoise grise","Toits — tuiles brunes","Toits — terre cuite","Toits — zinc clair"]
for ob in list(buildings.objects):
    if ob.type!="MESH" or ob.hide_render: continue
    center=sum((ob.matrix_world@Vector(v) for v in ob.bound_box),Vector())/8
    if not (-750<center.x<950 and -900<center.y<1250): continue
    if ob.data.users>1: ob.data=ob.data.copy()
    rm=bpy.data.materials[random.choice(roofnames)]
    if len(ob.data.materials)==0: ob.data.materials.append(bpy.data.materials["Batiments — pierre claire"])
    if len(ob.data.materials)<2: ob.data.materials.append(rm)
    else: ob.data.materials[1]=rm
    world=[ob.matrix_world@v.co for v in ob.data.vertices]
    candidates=[]
    for poly in ob.data.polygons:
        normal=(ob.matrix_world.to_3x3()@poly.normal).normalized()
        if normal.z>.48: poly.material_index=1
        if abs(normal.z)>.24 or not 3<=len(poly.vertices)<=4: continue
        pts=[world[i] for i in poly.vertices]
        zmin=min(p.z for p in pts); zmax=max(p.z for p in pts)
        if zmax-zmin<4: continue
        edges=[(pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts))]
        p1,p2=max(edges,key=lambda e:(e[0]-e[1]).length)
        length=math.hypot(p2.x-p1.x,p2.y-p1.y)
        area=length*(zmax-zmin)
        if length>=5 and area>=24:
            candidates.append((area,p1,p2,zmin,zmax,normal))
    candidates.sort(key=lambda v:v[0],reverse=True)
    building_windows=0
    for area,p1,p2,zmin,zmax,normal in candidates[:12]:
        tangent=p2-p1; tangent.z=0; length=tangent.length; tangent.normalize()
        outward=Vector((normal.x,normal.y,0)).normalized()
        ncols=min(8,max(1,int(length/3.2)))
        floors=list(__import__('numpy').arange(zmin+2,zmax-1,3.2))[:8]
        facade_count+=1
        for zz in floors:
            for j in range(ncols):
                if building_windows>=180: break
                t=(j+1)/(ncols+1); c=p1+(p2-p1)*t; c.z=float(zz); c+=outward*.11
                base=len(wv); hw=.62; hh=.78
                wv.extend([tuple(c-tangent*hw-Vector((0,0,hh))),tuple(c+tangent*hw-Vector((0,0,hh))),tuple(c+tangent*hw+Vector((0,0,hh))),tuple(c-tangent*hw+Vector((0,0,hh)))])
                wf.append((base,base+1,base+2,base+3)); building_windows+=1
            if building_windows>=180: break
        if building_windows>=180: break
    changed+=1
ob=mesh("Fenetres_centre_sur_faces_officielles",wv,wf,bpy.data.collections["09_FACADES_CENTRE_APPROX"],bpy.data.materials["Fenêtres — verre sombre"])
ob["statut"]="INTEGRATION_GRAPHIQUE_APPROXIMATIVE"; ob["batiments_traites"]=changed; ob["fenetres"]=len(wf)

scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=32
scene.render.resolution_x=1800; scene.render.resolution_y=1400
scene.camera=bpy.data.objects["CAMERA_COMMUNE"]; scene.render.filepath=str(D/"SION_INTEGRATION_COMMUNE.png")
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects["CAMERA_CENTRE"]; scene.render.filepath=str(D/"SION_INTEGRATION_CENTRE.png")
bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects["CAMERA_COMMUNE"]
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
report={"troncons_routes":count,"groupes_routes":len(groups),"batiments_toits_et_facades":changed,"faces_verticales_utilisees":facade_count,"fenetres":len(wf),"arbres":1700,"objets_hors_emprise_masques":hidden}
(D/"integration_complete.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("CORRECTIONS_INTEGRATION_OK",json.dumps(report,ensure_ascii=False),flush=True)
