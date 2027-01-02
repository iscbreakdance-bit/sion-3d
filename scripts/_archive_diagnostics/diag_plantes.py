"""Lecture seule : matériaux, partage des maillages et textures des plantes ajoutées."""
import bpy
for me in bpy.data.meshes:
    if me.name.startswith("PH_"):
        me.calc_loop_triangles()
        print("RAPPORT mesh", me.name, "tris", len(me.loop_triangles), "users", me.users, "mats", [(m.name, m.displacement_method, m.surface_render_method) for m in me.materials])
for i in bpy.data.images:
    if i.size[0] * i.size[1] >= 4_000_000 or "shrub" in i.name or "tree" in i.name:
        print("RAPPORT image", i.name, tuple(i.size), i.is_float, i.users)
sc = bpy.context.scene
print("RAPPORT rendu", sc.render.engine, sc.cycles.device, "persistent", sc.render.use_persistent_data, "simplify", sc.render.use_simplify)
obs = [o for o in bpy.data.objects if o.type == "MESH"]
print("RAPPORT objets", len(obs), "modificateurs", sum(bool(o.modifiers) for o in obs))
