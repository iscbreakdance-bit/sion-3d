"""LECTURE SEULE (rien enregistré) : vue de face des N façades les plus douteuses de FACADES_SUR_RUE.csv.

Vue orthographique, plan de coupe juste devant la façade (rien ne la masque), rendu Workbench léger.
  creneau.sh vues_facades_douteuses.py <dossier> [N]"""
import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import credit, sol_bvh, sol_chaussee  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
dossier, nombre = Path(args[0]), int(args[1]) if len(args) > 1 else 10
R = ICI.parent / "07_SUIVI/facades"
plans = list(csv.DictReader(open(R / "PLANS_MESURES.csv", encoding="utf-8")))
choix = list(csv.DictReader(open(R / "FACADES_SUR_RUE.csv", encoding="utf-8")))[:nombre]
sol = sol_chaussee(sol_bvh())

# Workbench ignore les nœuds : on reporte la couleur de base sur la couleur d'affichage (en mémoire seulement)
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            entree = n.inputs["Base Color"]
            if entree.is_linked and entree.links[0].from_node.type == "VALTORGB":
                c = entree.links[0].from_node.color_ramp.elements[0].color
            else:
                c = entree.default_value
            m.diffuse_color = tuple(c)
            break

sc = bpy.context.scene
credit(sc)
sc.render.engine = "BLENDER_WORKBENCH"
ombrage = sc.display.shading
ombrage.light, ombrage.color_type = "STUDIO", "MATERIAL"
ombrage.show_cavity = True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1000, 800
sc.render.image_settings.file_format = "JPEG"
cam = bpy.data.cameras.new("F")
cam.type, cam.ortho_scale = "ORTHO", 26
oc = bpy.data.objects.new("F", cam)
sc.collection.objects.link(oc)
sc.camera = oc
DIST = 30
cam.clip_start, cam.clip_end = DIST - 1.2, DIST + 4

for rang, l in enumerate(choix, 1):
    p = next(q for q in plans if q["egid"] == l["egid"] and q["x"] == l["x"] and q["y"] == l["y"])
    x, y = float(p["x"]), float(p["y"])
    n = Vector((float(p["nx"]), float(p["ny"]), 0)).normalized()
    z = sol(x + n.x * 0.8, y + n.y * 0.8)
    oc.location = Vector((x, y, z + 8)) + n * DIST
    oc.rotation_euler = (-n).to_track_quat("-Z", "Y").to_euler()
    sc.render.stamp_note_text = (f"{rang}. {l['adresse']} : {l['rangees']} rangées, registre {l['etages_regbl']} niveaux"
                                 "  -  © swisstopo · © OpenStreetMap contributors")
    sc.render.filepath = str(dossier / f"facade_{rang:02d}.jpg")
    bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", rang, l["adresse"], flush=True)
