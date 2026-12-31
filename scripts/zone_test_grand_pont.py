"""ZONE TEST (Grand-Pont, rayon 120 m) : pose des INSTANCES liées des composants 40_COMPOSANTS (mêmes données de maillage, pas de copie de géométrie)
dans la collection 41_ZONE_TEST_GRAND_PONT, aux positions OSM de 07_SUIVI/zone_test/candidats_grand_pont.json (bancs, arceaux vélo).
Préserve la géométrie existante : rien n'est supprimé ; les anciens bancs-boîtes de 33_MOBILIER_OSM situés à moins de 2 m d'un banc OSM
(s'ils sont des objets séparés) sont seulement MASQUÉS (hide_viewport/hide_render, réversible) et listés. Orientation : parallèle à la rue la plus proche
n'est pas connue → orientation par défaut face à l'axe de la rue Grand-Pont (à vérifier à l'œil). Relançable (collection refaite). Rapport : lignes RAPPORT."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer, sol_bvh  # noqa: E402
cand = json.load(open(ICI.parent / "07_SUIVI/zone_test/candidats_grand_pont.json"))
NOM = "41_ZONE_TEST_GRAND_PONT"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
sol = sol_bvh()
CIBLE = {"bench": ("ITK_SION_01_01_Banc_dossier", "ITK_SION_01_02_Banc_sans_dossier"), "bicycle_parking": ("ITK_SION_01_06_Arceau_velo",)}
ancien = bpy.data.collections.get("33_MOBILIER_OSM")
anciens = [o for o in (ancien.objects if ancien else []) if o.type == "MESH"]
n = {"posés": 0, "masqués": 0, "absents": 0}
for o in cand["objets"]:
    noms = CIBLE[o["type"]]
    nom = noms[1] if (o["type"] == "bench" and o["tags"].get("backrest") == "no") else noms[0]
    src = bpy.data.objects.get(nom)
    if src is None:
        n["absents"] += 1; continue
    z = sol(o["x"], o["y"])
    if z is None:
        n["absents"] += 1; continue
    inst = bpy.data.objects.new(f"ZT_{o['type']}_{o['osm_id']}", src.data)  # données partagées = instance liée
    inst.location = (o["x"], o["y"], z); inst.rotation_euler = (0, 0, math.radians(0))
    inst["osm_id"] = o["osm_id"]; inst["source_composant"] = nom; inst["statut"] = "ZONE_TEST_MESH_DEV_CONCEPT_IA"
    inst["position"] = "OSM (ODbL © OpenStreetMap contributors) ; orientation par défaut, non relevée"
    col.objects.link(inst); n["posés"] += 1
    if o["type"] == "bench":
        for a in anciens:
            if (a.location.xy - Vector((o["x"], o["y"]))).length < 2.0 and len(a.data.polygons) < 100:
                a.hide_viewport = a.hide_render = True; n["masqués"] += 1
print("RAPPORT zone test", n, "anciens objets 33_MOBILIER_OSM visibles testés", len(anciens))
enregistrer()
print("RAPPORT enregistré")
