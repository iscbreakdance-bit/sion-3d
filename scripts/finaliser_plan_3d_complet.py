"""Finalise l'unique MASTER : vue complète, objets contrôlés et rapport."""
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "05_BLENDER" / "moderne"
MASTER = D / "SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
terrain = bpy.data.objects["SION_TERRAIN_MODERNE_10m"]
batiments = [o for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects if o.type == "MESH"]
visibles = 0
for obj in batiments:
    points = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    hors = any(not (-5000 <= p.x <= 5490 and -6500 <= p.y <= 2490) for p in points)
    obj.hide_render = hors
    obj.hide_viewport = hors
    visibles += not hors
scene.camera = bpy.data.objects["CAMERA_COMMUNE"]
scene.render.resolution_x = 1800
scene.render.resolution_y = 1800
scene.render.resolution_percentage = 100
scene.cycles.samples = 24
scene.render.filepath = str(D / "SION_PLAN_3D_COMPLET.png")
scene["statut"] = "Plan 3D moderne complet selon les références locales disponibles"
scene["sources"] = "swissALTI3D 2024 ; SWISSIMAGE actuelle ; swissBUILDINGS3D 2.0"
scene["batiments_visibles"] = visibles
scene["limites"] = "Routes présentes sur l'orthophoto ; pas de réseau routier 3D séparé"
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), check_existing=False)
rapport = {
    "fichier": str(MASTER),
    "terrain_sommets": len(terrain.data.vertices),
    "terrain_dimensions_m": list(terrain.dimensions),
    "batiments_objets_total": len(batiments),
    "batiments_visibles": visibles,
    "batiments_hors_zone_masques": len(batiments) - visibles,
    "camera": scene.camera.name,
    "texture_integree": any(i.packed_file for i in bpy.data.images),
    "crs": scene.get("crs"),
    "sources": scene.get("sources"),
    "limites": scene.get("limites"),
}
(ROOT / "07_SUIVI" / "moderne" / "controle_plan_3d_complet.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(rapport, ensure_ascii=False), flush=True)
bpy.ops.render.render(write_still=True)
