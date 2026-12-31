"""Ajoute les bâtiments officiels à la map moderne et sauvegarde V02."""
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "05_BLENDER" / "moderne"
SOURCE = DOSSIER / "SION_MODERNE_COMMUNE_V01.blend"
SORTIE = DOSSIER / "SION_MODERNE_COMMUNE_V03_BATIMENTS.blend"
if SORTIE.exists():
    raise FileExistsError(f"Refus d'écraser : {SORTIE}")
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
scene = bpy.context.scene
col = bpy.data.collections.new("03_BATIMENTS_OFFICIELS_3D")
scene.collection.children.link(col)
infos = json.loads((ROOT / "03_GEODATA" / "Batiments_3D" / "origines_lv95.json").read_text())
compte = 0
for info in infos:
    if not (2588800 <= info["E"] <= 2599700 and 1113300 <= info["N"] <= 1123200):
        continue
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "03_GEODATA" / "Batiments_3D" / "glb" / info["glb"]))
    nouveaux = [o for o in bpy.data.objects if o not in avant and o.parent is None]
    for obj in nouveaux:
        obj.location.x += info["E"] - 2594000
        obj.location.y += info["N"] - 1120000
        obj.location.z += info["Z"]
        for ancienne in list(obj.users_collection):
            ancienne.objects.unlink(obj)
        col.objects.link(obj)
        # Déplace aussi les enfants dans la collection dédiée.
        for enfant in obj.children_recursive:
            for ancienne in list(enfant.users_collection):
                ancienne.objects.unlink(enfant)
            col.objects.link(enfant)
    compte += 1
    if compte % 50 == 0:
        print("TUILES_IMPORTEES", compte, flush=True)
scene["batiments"] = f"swissBUILDINGS3D 2.0, {compte} tuiles, géométrie officielle"
scene["version_donnees_batiments"] = "20261116 / série sb2_0"
scene["contenu"] = "Terrain, orthophoto et bâtiments modernes ; aucune donnée historique"
scene.render.filepath = str(DOSSIER / "SION_MODERNE_COMMUNE_V03_BATIMENTS.png")
bpy.ops.wm.save_as_mainfile(filepath=str(SORTIE), check_existing=False)
print("BATIMENTS_TUILES", compte, "OBJETS", len(col.objects))
bpy.ops.render.render(write_still=True)
print("SCENE_V03", SORTIE)
