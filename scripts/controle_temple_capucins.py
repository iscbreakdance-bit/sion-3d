"""Contrôle en lecture seule (rien n'est enregistré) : temple protestant et couvent des Capucins.

usage : creneau.sh controle_temple_capucins.py <dossier absolu>
"""
import gc, math, sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import commun
import details_villages as dv

SORTIE = Path(sys.argv[sys.argv.index("--") + 1])
SORTIE.mkdir(parents=True, exist_ok=True)


def preparer():
    sc = bpy.context.scene
    commun.credit(sc)
    cam = bpy.data.cameras.new("V_controle")
    cam.lens, cam.clip_end = 35, 20000
    oc = bpy.data.objects.new("V_controle", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 8
    sc.cycles.use_denoising = False
    sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
    sc.render.use_simplify = True
    sc.cycles.texture_limit_render = "1024"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1200, 800, 100
    sc.render.image_settings.file_format = "JPEG"
    return sc, oc


def rendre(sc, oc, nom, cible, position):
    oc.location = position
    oc.rotation_euler = (Vector(cible) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(SORTIE / f"{nom}.jpg")
    bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", sc.render.filepath, flush=True)


# Temple protestant et couvent des Capucins.
# Exclure les collections AVANT de masquer des objets : masquer un à un dans la scène entière dépassait 20 min.
LIEUX = {"TEMPLE": ((-0.6, 530.7), 85), "CAPUCINS": ((-145.7, 695.6), 110)}
sol = commun.sol_bvh()
points = {n: (x, y, sol(x, y) or 500.0) for n, ((x, y), _) in LIEUX.items()}
dv.NOM = "48_MONUMENTS_DETAILS"
dv.BATIMENTS = (*dv.BATIMENTS, "18_FACADES", "21_DETAILS_MONUMENTS", "22_RUES_VIEILLE_VILLE", "27_CORRECTIONS",
                "31_MURS_OSM", "54_MENUISERIES", "56_CASINO_N4", "55_REZ_GRAND_PONT")
print("RAPPORT allègement en cours", flush=True)
dv.alleger(LIEUX)
gc.collect()
sc, oc = preparer()
for nom, (_, d) in LIEUX.items():
    x, y, z = points[nom]
    for cote, (dx, dy) in (("sud", (0.0, -1.0)), ("ouest", (-1.0, 0.0)), ("est", (1.0, 0.0))):
        rendre(sc, oc, f"{nom}_{cote}", (x, y, z + 8), (x + dx * d, y + dy * d, z + d * 0.7))
print("RAPPORT contrôle terminé, rien enregistré", flush=True)
