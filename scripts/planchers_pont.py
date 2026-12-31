"""Lecture seule : combien des 325 bâtiments sans plancher obtiennent un contour bas fermé si on comble les petits trous (écart max testé : 2, 5, 10 m) ?"""
import collections
import bpy, bmesh
from mathutils import kdtree
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
sans = [o for o in col.objects if o.type == "MESH" and "plancher_nv" not in o.keys() and len(o.data.polygons)]

def contours(me, gap, tol_h=0.5):
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.01)
    bas = []
    for e in bm.edges:
        if not e.is_boundary: continue
        f = e.link_faces[0]
        if abs(f.normal.z) > 0.5: continue
        a, b = e.verts[0].co, e.verts[1].co
        if abs(a.z - b.z) > tol_h * (a - b).length: continue
        if f.calc_center_median().z < (a.z + b.z) / 2 + 0.01: continue
        bas.append(e)
    n0 = len(bas)
    if gap > 0 and bas:
        deg = collections.Counter(v.index for e in bas for v in e.verts)
        fins = [v for e in bas for v in e.verts if deg[v.index] == 1]
        fins = list({v.index: v for v in fins}.values())
        if len(fins) >= 2:
            kd = kdtree.KDTree(len(fins))
            for i, v in enumerate(fins): kd.insert(v.co, i)
            kd.balance(); pris = set()
            paires = []
            for i, v in enumerate(fins):
                for co, j, d in kd.find_range(v.co, gap):
                    if j > i: paires.append((d, i, j))
            for d, i, j in sorted(paires):
                if i in pris or j in pris: continue
                pris.add(i); pris.add(j)
                try: bas.append(bm.edges.new((fins[i], fins[j])))
                except ValueError: pass
    ok = True
    while ok:
        deg = collections.Counter(v.index for e in bas for v in e.verts)
        g = [e for e in bas if deg[e.verts[0].index] >= 2 and deg[e.verts[1].index] >= 2]
        ok = len(g) != len(bas); bas = g
    res = 0
    if bas:
        try:
            r = bmesh.ops.holes_fill(bm, edges=bas, sides=2000)
            res = sum(1 for f in r["faces"] if (f.normal_update() or True) and abs(f.normal.z) > 0.7)
        except Exception: res = 0
    bm.free(); return n0, res

for gap in (0, 2, 5, 10):
    avec = faces = 0
    for o in sans:
        n0, r = contours(o.data, gap)
        avec += r > 0; faces += r
    print("RAPPORT gap", gap, "avec plancher", avec, "sur", len(sans), "faces", faces)
