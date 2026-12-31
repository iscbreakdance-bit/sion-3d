"""Lecture seule : les 325 sans plancher sont-ils déjà fermés ou ont-ils des bords libres ailleurs ?"""
import collections
import bpy, bmesh
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
sans = [o for o in col.objects if o.type == "MESH" and "plancher_nv" not in o.keys() and len(o.data.polygons)]
tot = collections.Counter()
for o in sans[::4][:80]:
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.01)
    bord = [e for e in bm.edges if e.is_boundary]
    bas = sum(f.calc_area() for f in bm.faces if f.normal.z < -0.7)
    haut = sum(f.calc_area() for f in bm.faces if f.normal.z > 0.7)
    zs = [v.co.z for v in bm.verts]; zmin = min(zs)
    bordbas = [e for e in bord if max(e.verts[0].co.z, e.verts[1].co.z) < zmin + 1.0]
    tot["ferme_total"] += not bord; tot["a_face_bas"] += bas > 1.0; tot["bord_bas"] += bool(bordbas)
    tot["bord_haut_seul"] += bool(bord) and not bordbas
    tot["n"] += 1
    if tot["n"] <= 8: print("RAPPORT ex", o.name[-8:], "f", len(bm.faces), "bord", len(bord), "bordbas", len(bordbas), "aire bas %.0f haut %.0f" % (bas, haut))
    bm.free()
print("RAPPORT", dict(tot))
