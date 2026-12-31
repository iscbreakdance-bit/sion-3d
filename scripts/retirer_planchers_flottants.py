"""Retire les planchers OSM qui flottent sans bâtiment au-dessus (faux positifs de planchers_osm.py).
Pour chaque objet avec propriété plancher_osm : les faces ajoutées (indices >= plancher_nf) sont regroupées en îlots (une empreinte = un îlot) ;
pour chaque îlot, des rayons vers le haut (départ +1 m, portée 80 m) partent du centre de ses triangles ; si moins de 20 % touchent un objet de
03_BATIMENTS_OFFICIELS_3D, l'îlot est supprimé. Les sommets sont ceux ajoutés (indices >= plancher_nv) donc rien d'autre n'est touché.
Si un objet n'a plus aucun plancher, ses propriétés plancher_* sont retirées. Les planchers issus de la géométrie (sans plancher_osm) ne sont pas touchés.
Usage : retirer_planchers_flottants.py <essai|appliquer>   (essai : rien d'enregistré)"""
import sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer
mode = sys.argv[-1]
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
noms = {o.name for o in col.objects}
import numpy as np
from mathutils.bvhtree import BVHTree
# arbre de recherche des bâtiments (maillage brut, sans les planchers ajoutés) : bien plus rapide que scene.ray_cast sur toute la scène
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

def ilots(faces):
    """îlots de faces reliées par un sommet commun (union-find sur les indices de sommets)."""
    pere = {}
    def trouve(a):
        while pere.setdefault(a, a) != a:
            pere[a] = pere[pere[a]]; a = pere[a]
        return a
    for f in faces:
        vs = [v.index for v in f.verts]
        for v in vs[1:]: pere[trouve(v)] = trouve(vs[0])
    g = {}
    for f in faces: g.setdefault(trouve(f.verts[0].index), []).append(f)
    return list(g.values())

total_ilots = retires = faces_retirees = objets_touches = objets_vides = 0
a_supprimer = []   # (objet, [indices de faces])
for o in col.objects:
    if o.type != "MESH" or "plancher_osm" not in o.keys(): continue
    nf = int(o["plancher_nf"]); nv = int(o["plancher_nv"])
    me = o.data
    if len(me.polygons) <= nf: continue
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    fl = [f for f in bm.faces if f.index >= nf]
    mauvais = []
    for il in ilots(fl):
        total_ilots += 1
        touche = 0
        for f in il:
            c = f.calc_center_median()
            h = arbre.ray_cast(Vector((c.x, c.y, c.z + 1.0)), Vector((0, 0, 1)), 80.0)
            if h[0] is not None: touche += 1
        if touche < 0.2 * len(il): mauvais.append(il)
    if mauvais:
        retires += len(mauvais)
        idx = [f.index for il in mauvais for f in il]
        faces_retirees += len(idx); objets_touches += 1
        a_supprimer.append((o, idx, len(fl)))
    bm.free()
print("RAPPORT ilots", total_ilots, "a_retirer", retires, "faces", faces_retirees, "objets", objets_touches)
if mode != "appliquer":
    print("RAPPORT essai : rien modifie"); sys.exit(0)
if retires > 0.25 * max(total_ilots, 1):
    print("RAPPORT ARRET : plus de 25 % a retirer, rien modifie"); sys.exit(0)
for (o, idx, nbfl) in a_supprimer:
    nf = int(o["plancher_nf"]); nv = int(o["plancher_nv"])
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    fs = [bm.faces[i] for i in idx]
    bmesh.ops.delete(bm, geom=fs, context="FACES")
    bm.verts.index_update(); bm.verts.ensure_lookup_table()
    seuls = [v for v in bm.verts if v.index >= nv and not v.link_faces]
    bmesh.ops.delete(bm, geom=seuls, context="VERTS")
    bm.to_mesh(o.data); bm.free(); o.data.update()
    if len(idx) >= nbfl:
        for k in ("plancher_osm", "plancher_nv", "plancher_nf"):
            if k in o.keys(): del o[k]
        objets_vides += 1
print("RAPPORT retire ilots", retires, "faces", faces_retirees, "objets_sans_plancher_osm", objets_vides)
enregistrer(); print("RAPPORT enregistre sans planchers flottants")
