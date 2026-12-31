"""Grand-Pont : les morceaux de CHEMINS_paves restés au-dessus du pavage OSM (double sol, plaques visibles à la Grenette)
sont rabattus 2 cm sous le pavage. L'ancienne forme est gardée dans le maillage « CHEMINS_paves_ancien ».
Usage : chemins_grand_pont.py enregistrer | <dossier> <vues d'audit_pietons…> (vues : n'enregistre rien). Relançable."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer  # noqa: E402

X0, X1, Y0, Y1 = -45.0, -12.0, 185.0, 378.0  # couloir du Grand-Pont
pav = bpy.data.objects["OSM_pavage"]
M = pav.matrix_world
vs = [M @ v.co for v in pav.data.vertices]
arbre = BVHTree.FromPolygons(vs, [list(p.vertices) for p in pav.data.polygons])
ch = bpy.data.objects["CHEMINS_paves"]
if "CHEMINS_paves_ancien" not in bpy.data.meshes:
    ancien = ch.data.copy()
    ancien.name, ancien.use_fake_user = "CHEMINS_paves_ancien", True
M, Mi = ch.matrix_world, ch.matrix_world.inverted()
n = 0
for v in ch.data.vertices:
    p = M @ v.co
    if not (X0 < p.x < X1 and Y0 < p.y < Y1):
        continue
    bas = arbre.ray_cast(Vector((p.x, p.y, p.z + 0.6)), Vector((0, 0, -1)), 1.2)[0]
    if bas is not None and p.z > bas.z - 0.02:
        v.co = Mi @ Vector((p.x, p.y, bas.z - 0.02))
        n += 1
ch.data.update()
print("RAPPORT sommets de chemin rabattus", n, "sur", len(ch.data.vertices), flush=True)
args = sys.argv[sys.argv.index("--") + 1:]
if args[0] == "enregistrer":
    enregistrer()
    print("RAPPORT enregistré", flush=True)
else:
    exec((ICI / "audit_pietons.py").read_text().replace("__file__", repr(str(ICI / "audit_pietons.py"))))
