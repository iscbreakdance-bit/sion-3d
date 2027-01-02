"""Lecture seule : y a-t-il un volume au parking, à la passerelle et à l'extension de l'hôpital ?"""
import bpy
from mathutils import Vector

dg = bpy.context.evaluated_depsgraph_get()
for nom, x, y in (("parking_nord", 1890, 505), ("parking_sud", 1830, 455), ("passerelle", 1700, 500), ("extension", 1940, 305),
                  ("extension_ouest", 1900, 290), ("hopital_est", 1985, 340)):
    p, trouve = Vector((x, y, 3000)), []
    for _ in range(8):
        ok, ou, _n, _i, o, _m = bpy.context.scene.ray_cast(dg, p, Vector((0, 0, -1)))
        if not ok:
            break
        trouve.append((o.name[:30], o.users_collection[0].name, round(ou.z, 1)))
        p = ou + Vector((0, 0, -0.05))
        if "TERRAIN" in o.users_collection[0].name:
            break
    print("RAPPORT", nom, trouve, flush=True)
print("RESULTAT=OK", flush=True)
