"""Bâtiments officiels : sommets aberrants en altitude (barres diagonales).
Sans argument : rapport seul. Avec 'appliquer' : les faces fautives sont DÉPLACÉES (pas supprimées) dans l'objet
ANOMALIES_BATIMENTS (collection 43_ANOMALIES, masquée au rendu et à la vue), puis enregistrement."""
import sys
from pathlib import Path
import bpy, bmesh
sys.path.insert(0, str(Path(__file__).parent))
from commun import enregistrer, sol_bvh
import statistics
ECART = 80.0   # sommet à plus de 80 m de l'altitude médiane de son bâtiment = aberrant
appliquer = "appliquer" in sys.argv
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
fautifs = []
sol = sol_bvh()   # fonction z(x, y) -> altitude du terrain ou None
for o in col.objects:
    if o.type != "MESH": continue
    me = o.data; mw = o.matrix_world
    zl = [(mw @ v.co).z for v in me.vertices]
    if not zl or max(zl) - min(zl) < 300.0: continue   # un bâtiment réel ne fait pas 300 m de haut
    mauvais = set()
    for v, z in zip(me.vertices, zl):
        p = mw @ v.co
        zg = sol(p.x, p.y)
        if zg is not None and (z - zg < -40.0 or z - zg > 150.0): mauvais.add(v.index)
    if not mauvais: continue
    nf = [p.index for p in me.polygons if any(i in mauvais for i in p.vertices)]
    zs = [(mw @ me.vertices[i].co).z for i in mauvais]
    fautifs.append((o, nf))
    print("RAPPORT fautif", o.name[:40], "faces", len(nf), "/", len(me.polygons), "z[%.0f,%.0f]" % (min(zs), max(zs)))
print("RAPPORT objets fautifs", len(fautifs), "faces", sum(len(n) for _, n in fautifs))
if appliquer and fautifs:
    c = bpy.data.collections.get("43_ANOMALIES") or bpy.data.collections.new("43_ANOMALIES")
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    bm_out = bmesh.new()
    for o, nf in fautifs:
        mw = o.matrix_world
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        fs = [bm.faces[i] for i in nf]
        for f in fs:                                   # copie dans l'objet anomalies (coordonnées monde)
            vs = [bm_out.verts.new(mw @ v.co) for v in f.verts]
            try: bm_out.faces.new(vs)
            except ValueError: pass
        bmesh.ops.delete(bm, geom=fs, context="FACES")
        bm.to_mesh(o.data); bm.free(); o.data.update()
    me = bpy.data.meshes.new("ANOMALIES_BATIMENTS"); bm_out.to_mesh(me); bm_out.free()
    ob = bpy.data.objects.new("ANOMALIES_BATIMENTS", me); c.objects.link(ob)
    ob["note"] = "faces de 03_BATIMENTS_OFFICIELS_3D avec sommets à plus de 40 m sous ou 150 m au-dessus du terrain (barres diagonales), déplacées, non supprimées"
    ob.hide_render = True; ob.hide_viewport = True
    enregistrer(); print("RAPPORT enregistre anomalies", len(me.polygons))
