"""Rendus, sans rien enregistrer dans le .blend.

vues  <dossier>                 : images de contrôle
video <dossier> <debut> <fin> [pas]   : images PNG de la visite (reprend là où il s'est arrêté)
"""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
mode, sortie = args[0], Path(args[1])
sortie.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
# Crédit obligatoire sur toute image publiée.
r = sc.render
for a in ("date", "time", "render_time", "frame", "camera", "scene", "filename",
          "lens", "marker", "sequencer_strip", "memory", "hostname", "frame_range"):
    if hasattr(r, f"use_stamp_{a}"):
        setattr(r, f"use_stamp_{a}", False)
r.use_stamp = r.use_stamp_note = True
r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"

if mode == "vues":
    cam = bpy.data.cameras.new("V")
    o = bpy.data.objects.new("V", cam)
    sc.collection.objects.link(o)
    sc.camera = o
    cam.clip_end = 1e5
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.image_settings.file_format = "JPEG"
    for nom, p, t, lens in (
        ("SION_ensemble", (-700, -900, 1350), (250, 300, 550), 40),
        ("SION_vieille_ville", (-420, -30, 700), (-60, 290, 525), 42),
        ("SION_valere", (60, 40, 690), (268, 272, 618), 55),
        ("SION_tourbillon", (640, 370, 740), (470, 555, 655), 55),
        ("SION_commune", (-2600, -3400, 3400), (300, 600, 500), 35),
    ):
        o.location, cam.lens = p, lens
        o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(sortie / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
else:
    # EEVEE pour la vidéo : Cycles prendrait une dizaine d'heures.
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.render.use_persistent_data = True  # évite de recharger la ville à chaque image
    sc.eevee.use_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.image_settings.file_format = "PNG"
    for image in range(int(args[2]), int(args[3]) + 1, int(args[4]) if len(args) > 4 else 1):
        fichier = sortie / f"v{image:04d}.png"
        if fichier.exists():
            continue
        sc.frame_set(image)
        sc.render.filepath = str(fichier)
        bpy.ops.render.render(write_still=True)
print("RAPPORT rendu termine", mode)
