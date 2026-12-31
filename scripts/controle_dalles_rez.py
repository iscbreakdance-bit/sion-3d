"""Contrôle (audit 28) : les dalles de 41_INTERIEURS traversent-elles des murs, façades ou arcades ?
Lecture seule, rien n'est enregistré. Usage : controle_dalles_rez.py <rapport.json>"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils.bvhtree import BVHTree

sortie = Path(sys.argv[-1]).resolve()
print("RAPPORT collections", [(c.name, len(c.all_objects)) for c in bpy.context.scene.collection.children])

me = bpy.data.objects["INT_PLANCHERS"].data
mw = bpy.data.objects["INT_PLANCHERS"].matrix_world
V = [mw @ v.co for v in me.vertices]
# morceaux connexes : une dalle = un morceau ; épaisseur 0,20 m = étage, autre = rez
par = list(range(len(V)))
def racine(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
faces = [list(p.vertices) for p in me.polygons]
for f in faces:
    for i in f[1:]: par[racine(i)] = racine(f[0])
zmin, zmax = {}, {}
for i, p in enumerate(V):
    r = racine(i); zmin[r] = min(zmin.get(r, p.z), p.z); zmax[r] = max(zmax.get(r, p.z), p.z)
rez = {r for r in zmin if abs((zmax[r] - zmin[r]) - 0.2) > 0.005}
# seul le dessus des dalles est testé (les flancs sont cachés dans le terrain)
dessus = [f for f in faces if racine(f[0]) in rez and all(abs(V[i].z - zmax[racine(f[0])]) < 1e-3 for i in f)]
bvd = BVHTree.FromPolygons([(p.x, p.y, p.z - 0.01) for p in V], dessus)

res = defaultdict(lambda: dict(croisements=0, objets=Counter()))
par_col = Counter()
for col in bpy.context.scene.collection.children:
    if col.name.startswith(("41_", "43_")) or col.hide_render: continue
    for o in col.all_objects:
        if o.type != "MESH" or o.hide_render or not o.data.polygons: continue
        m = o.matrix_world
        vs = [m @ v.co for v in o.data.vertices]
        # murs seulement : faces proches de la verticale
        R = m.to_3x3()
        fs = [list(p.vertices) for p in o.data.polygons if abs((R @ p.normal).normalized().z) < 0.5]
        if not fs: continue
        for i, _j in bvd.overlap(BVHTree.FromPolygons(vs, fs)):
            d = res[racine(dessus[i][0])]; d["croisements"] += 1; d["objets"][col.name + "/" + o.name] += 1
            par_col[col.name] += 1

liste = []
for r, d in res.items():
    pts = [V[i] for i in range(len(V)) if racine(i) == r]
    c = sum(pts, pts[0] * 0) / len(pts)
    liste.append(dict(x=round(c.x, 1), y=round(c.y, 1), z=round(zmax[r], 2), croisements=d["croisements"], objets=d["objets"].most_common(3)))
liste.sort(key=lambda q: -q["croisements"])
# parties visibles du dehors : sommets ou points de dessus sans aucun toit au-dessus et plus hauts que le terrain
from mathutils import Vector
from commun import sol_bvh
sol = sol_bvh()
bv, bf = [], []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].all_objects:
    n0 = len(bv); m = o.matrix_world
    bv.extend(m @ v.co for v in o.data.vertices); bf.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
bat = BVHTree.FromPolygons(bv, bf)
dehors = defaultdict(list)
for f in dessus:
    r = racine(f[0]); a, b, c = (V[i] for i in f[:3])
    for i in range(5):
        for j in range(5 - i):
            p = a + (b - a) * ((i + 0.33) / 5) + (c - a) * ((j + 0.33) / 5)
            t = sol(p.x, p.y)
            if bat.ray_cast(p + Vector((0, 0, 0.05)), Vector((0, 0, 1)))[0] is None and t is not None and t < p.z - 0.05:
                dehors[r].append(p)
expose = sorted(((len(v), r) for r, v in dehors.items()), reverse=True)
detail = [dict(x=round(dehors[r][0].x, 1), y=round(dehors[r][0].y, 1), z=round(dehors[r][0].z, 2), points=n) for n, r in expose]
sortie.with_name("dalles_rez_dehors.json").write_text(json.dumps(detail, indent=1))
print("RAPPORT dalles rez visibles dehors", len(expose), "points", sum(n for n, _ in expose), "les pires", [(d["x"], d["y"], d["points"]) for d in detail[:6]])
sortie.write_text(json.dumps(liste, ensure_ascii=False, indent=1))
print("RAPPORT dalles rez", len(rez), "traversant un mur", len(liste), "par collection", par_col.most_common(12))
