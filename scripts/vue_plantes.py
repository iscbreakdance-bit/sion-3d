"""Contrôle : végétation détaillée au centre (vue large et vue rapprochée). Rien n'est enregistré."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import credit
sortie = Path(sys.argv[-1]).resolve()
for c in ("41_INTERIEURS", "43_CLOISONS"):  # invisibles de dehors : retirés en mémoire seulement, rien n'est enregistré
    if c in bpy.data.collections: bpy.data.batch_remove(list(bpy.data.collections[c].objects))
sc = bpy.context.scene; rd = sc.render
sc.cycles.debug_use_compact_bvh = True
cam = bpy.data.cameras.new("P"); cam.clip_end = 1e5
co = bpy.data.objects.new("P", cam); sc.collection.objects.link(co); sc.camera = co
rd.resolution_x, rd.resolution_y = 1600, 900; rd.image_settings.file_format = "JPEG"; sc.cycles.samples = 24; credit(sc)
def vue(nom, cible, d, lens):
    t = Vector((cible[0], cible[1], z0 + 3)); co.location = t + Vector(d); cam.lens = lens
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    rd.filepath = str(sortie / (nom + ".jpg")); bpy.ops.render.render(write_still=True)
if "sans_arbres" in sys.argv:  # essai de mémoire : arbres détaillés cachés au rendu
    for o in bpy.data.collections["19_NATURE_MOBILIER"].objects:
        if o.type == "MESH" and o.data.name.startswith(("PH_tree", "PH_island")): o.hide_render = True
if "sans_herbe" in sys.argv:
    for o in bpy.data.collections["46_PLANTES"].objects: o.hide_render = True
if "sans_buissons" in sys.argv:
    for o in bpy.data.collections["19_NATURE_MOBILIER"].objects:
        if o.type == "MESH" and o.data.name.startswith("PH_shrub"): o.hide_render = True
herbe = [o.location.xy for o in bpy.data.collections["46_PLANTES"].objects]
# la touffe la plus entourée
from collections import Counter
c = Counter((int(p.x // 15), int(p.y // 15)) for p in herbe).most_common(1)[0][0]
coin = (c[0] * 15 + 7.5, c[1] * 15 + 7.5)
z0 = min(bpy.data.collections["46_PLANTES"].objects, key=lambda o: (o.location.xy - Vector(coin)).length).location.z
if "buissons" in sys.argv:  # seule la vue des buissons les plus serrés
    pieds = [o for o in bpy.data.collections["46_PLANTES"].objects if o.name.startswith("plante_buisson")]
    c = Counter((int(o.location.x // 15), int(o.location.y // 15)) for o in pieds).most_common(1)[0][0]
    coin = (c[0] * 15 + 7.5, c[1] * 15 + 7.5)
    z0 = min(pieds, key=lambda o: (o.location.xy - Vector(coin)).length).location.z
    vue("PLANTES_buissons", coin, (8, -26, 16), 35)
else:
    vue("PLANTES_large", coin, (60, -130, 100), 40)
    vue("PLANTES_pres", coin, (6, -20, 9), 35)
print("RAPPORT vues plantes ok", coin)
