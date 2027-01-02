"""Lecture seule : objets sous des pixels du rendu PT_cote2 (même caméra que vues_points)."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import sol_bvh
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); sol = sol_bvh()
x, y, d = -1106.0, -305.0, 35.0
h = sc.ray_cast(dg, Vector((x, y, 3000)), Vector((0, 0, -1))); z = h[1].z if h[0] else 500.0
but = Vector((x, y, z + 3)); pos = but + Vector((0, -d, d * 0.8))
q = (but - pos).to_track_quat("-Z", "Y")
for nom, px, py in (("bande_gauche", 190, 420), ("bande_bas", 700, 650), ("ombre", 150, 580), ("mur", 850, 465), ("chaussee", 600, 530)):
    v = Vector(((px - 600) / 1200 * 36 / 28, (400 - py) / 1200 * 36 / 28, -1.0)).normalized()
    r = sc.ray_cast(dg, pos, q @ v)
    if r[0]:
        o = r[4]; p = r[1]; s = sol(p.x, p.y)
        print("RAPPORT", nom, "|", o.users_collection[0].name, "|", o.name, "| hauteur/sol %.2f" % (p.z - s if s is not None else 999), "| xy", round(p.x, 1), round(p.y, 1), "| mat", o.data.materials[o.data.polygons[r[3]].material_index].name if o.type == "MESH" and o.data.materials and r[3] < len(o.data.polygons) else "?")
