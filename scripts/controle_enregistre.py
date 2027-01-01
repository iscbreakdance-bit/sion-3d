"""Rendu de contrôle du fichier enregistré : une vue par morceau. Rien n'est enregistré.
Usage : creneau.sh controle_enregistre.py <dossier> [sans_aplats] [vues=C6_alaia,C8_sol]"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import details_villages as dv  # noqa: E402
import gare_v2  # noqa: E402
from commun import credit, sol_bvh  # noqa: E402

COLLECTIONS = ("60_RUES_SCANVAN", "61_PLANTA_V2", "62_ALAIA_BAY", "63_MONT_ORGE", "64_GARE_V2", "59_DEVANTURES_GP", "50_STADE_TOURBILLON")

args = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"]
sortie = Path(next(a for a in args if a != "sans_aplats" and "=" not in a))
manque = [n for n in COLLECTIONS if n not in bpy.data.collections]
print("RAPPORT collections enregistrées :", {n: len(bpy.data.collections[n].all_objects) for n in COLLECTIONS if n not in manque}, flush=True)
print("RAPPORT manquantes :", manque or "aucune", flush=True)
assert not manque
print("RAPPORT matières de sol à 0,5 m :", len([m for m in bpy.data.materials if m.name.startswith("SOL05_")]), flush=True)

if "sans_aplats" in args:
    from masquer_aplats import masquer

    assert masquer(), "aucun aplat trouvé"
if "sud" in args:
    from lisser_gare import corriger

    corriger()
if "toits" in args:
    from toits_photo import poser

    poser()
sol = sol_bvh()


def p(x, y, h):
    return Vector((x, y, sol(x, y) + h))


def drone(x, y, recul, haut):
    return p(x - recul * 0.6, y - recul, haut), p(x, y, 2.0)


gx, gy = gare_v2.scene(*gare_v2.VUES["GA_haut"][1][:2])
# nom : (position, cible, focale, rayon d'allègement)
VUES = {
    "C1_stade": (*drone(1150, 195, 140, 110), 32, 40),
    "C2_planta": (*drone(-232, 150, 60, 45), 28, 25),
    "C3_gare": (*drone(gx, gy, 90, 65), 28, 35),
    "C4_grand_pont": (p(-21, 215, 1.8), p(-20, 290, 3.5), 26, 30),
    "C5_rue_ritz": (p(-182.5, 419.5, 2.0), p(-200, 411, 2.0), 20, 25),
    "C6_alaia": (*drone(-2857, -1925, 160, 110), 30, 45),
    "C7_mont_orge": (*drone(-2030, -88, 90, 55), 32, 40),
    "C9_gare_sud": (p(*gare_v2.scene(-48, 74), 14.0), p(*gare_v2.scene(-22, 56), 0.5), 35, 25),
    "C10_toits": (*drone(-60, 260, 260, 210), 35, 45),
    "C11_toit_pres": (Vector((-100, 235, 720)), Vector((-100, 250, 500)), 50, 20),
    "C8_sol": (Vector((-2600, -2200, 1150)), Vector((-2500, -1500, 480)), 35, 40),
}
choix = next((a[5:].split(",") for a in args if a.startswith("vues=")), None)
if choix:
    VUES = {n: v for n, v in VUES.items() if n in choix}
assert VUES, "aucune vue choisie"
dv.NOM = "61_PLANTA_V2"
dv.BATIMENTS = (*dv.BATIMENTS, *COLLECTIONS, "18_FACADES", "19_NATURE_MOBILIER", "21_DETAILS_MONUMENTS", "22_RUES_VIEILLE_VILLE",
                "23_MAJORIE_PLANTA_CASINO", "24_APPORTS_VEILLE", "31_MURS_OSM", "33_MOBILIER_OSM", "37_LAMPADAIRES", "38_DETAILS_RUE",
                "49_OUVRAGES", "51_GARE_CFF", "52_GARE_ROUTIERE", "53_CASINO", "54_MENUISERIES", "57_PLANTA", "59_SOLS_VILLAGES")
dv.alleger({n: ((v[1].x, v[1].y), v[3]) for n, v in VUES.items()})
sol = None
dv.vider()
sc = bpy.context.scene
credit(sc)
cam = bpy.data.cameras.new("V_controle")
cam.clip_end = 20000
oc = bpy.data.objects.new("V_controle", cam)
sc.collection.objects.link(oc)
sc.camera = oc
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples = "CPU", 16
sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "4096" if "net" in args else "1024"
sc.view_settings.exposure += 0.6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 640, 100
sc.render.image_settings.file_format = "JPEG"
for nom, (pos, but, cam.lens, _) in VUES.items():
    oc.location = pos
    oc.rotation_euler = (but - pos).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(sortie / f"{nom}.jpg")
    bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", sc.render.filepath, flush=True)
print("RAPPORT contrôle terminé, rien enregistré")
print("RESULTAT=OK", flush=True)
