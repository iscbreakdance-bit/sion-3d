"""Ajoute routes officielles et monuments modernes approximatifs au MASTER unique."""
from pathlib import Path
import json
import math
import random
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "05_BLENDER" / "moderne"
G = ROOT / "03_GEODATA" / "Details_modernes"
MASTER = D / "SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
terrain = bpy.data.objects["SION_TERRAIN_MODERNE_10m"]
STATUS = "RECONSTRUCTION_APPROXIMATIVE_D_APRES_REFERENCES_MODERNES"
random.seed(19)

def collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    return col

roads_col = collection("05_ROUTES_SWISSTLM3D")
val_col = collection("06_VALERE_DETAILS")
tour_col = collection("07_TOURBILLON_DETAILS")
maj_col = collection("08_MAJORIE_DETAILS")
cam_col = collection("04_CAMERAS_DETAILS")

def material(name, color, roughness=0.85, stone=False):
    old = bpy.data.materials.get(name)
    if old:
        return old
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    if stone:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 5.5
        tex.inputs["Detail"].default_value = 3.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.2
        ramp.color_ramp.elements[0].color = (*(v * 0.62 for v in color), 1)
        ramp.color_ramp.elements[1].position = 0.8
        ramp.color_ramp.elements[1].color = (*(min(v * 1.25, 1) for v in color), 1)
        nt.links.new(tex.outputs["Fac"], ramp.inputs[0])
        nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.24
        bump.inputs["Distance"].default_value = 0.22
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return mat

stone = material("Monuments — calcaire de Sion", (0.52, 0.45, 0.34), stone=True)
stone_light = material("Valère — pierre claire", (0.66, 0.59, 0.46), stone=True)
stone_dark = material("Tourbillon — pierre ancienne", (0.42, 0.38, 0.31), stone=True)
roof = material("Monuments — ardoise", (0.12, 0.15, 0.16), 0.72)
roof_tile = material("Bourg — tuiles brunes", (0.25, 0.15, 0.10), 0.86)
window = material("Monuments — ouvertures sombres", (0.025, 0.032, 0.034), 0.95)
road_mat = material("Routes — revetement gris", (0.19, 0.205, 0.20), 0.95)
path_mat = material("Chemins — revetement clair", (0.43, 0.39, 0.31), 0.98)

def ground(x, y):
    hit, loc, normal, face = terrain.ray_cast(Vector((x, y, 4000)), Vector((0, 0, -1)))
    return loc.z if hit else 500.0

