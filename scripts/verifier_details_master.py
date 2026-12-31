"""Rouvre MASTER et vérifie les ajouts sans modifier la scène."""
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "05_BLENDER" / "moderne"
MASTER = D / "SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
scene = bpy.context.scene
required = [
    "SION_TERRAIN_MODERNE_10m", "CAMERA_VALERE", "CAMERA_TOURBILLON",
    "CAMERA_MAJORIE", "Valere_basilique_nef", "Valere_clocher",
    "Tourbillon_donjon", "Tourbillon_tour_ronde", "Majorie_corps_principal",
]
missing = [name for name in required if name not in bpy.data.objects]
if missing:
    raise RuntimeError(f"Objets manquants : {missing}")
counts = {
    "terrain_sommets": len(bpy.data.objects["SION_TERRAIN_MODERNE_10m"].data.vertices),
    "routes": len(bpy.data.collections["05_ROUTES_SWISSTLM3D"].objects),
    "valere": len(bpy.data.collections["06_VALERE_DETAILS"].objects),
    "tourbillon": len(bpy.data.collections["07_TOURBILLON_DETAILS"].objects),
    "majoriе": len(bpy.data.collections["08_MAJORIE_DETAILS"].objects),
    "origine": "EPSG:2056 ; E 2594000 / N 1120000 = X 0 / Y 0",
    "echelle": "1 unité Blender = 1 mètre",
    "statut_monuments": scene.get("statut_monuments"),
    "fichier_octets": MASTER.stat().st_size,
}
assert counts["routes"] > 100
assert counts["valere"] > 40
assert counts["tourbillon"] > 40
assert counts["terrain_sommets"] == 997500
(D / "verification_reouverture_details.json").write_text(json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8")
print("VERIFICATION_REOUVERTURE_OK", json.dumps(counts, ensure_ascii=False), flush=True)
