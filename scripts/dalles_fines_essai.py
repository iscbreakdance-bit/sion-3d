"""Lecture seule : triangles de plancher OSM longs et fins (hauteur min < 2 m, plus long cote > 8 m), avec couverture par un batiment au-dessus."""
import sys, csv
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
import numpy as np
from mathutils.bvhtree import BVHTree
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
V=[];P=[];dec=0
for ob in col.objects:
    if ob.type!="MESH": continue
    me=ob.data; nv=len(me.vertices)
    if nv==0 or not len(me.polygons): continue
    nv0=int(ob["plancher_nv"]) if "plancher_nv" in ob.keys() else nv
    nf0=int(ob["plancher_nf"]) if "plancher_nf" in ob.keys() else len(me.polygons)
    co=np.empty(nv*3,dtype=np.float32); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    M=np.array(ob.matrix_world); co=co@M[:3,:3].T+M[:3,3]
    V.append(co[:nv0])
    for f in list(me.polygons)[:nf0]: P.append(tuple(i+dec for i in f.vertices))
    dec+=nv0
arbre=BVHTree.FromPolygons([tuple(v) for v in np.concatenate(V)],P)
haut=Vector((0,0,1)); rows=[]; tot=0
for o in col.objects:
    if o.type!="MESH" or "plancher_osm" not in o.keys(): continue
    nf=int(o["plancher_nf"]); me=o.data
    if len(me.polygons)<=nf: continue
    M=o.matrix_world
    for p in me.polygons:
        if p.index<nf: continue
        tot+=1
        vs=[M@me.vertices[i].co for i in p.vertices]
        if len(vs)!=3: continue
        e=[(vs[i]-vs[(i+1)%3]).length for i in range(3)]
        L=max(e); A=p.area
        h=2*A/L if L>0 else 0
        if L>8 and h<2:
            c=sum(vs,Vector())/3
            n=sum(1 for q in [c]+[(c+v)*0.5 for v in vs] if arbre.ray_cast(Vector((q.x,q.y,q.z+1)),haut,80.0)[0] is not None)
            rows.append((o.name,p.index-nf,round(L,1),round(h,2),round(A,1),n,round(c.x,1),round(c.y,1)))
out=Path(__file__).resolve().parent.parent/"07_SUIVI"/"planchers"/"triangles_fins.csv"
with open(out,"w",newline="") as fh:
    w=csv.writer(fh); w.writerow(["objet","tri","long","haut","aire","pts_couverts_sur4","x","y"]); w.writerows(sorted(rows,key=lambda r:-r[2]))
print("RAPPORT triangles",tot,"fins_longs",len(rows))
for k in range(5): print("RAPPORT couverts",k,"/4 :",sum(1 for r in rows if r[5]==k))
print("RAPPORT plus longs:",[ (r[2],r[3],r[5]) for r in sorted(rows,key=lambda r:-r[2])[:10]])
