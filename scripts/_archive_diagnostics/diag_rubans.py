"""Lecture seule : hauteur des sommets des anciens rubans (05 et 14) au-dessus du terrain."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import sol_bvh
sol = sol_bvh()
for c in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR"):
    for o in bpy.data.collections[c].objects:
        mw = o.matrix_world
        h = []
        for v in o.data.vertices:
            p = mw @ v.co; z = sol(p.x, p.y)
            if z is not None: h.append(p.z - z)
        if not h: continue
        bornes = (-1e9, -0.3, 0.15, 0.4, 1.0, 1.5, 3.0, 1e9)
        n = [sum(a <= x < b for x in h) for a, b in zip(bornes[:-1], bornes[1:])]
        mats = [m.name for m in o.data.materials if m]
        nz = sum(abs(p.normal.z) < 0.3 for p in o.data.polygons)
        print("RAPPORT", c[:2], o.name, "| mods", [m.type for m in o.modifiers], "| verticales", nz, "| sommets <-0.3,-0.3..0.15,..0.4,..1,..1.5,..3,>3 :", n, "| cache_rendu", o.hide_render, "|", mats[:1])
