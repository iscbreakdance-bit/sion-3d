"""Matériau « Pavé brun-rouge Sion » (rue du Grand-Pont) : petits pavés brun-rouge avec joints et plages de dalles grises.
D'après PHOTOS_FACADES/Grand_Pont f007, f008, f022. Procédural, sans UV ni image : coordonnées = position en mètres dans la scène.
Toutes les tailles sont estimées à l'œil sur les photos (aucune n'est relevée). Les couleurs partent de pixels de f007/f008.

Importer ce fichier n'exécute rien. Appel : pave_grand_pont()  (n'enregistre pas le .blend).
Non reproduit : la pose des pavés en arcs.
"""
import bpy

NOM = "Pavé brun-rouge Sion"

PAVE = 0.10          # m, côté d'un pavé (estimé)
JOINT = 0.012        # m, largeur d'un joint (estimé)
MAILLE_DALLE = 2.4   # m, écart moyen entre centres de plages possibles (estimé)
PART_DALLES = 0.18   # part des cases qui deviennent une dalle grise (estimé)
BORD_DALLE = 0.15    # m, retrait de la dalle dans sa case (estimé)
ONDE = 0.20          # m, période des ondulations gravées sur les dalles, vues sur f008 (estimé ; agrandie pour rester lisible de loin)
RELIEF = 0.008       # m, hauteur du bombé des pavés (estimé)

# couleurs linéaires (estimées d'après f007/f008, réchauffées pour compenser le ciel couvert)
TEINTES = ((0.0, (0.16, 0.085, 0.070)), (0.3, (0.21, 0.125, 0.105)),
           (0.6, (0.17, 0.135, 0.130)), (0.85, (0.27, 0.185, 0.160)))
COUL_JOINT = (0.075, 0.062, 0.052)
COUL_DALLE = ((0.105, 0.095, 0.085), (0.215, 0.197, 0.175))  # 25.12 : gris chauffé (le ciel bleu les faisait paraître bleues) et vagues contrastées (f008)


def _prise(prises, identifiant):
    """Prise par identifiant (les noms affichés peuvent être traduits ou renommés)."""
    return next(s for s in prises if s.identifier == identifiant)


