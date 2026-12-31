"""Retire tout ou partie des plantes Poly Haven (les modèles restent sur le disque, plantes_polyhaven.py les remet).
Arguments : arbres herbe buissons (ce qu'on retire). "enregistrer" pour garder le résultat ; "vue" + dossier pour un rendu témoin."""
import sys, runpy
from pathlib import Path
import bpy
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer
args = sys.argv[sys.argv.index("--") + 1:]
prefixes = {"arbres": ("PH_tree", "PH_island"), "buissons": ("PH_shrub_02",)}
for quoi, p in prefixes.items():
    if quoi in args:
        for o in bpy.data.collections["19_NATURE_MOBILIER"].objects:
            if o.type == "MESH" and o.data.name.startswith(p) and "mesh_origine" in o:
                o.data = bpy.data.meshes[o["mesh_origine"]]
                k = o["echelle_origine"]; o.scale = (k, k, k); o.display_type = "TEXTURED"
# 46_PLANTES contient l'herbe (« plante ») et les pieds de buisson (« plante_buisson »)
noms = {n for k, n in (("herbe", "plante"), ("buissons", "plante_buisson")) if k in args}
if noms and "46_PLANTES" in bpy.data.collections:
    bpy.data.batch_remove([o for o in bpy.data.collections["46_PLANTES"].objects if o.name.split(".")[0] in noms])
meshes = [m for m in bpy.data.meshes if m.name.startswith("PH_") and not m.users]
mats = {s for m in meshes for s in m.materials if s}
bpy.data.batch_remove(meshes)
mats = [m for m in mats if not m.users]
images = {n.image for m in mats if m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
bpy.data.batch_remove(mats)
bpy.data.batch_remove([i for i in images if not i.users])
print("RAPPORT retiré", [a for a in args if a in ("arbres", "herbe", "buissons")], "maillages", len(meshes), "matériaux", len(mats), "images", len(images))
if "enregistrer" in args:
    enregistrer(); print("RAPPORT enregistré")
if "vue" in args:
    sys.argv = sys.argv[:sys.argv.index("--") + 1] + [args[-1]]
    runpy.run_path(str(ICI / "vue_nouveaux.py"), run_name="__main__")
