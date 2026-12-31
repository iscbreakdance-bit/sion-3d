"""Contrôle de la scène d'essai : peindre / effacer met à jour les semis, carte de peinture lisible, FBX relisible.
Usage : SCRIPT=verifier.py bash lancer.sh   (ne sauvegarde rien)"""
import bpy, json, os, sys
import numpy as np

SORTIE = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(SORTIE, "TEST_PINCEAUX.blend"))


def compte():
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    return sum(1 for i in dg.object_instances if i.is_instance)


sol = bpy.data.objects["SOL"]
g = sol.vertex_groups["herbe"]
tous = list(range(len(sol.data.vertices)))
r = {"instances_depart": compte()}
g.add(tous, 1.0, "REPLACE"); sol.data.update()
r["apres_herbe_partout"] = compte()
g.add(tous, 0.0, "REPLACE"); sol.data.update()
r["apres_herbe_effacee"] = compte()

img = bpy.data.images.load(os.path.join(SORTIE, "unreal", "carte_peinture_RGBA.png"))
px = np.array(img.pixels[:]).reshape(img.size[1], img.size[0], 4)
r["carte_taille"] = list(img.size)
r["carte_pixels_peints_par_canal_herbe_jardin_cailloux_eau"] = [int((px[..., k] > .5).sum()) for k in range(4)]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(SORTIE, "unreal", "prefabs.fbx"))
r["fbx_modeles"] = {o.name: [round(d, 3) for d in o.dimensions] for o in bpy.data.objects if o.type == "MESH"}
print("RAPPORT", json.dumps(r, ensure_ascii=False))
assert r["apres_herbe_effacee"] < r["instances_depart"] < r["apres_herbe_partout"], "la peinture ne met pas à jour les semis"
assert all(n > 0 for n in r["carte_pixels_peints_par_canal_herbe_jardin_cailloux_eau"]), "un canal de la carte est vide"
assert len(r["fbx_modeles"]) == 10 and all(0 < max(d) < 1 for d in r["fbx_modeles"].values()), "FBX : modèles manquants ou échelle fausse"
print("PASS")
