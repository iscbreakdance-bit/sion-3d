"""Intègre routes complètes, toitures, fenêtres et végétation dans MASTER."""
from pathlib import Path
from collections import defaultdict
import json
import math
import random
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
G=ROOT/"03_GEODATA"/"Details_modernes"
MASTER=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
terrain=bpy.data.objects["SION_TERRAIN_MODERNE_10m"]
random.seed(1950)
STATUS="INTEGRATION_GRAPHIQUE_APPROXIMATIVE_D_APRES_DONNEES_MODERNES"

def col(name):
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name); scene.collection.children.link(c)
    return c

def mat(name,color,rough=.85):
    m=bpy.data.materials.get(name)
    if m is None:
        m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
        p=m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough
    return m

def mesh(name,verts,faces,collection,material,status=STATUS):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); collection.objects.link(ob)
    if material: me.materials.append(material)
    ob["statut"]=status
    return ob

def ground(x,y):
    hit,loc,norm,face=terrain.ray_cast(Vector((x,y,4000)),Vector((0,0,-1)))
    return loc.z if hit else 500

# 1. Réseau complet, regroupé par type et largeur pour éviter 13 000 objets.
roads=col("05_ROUTES_SWISSTLM3D")
for ob in list(roads.objects):
    bpy.data.objects.remove(ob,do_unlink=True)
roadmat=mat("Routes — revetement gris",(.19,.205,.20),.95)
pathmat=mat("Chemins — revetement clair",(.43,.39,.31),.98)
widths={0:8.,1:7.,2:6.,3:5.,4:4.5,5:4.,6:3.5,7:3.,8:4.,9:2.5,10:6.,11:5.,12:4.,13:3.,14:2.5,15:1.8,16:1.5,17:1.5,18:1.5,19:1.5,20:2.}
groups=defaultdict(lambda:[[],[]])
data=json.loads((G/"routes_commune_swisstlm3d.geojson").read_text(encoding="utf-8"))
feature_count=0
for feat in data["features"]:
    kind=feat.get("properties",{}).get("objektart",9); width=widths.get(kind,2.5)
    geom=feat.get("geometry",{}); lines=geom.get("coordinates",[])
    if geom.get("type")=="LineString": lines=[lines]
    used=False
    for line in lines:
        if len(line)<2: continue
        for i in range(len(line)-1):
            e1,n1=line[i][:2]; e2,n2=line[i+1][:2]
            x1,y1=e1-2594000,n1-1120000; x2,y2=e2-2594000,n2-1120000
            dx=x2-x1; dy=y2-y1; ll=math.hypot(dx,dy)
            if ll<.05: continue
            nx=-dy/ll*width/2; ny=dx/ll*width/2
            vv,ff=groups[kind]; base=len(vv)
            for x,y in [(x1+nx,y1+ny),(x1-nx,y1-ny),(x2-nx,y2-ny),(x2+nx,y2+ny)]:
                vv.append((x,y,ground(x,y)+.7))
            ff.append((base,base+1,base+2,base+3)); used=True
    feature_count+=int(used)
for kind,(vv,ff) in groups.items():
    ob=mesh(f"Routes_commune_type_{kind}",vv,ff,roads,pathmat if kind>=8 else roadmat,"GEOMETRIE_OFFICIELLE_SWISSTLM3D_LARGEUR_APPROXIMATIVE")
    ob["source"]="swisstopo swissTLM3D, extraction complète par tuiles"
    ob["objektart"]=kind; ob["largeur_approximative_m"]=widths.get(kind,2.5); ob["largeur_verifiee"]=False
scene["routes_source"]="swissTLM3D ; 13 374 tronçons officiels ; largeurs graphiques approximatives"

# 2. Toitures et fenêtres des bâtiments du centre, sur les faces officielles existantes.
windows_col=col("09_FACADES_CENTRE_APPROX")
roofmats=[mat("Toits — ardoise grise",(.16,.19,.20)),mat("Toits — tuiles brunes",(.30,.17,.11)),mat("Toits — terre cuite",(.40,.22,.14)),mat("Toits — zinc clair",(.34,.37,.36),.65)]
winmat=mat("Fenêtres — verre sombre",(.035,.065,.075),.38)
wv=[]; wf=[]; changed=0; facade_count=0
buildings=bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
bpy.context.view_layer.update()
for ob in list(buildings.objects):
    if ob.type!="MESH" or ob.hide_render: continue
    center=sum((ob.matrix_world@Vector(c) for c in ob.bound_box),Vector())/8
    if not (-650<center.x<900 and -850<center.y<1200): continue
    if ob.data.users>1: ob.data=ob.data.copy()
    rm=roofmats[random.randrange(len(roofmats))]
    if len(ob.data.materials)==0: ob.data.materials.append(mat("Batiments — pierre claire",(.62,.58,.50)))
    if len(ob.data.materials)<2: ob.data.materials.append(rm)
    else: ob.data.materials[1]=rm
    worldverts=[ob.matrix_world@v.co for v in ob.data.vertices]
    for poly in ob.data.polygons:
        normal=(ob.matrix_world.to_3x3()@poly.normal).normalized()
        if normal.z>.48: poly.material_index=1
        if abs(normal.z)>.24 or len(poly.vertices)<3 or len(poly.vertices)>4: continue
        pts=[worldverts[i] for i in poly.vertices]
        zmin=min(p.z for p in pts); zmax=max(p.z for p in pts)
        if zmax-zmin<4: continue
        edges=[(pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts))]
        p1,p2=max(edges,key=lambda e:(e[0]-e[1]).length)
        tangent=p2-p1; tangent.z=0; length=tangent.length
        if length<4: continue
        tangent.normalize(); outward=Vector((normal.x,normal.y,0)).normalized()
        facade_count+=1
        ncols=min(14,max(1,int(length/3.0)))
        for zz in np.arange(zmin+2.0,zmax-1.0,3.1):
            for j in range(ncols):
                t=(j+1)/(ncols+1); c=p1+(p2-p1)*t; c.z=float(zz)
                c+=outward*.10
                if len(wf)>45000: break
                base=len(wv); hw=.62; hh=.78
                wv.extend([tuple(c-tangent*hw-Vector((0,0,hh))),tuple(c+tangent*hw-Vector((0,0,hh))),tuple(c+tangent*hw+Vector((0,0,hh))),tuple(c-tangent*hw+Vector((0,0,hh)))])
                wf.append((base,base+1,base+2,base+3))
            if len(wf)>45000: break
    changed+=1
    if len(wf)>45000: break
