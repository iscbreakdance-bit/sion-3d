"""Tour des Sorciers : retire les ouvertures « pierre grise » enterrées (centre sous le sol + 0,2 m), rayon 14 m
autour de (-250, 388). Une seule passe sûre : relançable (rien à retirer la 2e fois). Enregistre à la fin."""
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer, sol_bvh  # noqa: E402

sol = sol_bvh()
ob = next(o for o in bpy.data.collections["21_DETAILS_MONUMENTS"].objects if "pierre grise" in o.name)
me = ob.data
bm = bmesh.new()
bm.from_mesh(me)
mw = ob.matrix_world
vus, ilots = set(), []
for f in bm.faces:
    if f.index in vus:
        continue
    pile, comp = [f], []
    vus.add(f.index)
    while pile:
        g = pile.pop()
        comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in vus:
                    vus.add(h.index)
                    pile.append(h)
    ilots.append(comp)
retirer, details = [], []
for comp in ilots:
    pts = [mw @ v.co for g in comp for v in g.verts]
    cx, cy = sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts)
    zmax = max(p.z for p in pts)
    if (cx + 250) ** 2 + (cy - 388) ** 2 > 14 ** 2:
        continue
    zs = sol(cx, cy)
    if zs is not None and zmax < zs + 0.2:
        retirer += comp
        details.append((round(cx, 1), round(cy, 1), round(zmax, 1), round(zs, 1)))
bmesh.ops.delete(bm, geom=list(set(retirer)), context="FACES")
bm.to_mesh(me)
bm.free()
print("RAPPORT sorciers", len(details), details)
if details:
    enregistrer()
    print("RAPPORT enregistré")
