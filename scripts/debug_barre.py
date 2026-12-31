import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).parent))
from commun import sol_bvh
sol = sol_bvh()
o = bpy.data.objects["Batched_Building_ID_18434C12-C39E-409B-92BF-DE6BCE32661A"]
mw = o.matrix_world; me = o.data
pts = [mw @ v.co for v in me.vertices]
zs = sorted(p.z for p in pts)
print("RAPPORT n", len(pts), "z min/med/max", zs[0], zs[len(zs)//2], zs[-1], "loc", tuple(o.location), "parent", o.parent)
bad = [p for p in pts if p.z < 300 or p.z > 1500]
print("RAPPORT hors 300-1500:", len(bad), [tuple(round(c) for c in p) for p in bad[:6]])
for p in pts[:3] + bad[:3]:
    print("RAPPORT sol", tuple(round(c,1) for c in p), sol(p.x, p.y))
