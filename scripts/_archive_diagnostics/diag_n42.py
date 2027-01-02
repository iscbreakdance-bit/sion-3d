"""Lecture seule, sans rendu : pourquoi la façade du Grand-Pont n° 42 est-elle nue ? Rien n'est enregistré.
Liste les objets proches de la façade (collection, visibilité, faces) et les surfaces touchées depuis la rue."""
from collections import Counter

import bpy
from mathutils import Vector

ouest, est = -25.5, -13.0
bas, haut = 392.0, 420.0
lc_exclues = set()


def parcours(lc):
    for e in lc.children:
        if e.exclude or e.hide_viewport or e.collection.hide_render:
            lc_exclues.add(e.collection.name)
        parcours(e)


parcours(bpy.context.view_layer.layer_collection)
print("RAPPORT collections cachées", sorted(lc_exclues), flush=True)
for o in bpy.data.objects:
    if o.type != "MESH" or not o.data.polygons:
        continue
    mw = o.matrix_world
    bb = [mw @ Vector(c) for c in o.bound_box]
    if max(p.x for p in bb) < ouest or min(p.x for p in bb) > est or max(p.y for p in bb) < bas or min(p.y for p in bb) > haut:
        continue
    if len(o.data.polygons) > 3_000_000:
        print("RAPPORT ignoré (trop lourd)", o.name, len(o.data.polygons), flush=True)
        continue
    n, mats, zs = 0, Counter(), []
    for f in o.data.polygons:
        c = mw @ f.center
        if ouest < c.x < est and bas < c.y < haut:
            n += 1
            zs.append(c.z)
            m = o.data.materials[f.material_index] if o.data.materials else None
            mats[m.name if m else "-"] += 1
    if n:
        print("RAPPORT", [c.name for c in o.users_collection], o.name, "| faces", n, "| rendu caché", o.hide_render,
              "| z", round(min(zs), 1), round(max(zs), 1), "|", mats.most_common(5), flush=True)
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
for y in (396, 400, 403, 406, 410, 414):
    for h in (528.0, 531.0, 534.0, 537.0):
        ok, p, nor, _, ob, _ = sc.ray_cast(dg, Vector((-29.0, y, h)), Vector((1, 0.0, 0)), distance=20)
        print("RAPPORT rayon", y, h, (ob.name, round(p.x, 2)) if ok else None, flush=True)
print("RAPPORT diagnostic terminé, rien enregistré", flush=True)
