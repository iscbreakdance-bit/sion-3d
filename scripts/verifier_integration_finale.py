"""Vérifie l'intégration finale après réouverture de MASTER."""
from pathlib import Path
import json
import bpy

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
MASTER=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
scene=bpy.context.scene
checks={
    "terrain":len(bpy.data.objects["SION_TERRAIN_MODERNE_10m"].data.vertices),
    "groupes_routes":len(bpy.data.collections["05_ROUTES_SWISSTLM3D"].objects),
    "fenetres":len(bpy.data.objects["Fenetres_centre_sur_faces_officielles"].data.polygons),
    "arbres":bpy.data.objects["Vegetation_zones_vertes_orthophoto"].get("arbres",0),
    "valere":len(bpy.data.collections["06_VALERE_DETAILS"].objects),
    "tourbillon":len(bpy.data.collections["07_TOURBILLON_DETAILS"].objects),
    "majoriе":len(bpy.data.collections["08_MAJORIE_DETAILS"].objects),
    "crs":scene.get("crs"),
    "origine_E":scene.get("origine_E"),
    "origine_N":scene.get("origine_N"),
    "routes_source":scene.get("routes_source"),
    "fichier_octets":MASTER.stat().st_size,
}
assert checks["terrain"]==997500
assert checks["groupes_routes"]>=5
assert checks["fenetres"]>1000
assert checks["arbres"]>500
assert checks["valere"]>100 and checks["tourbillon"]>100
assert checks["origine_E"]==2594000 and checks["origine_N"]==1120000
for filename in ["SION_INTEGRATION_COMMUNE.png","SION_INTEGRATION_CENTRE.png"]:
    p=D/filename
    assert p.exists() and p.stat().st_size>100000, filename
(D/"verification_integration_finale.json").write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding="utf-8")
print("INTEGRATION_FINALE_VERIFIEE",json.dumps(checks,ensure_ascii=False),flush=True)
