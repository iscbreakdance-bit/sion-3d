"""Centre de Sion : un seul style d'arbre autour de la Planta et de la cathédrale.

- arbres en boules (DETAIL_arbre), cônes (Arbre_sapin) et feuillus simples à moins de RAYON m du centre → modèles
  Poly Haven (CC0) déjà dans le .blend, à hauteur égale ; l'ancien maillage est noté dans « mesh_origine » ;
- buissons détaillés plantés sur un pavage ou une route → 90_REMPLACES (rien supprimé).
Essences génériques, pas les arbres réels. À relancer après nature_mobilier.py, plantes_polyhaven.py ou details_pietons.py.
  creneau.sh harmoniser_arbres.py essai <dossier> | enregistrer"""
import math
import random
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import credit, enregistrer, sol_bvh, sol_chaussee  # noqa: E402

CENTRE, RAYON = Vector((-190, 210)), 320
args = sys.argv[sys.argv.index("--") + 1:]
rnd = random.Random(26)


def hauteur(me):
    zs = [v.co.z for v in me.vertices]
    return max(zs) - min(zs)


modeles = [bpy.data.meshes["PH_tree_small_02_LOD1"]]  # island_tree_02 écarté : troncs tordus (essai du 26.12)
TORDU = bpy.data.meshes["PH_island_tree_02_LOD1"]
haut = {me.name: hauteur(me) for me in [*modeles, TORDU]}
refs = {}
bilan = Counter()

sols = [o for n in ("OSM_pavage", "CHEMINS_paves") if (o := bpy.data.objects.get(n))]
for nom in ("35_PAVAGE", "36_ROUTES_FUSION"):
    c = bpy.data.collections.get(nom)
    if c:
        sols += [o for o in c.all_objects if o.type == "MESH" and o not in sols and not o.hide_render]
V, F = [], []
for o in sols:
    b, M = len(V), o.matrix_world
    V.extend(M @ v.co for v in o.data.vertices)
    F.extend([b + i for i in p.vertices] for p in o.data.polygons)
pave = BVHTree.FromPolygons(V, F)
cote = bpy.data.collections["90_REMPLACES"]

for o in list(bpy.context.scene.objects):
    if o.type != "MESH" or not o.name.startswith(("arbre", "DETAIL_arbre")):
        continue
    p = o.matrix_world.translation
    if (p.xy - CENTRE).length > RAYON or any(c == cote for c in o.users_collection):
        continue
    origine = o.get("mesh_origine", o.data.name)
    if origine.startswith(("Arbre_feuillu", "Arbre_sapin", "ITK_arbre_ville")) and not o.data.name.startswith("PH_"):
        if origine not in refs:
            refs[origine] = hauteur(bpy.data.meshes[origine])
        cible = refs[origine] * o.scale[2] * (0.8 if origine.startswith("Arbre_sapin") else 1.0)
        me = rnd.choice(modeles)
        o["mesh_origine"], o["echelle_origine"] = origine, o.scale[0]
        o.data = me
        k = cible / haut[me.name]
        o.scale = (k, k, k)
        o.display_type = "BOUNDS"
        bilan[origine] += 1
    elif o.data == TORDU:
        k = o.scale[2] * haut[TORDU.name] / haut[modeles[0].name]
        o.data, o.scale = modeles[0], (k, k, k)
        bilan["tronc tordu remplacé"] += 1
    elif origine.startswith("Arbuste") and o.data.name.startswith("PH_"):
        if pave.ray_cast(Vector((p.x, p.y, p.z + 0.8)), Vector((0, 0, -1)), 1.6)[0] is not None:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            cote.objects.link(o)
            bilan["buisson sur pavé retiré"] += 1
print("RAPPORT harmonisation", dict(bilan), "faces par modèle", [len(m.polygons) for m in modeles], flush=True)

if args[0] == "enregistrer":
    enregistrer()
    print("RAPPORT enregistré", flush=True)
else:
    sc = bpy.context.scene
    credit(sc)
    sol = sol_chaussee(sol_bvh())
    sc.view_settings.exposure += 1.0
    dg = bpy.context.evaluated_depsgraph_get()

    def libre(x, y, bx, by):
        """(x, y) s'il est à ciel ouvert avec 8 m de vue, sinon le point le plus proche qui l'est."""
        for r in [i * 1.5 for i in range(14)]:
            for k in range(1 if r == 0 else 16):
                px, py = x + r * math.cos(k * math.pi / 8), y + r * math.sin(k * math.pi / 8)
                z = sol(px, py)
                if z is None:
                    continue
                oeil, d = Vector((px, py, z + 1.7)), Vector((bx - px, by - py, 0)).normalized()
                if sc.ray_cast(dg, oeil, Vector((0, 0, 1)), distance=60)[0] or sc.ray_cast(dg, oeil, d, distance=8)[0]:
                    continue
                return (px, py), z
        return (x, y), sol(x, y)

    cam = bpy.data.cameras.new("V")
    cam.lens = 22
    oc = bpy.data.objects.new("V", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 10
    sc.render.resolution_x, sc.render.resolution_y = 1120, 750
    sc.render.image_settings.file_format = "JPEG"
    for nom, (a, b) in {"CATHEDRALE": ((-175, 250), (-140, 278)), "PLANTA_large": ((-200, 150), (-200, 230)),
                        "GP_sud_vers_nord": ((-20, 172), (-20, 230))}.items():
        a, z = libre(*a, *b)
        oc.location = (*a, z + 1.7)
        oc.rotation_euler = (Vector((*b, z + 6)) - oc.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{args[1]}/{nom}.jpg"
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", nom, flush=True)
