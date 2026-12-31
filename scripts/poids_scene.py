"""Lecture seule : triangles réellement stockés (maillages uniques) et objets par collection."""
import bpy
vus, lignes = set(), []
for c in bpy.data.collections:
    t = n = inst = 0
    for o in c.objects:
        n += 1
        if o.type != "MESH": continue
        me = o.data
        nt = sum(len(p.vertices) - 2 for p in me.polygons) if me.name not in vus else 0
        if o.modifiers and me.name in vus: nt = sum(len(p.vertices) - 2 for p in me.polygons)
        vus.add(me.name); t += nt
    lignes.append((t, n, c.name, c.hide_render))
for t, n, nom, h in sorted(lignes, reverse=True)[:25]:
    print("RAPPORT", nom, "tris", t, "objets", n, "masquée" if h else "")
print("RAPPORT total", sum(l[0] for l in lignes), "objets", sum(l[1] for l in lignes))
