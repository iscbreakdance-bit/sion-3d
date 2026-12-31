"""Vue de face de l'église des Jésuites, calée sur son oculus. Rien enregistré. Usage : vue_eglise.py <dossier>"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sortie = Path(sys.argv[-1])
sc = bpy.context.scene
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import credit  # noqa: E402
credit(sc)
cible = None
for o in bpy.data.collections["26_LIEUX_VIEILLE_VILLE"].objects:
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    for p in o.data.polygons:
        if "eau" in mats[p.material_index]:
            c = o.matrix_world @ p.center
            if (c.xy - Vector((73.5, 277.8))).length < 40 and abs(p.normal.z) < 0.1:
                cible = (c, Vector((p.normal.x, p.normal.y, 0)).normalized(), o.name)
assert cible, "oculus introuvable"
c, n, nom = cible
print("RAPPORT oculus", tuple(round(v, 1) for v in c), tuple(round(v, 2) for v in n))
cam = bpy.data.cameras.new("E")
cam.lens = 24
o = bpy.data.objects.new("E", cam)
sc.collection.objects.link(o)
sc.camera = o
but = c - Vector((0, 0, 3.5))
u = Vector((-n.y, n.x, 0))
dg = bpy.context.evaluated_depsgraph_get()
vise = c + n * 2.6 - Vector((0, 0, 3))
for d, cote, h in ((14, 3, -2), (12, 3, -2), (11, -2, -1), (10, 2, 0), (13, 5, 4), (12, 3, 9), (9, 1, 1)):
    pos = c + n * d + u * cote + Vector((0, 0, h))
    v = pos - vise
    if not sc.ray_cast(dg, vise, v.normalized(), distance=v.length)[0]:
        break
print("RAPPORT camera", d, cote, h)
o.location = pos
cam.lens = 20
o.rotation_euler = (but - o.location).to_track_quat("-Z", "Y").to_euler()
r = sc.render
r.image_settings.file_format = "JPEG"
r.resolution_x, r.resolution_y = 900, 1100
sc.cycles.samples = 20
sc.view_settings.exposure += 0.8
r.filepath = str(sortie / "LIEU_eglise_face.jpg")
bpy.ops.render.render(write_still=True)
