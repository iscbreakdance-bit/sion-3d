import bpy, bmesh, random
def etat(o):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bord=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    vol=bm.calc_volume(signed=True); nf=len(bm.faces); bm.free()
    return "f%d bord%d nonman%d vol%.0f"%(nf,bord,nm,vol)
for nom in ("03_BATIMENTS_OFFICIELS_3D","29_OSM_COMMUNE","06_VALERE_DETAILS","18_FACADES","27_CORRECTIONS"):
    c=bpy.data.collections[nom]; objs=[o for o in c.objects if o.type=="MESH"]
    tot=sum(len(o.data.polygons) for o in objs)
    print("RAPPORT",nom,len(objs),"faces",tot,"mods",sum(len(o.modifiers) for o in objs))
    for o in random.Random(3).sample(objs,min(4,len(objs))):
        print("RAPPORT   ",o.name[:40],len(o.data.polygons),etat(o),"mats",len(o.data.materials))
# gros objets 19
c=bpy.data.collections["19_NATURE_MOBILIER"]
from collections import Counter
print("RAPPORT 19 types",Counter(o.name.split("_")[0][:12] for o in c.objects).most_common(8))
