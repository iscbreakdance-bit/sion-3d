"""Pose les bacs plantés de la rue de l'Industrie (kit 67_KIT_JARDIN, en instances) aux emplacements relevés sur la vue aérienne
SWISSIMAGE 10 cm (© swisstopo, 2023). Positions lues à la main (précision ~0,5 m), orientation ESTIMÉE (pente de la rue).
Usage (dans SION_3D.blend) : -- enregistrer → collection 68_POSE_INDUSTRIE ; ou importé par controle_enregistre.py (« industrie »)."""
import math
import sys

import bpy

# (px, py) dans la découpe (1400,4500) de la tuile 2594-1119 à 0,1 m/px ; "b" = bac coudé avec banc
RELEVE = """150,432 283,400 313,358 351,321 366,379 341,283,b 449,318,b 441,280,b 527,296 557,359 592,323 577,250,b 623,290 665,315
686,266 724,319 661,245 697,218,b 843,265 973,193 981,230 1108,202 1154,168 1448,210 261,495 82,545 1432,73 1450,99 1504,110
1498,66 1587,80 1602,33""".split()


def poser():
    from mathutils import Vector

    assert not bpy.data.collections.get("68_POSE_INDUSTRIE"), "68_POSE_INDUSTRIE existe déjà"
    sources = {n: bpy.data.objects[n].data for n in ("SM_Jardin_bac_plante", "SM_Jardin_bac_banc")}
    from commun import sol_bvh

    sol = sol_bvh()
    col = bpy.data.collections.new("68_POSE_INDUSTRIE")
    bpy.context.scene.collection.children.link(col)
    for i, texte in enumerate(RELEVE):
        v = texte.split(",")
        x, y = 140 + int(v[0]) / 10, -450 - int(v[1]) / 10
        nom = "SM_Jardin_bac_banc" if len(v) == 3 else "SM_Jardin_bac_plante"
        o = bpy.data.objects.new(f"industrie_bac_{i:02d}", sources[nom])
        o.location = Vector((x, y, sol(x, y)))
        o.rotation_euler.z = math.radians(13 + (180 if i % 2 else 0))
        o.scale = (0.85, 0.85, 1.0)  # les bacs vus d'en haut font environ 4 m
        o["source"] = "emplacement : SWISSIMAGE 10 cm © swisstopo"
        col.objects.link(o)
    print("RAPPORT bacs posés", len(col.objects), "altitudes", round(min(o.location.z for o in col.objects), 1),
          round(max(o.location.z for o in col.objects), 1), flush=True)
    return len(col.objects)


if __name__ == "__main__":
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
