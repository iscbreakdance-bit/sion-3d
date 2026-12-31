"""Compléments d'après RECHERCHE_2026-12-23_monuments.md (photos Commons : EpsilonEridani, Zairon, Ark001, Pymouss,
CC BY-SA ; formes et couleurs jugées à l'œil, cotes SUPPOSÉES). Palais du Gouvernement, Saint-Théodule, tour de la
cathédrale ; retire aussi les contreforts isolés (détachés de tout mur). Collection 48_MONUMENTS_DETAILS. Relançable."""
from pathlib import Path
import math, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import collection, couleur, enregistrer, ilots, maillage, sol_bvh

NOM = "48_MONUMENTS_DETAILS"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = collection(NOM)
src = (ICI / "details_monuments.py").read_text()
exec(src[src.index('BAT = bpy.data.collections'):src.index('# ---------------------------------------------------------------- Cathédrale')])
for nom, rgb in (("ocre", (0.55, 0.34, 0.10)), ("rose pale", (0.72, 0.55, 0.48)), ("fleche", (0.17, 0.05, 0.03)),
                 ("fer", (0.012, 0.012, 0.014)), ("drapeau rouge", (0.45, 0.012, 0.01)), ("bulbe", (0.11, 0.055, 0.025))):
    M[nom] = couleur("Monument2 " + nom, rgb, variation=0.08)
X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))
dg = bpy.context.evaluated_depsgraph_get()
def dessus(x, y):
    hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((x, y, 800)), Vector((0, 0, -1)))
    return loc.z if hit else None
def croix(mat, p, h):
    boite(M[mat], p + HAUT * (h / 2) - Y * 0.05, X, Y, h * 0.09, h, 0.1)
    boite(M[mat], p + HAUT * (h * 0.68) - Y * 0.05, X, Y, h * 0.5, h * 0.09, 0.1)

