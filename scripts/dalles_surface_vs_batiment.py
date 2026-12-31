"""Critere surface dalle vs batiment (LECTURE SEULE : rien n'est modifie ni enregistre).
Pour chaque empreinte de plancher OSM (triangles regroupes par coordonnees arrondies au cm), calcule :
  A = surface de la dalle (m2), couverture = part de la surface qui a un batiment au-dessus (4 points par triangle, pondere par la surface des triangles).
Une dalle est 'depassante' si couverture < SEUIL (0.6 par defaut) : plus de 40 % de sa surface sort du batiment.
Ecrit la liste complete dans 07_SUIVI/planchers/dalles_depassantes.csv et un histogramme dans le log."""
import sys, csv
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer
APPLIQUER = sys.argv[-1] == 'appliquer'
A_SUPP = {}
import numpy as np
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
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
lignes = []
for o in col.objects:
    if o.type != "MESH" or "plancher_osm" not in o.keys(): continue
    nf = int(o["plancher_nf"]); me = o.data
    if len(me.polygons) <= nf: continue
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    M = o.matrix_world
    groupes = {}
    for f in bm.faces:
        if f.index < nf: continue
        cle = tuple(sorted((round(v.co.x, 2), round(v.co.y, 2)) for v in f.verts))
        # empreinte = triangles reliés par coordonnees : union-find sur coordonnees
        groupes.setdefault(f.index, f)
    # union-find sur les coordonnees des sommets
    pere = {}
    def trouve(a):
        while pere.setdefault(a, a) != a:
            pere[a] = pere[pere[a]]; a = pere[a]
        return a
    fl = [f for f in bm.faces if f.index >= nf]
    cles = lambda f: [(round(v.co.x, 2), round(v.co.y, 2)) for v in f.verts]
    for f in fl:
        c = cles(f)
        for k in c[1:]: pere[trouve(k)] = trouve(c[0])
    emp = {}
    for f in fl: emp.setdefault(trouve(cles(f)[0]), []).append(f)
    for fs in emp.values():
        A = cov = 0.0; cx = cy = 0.0
        for f in fs:
            a = f.calc_area(); A += a
            c = f.calc_center_median()
            pts = [c] + [(c + v.co) * 0.5 for v in f.verts]
            n = 0
            for p in pts:
                w = M @ Vector((p.x, p.y, p.z + 1.0))
                if arbre.ray_cast(w, haut, 80.0)[0] is not None: n += 1
            cov += a * n / 4.0
            cw = M @ c; cx += cw.x * a; cy += cw.y * a
        if A <= 0: continue
        if cov / A < 0.6: A_SUPP.setdefault(o.name, []).extend(f.index for f in fs)
        lignes.append((o.name, len(fs), round(A, 1), round(cov / A, 3), round(cx / A, 1), round(cy / A, 1)))
    bm.free()
SEUIL = 0.6
out = ICI.parent / "07_SUIVI" / "planchers" / "dalles_depassantes.csv"
with open(out, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["objet", "triangles", "surface_m2", "couverture", "x", "y"])
    for l in sorted(lignes, key=lambda l: l[3]): w.writerow(l)
cov = np.array([l[3] for l in lignes]); sur = np.array([l[2] for l in lignes])
print("RAPPORT empreintes", len(lignes), "surface_totale_m2", round(float(sur.sum())))
for a, b in [(0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)]:
    m = (cov >= a) & (cov < b)
    print("RAPPORT couverture %.1f-%.1f : %d empreintes, %d m2" % (a, b, m.sum(), sur[m].sum()))
m = cov < SEUIL
print("RAPPORT depassantes (couverture <", SEUIL, ") :", int(m.sum()), "empreintes", int(sur[m].sum()), "m2", "triangles", int(sum(l[1] for l in lignes if l[3] < SEUIL)))
print("RAPPORT lecture seule : rien modifie")

if APPLIQUER:
    tot = sum(len(v) for v in A_SUPP.values())
    nbtri = sum(l[1] for l in lignes)
    if tot > 0.05 * nbtri:
        print("RAPPORT ARRET : plus de 5 % a retirer, rien modifie"); sys.exit(0)
    for nom, idx in A_SUPP.items():
        o = bpy.data.objects[nom]; nv = int(o["plancher_nv"]); nf = int(o["plancher_nf"])
        nbfl = len(o.data.polygons) - nf
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in idx], context="FACES")
        bm.verts.index_update(); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index >= nv and not v.link_faces], context="VERTS")
        bm.to_mesh(o.data); bm.free(); o.data.update()
        if len(idx) >= nbfl:
            for k in ("plancher_osm", "plancher_nv", "plancher_nf"):
                if k in o.keys(): del o[k]
    print("RAPPORT retire triangles", tot, "objets", len(A_SUPP))
    enregistrer(); print("RAPPORT enregistre sans dalles depassantes (surface)")
