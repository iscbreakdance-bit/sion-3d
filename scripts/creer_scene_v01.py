"""Crée SION_1950_V01_TERRAIN.blend sans écraser une scène existante.
Exécution : Blender --background --factory-startup --python ce_fichier.py
Le relief est moderne (swissALTI3D 2024), pas un relevé historique de 1950.
Les quatre objets SION_REPERES sont des positions, pas des modèles de monuments.
"""
import csv
import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "05_BLENDER" / "SION_1950_V01_TERRAIN.blend"
if OUT.exists():
    raise FileExistsError(f"Refus d'écraser : {OUT}")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for collection in list(bpy.data.collections):
    bpy.data.collections.remove(collection)

scene = bpy.context.scene
scene.name = "SION_1950_V01_TERRAIN"
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"
scene.unit_settings.scale_length = 1.0
scene["projet"] = "SION_1950"
scene["crs"] = "EPSG:2056 / CH1903+ LV95"
scene["origine_E"] = 2594000.0
scene["origine_N"] = 1120000.0
scene["origine_Z"] = 0.0
scene["echelle"] = "1 unité Blender = 1 mètre"
scene["axes"] = "X = est ; Y = nord ; Z = altitude"
scene["statut_terrain"] = "MODERNE — swissALTI3D 2024, proxy de terrain"
scene["statut_reperes"] = "Positions actuelles ; présence en 1950 non vérifiée par ce fichier"
scene["batiments_historiques"] = "Aucun bâtiment reconstitué dans V01"


def collection(nom):
    col = bpy.data.collections.new(nom)
    scene.collection.children.link(col)
    return col


def deplacer(obj, col):
    for ancienne in list(obj.users_collection):
        ancienne.objects.unlink(obj)
    col.objects.link(obj)


terrain_col = collection("01_TERRAIN_MODERNE_2024")
reperes_col = collection("02_REPERES_PAS_MONUMENTS")
materiel_col = collection("03_CAMERA_ET_LUMIERE")

bpy.ops.wm.obj_import(
    filepath=str(ROOT / "05_BLENDER" / "terrain_ville.obj"),
    forward_axis="Y",
    up_axis="Z",
)
importes = [obj for obj in bpy.context.selected_objects if obj.type == "MESH"]
if len(importes) != 1:
    raise RuntimeError(f"Un seul terrain attendu, reçu : {len(importes)}")
terrain = importes[0]
terrain.name = "TERRAIN_SION_swissALTI3D_2024_5m"
deplacer(terrain, terrain_col)
terrain["source"] = "swisstopo swissALTI3D 2024"
terrain["resolution_m"] = 5.0
terrain["historique"] = False
terrain["limites"] = "Le relief moderne peut différer du relief de 1950."
for poly in terrain.data.polygons:
    poly.use_smooth = True

mat = bpy.data.materials.new("Terrain — gris terreux")
mat.diffuse_color = (0.29, 0.34, 0.25, 1)
mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
terrain.data.materials.append(mat)

reperes = []
with (ROOT / "02_CARTES" / "reperes.csv").open(encoding="utf-8") as f:
    for row in csv.DictReader(f):
        x = float(row["E_LV95"]) - 2594000.0
        y = float(row["N_LV95"]) - 1120000.0
        inverse = terrain.matrix_world.inverted()
        depart = inverse @ Vector((x, y, 5000.0))
        direction = inverse.to_3x3() @ Vector((0, 0, -1))
        touche, local, _, _ = terrain.ray_cast(depart, direction)
        if not touche:
            raise RuntimeError(f"Altitude introuvable pour {row['nom']}")
        z = (terrain.matrix_world @ local).z
        nom = "REPERE_" + row["nom"].replace(" ", "_")
        obj = bpy.data.objects.new(nom, None)
        reperes_col.objects.link(obj)
        obj.empty_display_type = "SPHERE"
        obj.empty_display_size = 35.0
        obj.color = (1.0, 0.12, 0.03, 1.0)
        obj.show_in_front = True
        obj.location = (x, y, z)
        obj["E_LV95"] = float(row["E_LV95"])
        obj["N_LV95"] = float(row["N_LV95"])
        obj["altitude_m"] = z
        obj["altitude_validee"] = True
        obj["source"] = row["source"]
        obj["notes"] = row["notes"]
        obj["statut"] = "REPERE — aucun volume historique modélisé"
        reperes.append({"nom": row["nom"], "x_local": x, "y_local": y, "z_m": z})

monde = bpy.data.worlds.new("Ciel gris clair")
scene.world = monde
monde.use_nodes = True
monde.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.63, 0.72, 1)
monde.node_tree.nodes["Background"].inputs[1].default_value = 0.6

bpy.ops.object.light_add(type="SUN", location=(-2500, 2000, 5000))
soleil = bpy.context.object
soleil.name = "SOLEIL_RELIEF"
soleil.rotation_euler = (0.45, -0.55, -0.5)
soleil.data.energy = 2.0
soleil.data.angle = 0.12
deplacer(soleil, materiel_col)

bpy.ops.object.camera_add(location=(-4300, -4800, 3900))
camera = bpy.context.object
camera.name = "CAMERA_VUE_GENERALE"
cible = Vector((0, 0, 650))
camera.rotation_euler = (cible - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 6100
camera.data.clip_end = 20000
deplacer(camera, materiel_col)
scene.camera = camera

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 1200
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(ROOT / "05_BLENDER" / "SION_1950_V01_TERRAIN.png")
scene.view_settings.view_transform = "AgX"

bpy.ops.wm.save_as_mainfile(filepath=str(OUT), check_existing=False)
print("SCENE_V01_CREEE", OUT)
print("REPERES", json.dumps(reperes, ensure_ascii=False))
