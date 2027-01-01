"""Grain fin sur les matériaux de sol en photo aérienne (floue de près en périphérie, 50 cm par pixel) : la couleur de la photo est
multipliée par un bruit procédural à deux échelles, sans changer la teinte moyenne. Les liens d'origine restent reconstructibles
(nœuds ajoutés nommés « detail_… »). Usage : -- enregistrer ; ou « soldetail » dans le contrôle."""
import sys
from pathlib import Path

import bpy

ICI = Path(__file__).resolve().parent


def poser():
    faits = []
    for m in bpy.data.materials:
        photo = m.use_nodes and any(n.type == "TEX_IMAGE" and n.image and "ortho" in (n.image.filepath + n.image.name).lower() for n in m.node_tree.nodes)
        if not (m.users and (photo or (m.use_nodes and m.name.startswith("SOL05_")))):
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf or not bsdf.inputs["Base Color"].is_linked or nt.nodes.get("detail_mult"):
            continue
        source = bsdf.inputs["Base Color"].links[0].from_socket
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        geo.name = "detail_pos"
        somme = None
        for i, echelle in enumerate((2.5, 0.35)):
            bruit = nt.nodes.new("ShaderNodeTexNoise")
            bruit.name = f"detail_bruit{i}"
            bruit.inputs["Scale"].default_value = echelle
            bruit.inputs["Detail"].default_value = 3.0
            nt.links.new(geo.outputs["Position"], bruit.inputs["Vector"])
            plage = nt.nodes.new("ShaderNodeMapRange")
            plage.name = f"detail_plage{i}"
            for nom, val in (("From Min", 0.3), ("From Max", 0.7), ("To Min", 0.55 if i == 0 else 0.78), ("To Max", 1.45 if i == 0 else 1.22)):
                plage.inputs[nom].default_value = val
            nt.links.new(bruit.outputs["Fac"], plage.inputs["Value"])
            if somme is None:
                somme = plage.outputs["Result"]
            else:
                x = nt.nodes.new("ShaderNodeMath")
                x.name, x.operation = "detail_x", "MULTIPLY"
                nt.links.new(somme, x.inputs[0])
                nt.links.new(plage.outputs["Result"], x.inputs[1])
                somme = x.outputs["Value"]
        mult = nt.nodes.new("ShaderNodeVectorMath")
        mult.name, mult.operation = "detail_mult", "SCALE"
        nt.links.new(source, mult.inputs[0])
        nt.links.new(somme, mult.inputs["Scale"])
        nt.links.new(mult.outputs["Vector"], bsdf.inputs["Base Color"])
        faits.append(m.name)
    print("RAPPORT sol : matériaux retouchés", len(faits), [f for f in faits if not f.startswith("SOL05_")], flush=True)
    return len(faits)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
