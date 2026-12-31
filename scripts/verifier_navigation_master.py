"""Vérifie les deux modes d'affichage après réouverture de MASTER."""
from pathlib import Path
import json
import bpy
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"05_BLENDER"/"moderne"
M=D/"SION_MODERNE_MASTER.blend"
bpy.ops.wm.open_mainfile(filepath=str(M))
s=bpy.context.scene
full=s.view_layers["01_INTEGRATION_COMPLETE"]
light=s.view_layers["02_NAVIGATION_LEGERE"]
result={
 "terrain_detaille":len(bpy.data.objects["SION_TERRAIN_MODERNE_10m"].data.vertices),
 "terrain_leger":len(bpy.data.objects["SION_TERRAIN_NAVIGATION_50m"].data.vertices),
 "mode_actif":bpy.context.view_layer.name,
 "complet_terrain_10m_visible":not full.layer_collection.children["01_TERRAIN_PHOTO_ACTUEL"].exclude,
 "complet_terrain_50m_masque":full.layer_collection.children["11_TERRAIN_NAVIGATION_LEGER"].exclude,
 "leger_terrain_10m_masque":light.layer_collection.children["01_TERRAIN_PHOTO_ACTUEL"].exclude,
 "leger_terrain_50m_visible":not light.layer_collection.children["11_TERRAIN_NAVIGATION_LEGER"].exclude,
 "leger_facades_masquees":light.layer_collection.children["09_FACADES_CENTRE_APPROX"].exclude,
 "leger_vegetation_masquee":light.layer_collection.children["10_VEGETATION_ORTHOPHOTO_APPROX"].exclude,
 "rendu_complet_actif":full.use and not light.use,
 "fichier_octets":M.stat().st_size,
}
assert result["terrain_detaille"]==997500
assert 30000<result["terrain_leger"]<50000
assert all(v for k,v in result.items() if k not in {"terrain_detaille","terrain_leger","mode_actif","fichier_octets"})
(D/"verification_navigation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print("NAVIGATION_VERIFIEE",json.dumps(result,ensure_ascii=False),flush=True)
