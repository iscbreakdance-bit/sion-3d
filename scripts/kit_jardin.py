"""Kit 2 de Sion : bacs et vases géants, arbres, fleurs, décorations. Mêmes règles que kit_rue.py (origine au sol, face vers -Y).
D'après photos réelles : rue de l'Industrie (RdA-CH, CC BY 2.0), pots rouges (crash71100, CC0), rond-point (J. Korom, CC BY-SA 2.0),
autres éléments : repérage libre du 28.12 (voir CREDITS.md). Dimensions ESTIMÉES ; essences des plantes non identifiées.
Usage : blender -b --factory-startup -P kit_jardin.py -- planche <image.png> ; (dans SION_3D.blend) -- enregistrer → 67_KIT_JARDIN"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_rue import ARGS, COULEURS, Module, banc  # noqa: E402,F401

COULEURS.update({
    "turquoise": ((0.22, 0.50, 0.55), 0.45, 0.2), "terre": ((0.035, 0.022, 0.014), 1.0, 0.0), "ecorce": ((0.10, 0.065, 0.040), 0.95, 0.0),
    "roseau": ((0.48, 0.38, 0.20), 0.9, 0.0), "feuille": ((0.10, 0.23, 0.035), 0.7, 0.0), "feuille_claire": ((0.25, 0.42, 0.05), 0.65, 0.0),
    "feuille_grise": ((0.23, 0.30, 0.17), 0.75, 0.0), "fleur_orange": ((0.75, 0.13, 0.01), 0.6, 0.0), "fleur_violette": ((0.20, 0.06, 0.35), 0.6, 0.0),
    "fleur_jaune": ((0.85, 0.55, 0.02), 0.6, 0.0), "coeur": ((0.04, 0.02, 0.01), 0.9, 0.0), "pot_rouge": ((0.45, 0.012, 0.06), 0.35, 0.0),
    "affiche_1": ((0.55, 0.30, 0.08), 0.5, 0.0), "affiche_2": ((0.06, 0.20, 0.35), 0.5, 0.0), "globe": ((0.86, 0.86, 0.82), 0.25, 0.0),
})
R = random.Random(1950)


def tige(m, p0, p1, r0, r1, mat, n=7):
    p0, p1 = Vector(p0), Vector(p1)
    q = (p1 - p0).to_track_quat("Z", "Y")
    pts = [p + q @ Vector((r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), 0)) for p, r in ((p0, r0), (p1, r1)) for i in range(n)]
    m.ajoute(pts, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat)


def feuilles(m, centre, rayons, nombre, taille, mat):
    """Nuage de petites feuilles en losange dans un ellipsoïde."""
    for _ in range(nombre):
        while True:
            u = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
            if u.length <= 1:
                break
        c = Vector(centre) + Vector((u.x * rayons[0], u.y * rayons[1], u.z * rayons[2]))
        a = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .5))).normalized() * taille
        b = a.orthogonal().normalized() * taille * 0.55
        m.ajoute([c - a, c + b, c + a, c - b], [(0, 1, 2, 3)], mat)


def arbre(m, x, y, z, hauteur, couronne, roseau=False, mat="feuille_claire"):
    tronc = hauteur * 0.52
    tige(m, (x, y, z), (x, y, z + tronc), 0.075, 0.05, "ecorce", 10)
    if roseau:
        for i in range(22):
            a = i * math.tau / 22
            tige(m, (x + .082 * math.cos(a), y + .082 * math.sin(a), z), (x + .068 * math.cos(a), y + .068 * math.sin(a), z + tronc * .8),
                 0.009, 0.008, "roseau", 4)
    for i in range(6):
        a = i * math.tau / 6 + R.uniform(-.4, .4)
        p0 = (x, y, z + tronc * R.uniform(.78, 1.0))
        p1 = (x + math.cos(a) * couronne * .65, y + math.sin(a) * couronne * .65, z + hauteur * R.uniform(.68, .92))
        tige(m, p0, p1, 0.032, 0.008, "ecorce", 6)
        feuilles(m, p1, (couronne * .5, couronne * .5, couronne * .4), 150, 0.065, mat)
    tige(m, (x, y, z + tronc), (x, y, z + hauteur * .9), 0.045, 0.01, "ecorce", 6)
    feuilles(m, (x, y, z + hauteur * .82), (couronne * .85, couronne * .85, couronne * .7), 620, 0.065, mat)


def fleur(m, x, y, z, h, mat, r=0.035):
    tige(m, (x, y, z), (x, y, z + h), 0.004, 0.003, "feuille", 4)
    m.prisme([(x + r * (1 if i % 2 == 0 else .55) * math.cos(i * math.pi / 7), y + r * (1 if i % 2 == 0 else .55) * math.sin(i * math.pi / 7))
              for i in range(14)], z + h, z + h + .008, mat)
    m.tour([(r * .33, z + h + .008), (r * .18, z + h + .020)], "coeur", 7, (x, y))


def massif(m, dans, x0, x1, y0, y1, z, touffes, fleurs):
    n = 0
    while n < touffes:
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        if not dans(x, y):
            continue
        h = R.uniform(.08, .26)
        feuilles(m, (x, y, z + h * .6), (.16, .16, h * .7), 45, 0.04, R.choice(("feuille", "feuille", "feuille_grise", "feuille_claire")))
        n += 1
    n = 0
    while n < fleurs:
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        if not dans(x, y):
            continue
        mat = R.choice(("fleur_orange", "fleur_orange", "fleur_violette", "fleur_jaune"))
        fleur(m, x, y, z, R.uniform(.22, .55), mat)
        n += 1


def cuve(m, bas, haut, z, mat):
    """Bac à parois inclinées : contours bas et haut de même nombre de points, rempli de terre."""
    n = len(bas)
    m.ajoute([(x, y, 0) for x, y in bas] + [(x, y, z) for x, y in haut],
             [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1))], mat)
    m.prisme(haut, z - .06, z - .04, "terre")


def bac_plante():
    m = Module()
    bas = [(-1.45, -.38), (1.45, -.38), (1.45, .38), (-1.45, .38)]
    haut = [(-1.65, -.52), (1.65, -.52), (1.65, .52), (-1.65, .52)]
    cuve(m, bas, haut, 0.62, "turquoise")
    for a, b in zip(haut, haut[1:] + haut[:1]):
        tige(m, (*a, .62), (*b, .62), 0.028, 0.028, "turquoise", 8)
    m.boite(-.85, -.478, .22, -.55, -.470, .48, "inox")
    massif(m, lambda x, y: True, -1.45, 1.45, -.36, .36, .58, 55, 70)
    arbre(m, -.6, .02, .58, 3.6, 1.15, True)
    arbre(m, .75, -.05, .58, 3.3, 1.0, True)
    return m


def bac_banc():
    m = Module()
    haut = [(-2.3, -.15), (-.1, -.62), (2.3, -.30), (2.3, .55), (-.1, .30), (-2.3, .62)]
    bas = [(x * .93, y * .82) for x, y in haut]
    cuve(m, bas, haut, 0.46, "turquoise")
    for (x0, y0), (x1, y1) in ((haut[0], haut[1]), (haut[1], haut[2])):  # assise en lames sur le bord avant
        for k in range(4):
            d = 0.012 + k * 0.095
            m.prisme([(x0, y0 + d - .06), (x1, y1 + d - .06), (x1, y1 + d + .023), (x0, y0 + d + .023)], 0.46, 0.505, "bois")
    dans = lambda x, y: y > (-.15 - .47 * (x + 2.3) / 2.2 if x < -.1 else -.62 + .32 * (x + .1) / 2.4) + .45 and y < .45 - .2 * (1 - abs(x) / 2.3)
    massif(m, dans, -2.2, 2.2, -.2, .55, .42, 65, 55)
    arbre(m, -1.0, .24, .42, 3.5, 1.1)
    arbre(m, 1.2, .24, .42, 3.7, 1.2)
    return m


def pot_rouge():
    m = Module()
    m.tour([(0.23, 0.0), (0.30, 0.35), (0.38, 0.86), (0.42, 0.88), (0.42, 0.95), (0.37, 0.95)], "pot_rouge", 32)
    m.tour([(0.36, 0.90), (0.35, 0.92)], "terre", 32)
    tige(m, (0, 0, .9), (.02, 0, 1.55), .04, .025, "ecorce")
    feuilles(m, (0.02, 0, 1.85), (0.52, 0.52, 0.45), 1100, 0.045, "feuille_grise")
    return m


def arbre_grille():
    m = Module()
    for i in range(32):
        a = i * math.tau / 32
        m.couronne(0.30, 0.74, 0.0, 0.012, "fonte_noire", a, a + math.tau / 32 * 0.55)
    m.couronne(0.26, 0.31, 0.0, 0.016, "fonte_noire")
    m.couronne(0.73, 0.80, 0.0, 0.016, "fonte_noire")
    m.couronne(0.0001, 0.27, -0.02, 0.0, "terre")
    arbre(m, 0, 0, 0, 5.4, 1.75, False, "feuille")
    return m


def colonne_affichage():
    m = Module()
    m.tour([(0.62, 0.0), (0.62, 0.12), (0.56, 0.16), (0.55, 2.55), (0.62, 2.60), (0.62, 2.85)], "fonte_noire", 32)
    m.tour([(0.64, 2.85), (0.55, 3.05), (0.35, 3.22), (0.10, 3.32), (0.05, 3.42)], "fonte_noire", 32)
    for i, mat in enumerate(("affiche_1", "affiche_2", "blanc", "affiche_2", "affiche_1", "blanc")):
        a = i * math.tau / 6
        m.couronne(0.551, 0.558, 0.45, 2.25, mat, a + .08, a + math.tau / 6 - .08, n=96)
    return m


def bornes_chaine():
    m = Module()
    for x in (0.0, 1.5, 3.0):
        m.tour([(0.15, 0.0), (0.15, 0.06), (0.11, 0.09), (0.095, 0.48), (0.14, 0.51), (0.14, 0.57), (0.07, 0.60)], "granit", 20, (x, 0))
        m.tour([(0.03, 0.60), (0.055, 0.63), (0.02, 0.66)], "fonte_noire", 10, (x, 0))
    for x0 in (0.0, 1.5):
        pts = [Vector((x0 + 1.5 * k / 24, 0, 0.60 - 0.30 * 4 * (k / 24) * (1 - k / 24))) for k in range(25)]
        for k, (p, q) in enumerate(zip(pts, pts[1:])):  # maillons alternés
            d = (q - p).normalized()
            n = d.orthogonal().normalized() if k % 2 else d.cross(d.orthogonal()).normalized()
            c, boucle = (p + q) / 2, []
            for i in range(9):
                t = i * math.tau / 8
                boucle.append(c + d * math.cos(t) * .045 + n * math.sin(t) * .026)
            for a, b in zip(boucle, boucle[1:]):
                tige(m, a, b, .007, .007, "fonte_noire", 5)
    return m


def lanterne():
    m = Module()
    m.tour([(0.17, 0.0), (0.17, 0.10), (0.11, 0.18), (0.085, 0.75), (0.11, 0.80), (0.055, 0.86), (0.045, 1.9), (0.065, 1.94), (0.04, 2.0),
            (0.032, 3.05), (0.07, 3.12)], "fonte_noire", 16)

    def anneau(r, z):
        return [(r * math.cos(math.pi / 4 + i * math.pi / 2), r * math.sin(math.pi / 4 + i * math.pi / 2), z) for i in range(4)]

    b, h = anneau(0.16, 3.14), anneau(0.28, 3.62)
    m.ajoute(b + h, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], "verre")
    for i in range(4):
        tige(m, b[i], h[i], .014, .014, "fonte_noire", 5)
        tige(m, b[i], b[(i + 1) % 4], .016, .016, "fonte_noire", 5)
    toit = anneau(0.34, 3.62) + anneau(0.12, 3.82)
    m.ajoute(toit, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(3, 2, 1, 0), (4, 5, 6, 7)], "fonte_noire")
    m.tour([(0.08, 3.82), (0.07, 3.90), (0.02, 3.93), (0.012, 4.02)], "fonte_noire", 10)
    return m


def candelabre_3_globes():
    m = Module()
    m.tour([(0.09, 0.0), (0.09, 0.08), (0.055, 0.12), (0.045, 4.0)], "inox", 14)
    for a in (0, math.tau / 3, 2 * math.tau / 3):
        pts = [Vector((math.cos(a) * r, math.sin(a) * r, z)) for r, z in ((0.04, 3.35), (0.22, 3.25), (0.40, 3.36), (0.46, 3.62), (0.46, 3.74))]
        for p, q in zip(pts, pts[1:]):
            tige(m, p, q, .022, .022, "inox", 7)
        c = (0.46 * math.cos(a), 0.46 * math.sin(a))
        m.tour([(0.24 * math.sin(math.pi * i / 12) + .001, 3.98 - 0.24 * math.cos(math.pi * i / 12)) for i in range(13)], "globe", 20, c)
    m.tour([(0.26 * math.sin(math.pi * i / 12) + .001, 4.38 - 0.26 * math.cos(math.pi * i / 12)) for i in range(13)], "globe", 20)
    return m


def banc_lounge():
    m = Module()
    m.boite(-1.2, -.55, 0.0, 1.2, .55, 0.30, "fonte_noire")
    for k in range(10):
        y = -.70 + k * 0.105
        m.boite(-1.35, y, 0.30, 1.35, y + .095, 0.345, "bois")
    d = Vector((0, math.cos(math.radians(38)), math.sin(math.radians(38))))
    n = Vector((0, -d.z, d.y)) * 0.045
    for k in range(9):  # dossier incliné
        p, q = Vector((0, .32, .35)) + d * (k * 0.105), Vector((0, .32, .35)) + d * (k * 0.105 + 0.095)
        pts = [Vector((x, 0, 0)) + v for x in (-1.35, 1.35) for v in (p, q, q + n, p + n)]
        m.ajoute(pts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "bois")
    for x in (-1.28, 1.24):
        m.ajoute([(x + dx, y, z) for dx in (0, .04) for y, z in ((.40, .0), (1.05, .0), (1.05, .88))],
                 [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], "bois")
    return m


def massif_rond_point():
    m = Module()
    m.couronne(2.75, 3.05, 0.0, 0.32, "granit", n=72)
    m.tour([(2.76, 0.18), (1.4, 0.40), (0.25, 0.52)], "terre", 48)
    for i in range(2100):  # spirale de couleurs comme sur la photo
        r, a = 2.68 * math.sqrt(R.random()), R.random() * math.tau
        z = 0.52 - 0.34 * (r / 2.76)
        bande = int((r * 2.4 + a / math.tau * 2) % 3)
        x, y = r * math.cos(a), r * math.sin(a)
        feuilles(m, (x, y, z + .05), (.07, .07, .05), 7, 0.028, ("feuille", "feuille_grise", "feuille_claire")[bande])
        if i % 2 == 0 or bande == 0:
            m.prisme([(x + .04 * math.cos(k * math.tau / 6), y + .04 * math.sin(k * math.tau / 6)) for k in range(6)], z + .09, z + .105,
                     ("fleur_jaune", "fleur_violette", "fleur_jaune")[bande])
    m.tour([(0.22, 0.45), (0.18, 0.75)], "fonte_bronze", 12)  # sculpture métallique centrale, simplifiée
    for i in range(6):
        a = i * math.tau / 6
        tige(m, (0, 0, .75), (.45 * math.cos(a), .45 * math.sin(a), 2.0), .025, .018, "fonte_bronze", 6)
    return m


KIT = (("SM_Jardin_bac_plante", bac_plante), ("SM_Jardin_bac_banc", bac_banc), ("SM_Jardin_pot_geant_rouge", pot_rouge),
       ("SM_Jardin_arbre_grille", arbre_grille), ("SM_Deco_colonne_affichage", colonne_affichage), ("SM_Deco_bornes_chaine", bornes_chaine),
       ("SM_Deco_lanterne_ancienne", lanterne), ("SM_Deco_candelabre_3_globes", candelabre_3_globes), ("SM_Deco_banc_lounge", banc_lounge),
       ("SM_Jardin_massif_rond_point", massif_rond_point))


def creer(col):
    o = {}
    for nom, f in KIT:
        o[nom] = f().objet(nom, col, "photos réelles de Sion, voir kit_jardin.py")
    return o


if ARGS[0] == "enregistrer":
    from commun import enregistrer
    assert not bpy.data.collections.get("67_KIT_JARDIN"), "67_KIT_JARDIN existe déjà"
    col = bpy.data.collections.new("67_KIT_JARDIN")
    bpy.context.scene.collection.children.link(col)
    for i, ob in enumerate(creer(col).values()):
        ob.location = (3000 + i * 8, -9140, 0)
        ob.asset_mark()
    col.hide_render = True
    enregistrer()
    print("RESULTAT=OK modules", len(col.objects), flush=True)
else:
    sc = bpy.context.scene
    for ob in list(sc.collection.all_objects):
        bpy.data.objects.remove(ob)
    col = sc.collection
    o = creer(col)
    for nom, x, y in (("SM_Jardin_bac_plante", -7.0, 2.0), ("SM_Jardin_arbre_grille", -2.4, 5.0), ("SM_Jardin_bac_banc", 2.6, 2.2),
                      ("SM_Jardin_massif_rond_point", 9.5, 4.0), ("SM_Jardin_pot_geant_rouge", -6.4, -1.8), ("SM_Deco_colonne_affichage", -4.4, -1.4),
                      ("SM_Deco_lanterne_ancienne", -2.8, -1.8), ("SM_Deco_candelabre_3_globes", -1.2, -1.0), ("SM_Deco_bornes_chaine", 0.3, -2.2),
                      ("SM_Deco_banc_lounge", 5.9, -1.6)):
        o[nom].location = (x, y, 0)
    sol = Module()
    sol.boite(-14, -7, -0.3, 18, 12, -0.02, "dalle")
    sol.objet("fond", col, "support de la planche")
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.view_settings.view_transform = "Standard"
    monde = bpy.data.worlds.new("m")
    sc.world = monde
    monde.use_nodes = True
    fond = next(n for n in monde.node_tree.nodes if n.type == "BACKGROUND")
    fond.inputs["Color"].default_value = (0.45, 0.62, 0.85, 1)
    fond.inputs["Strength"].default_value = 0.9
    soleil = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    soleil.data.energy = 3.5
    soleil.rotation_euler = (math.radians(45), 0, math.radians(35))
    col.objects.link(soleil)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    col.objects.link(cam)
    sc.camera = cam
    sortie = Path(ARGS[1])
    for suffixe, pos, cible, focale, taille in (("", (2.0, -20.0, 10.0), (1.0, 1.0, 1.4), 38, (1800, 1100)),
                                                ("_bacs", (-2.0, -6.0, 3.0), (2.4, 2.4, 1.1), 35, (1400, 950))):
        cam.location = pos
        cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = focale
        sc.render.resolution_x, sc.render.resolution_y = taille
        sc.render.filepath = str(sortie.with_name(sortie.stem + suffixe + ".png"))
        bpy.ops.render.render(write_still=True)
    for nom, ob in o.items():
        print("RAPPORT", nom, len(ob.data.polygons), "faces", tuple(round(d, 2) for d in ob.dimensions))
    print("RESULTAT=OK", flush=True)