# ------------------------------------------------ contreforts isolés (détails précédents)
otes = 0
for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("Monuments_") or o.name in bpy.data.collections["21_DETAILS_MONUMENTS"].objects)]:
    bm = bmesh.new(); bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    parent = list(range(len(bm.verts)))
    def rac(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    pos = {}
    for v in bm.verts:
        k = tuple(round(c, 2) for c in v.co)
        if k in pos: parent[rac(v.index)] = rac(pos[k])
        else: pos[k] = v.index
    for f in bm.faces:
        for v in f.verts[1:]: parent[rac(v.index)] = rac(f.verts[0].index)
    blocs = {}
    for v in bm.verts: blocs.setdefault(rac(v.index), []).append(v)
    sup = []
    for vs in blocs.values():
        xs, ys, zs = [v.co.x for v in vs], [v.co.y for v in vs], [v.co.z for v in vs]
        c = Vector((sum(xs) / len(xs), sum(ys) / len(ys), 0))
        if math.dist(c.xy, (-122, 292)) > 45 or max(zs) - min(zs) < 4.5 or max(max(xs) - min(xs), max(ys) - min(ys)) > 1.8:
            continue
        essais = [MONDE.find_nearest(Vector((c.x, c.y, min(zs) + (max(zs) - min(zs)) * t)), 1.2)[0] is not None for t in (0.2, 0.5, 0.8)]
        # 7 blocs derrière la cathédrale vus détachés au rendu (ils frôlent un autre bâtiment, l'essai ci-dessus les gardait)
        if sum(essais) < 2 or math.dist(c.xy, (-101, 303)) < 7: sup.extend(vs); otes += 1
    bmesh.ops.delete(bm, geom=sup, context="VERTS")
    bm.to_mesh(o.data); bm.free()

# ------------------------------------------------ Saint-Théodule
ouest = [m for m in murs(-153, 230, 22, 505) if m[5] - m[4] > 7 and m[7] - m[6] > 9 and m[1].x < -0.8]
aire, n, u, d, s0, s1, z0, z1 = min(ouest, key=lambda m: (m[1] * m[3] + m[2] * ((m[4] + m[5]) / 2) - Vector((-168, 227, 0))).xy.length)
milieu = n * d + u * ((s0 + s1) / 2); large = s1 - s0
pied = max(z0, sol_bvh()((milieu + n * 2).x, (milieu + n * 2).y))
pignon = pied + 14.0
boite(M["gris"], milieu + HAUT * (pied + 13.6), u, n, large * 0.98, 0.35, 0.3)          # corniche
disque("gris", milieu + HAUT * min(z1 - 2.0, pied + 15.6), u, n, 0.6, 0.06)             # oculus
disque("vitrail", milieu + HAUT * min(z1 - 2.0, pied + 15.6), u, n, 0.42, 0.09)
croix("fer", milieu + HAUT * z1 + n * 0.2, 1.6)
pts = [o.matrix_world @ o.data.vertices[i].co for o, p in faces_pres(-161, 222.5, 4, 530) for i in p.vertices]
pts = [q for q in pts if math.dist(q.xy, (-161, 222.5)) < 2.8]
sommet = max(pts, key=lambda q: q.z)
revolution("fer", sommet - HAUT * 0.1, [(0.04, 0), (0.28, 0.3), (0.04, 0.6)], 8)
croix("fer", sommet + HAUT * 0.45, 1.5)
print("RAPPORT tourelle", [round(v, 1) for v in sommet])
# clocheton : posé sur le point le plus haut du toit de l'église
haut_pts = [o.matrix_world @ v.co for o, p in faces_pres(-145, 236, 17) for v in (o.data.vertices[i] for i in p.vertices)]
top = max(haut_pts, key=lambda q: q.z)
pres = [q for q in haut_pts if (q.xy - top.xy).length < 3 and q.z > top.z - 0.4]
top = Vector((sum(q.x for q in pres) / len(pres), sum(q.y for q in pres) / len(pres), top.z))
revolution("bulbe", top, [(1.1, 0), (0.95, 0.4), (1.45, 1.2), (1.3, 1.9), (0.5, 2.5), (0.25, 3.1), (0.45, 3.4), (0.05, 4.1)], 12)
croix("fer", top + HAUT * 4.0, 1.4)

# ------------------------------------------------ cathédrale : 4 arcs au dernier niveau, flèche brun-rouge
coins = [Vector(c) for c in ((-150.6, 279.5), (-145.9, 270.1), (-136.5, 274.7), (-141.2, 284.1))]
axe = sum(coins, Vector((0, 0))) / 4
pierre_tour = couleur("Monument2 pierre tour", (0.34, 0.28, 0.20), variation=0.2, echelle=1.2)
M["tour"] = pierre_tour
for a, b in zip(coins, coins[1:] + coins[:1]):
    m2 = (a + b) / 2
    nn = Vector((*(m2 - axe), 0)).normalized(); uu = Vector((-nn.y, nn.x, 0))
    c = Vector((m2.x, m2.y, 540.0)) + nn * 0.12
    boite(M["tour"], c, uu, nn, 5.6, 3.7, 0.02)
    for i in range(4):
        baie(c + uu * ((i - 1.5) * 1.25) + nn * 0.02, uu, nn, 0.8, 3.0)
peintes = 0
for o, p in list(faces_pres(axe.x, axe.y, 6.5, 548.2)):
    if p.normal.z > -0.1:
        if M["fleche"].name not in o.data.materials: o.data.materials.append(M["fleche"])
        p.material_index = o.data.materials.find(M["fleche"].name); peintes += 1

# ------------------------------------------------ Palais du Gouvernement
s = (ICI / "majorie_planta_casino.py").read_text()
s = s[s.index("def facade_de("):s.index("# ---------------------------------------------------------------- Palais du Gouvernement")]
sol = sol_bvh()
exec(s)
milieu, u, n, large, pied, haut, plan = facade_de(-178, 199, 30, -X, 14)
toit = pied + min(haut - pied, 14.0)
def pan(mat, s_a, s_b, z_a, z_b, dec):
    poly(M[mat], [milieu + u * a + HAUT * z + n * dec for a, z in ((s_a, z_a), (s_b, z_a), (s_b, z_b), (s_a, z_b))])
pan("rose pale", -large / 2, large / 2, pied + 4.0, toit, 0.03)
for p in (-large / 2 + 0.35, -4.9, 4.9, large / 2 - 0.35):
    boite(M["ocre"], milieu + u * p + HAUT * ((pied + 4.0 + toit) / 2) + n * 0.04, u, n, 0.55, toit - pied - 4.0, 0.08)
z = pied + 4.45
boite(M["pierre"], milieu + HAUT * z + n * 0.1, u, n, 5.0, 0.18, 0.8)                    # balcon central
for i in range(17):
    boite(M["fer"], milieu + u * (-2.4 + i * 0.3) + HAUT * (z + 0.6) + n * 0.82, u, n, 0.05, 1.0, 0.05)
boite(M["fer"], milieu + HAUT * (z + 1.12) + n * 0.82, u, n, 4.9, 0.07, 0.07)
mat0 = milieu + HAUT * (toit + 2.8) + n * 0.3
boite(M["fer"], mat0 + HAUT * 2.0, u, n, 0.1, 4.0, 0.1)
for k, c in ((0.55, "blanc"), (1.65, "drapeau rouge")):
    boite(M[c], mat0 + u * k + HAUT * 3.3, u, n, 1.1, 1.3, 0.03)

for mat, (v, f) in sacs.items():
    maillage(col, "M2_" + mat.name, v, f, [mat], [0] * len(f))
print("RAPPORT contreforts isolés retirés", otes, "| faces de flèche peintes", peintes, "| clocheton", [round(v) for v in top], "| palais", round(large, 1))
enregistrer()
print("RAPPORT enregistré")
