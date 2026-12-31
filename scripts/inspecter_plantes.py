"""Lecture seule : contenu des 5 plantes Poly Haven (CC0) avant de les placer."""
from pathlib import Path
import bpy
root = Path(__file__).resolve().parent.parent / "05_BLENDER/assets_vegetation/polyhaven"
for f in sorted(root.glob("*/*.blend")):
    with bpy.data.libraries.load(str(f), link=False) as (src, dst):
        print("RAPPORT", f.parent.name, "textes", list(src.texts), "collections", list(src.collections), "node_groups", list(src.node_groups))
        dst.objects = list(src.objects)
    for o in dst.objects:
        if o.type != "MESH":
            print("RAPPORT   autre", o.name, o.type); continue
        me = o.data; me.calc_loop_triangles()
        print("RAPPORT   ", o.name, "tris", len(me.loop_triangles), "dim", tuple(round(v, 2) for v in o.dimensions), "mods", [m.type for m in o.modifiers], "mats", [m.name for m in me.materials if m])