def mesh_obj(name, verts, faces, col, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if mat:
        mesh.materials.append(mat)
    obj["statut"] = STATUS
    return obj

def box(name, center, size, col, mat, angle=0):
    x, y, z = center
    sx, sy, sz = (v / 2 for v in size)
    verts = []
    for a, b, c in [(-sx,-sy,-sz),(sx,-sy,-sz),(sx,sy,-sz),(-sx,sy,-sz),(-sx,-sy,sz),(sx,-sy,sz),(sx,sy,sz),(-sx,sy,sz)]:
        verts.append((x + a*math.cos(angle)-b*math.sin(angle), y+a*math.sin(angle)+b*math.cos(angle), z+c))
    faces = [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
    return mesh_obj(name, verts, faces, col, mat)

def local(cx, cy, u, v, angle):
    return (cx+u*math.cos(angle)-v*math.sin(angle), cy+u*math.sin(angle)+v*math.cos(angle))

def lbox(name, cx, cy, u, v, z, size, col, mat, angle):
    x, y = local(cx, cy, u, v, angle)
    return box(name, (x,y,z), size, col, mat, angle)

def pitched_roof(name, cx, cy, u, v, z, length, width, rise, col, mat, angle):
    pts = [(-length/2,-width/2,z),(length/2,-width/2,z),(length/2,width/2,z),(-length/2,width/2,z),(-length/2,0,z+rise),(length/2,0,z+rise)]
    verts = []
    for a,b,c in pts:
        x,y = local(cx,cy,u+a,v+b,angle)
        verts.append((x,y,c))
    return mesh_obj(name, verts, [(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)], col, mat)

def wall(name, p1, p2, z1, z2, height, thick, col, mat, crenels=False):
    x1,y1=p1; x2,y2=p2
    dx=x2-x1; dy=y2-y1; length=math.hypot(dx,dy)
    angle=math.atan2(dy,dx)
    z=min(z1,z2)-0.7
    obj=box(name,((x1+x2)/2,(y1+y2)/2,z+height/2),(length,thick,height),col,mat,angle)
    if crenels:
        n=max(2,int(length/3.2))
        for i in range(n+1):
            t=i/n
            x=x1+dx*t; y=y1+dy*t
            zz=z1+(z2-z1)*t+height-0.7
            box(name+f"_merlon_{i:02d}",(x,y,zz+0.8),(1.45,thick+0.12,1.6),col,mat,angle)
    return obj

def cylinder(name, x,y,z,radius,depth,col,mat,vertices=24):
    verts=[]
    for zz in (z,z+depth):
        verts.extend((x+radius*math.cos(i*2*math.pi/vertices),y+radius*math.sin(i*2*math.pi/vertices),zz) for i in range(vertices))
    faces=[tuple(reversed(range(vertices))),tuple(range(vertices,vertices*2))]
    faces += [(i,(i+1)%vertices,(i+1)%vertices+vertices,i+vertices) for i in range(vertices)]
    return mesh_obj(name,verts,faces,col,mat)

def opening(name,cx,cy,u,v,z,w,h,col,angle,side="front"):
    return lbox(name,cx,cy,u,v,z,(w,0.16,h),col,window,angle)

# Masque seulement les volumes génériques qui recouvrent les trois monuments.
zones=[("Valère",281,281,68),("Tourbillon",484,562,65),("Majorie",32,327,42)]
masked=[]
generic=bpy.data.collections.get("03_BATIMENTS_OFFICIELS_3D")
if generic:
    for obj in generic.objects:
        if obj.type != "MESH":
            continue
        center=sum((obj.matrix_world @ Vector(c) for c in obj.bound_box),Vector())/8
        for name,x,y,r in zones:
            if math.hypot(center.x-x,center.y-y)<r:
                obj.hide_render=True
                obj.hide_set(True)
                obj["remplace_par_details"]=name
                masked.append(obj.name)
                break

# Routes : coordonnées LV95 officielles, largeurs explicitement approximatives.
data=json.loads((G/"ruelles_swisstlm3d.geojson").read_text(encoding="utf-8"))
widths={0:8.0,1:7.0,2:6.0,3:5.0,4:4.5,5:4.0,6:3.5,7:3.0,8:4.0,9:2.5,10:6.0,11:5.0,12:4.0,13:3.0,14:2.5,15:1.8,16:1.5,17:1.5,18:1.5,19:1.5,20:2.0}
road_count=0
for feat in data.get("results",[]):
    props=feat.get("properties",{})
    kind=props.get("objektart",9)
    width=widths.get(kind,2.5)
    geom=feat.get("geometry",{})
    lines=geom.get("coordinates",[])
    if geom.get("type")=="LineString":
        lines=[lines]
    for li,line in enumerate(lines):
        if len(line)<2:
            continue
        verts=[]; faces=[]
        for i in range(len(line)-1):
            e1,n1=line[i]; e2,n2=line[i+1]
            x1,y1=e1-2594000,n1-1120000; x2,y2=e2-2594000,n2-1120000
            dx=x2-x1; dy=y2-y1; ll=math.hypot(dx,dy)
            if ll<0.05:
                continue
            nx=-dy/ll*width/2; ny=dx/ll*width/2
            base=len(verts)
            for x,y in [(x1+nx,y1+ny),(x1-nx,y1-ny),(x2-nx,y2-ny),(x2+nx,y2+ny)]:
                verts.append((x,y,ground(x,y)+0.65))
            faces.append((base,base+1,base+2,base+3))
        if not faces:
            continue
        name=props.get("strassenname") or f"Tronçon {feat.get('featureId')}"
        obj=mesh_obj(f"TLM_{feat.get('featureId')}_{li}_{name}",verts,faces,roads_col,path_mat if kind>=8 else road_mat)
        obj["source"]="swisstopo swissTLM3D — API geo.admin.ch"
        obj["nom_officiel"]=name
        obj["objektart"]=kind
        obj["largeur_approximative_m"]=width
        obj["largeur_verifiee"]=False
        road_count+=1

# Valère : orientation et empreinte lues sur SWISSIMAGE.
cx,cy=281,281; ang=math.radians(40)
z=max(ground(*local(cx,cy,u,v,ang)) for u in range(-35,36,10) for v in (-10,0,10))-0.5
lbox("Valere_basilique_nef",cx,cy,0,0,z+10,(58,18,20),val_col,stone_light,ang)
pitched_roof("Valere_toit_basilique",cx,cy,0,0,z+20,61,21,8,val_col,roof,ang)
lbox("Valere_abside",cx,cy,30,0,z+9,(8,15,18),val_col,stone_light,ang)
pitched_roof("Valere_toit_abside",cx,cy,30,0,z+18,9,17,5,val_col,roof,ang)
lbox("Valere_clocher",cx,cy,-25,0,z+16,(13,14,32),val_col,stone_light,ang)
lbox("Valere_clocher_couronnement",cx,cy,-25,0,z+31.5,(14.5,15.5,2),val_col,stone_light,ang)
for u in (-30.5,-25,-19.5):
    for v in (-6.3,6.3):
        lbox("Valere_clocher_merlon",cx,cy,u,v,z+34,(2,2,3),val_col,stone_light,ang)
for u in (-20,-8,4,16,27):
    for v in (-10.0,10.0):
        lbox("Valere_contrefort",cx,cy,u,v,z+7,(2,2.2,14),val_col,stone_light,ang)
        lbox("Valere_fenetre_laterale",cx,cy,u,v+(-0.18 if v<0 else 0.18),z+12,(1.3,0.18,5),val_col,window,ang)
for v in (-4,0,4):
    lbox("Valere_fenetre_clocher",cx,cy,-31.6,v,z+22,(0.18,1.1,3.2),val_col,window,ang)
# Oculus de façade, réduit à un disque sombre posé sur le mur.
x,y=local(cx,cy,-29.08,0,ang)
oc=cylinder("Valere_oculus",x,y,z+14,2.2,0.18,val_col,window,32)
oc.rotation_euler=(0,math.pi/2,ang)
# Bâtiments du bourg fortifié, disposés sur le flanc nord-ouest.
for i,(u,v,L,W,H) in enumerate([(-37,22,19,10,11),(-17,25,18,11,13),(3,27,17,10,11),(21,23,14,9,10),(-43,8,12,10,10)]):
    bx,by=local(cx,cy,u,v,ang); bz=ground(bx,by)-0.5
    lbox(f"Valere_bourg_{i+1}",cx,cy,u,v,bz+H/2,(L,W,H),val_col,stone,ang)
    pitched_roof(f"Valere_bourg_toit_{i+1}",cx,cy,u,v,bz+H,L+1,W+1,4,val_col,roof_tile,ang)
# Enceintes successives, ancrées individuellement sur le relief.
for ring,pts,h in [
    ("haute",[(-45,-18),(-25,-29),(5,-30),(38,-18),(44,5),(31,34),(-5,40),(-43,30),(-51,7)],5.5),
    ("basse",[(-55,-25),(-26,-42),(8,-43),(43,-28),(54,-5),(43,24)],3.8),
]:
    world=[local(cx,cy,u,v,ang) for u,v in pts]
    for i,p1 in enumerate(world):
        p2=world[(i+1)%len(world)]
        wall(f"Valere_enceinte_{ring}_{i}",p1,p2,ground(*p1),ground(*p2),h,1.8,val_col,stone,ring=="haute")

# Tourbillon : ruine sans toit, donjon carré et tour circulaire.
cx,cy=484,562; ang=math.radians(12)
pts=[(-37,-15),(-18,-28),(15,-25),(37,-8),(32,20),(10,31),(-20,25),(-39,8)]
world=[local(cx,cy,u,v,ang) for u,v in pts]
for i,p1 in enumerate(world):
    p2=world[(i+1)%len(world)]
    wall(f"Tourbillon_enceinte_{i}",p1,p2,ground(*p1),ground(*p2),9+(i%3),2.3,tour_col,stone_dark,True)
# Plateforme intérieure discrète.
z=max(ground(*local(cx,cy,u,v,ang)) for u,v in [(-20,-8),(-5,0),(15,8)])-0.5
lbox("Tourbillon_donjon",cx,cy,-12,3,z+15,(18,17,30),tour_col,stone_dark,ang)
for u in (-20,-12,-4):
    for v in (-5.5,11.5):
        lbox("Tourbillon_donjon_merlon",cx,cy,u,v,z+31,(3.4,2.4,3.2),tour_col,stone_dark,ang)
for v in (-3,3,9):
    for zz in (z+10,z+21):
        lbox("Tourbillon_donjon_meurtriere",cx,cy,-21.1,v,zz,(0.16,0.65,2.3),tour_col,window,ang)
# Tour ronde occidentale.
tx,ty=local(cx,cy,-34,-6,ang); tz=ground(tx,ty)-0.6
cylinder("Tourbillon_tour_ronde",tx,ty,tz,5.2,20,tour_col,stone_dark,32)
for i in range(10):
    a=i*math.tau/10
    box(f"Tourbillon_tour_ronde_merlon_{i}",(tx+4.7*math.cos(a),ty+4.7*math.sin(a),tz+20.8),(1.6,1.6,2.2),tour_col,stone_dark,a)
# Restes du logis et pignon en escalier visibles sur la photo.
lbox("Tourbillon_logis_ruine",cx,cy,17,8,z+6,(22,3,12),tour_col,stone_dark,ang)
for i,(u,h) in enumerate([(7,13),(12,16),(17,19),(22,16),(27,13)]):
    lbox(f"Tourbillon_pignon_{i}",cx,cy,u,8,z+h/2,(5.2,3,h),tour_col,stone_dark,ang)
for u in (12,17,22):
    lbox("Tourbillon_pignon_ouverture",cx,cy,u,6.42,z+8,(2.0,0.18,4.0),tour_col,window,ang)
lbox("Tourbillon_chapelle_ruine",cx,cy,24,-15,z+5,(19,12,10),tour_col,stone_dark,ang)
for u in (17,23,29):
    lbox("Tourbillon_chapelle_merlon",cx,cy,u,-15,z+11,(2.2,12.4,2.2),tour_col,stone_dark,ang)

# Majorie : silhouette principale et tours, précision limitée.
cx,cy=32,327; ang=math.radians(8); z=ground(cx,cy)-0.4
lbox("Majorie_corps_principal",cx,cy,0,0,z+9,(29,18,18),maj_col,stone_light,ang)
pitched_roof("Majorie_toit",cx,cy,0,0,z+18,31,20,6,maj_col,roof,ang)
for u in (-14,14):
    x,y=local(cx,cy,u,-8,ang)
    cylinder("Majorie_tour",x,y,z,4.5,21,maj_col,stone_light,24)
    for i in range(8):
        a=i*math.tau/8
        box("Majorie_tour_merlon",(x+4*math.cos(a),y+4*math.sin(a),z+21.8),(1.4,1.4,1.8),maj_col,stone_light,a)
for u in (-8,0,8):
    lbox("Majorie_fenetre",cx,cy,u,-9.1,z+11,(1.4,0.16,2.8),maj_col,window,ang)

# Caméras rapprochées réellement cadrées sur chaque monument.
def camera(name,pos,target,lens=52):
    obj=bpy.data.objects.get(name)
    if obj is None:
        obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        cam_col.objects.link(obj)
    obj.location=pos
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    obj.data.type="PERSP"; obj.data.lens=lens; obj.data.clip_end=20000
    return obj

cameras=[
    (camera("CAMERA_VALERE",(650,-160,820),(281,281,635),58),"SION_VALERE_DETAILS.png"),
    (camera("CAMERA_TOURBILLON",(850,210,840),(484,562,680),58),"SION_TOURBILLON_DETAILS.png"),
    (camera("CAMERA_MAJORIE",(190,100,650),(32,327,565),58),"SION_MAJORIE_DETAILS.png"),
]
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=32
scene.render.resolution_x=1500
scene.render.resolution_y=1100
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene["contenu"]="Map moderne : terrain, orthophoto, bâtiments, routes officielles et monuments détaillés"
scene["statut_monuments"]=STATUS
scene["routes_source"]="swissTLM3D, géométries officielles ; largeurs approximatives"
scene["photos_references"]="Valère © Giles Laurent CC BY-SA 4.0 ; Tourbillon © Kateryna Baiduzha CC BY-SA 4.0"
scene.camera=cameras[0][0]
scene.render.filepath=str(D/cameras[0][1])
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
for cam,filename in cameras:
    scene.camera=cam
    scene.render.filepath=str(D/filename)
    bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects.get("CAMERA_CENTRE") or cameras[0][0]
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),check_existing=False)
report={"routes":road_count,"objets_generiques_masques":len(masked),"objets_valere":len(val_col.objects),"objets_tourbillon":len(tour_col.objects),"objets_majorie":len(maj_col.objects),"statut":STATUS}
(D/"verification_details.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("DETAILS_TERMINES",json.dumps(report,ensure_ascii=False),flush=True)
