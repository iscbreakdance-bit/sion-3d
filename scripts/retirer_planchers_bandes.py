"""Retire les planchers OSM en forme de bande longue et fine (empreintes OSM très étroites qui relient des bâtiments).
Les triangles de plancher d'un objet (indices >= plancher_nf) sont regroupés par coordonnées (arrondi 1 cm) en empreintes ; pour chacune :
aire A, périmètre P (arêtes utilisées une seule fois), largeur w = 2A/P, longueur L ≈ P/2 − w. Retrait si w < 2,0 m et L/w > 5.
Garde-fous : arrêt sans rien changer si plus de 15 % des empreintes seraient retirées. Planchers de la géométrie (sans plancher_osm) non touchés.
Usage : retirer_planchers_bandes.py <essai|appliquer>"""
import sys
from pathlib import Path
import bpy, bmesh
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer
mode = sys.argv[-1]
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
K = lambda v: (round(v.co.x * 100), round(v.co.y * 100), round(v.co.z * 100))
total = retires = faces_ret = objets = vides = 0
plan = []
exemples = []
for o in col.objects:
    if o.type != "MESH" or "plancher_osm" not in o.keys(): continue
    nf = int(o["plancher_nf"]); me = o.data
    if len(me.polygons) <= nf: continue
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    fl = [f for f in bm.faces if f.index >= nf]
    pere = {}
    def trouve(a):
        while pere.setdefault(a, a) != a:
            pere[a] = pere[pere[a]]; a = pere[a]
        return a
    for f in fl:
        ks = [K(v) for v in f.verts]
        for k in ks[1:]: pere[trouve(k)] = trouve(ks[0])
    g = {}
    for f in fl: g.setdefault(trouve(K(f.verts[0])), []).append(f)
    mauvais = []
    for fs in g.values():
        total += 1
        A = sum(f.calc_area() for f in fs)
        ar = {}
        for f in fs:
            for e in f.edges:
                kk = tuple(sorted((K(e.verts[0]), K(e.verts[1]))))
                ar[kk] = ar.get(kk, 0) + 1; ar.setdefault(("L", kk), e.calc_length())
        P = sum(ar[("L", kk)] for kk, n in ar.items() if kk[0] != "L" and n == 1)
        if P <= 0: continue
        w = 2 * A / P; L = P / 2 - w
        if w < 2.0 and L / max(w, 1e-6) > 5:
            mauvais.append(fs)
            if len(exemples) < 5: exemples.append((o.name[-14:], round(w, 2), round(L, 1), round(A, 1)))
    if mauvais:
        idx = [f.index for fs in mauvais for f in fs]
        retires += len(mauvais); faces_ret += len(idx); objets += 1
        plan.append((o, idx, len(fl)))
    bm.free()
print("RAPPORT empreintes", total, "bandes", retires, "faces", faces_ret, "objets", objets, "exemples(nom,largeur,longueur,aire)", exemples)
if mode != "appliquer": print("RAPPORT essai : rien modifie"); sys.exit(0)
if retires > 0.15 * max(total, 1): print("RAPPORT ARRET : plus de 15 % a retirer, rien modifie"); sys.exit(0)
for (o, idx, nbfl) in plan:
    nv = int(o["plancher_nv"])
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in idx], context="FACES")
    bm.verts.index_update(); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index >= nv and not v.link_faces], context="VERTS")
    bm.to_mesh(o.data); bm.free(); o.data.update()
    if len(idx) >= nbfl:
        for k in ("plancher_osm", "plancher_nv", "plancher_nf"):
            if k in o.keys(): del o[k]
        vides += 1
print("RAPPORT retire bandes", retires, "faces", faces_ret, "objets_sans_plancher_osm", vides)
enregistrer(); print("RAPPORT enregistre sans bandes fines")
