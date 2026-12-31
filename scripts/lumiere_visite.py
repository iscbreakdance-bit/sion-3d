"""Étape 7 : ciel, soleil de fin d'après-midi et caméra de visite (rien n'est rendu ici)."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer, sol_bvh  # noqa: E402

sc = bpy.context.scene
z_sol = sol_bvh()

monde = sc.world or bpy.data.worlds.new("Ciel")
sc.world = monde
monde.use_nodes = True
fond = next(n for n in monde.node_tree.nodes if n.type == "BACKGROUND")
fond.inputs["Color"].default_value = (0.32, 0.48, 0.72, 1)
fond.inputs["Strength"].default_value = 0.55

soleils = [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN"]
soleil = soleils[0] if soleils else bpy.data.objects.new("Soleil", bpy.data.lights.new("Soleil", "SUN"))
if not soleils:
    sc.collection.objects.link(soleil)
for o in soleils[1:]:
    o.hide_render = True
soleil.data.energy = 3.6
soleil.data.color = (1.0, 0.86, 0.66)
soleil.data.angle = math.radians(0.6)
soleil.rotation_euler = (math.radians(58), 0, math.radians(-52))  # sud-ouest, bas

# Visite : (seconde, position, point visé).
ETAPES = [
    (0, (-750, -650, 950), (100, 280, 600)),
    (6, (-430, -40, 690), (-100, 290, 520)),    # cathédrale et vieille ville
    (11, (-200, 110, 600), (30, 300, 530)),     # Majorie
    (16, (60, 60, 680), (265, 270, 620)),       # Valère sud-ouest
    (21, (460, 120, 720), (265, 270, 620)),     # Valère est
    (26, (290, 420, 735), (470, 555, 655)),     # vers Tourbillon
    (31, (640, 380, 760), (470, 555, 660)),     # Tourbillon
    (37, (500, 1000, 900), (200, 300, 580)),
    (42, (-700, -900, 1350), (250, 250, 550)),
]
cam = bpy.data.cameras.new("CAMERA_VISITE_V2")
cam.lens, cam.clip_end = 38, 100000
ob = bpy.data.objects.new("CAMERA_VISITE_V2", cam)
bpy.data.collections["12_ANIMATION_VISITE"].objects.link(ob)
ips = 24
avant = None
for seconde, pos, cible in ETAPES:
    image = 1 + seconde * ips
    p = Vector(pos)
    sol = z_sol(p.x, p.y)
    if sol is not None:
        p.z = max(p.z, sol + 45)
    ob.location = p
    rot = (Vector(cible) - p).to_track_quat("-Z", "Y").to_euler("XYZ", avant) if avant else \
        (Vector(cible) - p).to_track_quat("-Z", "Y").to_euler()
    avant = rot
    ob.rotation_euler = rot
    ob.keyframe_insert("location", frame=image)
    ob.keyframe_insert("rotation_euler", frame=image)

sc.camera = ob
sc.frame_start, sc.frame_end, sc.render.fps = 1, 1 + ETAPES[-1][0] * ips, ips
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = "AgX"
enregistrer()
print("RAPPORT moteur", sc.render.engine, "images", sc.frame_end)
