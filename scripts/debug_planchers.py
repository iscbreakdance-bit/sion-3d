"""Lecture seule : pourquoi les bords restent ouverts après plancher (6 premiers bâtiments)."""
import sys
from pathlib import Path
import bpy, bmesh
sys.path.insert(0, str(Path(__file__).parent))
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
objs = [o for o in col.objects if o.type == "MESH" and len(o.data.polygons)][:6]
for o in objs:
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.01)
    zs = [v.co.z for v in bm.verts]; zc = sum(zs)/len(zs)
    bord = [e for e in bm.edges if e.is_boundary]
    nm = [e for e in bm.edges if len(e.link_faces) > 2]
    bz = [ (e.verts[0].co.z+e.verts[1].co.z)/2 for e in bord]
    print("RAPPORT", o.name[-8:], "faces", len(bm.faces), "zmin %.1f zmax %.1f zc %.1f" % (min(zs), max(zs), zc),
          "bord", len(bord), "bord z min %.1f max %.1f" % ((min(bz), max(bz)) if bz else (0,0)), "nonmanifold", len(nm),
          "mods", [m.name for m in o.modifiers])
    # boucles
    res = bmesh.ops.holes_fill(bm, edges=bord, sides=2000)
    out = []
    for f in res["faces"]:
        f.normal_update(); c = f.calc_center_median()
        out.append((len(f.verts), round(f.normal.z, 2), round(c.z - zc, 1)))
    print("RAPPORT   remplis", out[:12])
    bm.free()
