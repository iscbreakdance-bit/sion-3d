"""Lecture seule : objets vus aux pixels de l'eau qui déborde (vue VIGNES_large)."""
import bpy
from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get()
o = bpy.data.objects["VIGNES"]
x, y = 603.0, 439.0
z = min(o.data.vertices, key=lambda p: (p.co.x - x) ** 2 + (p.co.y - y) ** 2).co.z
t = Vector((x, y, z)); pos = t + Vector((120, -380, 260)); q = (t - pos).to_track_quat("-Z", "Y")
for px, py in ((1420, 760), (1500, 700), (1330, 830), (1560, 540), (1290, 880)):
    d = q @ Vector(((px - 800) / 1600 * 36 / 40, (450 - py) / 1600 * 36 / 40, -1)).normalized()
    hit, loc, n, i, ob, _m = bpy.context.scene.ray_cast(dg, pos, d)
    if not hit: continue
    me = ob.data
    mat = me.materials[me.polygons[i].material_index].name if me.materials and i < len(me.polygons) else None
    h2 = bpy.context.scene.ray_cast(dg, loc + d * 0.05, d)
    print("RAPPORT", px, py, ob.name, [c.name for c in ob.users_collection], mat, tuple(round(v, 1) for v in loc), "| derrière:", h2[4].name if h2[0] else None, round((h2[1] - loc).length, 2) if h2[0] else None)
for c in ("29_OSM_COMMUNE",):
    print("RAPPORT objets", [(o.name, len(o.data.polygons)) for o in bpy.data.collections[c].objects if o.type == "MESH"])
