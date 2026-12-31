"""Pose les tuiles de sol à 0,5 m (sol_tuiles_05m.py) sur le grand terrain.
Une matière par tuile, image placée d'après la position réelle : aucune UV modifiée.
Usage : creneau.sh sol_05m.py <dossier> [tuiles=2591-1118,…]   images, rien enregistré
        creneau.sh sol_05m.py enregistrer [tuiles=toutes]      enregistre"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DOSSIER = ICI.parent / "03_GEODATA/Orthophotos_actuelles/tuiles_05m"


def matiere(modele, tuile):
    """Copie de la matière du terrain, avec l'image de la tuile à la place de l'ancienne."""
    import bpy

    m = modele.copy()
    m.name = "SOL05_" + tuile["fichier"][4:-4]
    nt = m.node_tree
    image = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    image.image = bpy.data.images.load(str(DOSSIER / tuile["fichier"]), check_existing=True)
    image.image.filepath = bpy.path.relpath(str(DOSSIER / tuile["fichier"]))
    image.extension = "EXTEND"
    geo, carte = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMapping")
    carte.vector_type = "TEXTURE"  # (position - coin) / taille
    carte.inputs["Location"].default_value = (tuile["x0"], tuile["y0"], 0)
    carte.inputs["Scale"].default_value = (tuile["taille_m"], tuile["taille_m"], 1)
    nt.links.new(geo.outputs["Position"], carte.inputs["Vector"])
    nt.links.new(carte.outputs["Vector"], image.inputs["Vector"])
    return m


def poser(tuiles):
    """Donne la matière de sa tuile à chaque face du grand terrain dont le centre tombe dedans."""
    import bpy
    import numpy as np

    total = {t["fichier"]: 0 for t in tuiles}
    for o in bpy.data.collections["01_TERRAIN_PHOTO_ACTUEL"].all_objects:
        if o.type != "MESH" or not o.data.materials:
            continue
        me = o.data
        n = len(me.polygons)
        centres = np.empty(n * 3, np.float32)
        me.polygons.foreach_get("center", centres)
        mw = np.array(o.matrix_world)
        c = centres.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        indices = np.empty(n, np.int32)
        me.polygons.foreach_get("material_index", indices)
        modele = next((m for m in me.materials if m and m.node_tree and any(k.type == "TEX_IMAGE" for k in m.node_tree.nodes)), None)
        if not modele:
            print("RAPPORT terrain sans image, laissé :", o.name, flush=True)
            continue
        for t in tuiles:
            dans = (c[:, 0] >= t["x0"]) & (c[:, 0] < t["x0"] + t["taille_m"]) & (c[:, 1] >= t["y0"]) & (c[:, 1] < t["y0"] + t["taille_m"])
            if dans.any():
                me.materials.append(matiere(modele, t))
                indices[dans] = len(me.materials) - 1
                total[t["fichier"]] += int(dans.sum())
        me.polygons.foreach_set("material_index", indices)
        me.update()
    for k, v in total.items():
        print("RAPPORT tuile", k, v, "faces", "" if v else "ATTENTION : rien", flush=True)
    return total


def principal():
    import bpy
    from mathutils import Vector

    sys.path.insert(0, str(ICI))
    from commun import credit, enregistrer

    args = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"]
    garder = "enregistrer" in args
    dossier = next((a for a in args if a != "enregistrer" and "=" not in a), None)
    choix = next((a[7:].split(",") for a in args if a.startswith("tuiles=")), ["2591-1118"])
    index = json.loads((DOSSIER / "index.json").read_text())["tuiles"]
    tuiles = index if choix == ["toutes"] else [t for t in index if t["fichier"][4:-4] in choix]
    assert tuiles, ("tuile inconnue", choix)
    poser(tuiles)
    if garder:
        enregistrer()
        print("RAPPORT enregistré")
        print("RESULTAT=OK", flush=True)
        return
    assert dossier, "usage : sol_05m.py <dossier> | enregistrer"
    import details_villages as dv

    t = tuiles[0]
    x, y = t["x0"] + 500, t["y0"] + 500
    vues = {"SOL_haut": ((x - 100, y - 700, 1150), (x, y, 480), 35), "SOL_bas": ((x - 60, y - 260, 560), (x + 90, y - 40, 482), 28)}
    dv.NOM = "01_TERRAIN_PHOTO_ACTUEL"
    dv.alleger({n: ((x, y), 200) for n in vues})
    dv.vider()
    sc = bpy.context.scene
    credit(sc)
    cam = bpy.data.cameras.new("V_sol")
    cam.clip_end = 20000
    oc = bpy.data.objects.new("V_sol", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 16
    sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 640, 100
    sc.render.image_settings.file_format = "JPEG"
    for nom, (pos, but, cam.lens) in vues.items():
        oc.location = pos
        oc.rotation_euler = (Vector(but) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(Path(dossier) / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", sc.render.filepath, flush=True)
    print("RAPPORT contrôle terminé, rien enregistré")
    print("RESULTAT=OK", flush=True)


if __name__ == "__main__":
    principal()
