"""Lecture seule : objets vus sur les voies (caméra COUR_DE_GARE) et ce qu'il y a sous eux."""
import bpy, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import sol_bvh
sol = sol_bvh(); dg = bpy.context.evaluated_depsgraph_get()
t = Vector((125, -385, sol(125, -385) + 4)); pos = t + Vector((-60, -260, 190))
q = (t - pos).to_track_quat("-Z", "Y")
for px, py in ((597, 540), (848, 503), (270, 670), (450, 683), (618, 688), (1033, 500)):
    d = q @ Vector(((px - 800) / 1600 * 36 / 40, (450 - py) / 1600 * 36 / 40, -1)).normalized()
    hit, loc, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, pos, d)
    if not hit: print("RAPPORT", px, py, None); continue
    h2 = bpy.context.scene.ray_cast(dg, loc + Vector((0, 0, -3)), Vector((0, 0, -1)))
    print("RAPPORT", px, py, ob.name, [c.name for c in ob.users_collection], tuple(round(v, 1) for v in loc), "dessous:", h2[4].name if h2[0] else None, round(loc.z - h2[1].z, 1) if h2[0] else None)
