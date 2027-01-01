"""Toits du centre habillés avec la photo aérienne (© swisstopo, SWISSIMAGE 10 cm 2023, réduite à 0,2 m).
Faces inclinées vers le ciel des bâtiments officiels, sur les 4 tuiles du secteur fin ; aucune géométrie ni UV modifiée.
Images : python3 -I toits_photo.py (sans Blender). Essai : controle_enregistre.py <dossier> toits vues=C10_toits
Enregistrer : creneau.sh toits_photo.py enregistrer"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
TEX = ICI.parent / "03_GEODATA/Secteur_fin/textures"
TUILES = {"2593-1119": (-1000, -1000), "2593-1120": (-1000, 0), "2594-1119": (0, -1000), "2594-1120": (0, 0)}  # coin sud-ouest, m
COLLECTIONS = ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_MANQUANTS", "44_BATIMENTS_OSM_MANQUANTS")


def matiere(tuile, x0, y0):
    import bpy

    nom = "TOIT_PHOTO_" + tuile
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    image = nt.nodes.new("ShaderNodeTexImage")
    chemin = TEX / f"toit_{tuile}.jpg"
    image.image = bpy.data.images.load(str(chemin), check_existing=True)
    image.image.filepath = bpy.path.relpath(str(chemin))
    image.extension = "EXTEND"
    geo, carte = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMapping")
    carte.vector_type = "TEXTURE"
    carte.inputs["Location"].default_value = (x0, y0, 0)
    carte.inputs["Scale"].default_value = (1000, 1000, 1)
    nt.links.new(geo.outputs["Position"], carte.inputs["Vector"])
    nt.links.new(carte.outputs["Vector"], image.inputs["Vector"])
    nt.links.new(image.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def poser():
    import bpy
    import numpy as np

    total, faits = 0, set()
    for nom in COLLECTIONS:
        col = bpy.data.collections.get(nom)
        for o in (col.all_objects if col else []):
            if o.type != "MESH" or o.data.name in faits or not o.data.polygons:
                continue
            faits.add(o.data.name)
            me, mw = o.data, np.array(o.matrix_world)
            n = len(me.polygons)
            c, nor = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
            me.polygons.foreach_get("center", c)
            me.polygons.foreach_get("normal", nor)
            c = c.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            nor = nor.reshape(-1, 3) @ np.linalg.inv(mw[:3, :3])
            haut = nor[:, 2] / np.maximum(np.linalg.norm(nor, axis=1), 1e-9) > 0.3
            indices = np.empty(n, np.int32)
            me.polygons.foreach_get("material_index", indices)
            change = False
            for tuile, (x0, y0) in TUILES.items():
                dans = haut & (c[:, 0] >= x0) & (c[:, 0] < x0 + 1000) & (c[:, 1] >= y0) & (c[:, 1] < y0 + 1000)
                if dans.any():
                    m = matiere(tuile, x0, y0)
                    if m.name not in [k.name for k in me.materials if k]:
                        me.materials.append(m)
                    indices[dans] = next(i for i, k in enumerate(me.materials) if k and k.name == m.name)
                    total += int(dans.sum())
                    change = True
            if change:
                me.polygons.foreach_set("material_index", indices)
                me.update()
    assert total, "aucune face de toit trouvée"
    print("RAPPORT toits photo : faces", total, "maillages lus", len(faits), flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
    except ImportError:
        from PIL import Image

        Image.MAX_IMAGE_PIXELS = 200_000_000
        for t in TUILES:
            with Image.open(TEX / f"ortho_{t}.jpg") as im:
                im.reduce(2).save(TEX / f"toit_{t}.jpg", quality=90)
        print("RESULTAT=OK")
    else:
        sys.path.insert(0, str(ICI))
        from commun import enregistrer

        if "enregistrer" in sys.argv:
            poser()
            enregistrer()
            print("RAPPORT enregistré")
            print("RESULTAT=OK", flush=True)
