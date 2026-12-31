"""Contrôle visuel (audit 28) : dalles du rez peintes en rouge vif, vues de la rue aux pires endroits. Rien n'est enregistré.
Usage : vue_dalles.py <dossier rendus>"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import credit
sortie = Path(sys.argv[-1]).resolve(); sortie.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene; rd = sc.render; dg = bpy.context.evaluated_depsgraph_get()
m = bpy.data.materials["INT_PLANCHER_BOIS"]; m.use_nodes = True
nt = m.node_tree; em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 0, 0, 1); em.inputs["Strength"].default_value = 3
nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
cam = bpy.data.cameras.new("V"); cam.lens, cam.clip_end = 24, 1e5
co = bpy.data.objects.new("V", cam); sc.collection.objects.link(co); sc.camera = co
rd.resolution_x, rd.resolution_y = 1200, 800; rd.image_settings.file_format = "JPEG"; sc.cycles.samples = 16; credit(sc)
for nom, c in (("vitrines", (18.0, 164.9, 513.5)), ("lieu", (-73.1, 273.4, 519.44)), ("dehors", (98.2, -15.1, None))):
    if c[2] is None:
        import json
        d = json.loads((sortie.parent / "dalles_rez_dehors.json").read_text())[0]; c = (d["x"], d["y"], d["z"])
    t = Vector(c) + Vector((0, 0, 0.3))
    meilleur = None
    for d in (16, 12, 9, 6):
        for h in (3.0, 7.0, 15.0):
            for k in range(16):
                a = k * math.pi / 8
                p = t + Vector((d * math.cos(a), d * math.sin(a), h))
                v = p - t
                # ciel au-dessus de la caméra (dehors) et chemin libre jusqu'à 2 m de la cible
                if sc.ray_cast(dg, p, Vector((0, 0, 1)))[0]: continue
                hit, loc, *_ = sc.ray_cast(dg, p, -v.normalized(), distance=v.length)
                libre = (loc - p).length if hit else v.length
                score = libre / v.length + 0.001 * d
                if meilleur is None or score > meilleur[0]: meilleur = (score, p)
    co.location = meilleur[1]; co.rotation_euler = (t - meilleur[1]).to_track_quat("-Z", "Y").to_euler()
    rd.filepath = str(sortie / ("DALLE_%s.jpg" % nom)); bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", nom, round(meilleur[0], 2), tuple(round(x, 1) for x in meilleur[1]))
