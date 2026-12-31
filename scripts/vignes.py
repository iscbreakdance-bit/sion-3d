"""Collection 47_VIGNES : rangs de vigne et murets dans un rayon de 2,5 km du centre.
Parcelles © contributeurs OpenStreetMap ; orientation et écartement mesurés sur SWISSIMAGE (© swisstopo) quand le pic est net,
sinon SUPPOSÉS (rangs dans la pente, 2 m). Murets SUPPOSÉS sur les bords bas des parcelles en pente. Relançable, enregistre.
Préalable : vignes_parcelles.py"""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh

NOM = "47_VIGNES"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
sol = sol_bvh()
v, f = [], []
for c in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS", "36_ROUTES_FUSION", "14_CHEMINS_SECTEUR", "05_ROUTES_SWISSTLM3D"):
    for o in bpy.data.collections[c].all_objects:
        if o.type != "MESH": continue
        n0 = len(v); m = o.matrix_world
        v.extend(m @ p.co for p in o.data.vertices); f.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
dur = BVHTree.FromPolygons(v, f); del v, f

M = [couleur("Vigne feuillage", (0.07, 0.12, 0.022), 0.95, variation=0.45, echelle=0.6), couleur("Vigne muret pierre", (0.30, 0.27, 0.21), 0.95, variation=0.35, echelle=1.2)]
V, F, I = [], [], []
def face(pts, m):
    n = len(V); V.extend(pts); F.append(list(range(n, n + len(pts)))); I.append(m)
def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: d = not d
    return d

nb = mes = rangs = murets = 0
for q in json.loads((ICI.parent / "07_SUIVI/vignes_parcelles.json").read_text()):
    if math.hypot(*q["c"]) > 2500 or q["aire"] < 100: continue
    r = [Vector(p) for p in q["p"]]
    c = Vector(q["c"])
    h = [sol(c.x + dx, c.y + dy) for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8))]
    grad = Vector(((h[0] - h[1]) / 16, (h[2] - h[3]) / 16)) if None not in h else Vector((0, 0))
    if "angle" in q:
        angle, pas = q["angle"], q["pas"]; mes += 1
    else:
        angle, pas = math.atan2(grad.y, grad.x), 2.0
    nb += 1
    u = Vector((math.cos(angle), math.sin(angle))); w = Vector((-u.y, u.x))
    pu = [(p.dot(u), p.dot(w)) for p in r]
    t = min(b for _, b in pu) + pas / 2
    while t < max(b for _, b in pu):
        xs = sorted(a0 + (a1 - a0) * (t - b0) / (b1 - b0) for (a0, b0), (a1, b1) in zip(pu, pu[1:] + pu[:1]) if (b0 > t) != (b1 > t))
        for s0, s1 in zip(xs[::2], xs[1::2]):
            s0, s1 = s0 + 0.6, s1 - 0.6
            if s1 - s0 < 2: continue
            n = max(1, math.ceil((s1 - s0) / 7))
            pts = [u * (s0 + (s1 - s0) * k / n) + w * t for k in range(n + 1)]
            zs = [sol(p.x, p.y) for p in pts]
            for k in range(n):
                a, b, za, zb = pts[k], pts[k + 1], zs[k], zs[k + 1]
                if za is None or zb is None: continue
                m = (a + b) / 2
                if dur.ray_cast(Vector((m.x, m.y, max(za, zb) + 30)), Vector((0, 0, -1)), 32)[0] is not None: continue
                for cote in (-0.35, 0.35):
                    face([(a.x + w.x * cote, a.y + w.y * cote, za + 0.35), (b.x + w.x * cote, b.y + w.y * cote, zb + 0.35),
                          (b.x, b.y, zb + 1.15), (a.x, a.y, za + 1.15)], 0)
                rangs += 1
        t += pas
    if grad.length < 0.2: continue
    bas = -grad.normalized()
    for a, b in zip(r, r[1:] + r[:1]):
        e = b - a
        if e.length < 3: continue
        e.normalize(); nrm = Vector((e.y, -e.x))
        if dedans((a + b) / 2 + nrm * 0.5, r): nrm = -nrm
        if nrm.dot(bas) < 0.7: continue
        n = max(1, math.ceil((b - a).length / 5))
        pts = [a.lerp(b, k / n) for k in range(n + 1)]
        zs = [sol(p.x, p.y) for p in pts]
        for k in range(n):
            p0, p1, z0, z1 = pts[k], pts[k + 1], zs[k], zs[k + 1]
            if z0 is None or z1 is None: continue
            m = (p0 + p1) / 2
            if dur.ray_cast(Vector((m.x, m.y, max(z0, z1) + 30)), Vector((0, 0, -1)), 32)[0] is not None: continue
            d = nrm * 0.2
            coin = lambda p, z, s: (p.x + d.x * s, p.y + d.y * s, z)
            face([coin(p0, z0 - 0.6, 1), coin(p1, z1 - 0.6, 1), coin(p1, z1 + 0.9, 1), coin(p0, z0 + 0.9, 1)], 1)
            face([coin(p0, z0 + 0.9, 1), coin(p1, z1 + 0.9, 1), coin(p1, z1 + 0.9, -1), coin(p0, z0 + 0.9, -1)], 1)
            face([coin(p1, z1 - 0.6, -1), coin(p0, z0 - 0.6, -1), coin(p0, z0 + 0.9, -1), coin(p1, z1 + 0.9, -1)], 1)
            murets += 1
maillage(col, "VIGNES", V, F, M, I)
print("RAPPORT parcelles", nb, "orientation mesurée", mes, "tronçons de rang", rangs, "tronçons de muret", murets, "faces", len(F))
enregistrer()
print("RAPPORT enregistré")
