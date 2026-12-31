"""Retire les triangles de plancher OSM qui depassent des batiments (aucun batiment au-dessus).
Pour chaque triangle de plancher OSM (faces >= plancher_nf), 4 points (centre + 3 points a mi-chemin du centre vers les sommets) partent
vers le haut (depart +1 m, portee 80 m) contre le maillage brut de 03_BATIMENTS_OFFICIELS_3D. Si aucun des 4 ne touche : triangle retire.
Arret sans rien modifier si plus de 15 % des triangles OSM seraient retires. Les sommets orphelins ajoutes (>= plancher_nv) sont retires.
Usage : retirer_planchers_depassants.py <essai|appliquer>"""
import sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer
mode = sys.argv[-1]
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
import numpy as np
from mathutils.bvhtree import BVHTree
V = []; P = []; dec = 0
for ob in col.objects:
    if ob.type != "MESH": continue
    me = ob.data; nv = len(me.vertices)
    if nv == 0 or not len(me.polygons): continue
    nv0 = int(ob["plancher_nv"]) if "plancher_nv" in ob.keys() else nv
    nf0 = int(ob["plancher_nf"]) if "plancher_nf" in ob.keys() else len(me.polygons)
    co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    V.append(co[:nv0])
    for f in list(me.polygons)[:nf0]:
        P.append(tuple(i + dec for i in f.vertices))
    dec += nv0
arbre = BVHTree.FromPolygons([tuple(v) for v in np.concatenate(V)], P)
print("RAPPORT bvh faces", len(P))
haut = Vector((0, 0, 1))
total = retires = objets = 0
a_supprimer = []
for o in col.objects:
    if o.type != "MESH" or "plancher_osm" not in o.keys(): continue
    nf = int(o["plancher_nf"]); me = o.data
    if len(me.polygons) <= nf: continue
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    fl = [f for f in bm.faces if f.index >= nf]
    mauvais = []
    for f in fl:
        total += 1
        c = f.calc_center_median()
        pts = [c] + [(c + v.co) * 0.5 for v in f.verts]
        if not any(arbre.ray_cast(Vector((p.x, p.y, p.z + 1.0)), haut, 80.0)[0] is not None for p in pts):
            mauvais.append(f.index)
    if mauvais:
        retires += len(mauvais); objets += 1
        a_supprimer.append((o, mauvais, len(fl)))
    bm.free()
print("RAPPORT triangles", total, "a_retirer", retires, "objets", objets)
if mode != "appliquer":
    print("RAPPORT essai : rien modifie"); sys.exit(0)
if retires > 0.15 * max(total, 1):
    print("RAPPORT ARRET : plus de 15 % a retirer, rien modifie"); sys.exit(0)
vides = 0
for (o, idx, nbfl) in a_supprimer:
    nv = int(o["plancher_nv"])
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in idx], context="FACES")
    bm.verts.index_update(); bm.verts.ensure_lookup_table()
    seuls = [v for v in bm.verts if v.index >= nv and not v.link_faces]
    bmesh.ops.delete(bm, geom=seuls, context="VERTS")
    bm.to_mesh(o.data); bm.free(); o.data.update()
    if len(idx) >= nbfl:
        for k in ("plancher_osm", "plancher_nv", "plancher_nf"):
            if k in o.keys(): del o[k]
        vides += 1
print("RAPPORT retire triangles", retires, "objets", objets, "sans_plancher_osm", vides)
enregistrer(); print("RAPPORT enregistre sans dalles depassantes")
