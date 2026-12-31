"""Fenêtres de façade par shader sur les matériaux « Mur N » (bâtiments officiels), uniquement HORS du secteur fin
(max(|x|,|y|) > 1000 m), là où il n'y a pas de fenêtres modélisées. Grille de 3,4 m en largeur et 3 m en hauteur,
uniquement sur les faces verticales. Aucune géométrie ajoutée. Une seule passe (repère mat['fenetres_shader'])."""
import re
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402


def maths(n, op, a=None, b=None, nom=None):
    m = n.new("ShaderNodeMath")
    m.operation = op
    if a is not None and not hasattr(a, "node"):
        m.inputs[0].default_value = a
    if b is not None and not hasattr(b, "node"):
        m.inputs[1].default_value = b
    return m


def lien(l, src, dst, idx):
    l.new(src, dst.inputs[idx])


def appliquer(mat):
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    pr = next((x for x in n if x.type == "BSDF_PRINCIPLED"), None)
    if pr is None:
        return False
    entree = pr.inputs["Base Color"]
    source = entree.links[0].from_socket if entree.links else None
    geo = n.new("ShaderNodeNewGeometry")
    sep_p = n.new("ShaderNodeSeparateXYZ")
    sep_n = n.new("ShaderNodeSeparateXYZ")
    l.new(geo.outputs["Position"], sep_p.inputs[0])
    l.new(geo.outputs["Normal"], sep_n.inputs[0])
    cross = n.new("ShaderNodeVectorMath")
    cross.operation = "CROSS_PRODUCT"
    l.new(geo.outputs["Normal"], cross.inputs[0])
    cross.inputs[1].default_value = (0, 0, 1)
    norm = n.new("ShaderNodeVectorMath")
    norm.operation = "NORMALIZE"
    l.new(cross.outputs["Vector"], norm.inputs[0])
    dot = n.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    l.new(geo.outputs["Position"], dot.inputs[0])
    l.new(norm.outputs["Vector"], dot.inputs[1])
    # colonnes
    du = maths(n, "DIVIDE", None, 3.4)
    l.new(dot.outputs["Value"], du.inputs[0])
    fu = maths(n, "FRACT")
    l.new(du.outputs[0], fu.inputs[0])
    u1 = maths(n, "GREATER_THAN", None, 0.28)
    l.new(fu.outputs[0], u1.inputs[0])
    u2 = maths(n, "LESS_THAN", None, 0.72)
    l.new(fu.outputs[0], u2.inputs[0])
    # étages
    dv = maths(n, "DIVIDE", None, 3.0)
    l.new(sep_p.outputs["Z"], dv.inputs[0])
    fv = maths(n, "FRACT")
    l.new(dv.outputs[0], fv.inputs[0])
    v1 = maths(n, "GREATER_THAN", None, 0.30)
    l.new(fv.outputs[0], v1.inputs[0])
    v2 = maths(n, "LESS_THAN", None, 0.78)
    l.new(fv.outputs[0], v2.inputs[0])
    # faces verticales
    nz = maths(n, "ABSOLUTE")
    l.new(sep_n.outputs["Z"], nz.inputs[0])
    vert = maths(n, "LESS_THAN", None, 0.35)
    l.new(nz.outputs[0], vert.inputs[0])
    # hors secteur
    ax = maths(n, "ABSOLUTE")
    l.new(sep_p.outputs["X"], ax.inputs[0])
    ay = maths(n, "ABSOLUTE")
    l.new(sep_p.outputs["Y"], ay.inputs[0])
    mx = maths(n, "MAXIMUM")
    l.new(ax.outputs[0], mx.inputs[0])
    l.new(ay.outputs[0], mx.inputs[1])
    hors = maths(n, "GREATER_THAN", None, 1000.0)
    l.new(mx.outputs[0], hors.inputs[0])
    # produit
    chaine = [u1, u2, v1, v2, vert, hors]
    cur = chaine[0].outputs[0]
    for nd in chaine[1:]:
        mul = maths(n, "MULTIPLY")
        l.new(cur, mul.inputs[0])
        l.new(nd.outputs[0], mul.inputs[1])
        cur = mul.outputs[0]
    mix = n.new("ShaderNodeMixRGB")
    mix.blend_type = "MIX"
    mix.inputs["Color2"].default_value = (0.022, 0.028, 0.038, 1)
    l.new(cur, mix.inputs["Fac"])
    if source is not None:
        l.new(source, mix.inputs["Color1"])
    else:
        mix.inputs["Color1"].default_value = tuple(entree.default_value)
    l.new(mix.outputs["Color"], entree)
    mat["fenetres_shader"] = True
    return True


cibles = [m for m in bpy.data.materials if m.use_nodes and re.match(r"^(Mur\b|Batiments)", m.name) and not m.get("fenetres_shader")]
print("RAPPORT matériaux Mur à traiter", len(cibles), [m.name for m in cibles][:20])
ok = sum(1 for m in cibles if appliquer(m))
print("RAPPORT fenêtres shader appliquées", ok)
if ok:
    enregistrer()
    print("RAPPORT enregistré")
