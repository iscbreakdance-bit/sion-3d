"""Contrôle : Cour de Gare (immeubles ajoutés) et Grand-Pont vu de près (passants). Rien n'est enregistré."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import credit
sortie = Path(sys.argv[-1]).resolve(); sortie.mkdir(parents=True, exist_ok=True)
for c in ("41_INTERIEURS", "43_CLOISONS"):  # invisibles de dehors : retirés en mémoire seulement, rien n'est enregistré
    if c in bpy.data.collections: bpy.data.batch_remove(list(bpy.data.collections[c].objects))
sc = bpy.context.scene; rd = sc.render
sc.cycles.debug_use_compact_bvh = True
cam = bpy.data.cameras.new("N"); cam.clip_end = 1e5
co = bpy.data.objects.new("N", cam); sc.collection.objects.link(co); sc.camera = co
rd.resolution_x, rd.resolution_y = 1600, 900; rd.image_settings.file_format = "JPEG"; sc.cycles.samples = 24; credit(sc)
def vue(nom, cible, d, lens):
    t = Vector((cible[0], cible[1], cible[2] + 4)); co.location = t + Vector(d); cam.lens = lens
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    rd.filepath = str(sortie / (nom + ".jpg")); bpy.ops.render.render(write_still=True)
def xy(n):
    o = [o for o in bpy.data.collections["45_PERSONNAGES"].objects]
    return min(o, key=lambda o: (o.location.xy - Vector(n)).length).location.to_tuple()
from math import cos, radians
vue("COUR_DE_GARE", (125.0, -385.0, 491.0), (-60, -260, 190), 40)
vue("PASSANTS", xy((-24, 250)), (6, -28, 14), 35)
print("RAPPORT vues nouveaux ok")
