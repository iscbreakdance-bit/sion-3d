"""Contrôle en lecture seule (rien n'est enregistré) : rue du Grand-Pont à hauteur d'homme.

usage : creneau.sh controle_grand_pont.py <dossier absolu> [epaisseur] [essai] [fontaine] [devantures]
"""
import gc, sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import commun
import details_villages as dv

SORTIE = Path(sys.argv[sys.argv.index("--") + 1])
SORTIE.mkdir(parents=True, exist_ok=True)

pave = [v.co.copy() for v in bpy.data.objects["CHEMINS_paves"].data.vertices]


def rue(x, y, h):
    v = min(pave, key=lambda v: (v.x - x) ** 2 + (v.y - y) ** 2)
    return Vector((v.x, v.y, v.z + h))


# (nom, position, cible, focale) — mêmes points que rendus_tous.py, plus le retour depuis le nord.
VUES = (
    ("GP_vers_nord", rue(-21, 215, 1.8), rue(-20, 290, 3.5), 26),
    ("GP_vers_sud", rue(-21, 278, 1.8), rue(-22, 225, 3.5), 26),
    ("GP_ouest", rue(-23, 238, 1.8), rue(-34, 266, 5.0), 22),
    ("GP_est", rue(-27, 243, 1.7), rue(-15, 265, 5.0), 22),
)

dv.NOM = "53_CASINO"
dv.BATIMENTS = (*dv.BATIMENTS, "18_FACADES", "21_DETAILS_MONUMENTS", "22_RUES_VIEILLE_VILLE", "23_MAJORIE_PLANTA_CASINO",
                "26_LIEUX_VIEILLE_VILLE", "27_CORRECTIONS", "28_BALCONS_DRAPEAUX", "31_MURS_OSM", "33_MOBILIER_OSM",
                "35_PAVAGE", "37_LAMPADAIRES", "38_DETAILS_RUE", "39_BORDURES_LIGNES", "41_ZONE_TEST_GRAND_PONT",
                "44_BATIMENTS_OSM_MANQUANTS", "45_PERSONNAGES", "46_PLANTES", "50_GRENETTE", "51_BORNES_GRAND_PONT",
                "54_MENUISERIES", "55_REZ_GRAND_PONT", "56_CASINO_N4", "58_FONTAINE_LION")
if "epaisseur" in sys.argv:  # murs dont l'épaisseur recouvre les fenêtres
    import epaisseur_sens
    epaisseur_sens.corriger()
print("RAPPORT allègement en cours", flush=True)
dv.alleger({"GP": ((-22.0, 255.0), 45)})  # objets à plus de 180 m masqués


def exclure(lc, noms):
    for enfant in lc.children:
        if enfant.collection.name in noms:
            enfant.exclude = True
        else:
            exclure(enfant, noms)


# Premier essai (30.12) arrêté par le garde à 16 Go : le terrain de tout le secteur, inutile dans la rue, est retiré.
exclure(bpy.context.view_layer.layer_collection, {"13_TERRAIN_SECTEUR_1M", "14_CHEMINS_SECTEUR"})
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
print("RAPPORT instances à rendre", sum(1 for i in dg.object_instances if i.is_instance), flush=True)
gc.collect()

if "essai" in sys.argv:
    import essai_grand_pont
    essai_grand_pont.appliquer()
    z = rue(-25, 250, 0).z
    cible = Vector((-25.0, 250.0, z + 2.8))
    VUES += (("GP_fontaine", Vector((-22.4, 240.6, z + 1.7)), cible, 35),
             ("GP_fontaine_ouest", Vector((-31.6, 247.0, z + 2.2)), cible, 35))
    if "fontaine" in sys.argv:
        VUES = VUES[4:]

if "devantures" in sys.argv:
    import essai_devantures_gp
    essai_devantures_gp.appliquer()
    VUES = (("DV_pharmacie", rue(-19, 193, 1.8), rue(-9, 203, 2.6), 24),
            ("DV_n6", rue(-24, 252, 1.8), rue(-12, 233, 2.6), 24),
            ("DV_grenette", rue(-32, 310, 1.8), rue(-20, 328, 2.6), 22),
            ("DV_delice", rue(-30, 392, 1.8), rue(-19, 403, 2.8), 26),
            ("DV_croix", rue(-31, 286, 1.8), rue(-45, 295, 2.8), 22))

choix = [a[5:].split(",") for a in sys.argv if a.startswith("vues=")]  # le garde mémoire ne laisse passer que ~3 vues
if choix:
    VUES = tuple(v for v in VUES if v[0] in choix[0])

sc = bpy.context.scene
commun.credit(sc)
cam = bpy.data.cameras.new("V_controle")
cam.clip_end = 20000
oc = bpy.data.objects.new("V_controle", cam)
sc.collection.objects.link(oc)
sc.camera = oc
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples = "CPU", 16
sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "512"
sc.view_settings.exposure += 0.6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 640, 100
sc.render.image_settings.file_format = "JPEG"
for nom, pos, but, lens in VUES:
    oc.location, cam.lens = pos, lens
    oc.rotation_euler = (but - pos).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(SORTIE / f"{nom}.jpg")
    bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", sc.render.filepath, flush=True)
print("RAPPORT contrôle terminé, rien enregistré", flush=True)
