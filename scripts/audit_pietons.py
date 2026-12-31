"""Vues à hauteur d'homme de la zone pilote (Grand-Pont, Planta, rues voisines). N'enregistre rien.
Usage : audit_pietons.py <dossier> [noms de vues…]"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import credit, sol_bvh  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
sortie, choix = args[0], set(args[1:])
sol = sol_bvh()
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()


def libre(x, y, vise_x, vise_y):
    """Le point (x, y) s'il est à ciel ouvert, sinon le plus proche qui l'est, avec une vue dégagée sur 8 m."""
    for r in [i * 1.5 for i in range(0, 14)]:
        for k in range(1 if r == 0 else 16):
            px, py = x + r * math.cos(k * math.pi / 8), y + r * math.sin(k * math.pi / 8)
            z = sol(px, py)
            if z is None:
                continue
            oeil = Vector((px, py, z + 1.7))
            if scene.ray_cast(dg, oeil, Vector((0, 0, 1)), distance=60)[0]:
                continue
            d = Vector((vise_x - px, vise_y - py, 0)).normalized()
            if scene.ray_cast(dg, oeil, d, distance=8)[0]:
                continue
            return px, py, z
    return x, y, sol(x, y) or 515


VUES = {  # nom : (position, cible)
    "GP_sud_vers_nord": ((-20, 172), (-20, 230)),
    "GP_casino_vers_nord": ((-21, 225), (-20, 290)),
    "GP_hdv": ((-21, 275), (-18, 250)),
    "GP_grenette": ((-21, 288), (-24, 345)),
    "GP_nord_vers_sud": ((-22, 362), (-22, 300)),
    "PLANTA_palais": ((-225, 199), (-178, 199)),
    "PLANTA_large": ((-200, 150), (-200, 230)),
    "LAUSANNE": ((-177, 115), (-146, 129)),
    "CONTHEY": ((-40, 265), (-90, 262)),
    "CATHEDRALE": ((-175, 250), (-140, 278)),
    "N4_face": ((-24, 196), (-13, 212)),
    "REZ_14": ((-31, 311), (-25, 290)),
    "REZ_6": ((-21, 219), (-17, 240)),
    "N14_face": ((-33, 293), (-25.5, 292.3)),
}
credit(scene)
scene.view_settings.exposure += 1.0  # vues de contrôle : les ruelles à l'ombre restent lisibles
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 10
scene.render.resolution_x, scene.render.resolution_y = 1120, 750
cam = bpy.data.cameras.new("V")
cam.lens = 22
oc = bpy.data.objects.new("V", cam)
scene.collection.objects.link(oc)
scene.camera = oc
for nom, (pos, cible) in VUES.items():
    if choix and nom not in choix:
        continue
    x, y, z = libre(*pos, *cible)
    oc.location = (x, y, z + 1.7)
    but = Vector((cible[0], cible[1], z + 6))
    oc.rotation_euler = (but - oc.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.image_settings.file_format = "JPEG"
    scene.render.filepath = f"{sortie}/{nom}.jpg"
    bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", nom, round(x, 1), round(y, 1), round(z, 1))
