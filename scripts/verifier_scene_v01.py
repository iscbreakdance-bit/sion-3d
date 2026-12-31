"""Contrôle la scène V01 dans un processus Blender neuf et produit son aperçu."""
import json
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "05_BLENDER" / "SION_1950_V01_TERRAIN.blend"
CONTROLE = ROOT / "07_SUIVI" / "controle_v01_corrige.json"
IMAGE = ROOT / "05_BLENDER" / "SION_1950_V01_TERRAIN.png"
if CONTROLE.exists() or IMAGE.exists():
    raise FileExistsError("Refus d'écraser un contrôle ou une image existante.")

bpy.ops.wm.open_mainfile(filepath=str(SCENE))
scene = bpy.context.scene
terrain = bpy.data.objects.get("TERRAIN_SION_swissALTI3D_2024_5m")
reperes = sorted(
    [obj for obj in scene.objects if obj.name.startswith("REPERE_")],
    key=lambda obj: obj.name,
)
resultats = {
    "scene": str(SCENE),
    "blender": bpy.app.version_string,
    "terrain_present": terrain is not None and terrain.type == "MESH",
    "sommets_terrain": len(terrain.data.vertices) if terrain else 0,
    "dimensions_terrain_m": list(terrain.dimensions) if terrain else [],
    "reperes": [],
    "unites_metriques": scene.unit_settings.system == "METRIC" and scene.unit_settings.scale_length == 1.0,
    "crs": scene.get("crs"),
    "origine_E": scene.get("origine_E"),
    "origine_N": scene.get("origine_N"),
    "statut_terrain": scene.get("statut_terrain"),
    "statut_historique": "Terrain moderne et repères seulement ; bâtiments de 1950 non reconstitués.",
}
for obj in reperes:
    resultats["reperes"].append({
        "nom": obj.name,
        "position_locale_m": list(obj.location),
        "E_LV95": obj.get("E_LV95"),
        "N_LV95": obj.get("N_LV95"),
        "altitude_validee": obj.get("altitude_validee", False),
    })
verifications = {
    "terrain_640000_sommets": resultats["sommets_terrain"] == 640000,
    "etendue_grille_3995m_zone_4000m": bool(terrain) and abs(terrain.dimensions.x - 3995) < 0.01 and abs(terrain.dimensions.y - 3995) < 0.01,
    "quatre_reperes": len(reperes) == 4,
    "altitudes_valides": len(reperes) == 4 and all(obj.get("altitude_validee") for obj in reperes),
    "georeferencement": resultats["unites_metriques"] and resultats["crs"] == "EPSG:2056 / CH1903+ LV95",
}
resultats["verifications"] = verifications
resultats["controle_technique_reussi"] = all(verifications.values())
CONTROLE.write_text(json.dumps(resultats, ensure_ascii=False, indent=2), encoding="utf-8")
if not resultats["controle_technique_reussi"]:
    raise RuntimeError(f"Contrôle échoué : {verifications}")
bpy.ops.render.render(write_still=True)
print("CONTROLE_V01_REUSSI", CONTROLE)
print("APERÇU_V01", IMAGE)
