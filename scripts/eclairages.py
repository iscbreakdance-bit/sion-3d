"""Quatre éclairages de Sion (matin, midi, soir, nuit). Positions du soleil ESTIMÉES pour un jour d'été à 46,23° N, pas des éphémérides.
Dans Blender : ouvrir le texte « eclairages.py », choisir MODE puis lancer. « d_origine » revient au réglage du fichier.
Usage script : -- enregistrer (ajoute les soleils et les ciels au fichier, sans changer le réglage affiché)."""
import math
import sys

import bpy

MODE = "midi"
#          azimut (depuis le nord, vers l'est), hauteur, énergie, couleur du soleil, couleur du ciel, force du ciel, exposition
REGLAGES = {
    "matin": (95, 16, 3.0, (1.0, 0.78, 0.56), (0.48, 0.62, 0.86), 0.55, 0.0),
    "midi": (180, 58, 4.5, (1.0, 0.96, 0.90), (0.35, 0.55, 0.90), 0.70, -0.55),
    "soir": (262, 14, 3.6, (1.0, 0.50, 0.24), (0.55, 0.42, 0.55), 0.55, 0.5),
    "nuit": (150, 40, 0.28, (0.55, 0.66, 1.0), (0.020, 0.030, 0.075), 1.0, 1.4),
}
LAMPES = ("37_LAMPADAIRES", "78_LAMPADAIRES_RUES")  # le verre de leurs têtes s'allume la nuit


def creer():
    col = bpy.data.collections.get("107_ECLAIRAGES")
    if col is None:
        col = bpy.data.collections.new("107_ECLAIRAGES")
        bpy.context.scene.collection.children.link(col)
    for nom, (az, h, e, cs, cc, f, _) in REGLAGES.items():
        o = bpy.data.objects.get("Soleil_" + nom)
        if o is None:
            lampe = bpy.data.lights.new("Soleil_" + nom, "SUN")
            lampe.energy, lampe.color, lampe.angle = e, cs, math.radians(0.53)
            o = bpy.data.objects.new("Soleil_" + nom, lampe)
            col.objects.link(o)
            o.rotation_euler = (math.radians(90 - h), 0, math.radians(180 - az))
            o.hide_render = True
            o.hide_set(True) if o.name in bpy.context.view_layer.objects else None
        w = bpy.data.worlds.get("Ciel_" + nom)
        if w is None:
            w = bpy.data.worlds.new("Ciel_" + nom)
            w.use_nodes = True
            fond = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
            fond.inputs[0].default_value = (*cc, 1)
            fond.inputs[1].default_value = f
            w.use_fake_user = True


def regler(mode):
    sc = bpy.context.scene
    creer()
    if "ciel_origine" not in sc:
        sc["ciel_origine"] = sc.world.name if sc.world else ""
        sc["exposition_origine"] = sc.view_settings.exposure
        sc["soleils_origine"] = [o.name for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"
                                 and not o.name.startswith("Soleil_") and not o.hide_render]
    for nom in REGLAGES:
        o = bpy.data.objects["Soleil_" + nom]
        o.hide_render = o.hide_viewport = nom != mode
    for n in sc["soleils_origine"]:
        bpy.data.objects[n].hide_render = bpy.data.objects[n].hide_viewport = mode != "d_origine"
    sc.world = bpy.data.worlds[sc["ciel_origine"] if mode == "d_origine" else "Ciel_" + mode]
    sc.view_settings.exposure = sc["exposition_origine"] + (0 if mode == "d_origine" else REGLAGES[mode][6])
    allumes = 0
    tetes = {m for c in LAMPES if c in bpy.data.collections for o in bpy.data.collections[c].all_objects if o.type == "MESH"
             for m in o.data.materials if m and "verre" in m.name.lower()}
    for m in tetes:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Color"].default_value = (1.0, 0.78, 0.45, 1)
                    n.inputs["Emission Strength"].default_value = 12.0 if mode == "nuit" else 0.0
                    allumes += 1
    print("RAPPORT éclairage", mode, "matériaux de lampes", sorted(m.name for m in tetes), allumes, flush=True)


if __name__ == "__main__":
    if "enregistrer" in sys.argv:
        from pathlib import Path

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from commun import enregistrer

        assert not bpy.data.collections.get("107_ECLAIRAGES")
        creer()
        t = bpy.data.texts.new("eclairages.py")
        t.write(Path(__file__).read_text())
        t.use_fake_user = True
        enregistrer()
        print("RESULTAT=OK", flush=True)
    else:
        regler(MODE)
