"""Lecture seule : sol (terrains) et bâtiments, pour décider de l'épaisseur."""
import bpy, bmesh
from mathutils import Vector
print("RAPPORT collections")
for c in bpy.data.collections:
    n = len(c.objects)
    if n:
        print("RAPPORT  ", c.name, n, c.hide_viewport, c.hide_render)
for nom in ("13_TERRAIN_SECTEUR_1M","01_TERRAIN_PHOTO_ACTUEL"):
    c = bpy.data.collections.get(nom)
    if not c: print("RAPPORT absent", nom); continue
    for o in c.objects:
        if o.type!="MESH": continue
        me=o.data
        zs=[(o.matrix_world@v.co).z for v in me.vertices]
        xs=[(o.matrix_world@v.co).x for v in me.vertices]; ys=[(o.matrix_world@v.co).y for v in me.vertices]
        bm=bmesh.new(); bm.from_mesh(me)
        bord=sum(1 for e in bm.edges if e.is_boundary); bm.free()
        print("RAPPORT terrain",nom,o.name,"v",len(me.vertices),"f",len(me.polygons),"bord",bord,
              "x[%.0f,%.0f] y[%.0f,%.0f] z[%.1f,%.1f]"%(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)),"mats",len(me.materials), "mods",[m.type for m in o.modifiers])
# bâtiments : échantillon
import random
for c in bpy.data.collections:
    if any(k in c.name.upper() for k in ("BATIMENT","MAISON","VIEILLE","MODERNE","IMMEUBLE")):
        objs=[o for o in c.objects if o.type=="MESH"]
        print("RAPPORT bat",c.name,len(objs))
        for o in random.Random(1).sample(objs,min(3,len(objs))):
            me=o.data; zs=[(o.matrix_world@v.co).z for v in me.vertices]
            bm=bmesh.new(); bm.from_mesh(me); bord=sum(1 for e in bm.edges if e.is_boundary); bm.free()
            print("RAPPORT   ",o.name,"v",len(me.vertices),"f",len(me.polygons),"bord",bord,"z[%.1f,%.1f]"%(min(zs),max(zs)))
