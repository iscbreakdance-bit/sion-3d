"""Lecture seule : pourquoi 325 bâtiments n'ont pas de boucle basse fermée (échantillon de 40)."""
import sys, collections
from pathlib import Path
import bpy, bmesh
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
sans = [o for o in col.objects if o.type == "MESH" and "plancher_nv" not in o.keys()]
print("RAPPORT sans plancher", len(sans), "dont sans faces", sum(1 for o in sans if not len(o.data.polygons)))
sans = [o for o in sans if len(o.data.polygons)]
for tol in (0.01, 0.1, 0.3):
    cnt = collections.Counter()
    for o in sans[::8][:40]:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=tol)
        bas = []
        for e in bm.edges:
            if not e.is_boundary: continue
            f = e.link_faces[0]
            if abs(f.normal.z) > 0.5: continue
            a, b = e.verts[0].co, e.verts[1].co
            if abs(a.z-b.z) > 0.35*(a-b).length: continue
            if f.calc_center_median().z < (a.z+b.z)/2+0.01: continue
            bas.append(e)
        ok = True
        while ok:
            deg = collections.Counter(v.index for e in bas for v in e.verts)
            g = [e for e in bas if deg[e.verts[0].index] >= 2 and deg[e.verts[1].index] >= 2]
            ok = len(g) != len(bas); bas = g
        deg = collections.Counter(v.index for e in bas for v in e.verts)
        cnt["avec_aretes_basses"] += bool(bas); cnt["deg>2"] += any(d > 2 for d in deg.values())
        cnt["murs"] += any(abs(f.normal.z) <= 0.5 for f in bm.faces)
        cnt["faces<=12"] += len(bm.faces) <= 12
        bm.free()
    print("RAPPORT tol", tol, dict(cnt), "sur", len(sans[::8][:40]))
for o in sans[::40][:6]:
    print("RAPPORT ex", o.name[-8:], "faces", len(o.data.polygons), "mods", [m.name for m in o.modifiers])
