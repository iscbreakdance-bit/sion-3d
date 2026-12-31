"""Lecture seule : quels objets et matériaux voit-on aux pixels donnés d'une caméra ?
Usage : identifier_pixel.py px,py pz… (caméra SION_tourbillon, image 1600x900)"""
import sys
import bpy
from mathutils import Vector
pos, but, lens = Vector((640, 370, 740)), Vector((470, 555, 655)), 55
q = (but - pos).to_track_quat("-Z", "Y")
dg = bpy.context.evaluated_depsgraph_get()
for a in [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"]:
    px, py = map(float, a.split(","))
    d = q @ Vector(((px - 800) / 1600 * 36 / lens, (450 - py) / 1600 * 36 / lens, -1)).normalized()
    hit, loc, _n, idx, ob, _m = bpy.context.scene.ray_cast(dg, pos, d)
    mat = None
    if hit:
        me = ob.evaluated_get(dg).data
        if me.materials and idx < len(me.polygons): mat = getattr(me.materials[me.polygons[idx].material_index], "name", None)
    print("RAPPORT pixel", a, ob.name if hit else None, [c.name for c in ob.users_collection] if hit else None, mat, tuple(round(v, 1) for v in loc) if hit else None)
