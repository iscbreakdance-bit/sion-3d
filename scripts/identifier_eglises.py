"""Lecture seule : objets vus à la tourelle de Saint-Théodule et aux piliers derrière la cathédrale."""
import bpy
from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get()
for nom, t, d, pix in (("tourelle", (-150, 232, 525), (-65, -60, 45), ((490, 263), (490, 285), (491, 320), (490, 420))),
                       ("piliers", (-122, 296, 530), (-75, -70, 55), ((605, 140), (620, 130), (572, 185), (606, 170), (325, 290), (275, 440)))):
    t = Vector(t); pos = t + Vector(d); q = (t - pos).to_track_quat("-Z", "Y")
    for px, py in pix:
        r = q @ Vector(((px - 500) / 1000 * 36 / 55, (350 - py) / 1000 * 36 / 55, -1)).normalized()
        o_ = pos
        while True:
            hit, loc, n, i, ob, _m = bpy.context.scene.ray_cast(dg, o_, r)
            if not hit or not (ob.hide_render or ob.type != "MESH"): break
            o_ = loc + r * 0.05
        if not hit: continue
        me = ob.data
        if ob.type != "MESH": print("RAPPORT", nom, px, py, ob.name, ob.type, tuple(round(v, 1) for v in loc)); continue
        mat = me.materials[me.polygons[i].material_index].name if me.materials and i < len(me.polygons) else None
        print("RAPPORT", nom, px, py, ob.name, mat, tuple(round(v, 1) for v in loc))
