"""Diagnostic en lecture seule : objets bâtis autour de la rue de l'Industrie (scène x 120..420, y -520..-380)."""
import bpy
from mathutils import Vector

for o in bpy.data.objects:
    if o.type != "MESH" or not o.data.polygons:
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    h = max(p.z for p in pts) - min(p.z for p in pts)
    if h > 8 and x1 > 120 and x0 < 420 and y1 > -520 and y0 < -380:
        print("RAPPORT objet", o.name, "|", o.users_collection[0].name, "| x", round(x0), round(x1), "y", round(y0), round(y1),
              "| h", round(h, 1), "z", round(min(p.z for p in pts), 1), "| faces", len(o.data.polygons),
              "|", [m.name for m in o.data.materials if m][:5], "| caché" if o.hide_render else "", flush=True)
print("RESULTAT=OK", flush=True)
