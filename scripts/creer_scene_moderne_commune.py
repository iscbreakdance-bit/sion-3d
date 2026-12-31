"""Crée la map 3D moderne de toute la commune de Sion, sans historique."""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "05_BLENDER" / "moderne"
SORTIE = DOSSIER / "SION_MODERNE_COMMUNE_V01.blend"
if SORTIE.exists():
    raise FileExistsError(f"Refus d'écraser : {SORTIE}")
archive = np.load(DOSSIER / "terrain_commune_10m.npz")
z = archive["z"]
lignes, colonnes = z.shape
xmin, ymin, xmax, ymax = 2589000, 1113500, 2599500, 1123000

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for col in list(bpy.data.collections):
    bpy.data.collections.remove(col)
scene = bpy.context.scene
scene.name = "SION_MODERNE_COMMUNE_V01"
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"
scene.unit_settings.scale_length = 1
scene["projet"] = "SION_MODERNE"
scene["crs"] = "EPSG:2056 / CH1903+ LV95"
scene["origine_E"] = 2594000.0
scene["origine_N"] = 1120000.0
scene["echelle"] = "1 unité = 1 mètre"
scene["contenu"] = "Relief moderne et orthophoto actuelle ; aucune donnée historique"
scene["bbox_lv95"] = [xmin, ymin, xmax, ymax]
scene["resolution_terrain_m"] = 10.0

col = bpy.data.collections.new("01_TERRAIN_PHOTO_ACTUEL")
scene.collection.children.link(col)
mesh = bpy.data.meshes.new("Grille_terrain_10m")
mesh.vertices.add(lignes * colonnes)
xs = np.arange(colonnes, dtype=np.float32) * 10 + xmin - 2594000
ys = ymax - np.arange(lignes, dtype=np.float32) * 10 - 1120000
xx, yy = np.meshgrid(xs, ys)
coords = np.column_stack((xx.ravel(), yy.ravel(), z.ravel())).astype(np.float32)
mesh.vertices.foreach_set("co", coords.ravel())
a = (np.arange(lignes - 1)[:, None] * colonnes + np.arange(colonnes - 1)[None, :]).ravel()
faces = np.column_stack((a, a + 1, a + colonnes + 1, a + colonnes)).astype(np.int32)
mesh.loops.add(faces.size)
mesh.polygons.add(len(faces))
mesh.loops.foreach_set("vertex_index", faces.ravel())
mesh.polygons.foreach_set("loop_start", np.arange(len(faces), dtype=np.int32) * 4)
mesh.polygons.foreach_set("loop_total", np.full(len(faces), 4, dtype=np.int32))
mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
uv = mesh.uv_layers.new(name="LV95_Orthophoto")
u = (coords[:, 0] - (xmin - 2594000)) / (xmax - xmin)
v = (coords[:, 1] - (ymin - 1120000)) / (ymax - ymin)
uvs = np.column_stack((u, v)).astype(np.float32)
indices = np.empty(len(mesh.loops), dtype=np.int32)
mesh.loops.foreach_get("vertex_index", indices)
uv.data.foreach_set("uv", uvs[indices].ravel())
mesh.update()
obj = bpy.data.objects.new("SION_TERRAIN_MODERNE_10m", mesh)
col.objects.link(obj)
obj["source_relief"] = "swisstopo swissALTI3D 2024"
obj["source_photo"] = "swisstopo SWISSIMAGE, TIME=current ; date exacte non vérifiée"

mat = bpy.data.materials.new("Orthophoto_actuelle")
mat.use_nodes = True
nodes = mat.node_tree.nodes
liens = mat.node_tree.links
bsdf = nodes.get("Principled BSDF")
bsdf.inputs["Roughness"].default_value = 1
tex = nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(str(ROOT / "03_GEODATA" / "Orthophotos_actuelles" / "Sion_commune_actuelle_3072.png"))
tex.image.pack()
liens.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
mesh.materials.append(mat)

materiel = bpy.data.collections.new("02_CAMERA_ET_LUMIERE")
scene.collection.children.link(materiel)
monde = bpy.data.worlds.new("Ciel_neutre")
scene.world = monde
monde.use_nodes = True
monde.node_tree.nodes["Background"].inputs[0].default_value = (0.65, 0.72, 0.82, 1)
monde.node_tree.nodes["Background"].inputs[1].default_value = 0.8
bpy.ops.object.light_add(type="SUN")
soleil = bpy.context.object
soleil.name = "Soleil"
soleil.rotation_euler = (0.5, -0.5, -0.4)
soleil.data.energy = 2
for c in list(soleil.users_collection): c.objects.unlink(soleil)
materiel.objects.link(soleil)
bpy.ops.object.camera_add(location=(-10500, -14000, 10500))
cam = bpy.context.object
cam.name = "Vue_generale_commune"
cam.rotation_euler = (Vector((0, -1750, 800)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 14500
cam.data.clip_end = 50000
for c in list(cam.users_collection): c.objects.unlink(cam)
materiel.objects.link(cam)
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 1400
scene.render.resolution_y = 1400
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(DOSSIER / "SION_MODERNE_COMMUNE_V01.png")
bpy.ops.wm.save_as_mainfile(filepath=str(SORTIE), check_existing=False)
print("SCENE_MODERNE_CREEE", SORTIE)
bpy.ops.render.render(write_still=True)
print("RENDU_MODERNE_TERMINE", scene.render.filepath)