def pave_grand_pont(nom=NOM):
    """Crée le matériau, ou reconstruit entièrement ses nœuds s'il existe déjà. Renvoie le matériau."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    if m.node_tree is None:  # versions avant 5.0 ; en 5.x les nœuds sont toujours présents
        m.use_nodes = True
    n, liens = m.node_tree.nodes, m.node_tree.links
    n.clear()

    def noeud(genre, x, y, **reglages):
        o = n.new(genre)
        o.location = (x, y)
        for cle, val in reglages.items():
            setattr(o, cle, val)
        return o

    def brancher(source, prise):
        if isinstance(source, (int, float, tuple)):
            prise.default_value = source
        else:
            liens.new(source, prise)

    def calcul(operation, a, b, x, y):
        o = noeud("ShaderNodeMath", x, y, operation=operation)
        brancher(a, o.inputs[0])
        brancher(b, o.inputs[1])
        return o.outputs[0]

    def echelon(valeur, de, a, x, y):
        """0 sous « de », 1 au-dessus de « a », transition douce."""
        o = noeud("ShaderNodeMapRange", x, y, interpolation_type="SMOOTHSTEP")
        brancher(valeur, _prise(o.inputs, "Value"))
        _prise(o.inputs, "From Min").default_value = de
        _prise(o.inputs, "From Max").default_value = a
        return _prise(o.outputs, "Result")

    def melange(facteur, a, b, x, y, mode="MIX"):
        o = noeud("ShaderNodeMix", x, y, data_type="RGBA", blend_type=mode)
        brancher(facteur, _prise(o.inputs, "Factor_Float"))
        brancher((*a, 1.0) if isinstance(a, tuple) else a, _prise(o.inputs, "A_Color"))
        brancher((*b, 1.0) if isinstance(b, tuple) else b, _prise(o.inputs, "B_Color"))
        return _prise(o.outputs, "Result_Color")

    def voronoi(forme, taille, hasard, x, y):
        o = noeud("ShaderNodeTexVoronoi", x, y, voronoi_dimensions="2D", feature=forme)
        liens.new(position, _prise(o.inputs, "Vector"))
        _prise(o.inputs, "Scale").default_value = 1.0 / taille
        _prise(o.inputs, "Randomness").default_value = hasard
        return o

    def tirage(couleur, x, y):
        """Nombre au hasard (0 à 1) propre à chaque case Voronoi."""
        o = noeud("ShaderNodeSeparateColor", x, y)
        liens.new(couleur, o.inputs[0])
        return _prise(o.outputs, "Red")

    position = _prise(noeud("ShaderNodeNewGeometry", -1400, 0).outputs, "Position")

    # ---- pavés : une case Voronoi peu désordonnée = un pavé ; distance au bord = joint
    cases = voronoi("F1", PAVE, 0.45, -1200, 300)
    bords = voronoi("DISTANCE_TO_EDGE", PAVE, 0.45, -1200, 0)
    bord = _prise(bords.outputs, "Distance")  # en unités de case
    pierre = echelon(bord, JOINT / PAVE * 0.35, JOINT / PAVE * 0.65, -900, 0)  # 0 = joint, 1 = pavé

    rampe = noeud("ShaderNodeValToRGB", -700, 300)
    elements = rampe.color_ramp.elements
    while len(elements) < len(TEINTES):
        elements.new(0.5)
    for e, (pos, rgb) in zip(elements, TEINTES):
        e.position, e.color = pos, (*rgb, 1.0)
    rampe.color_ramp.interpolation = "CONSTANT"
    liens.new(tirage(_prise(cases.outputs, "Color"), -900, 300), rampe.inputs[0])
    paves = melange(pierre, COUL_JOINT, rampe.outputs[0], -400, 200)

    # ---- plages de dalles : grandes cases très désordonnées, seule une petite part devient une dalle
    zones = voronoi("F1", MAILLE_DALLE, 0.9, -1200, -350)
    limites = voronoi("DISTANCE_TO_EDGE", MAILLE_DALLE, 0.9, -1200, -650)
    choisie = calcul("LESS_THAN", tirage(_prise(zones.outputs, "Color"), -900, -350), PART_DALLES, -700, -350)
    retrait = calcul("GREATER_THAN", _prise(limites.outputs, "Distance"), BORD_DALLE / MAILLE_DALLE, -700, -550)
    dalle = calcul("MULTIPLY", choisie, retrait, -500, -450)  # 1 = dalle
    # les dalles gravées n'ont été vues qu'au Grand-Pont : aucune ailleurs (Conthey, cathédrale…)
    xyz = noeud("ShaderNodeSeparateXYZ", -1200, -1100)
    liens.new(position, xyz.inputs[0])
    for axe, mini, maxi in (("X", -50.0, -10.0), ("Y", 180.0, 390.0)):
        v = _prise(xyz.outputs, axe)
        dalle = calcul("MULTIPLY", dalle, calcul("GREATER_THAN", v, mini, -900, -1100), -700, -1100)
        dalle = calcul("MULTIPLY", dalle, calcul("LESS_THAN", v, maxi, -900, -1200), -500, -1100)

    onde = noeud("ShaderNodeTexWave", -900, -850)
    liens.new(position, _prise(onde.inputs, "Vector"))
    _prise(onde.inputs, "Scale").default_value = 0.314 / ONDE  # période = 2π / (20 × échelle)
    _prise(onde.inputs, "Distortion").default_value = 6.0
    _prise(onde.inputs, "Detail").default_value = 0.0
    creux = onde.outputs[0]
    gris = melange(creux, COUL_DALLE[0], COUL_DALLE[1], -400, -650)

    # ---- salissures larges (quelques mètres) sur l'ensemble
    bruit = noeud("ShaderNodeTexNoise", -700, 600)
    liens.new(position, _prise(bruit.inputs, "Vector"))
    _prise(bruit.inputs, "Scale").default_value = 0.35
    _prise(bruit.inputs, "Detail").default_value = 3.0
    usure = echelon(_prise(bruit.outputs, "Fac"), 0.35, 0.65, -500, 600)
    base = melange(dalle, paves, gris, -150, 100)
    teinte = melange(usure, (0.82, 0.82, 0.82), (1.12, 1.12, 1.12), -150, 450)
    couleur = melange(1.0, base, teinte, 100, 200, mode="MULTIPLY")

    # ---- relief : pavés bombés, joints creux ; dalles à fleur avec ondulations légères
    bombe = echelon(bord, 0.0, 0.3, -700, -100)
    hauteur_dalle = calcul("ADD", calcul("MULTIPLY", creux, 0.03, -500, -900), 0.97, -350, -900)
    part_pave = calcul("MULTIPLY", bombe, calcul("SUBTRACT", 1.0, dalle, -350, -300), -150, -200)
    hauteur = calcul("ADD", part_pave, calcul("MULTIPLY", dalle, hauteur_dalle, -150, -500), 100, -300)
    relief = noeud("ShaderNodeBump", 300, -250)
    _prise(relief.inputs, "Distance").default_value = RELIEF
    _prise(relief.inputs, "Strength").default_value = 1.0
    liens.new(hauteur, _prise(relief.inputs, "Height"))

    bsdf = noeud("ShaderNodeBsdfPrincipled", 500, 100)
    liens.new(couleur, _prise(bsdf.inputs, "Base Color"))
    _prise(bsdf.inputs, "Roughness").default_value = 0.85
    liens.new(_prise(relief.outputs, "Normal"), _prise(bsdf.inputs, "Normal"))
    sortie = noeud("ShaderNodeOutputMaterial", 800, 100)
    liens.new(bsdf.outputs[0], _prise(sortie.inputs, "Surface"))

    m.diffuse_color = (0.20, 0.13, 0.11, 1.0)  # aperçu en vue « solide »
    m.roughness = 0.85
    return m