windows=mesh("Fenetres_centre_sur_faces_officielles",wv,wf,windows_col,winmat)
windows["batiments_traites"]=changed; windows["fenetres"]=len(wf)
windows["note"]="Fenêtres graphiques alignées sur les grandes faces verticales ; pas un relevé des baies"

# 3. Végétation simplifiée guidée par les pixels verts de l'orthophoto.
vegcol=col("10_VEGETATION_ORTHOPHOTO_APPROX")
img=next((i for i in bpy.data.images if "Sion_commune_actuelle" in i.name),None)
verts=[]; faces=[]; mi=[]; tree_count=0
if img:
    w,h=img.size
    pixels=np.empty(w*h*4,dtype=np.float32); img.pixels.foreach_get(pixels)
    pixels=pixels.reshape((h,w,4))
    centers=[]
    for ob in buildings.objects:
        if ob.type=="MESH" and not ob.hide_render:
            c=sum((ob.matrix_world@Vector(v) for v in ob.bound_box),Vector())/8
            centers.append((c.x,c.y))
    trunkmat=mat("Arbres — troncs",(.16,.10,.055))
    leafmats=[mat("Arbres — feuillage sombre",(.10,.19,.08)),mat("Arbres — feuillage moyen",(.16,.26,.10)),mat("Arbres — feuillage clair",(.23,.31,.12))]
    attempts=0
    while tree_count<1700 and attempts<45000:
        attempts+=1
        x=random.uniform(-4950,5450); y=random.uniform(-6450,2950)
        # Le centre bâti reste dégagé ; la végétation sert surtout les collines et coteaux.
        if -750<x<950 and -900<y<1250 and random.random()<.96: continue
        px=min(w-1,max(0,int((x+5000)/10500*w)))
        py=min(h-1,max(0,int((y+6500)/9500*h)))
        r,g,b,a=pixels[py,px]
        if not (g>r*.98 and g>b*1.05 and g>.12 and r<.58): continue
        if any((x-bx)**2+(y-by)**2<18**2 for bx,by in centers): continue
        z=ground(x,y)
        if abs(ground(x+8,y)-z)>7 or abs(ground(x,y+8)-z)>7: continue
        radius=random.uniform(2.4,5.2); height=random.uniform(5.,11.)
        base=len(verts); sides=7
        for k in range(sides):
            a=k*math.tau/sides
            verts.append((x+radius*.25*math.cos(a),y+radius*.25*math.sin(a),z-.2))
        for k in range(sides):
            a=k*math.tau/sides
            verts.append((x+radius*math.cos(a),y+radius*math.sin(a),z+height*.42))
        verts.append((x,y,z+height))
        material_index=random.randrange(3)
        for k in range(sides):
            faces.append((base+k,base+(k+1)%sides,base+sides+(k+1)%sides,base+sides+k)); mi.append(3)
            faces.append((base+sides+k,base+sides+(k+1)%sides,base+2*sides)); mi.append(material_index)
        tree_count+=1
    trees=mesh("Vegetation_zones_vertes_orthophoto",verts,faces,vegcol,None)
    for m in leafmats+[trunkmat]: trees.data.materials.append(m)
    for p,idx in zip(trees.data.polygons,mi): p.material_index=idx
    trees["arbres"]=tree_count; trees["note"]="Positions déduites des couleurs de l'orthophoto ; arbres non relevés individuellement"
    del pixels

# 4. Sauvegarde et rendus de contrôle.
scene["integration"]="Réseau routier complet, bâtiments officiels, façades graphiques, monuments et végétation approximative"
scene["statut_details_urbains"]=STATUS
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=32
scene.render.resolution_x=1800; scene.render.resolution_y=1400; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.camera=bpy.data.objects["CAMERA_COMMUNE"]
scene.render.filepath=str(D/"SION_INTEGRATION_COMMUNE.png")
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects["CAMERA_CENTRE"]
scene.render.filepath=str(D/"SION_INTEGRATION_CENTRE.png")
bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects["CAMERA_COMMUNE"]
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
report={"troncons_routes":feature_count,"groupes_routes":len(groups),"batiments_toits":changed,"faces_verticales_utilisees":facade_count,"fenetres":len(wf),"arbres":tree_count,"statut_details":STATUS}
(D/"integration_complete.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("INTEGRATION_COMPLETE",json.dumps(report,ensure_ascii=False),flush=True)
