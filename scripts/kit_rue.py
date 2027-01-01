"""Kit de rue de Sion, méthode « bâtiments modulaires » : modules réutilisables, origine au sol, face vers -Y, matériaux partagés.
Modelés d'après des photos réelles (J. Korom, CC BY-SA 2.0 : DSC_0266 bouche d'égout, DSC_0355 bancs, lampadaire, potelet, corbeille,
DSC_0389 plaque de rue). Aucune image n'est reprise comme texture. TOUTES les dimensions sont ESTIMÉES (pas de mesure sur place).
Usage : blender -b --factory-startup -P kit_rue.py -- planche <image.png>
        (dans SION_3D.blend) -- enregistrer      → collection 66_KIT_RUE, hors rendu"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ARGS = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"]
COULEURS = {  # nom : (rvb, rugosité, métal)
    "fonte_noire": ((0.018, 0.019, 0.021), 0.45, 0.8), "fonte_bronze": ((0.20, 0.15, 0.10), 0.42, 0.9),
    "fonte_creux": ((0.055, 0.045, 0.035), 0.8, 0.5), "bois": ((0.23, 0.072, 0.022), 0.35, 0.0), "inox": ((0.55, 0.56, 0.57), 0.3, 0.9),
    "granit": ((0.33, 0.32, 0.30), 0.85, 0.0), "porphyre": ((0.22, 0.13, 0.105), 0.9, 0.0), "dalle": ((0.17, 0.175, 0.18), 0.75, 0.0),
    "plaque": ((0.16, 0.040, 0.020), 0.4, 0.2), "blanc": ((0.80, 0.80, 0.77), 0.45, 0.0), "verre": ((0.65, 0.66, 0.60), 0.15, 0.0),
}


def matiere(nom):
    m = bpy.data.materials.get("KitRue_" + nom)
    if not m:
        rvb, rug, metal = COULEURS[nom]
        m = bpy.data.materials.new("KitRue_" + nom)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*rvb, 1)
        b.inputs["Roughness"].default_value = rug
        b.inputs["Metallic"].default_value = metal
        m.diffuse_color = (*rvb, 1)
    return m


class Module:
    """Accumule des volumes puis en fait un seul objet."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def ajoute(self, pts, faces, mat):
        d = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f += [[d + i for i in f] for f in faces]
        self.m += [mat] * len(faces)

    def boite(self, x0, y0, z0, x1, y1, z1, mat):
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        self.ajoute(p, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)

    def tour(self, profil, mat, n=24, centre=(0, 0)):
        """Solide de révolution : profil = [(rayon, z), ...] de bas en haut."""
        p = [(centre[0] + r * math.cos(2 * math.pi * i / n), centre[1] + r * math.sin(2 * math.pi * i / n), z) for r, z in profil for i in range(n)]
        f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(profil) - 1) for i in range(n)]
        f.append(tuple(range(n - 1, -1, -1)))
        f.append(tuple((len(profil) - 1) * n + i for i in range(n)))
        self.ajoute(p, f, mat)

    def couronne(self, r0, r1, z0, z1, mat, a0=0.0, a1=2 * math.pi, n=48):
        """Secteur d'anneau extrudé (faces fermées aux deux bouts)."""
        k = max(1, int(n * (a1 - a0) / (2 * math.pi)))
        p = []
        for i in range(k + 1):
            a = a0 + (a1 - a0) * i / k
            c, s = math.cos(a), math.sin(a)
            p += [(r0 * c, r0 * s, z0), (r1 * c, r1 * s, z0), (r1 * c, r1 * s, z1), (r0 * c, r0 * s, z1)]
        f = []
        for i in range(k):
            b = i * 4
            f += [(b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2), (b + 2, b + 6, b + 7, b + 3), (b + 3, b + 7, b + 4, b)]
        f += [(0, 1, 2, 3), (k * 4 + 3, k * 4 + 2, k * 4 + 1, k * 4)]
        self.ajoute(p, f, mat)

    def prisme(self, contour, z0, z1, mat):
        n = len(contour)
        p = [(x, y, z0) for x, y in contour] + [(x, y, z1) for x, y in contour]
        f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.ajoute(p, f, mat)

    def barre(self, points, largeur, epaisseur, mat):
        """Fer plat suivant une ligne brisée dans le plan YZ, épaisseur en X autour de `epaisseur[0]`."""
        x0, x1 = epaisseur
        for (y0, z0), (y1, z1) in zip(points, points[1:]):
            d = Vector((y1 - y0, z1 - z0)).normalized()
            n = Vector((-d.y, d.x)) * largeur / 2
            coins = [(y0 + n.x, z0 + n.y), (y1 + n.x, z1 + n.y), (y1 - n.x, z1 - n.y), (y0 - n.x, z0 - n.y)]
            p = [(x0, y, z) for y, z in coins] + [(x1, y, z) for y, z in coins]
            self.ajoute(p, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)

    def texte(self, txt, taille, matrice, mat, relief, gras=True):
        c = bpy.data.curves.new("t", "FONT")
        c.body, c.size, c.align_x, c.align_y, c.extrude = txt, taille, "CENTER", "CENTER", relief
        c.offset = taille * 0.018 if gras else 0.0
        o = bpy.data.objects.new("t", c)
        bpy.context.scene.collection.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        self.ajoute([matrice @ v.co for v in me.vertices], [list(p.vertices) for p in me.polygons], mat)
        bpy.data.objects.remove(o)
        bpy.data.curves.remove(c)
        bpy.data.meshes.remove(me)

    def objet(self, nom, collection, source):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(self.v, [], self.f)
        cles = sorted(set(self.m))
        for c in cles:
            me.materials.append(matiere(c))
        me.polygons.foreach_set("material_index", [cles.index(c) for c in self.m])
        me.update()
        o = bpy.data.objects.new(nom, me)
        o["source"], o["dimensions"] = source, "ESTIMÉES d'après photo"
        collection.objects.link(o)
        return o


def bouche_egout():
    m = Module()
    R = 0.40
    m.couronne(0.0001, R, 0.0, 0.008, "fonte_creux", n=72)
    for i in range(16):  # couronne extérieure en segments, avec deux rangs de tirets
        a = i * math.pi / 8
        m.couronne(0.352, R, 0.008, 0.016, "fonte_bronze", a + 0.015, a + math.pi / 8 - 0.015)
        m.couronne(0.366, 0.372, 0.016, 0.018, "fonte_creux", a + 0.05, a + 0.34)
    for i in range(88):  # crénelage
        a = i * math.tau / 88
        m.couronne(0.318, 0.344, 0.008, 0.015, "fonte_bronze", a, a + 0.045)
    m.couronne(0.308, 0.316, 0.008, 0.017, "fonte_bronze", n=72)
    m.couronne(0.228, 0.236, 0.008, 0.017, "fonte_bronze", n=72)
    for i in range(72):  # rayons
        a = i * math.tau / 72
        m.couronne(0.150, 0.224, 0.008, 0.013, "fonte_bronze", a, a + 0.035)
    for texte, milieu in (("VILLE DE SION", math.radians(72)), ("VILLE DE SION", math.radians(-108))):
        pas = math.radians(10.4)
        for i, lettre in enumerate(texte):
            if lettre == " ":
                continue
            a = milieu + (len(texte) - 1) * pas / 2 - i * pas
            mat = Matrix.Translation((0.272 * math.cos(a), 0.272 * math.sin(a), 0.014)) @ Matrix.Rotation(a - math.pi / 2, 4, "Z")
            m.texte(lettre, 0.066, mat, "fonte_bronze", 0.005)
    ecu = [(-0.105, 0.115), (-0.05, 0.132), (0.0, 0.118), (0.05, 0.132), (0.105, 0.115), (0.098, -0.04), (0.06, -0.105), (0.0, -0.145),
           (-0.06, -0.105), (-0.098, -0.04)]
    m.prisme(ecu, 0.008, 0.014, "fonte_bronze")
    for x in (0.012, 0.030, 0.048, 0.066, 0.083):  # moitié droite hachurée
        m.boite(x, -0.085 + max(0, x - 0.05) * 1.2, 0.014, x + 0.007, 0.108, 0.018, "fonte_creux")
    for cy in (0.045, -0.040):  # deux étoiles
        etoile = [(-0.047 + (0.030 if k % 2 == 0 else 0.012) * math.cos(math.pi / 2 + k * math.pi / 5),
                   cy + (0.030 if k % 2 == 0 else 0.012) * math.sin(math.pi / 2 + k * math.pi / 5)) for k in range(10)]
        m.prisme(etoile, 0.014, 0.019, "fonte_creux")
    return m


def banc():
    m = Module()
    L = 1.80
    for x in (-L / 2 + 0.22, L / 2 - 0.22):
        e = (x - 0.025, x + 0.025)
        m.barre([(-0.24, 0.0), (-0.17, 0.05), (-0.13, 0.17), (-0.17, 0.30), (-0.22, 0.415), (0.20, 0.415)], 0.045, e, "fonte_noire")
        m.barre([(0.24, 0.0), (0.17, 0.05), (0.12, 0.18), (0.15, 0.30), (0.19, 0.42), (0.24, 0.62), (0.29, 0.86)], 0.045, e, "fonte_noire")
        m.barre([(-0.13, 0.17), (-0.04, 0.24), (0.04, 0.24), (0.12, 0.18)], 0.03, e, "fonte_noire")
        for cy, cz, r in ((-0.075, 0.305, 0.055), (0.065, 0.30, 0.05), (0.0, 0.18, 0.04)):  # volutes
            m.barre([(cy + r * math.cos(t * math.tau / 10), cz + r * math.sin(t * math.tau / 10)) for t in range(11)], 0.018,
                    (x - 0.014, x + 0.014), "fonte_noire")
        m.tour([(0.028, 0.86), (0.038, 0.885), (0.012, 0.915)], "fonte_noire", 10, (x, 0.292))
    for y in (-0.235, -0.095, 0.045):  # trois lattes d'assise
        m.boite(-L / 2, y, 0.438, L / 2, y + 0.125, 0.468, "bois")
    m.ajoute(*planche_inclinee(L, 0.725, 0.855, 0.22, 0.25), "bois")
    return m


def planche_inclinee(L, z0, z1, y0, y1):
    e = 0.028
    p = [(x, y + d, z) for x in (-L / 2, L / 2) for y, z in ((y0, z0), (y1, z1)) for d in (0, e)]
    return p, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def lampadaire():
    m = Module()
    H = 5.2
    m.tour([(0.13, 0.0), (0.13, 0.04), (0.095, 0.06), (0.052, H)], "fonte_noire", 20)
    for k in range(70):  # losanges en relief
        z = 0.15 + k * 0.062
        r = 0.095 + (0.052 - 0.095) * (z - 0.06) / (H - 0.06)
        for i in range(8):
            a = (i + 0.5 * (k % 2)) * math.tau / 8
            base = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r, 0, z))
            w, h = r * 0.30, 0.028
            pts = [base @ Vector(v) for v in ((0, -w, 0), (0, 0, -h), (0, w, 0), (0, 0, h), (0.007, 0, 0))]
            m.ajoute(pts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "fonte_noire")
    m.tour([(0.052, H), (0.075, H + 0.08), (0.06, H + 0.10)], "fonte_noire")
    m.tour([(0.06, H + 0.10), (0.19, H + 0.42)], "verre")
    m.tour([(0.27, H + 0.42), (0.28, H + 0.45), (0.12, H + 0.50), (0.02, H + 0.52)], "fonte_noire", 32)
    return m


def potelet():
    m = Module()
    m.tour([(0.045, 0.0), (0.045, 0.80)], "fonte_noire", 16)
    m.tour([(0.047, 0.80), (0.047, 0.85)], "inox", 16)
    m.tour([(0.045, 0.85), (0.045, 0.90), (0.02, 0.93)], "fonte_noire", 16)
    return m


def corbeille():
    m = Module()
    m.boite(-0.05, 0.06, 0.0, 0.05, 0.14, 0.95, "fonte_noire")
    m.tour([(0.15, 0.35), (0.165, 0.40), (0.175, 0.95), (0.19, 0.97), (0.19, 1.00)], "fonte_noire", 20, (0, -0.06))
    for i in range(20):
        a = i * math.tau / 20
        c = (0.178 * math.cos(a), -0.06 + 0.178 * math.sin(a))
        m.tour([(0.008, 0.42), (0.008, 0.94)], "fonte_noire", 6, c)
    m.tour([(0.19, 1.05), (0.20, 1.07), (0.05, 1.12)], "fonte_noire", 20, (0, -0.06))
    for x in (-0.15, 0.14):
        m.boite(x, -0.07, 1.00, x + 0.012, -0.05, 1.06, "fonte_noire")
    return m


def plaque_rue(nom="Rue des Tonneliers", sous=("Anciennement", "Rue des Charpentiers")):
    """Plaque murale, dos en y = 0, centre en (0, 0, 0). Changer le texte pour chaque rue."""
    m = Module()
    L, h = max(0.82, 0.052 * len(nom)), 0.28 if sous else 0.17
    m.boite(-L / 2, -0.012, -h / 2, L / 2, 0.0, h / 2, "plaque")
    for x0, z0, x1, z1 in ((-L / 2 + .012, h / 2 - .016, L / 2 - .012, h / 2 - .012), (-L / 2 + .012, -h / 2 + .012, L / 2 - .012, -h / 2 + .016),
                           (-L / 2 + .012, -h / 2 + .012, -L / 2 + .016, h / 2 - .012), (L / 2 - .016, -h / 2 + .012, L / 2 - .012, h / 2 - .012)):
        m.boite(x0, -0.0135, z0, x1, -0.012, z1, "blanc")
    face = lambda z: Matrix.Translation((0, -0.0125, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    m.texte(nom, 0.082, face(0.06 if sous else 0.0), "blanc", 0.0012)
    if sous:
        m.texte(sous[0], 0.044, face(-0.022), "blanc", 0.001, False)
        m.texte(sous[1], 0.058, face(-0.087), "blanc", 0.001, False)
    for x in (-L / 2 + 0.035, L / 2 - 0.035):
        for z in (-h / 2 + 0.035, h / 2 - 0.035):
            m.boite(x - 0.006, -0.016, z - 0.006, x + 0.006, -0.012, z + 0.006, "inox")
    return m


def bordure():
    """Module de 2 m : bordure de granit en deux pierres, origine au coin avant gauche, au niveau de la chaussée."""
    m = Module()
    for x in (0.0, 1.0):
        m.prisme([(x + .004, 0.015), (x + .996, 0.015), (x + .996, 0.15), (x + .004, 0.15)], -0.15, 0.108, "granit")
        m.boite(x + .004, 0.0, -0.15, x + .996, 0.015, 0.09, "granit")
    return m


def trottoir():
    """Dalle de 2 × 2 m : petits pavés de porphyre en arcs et un polygone de pierre grise, comme devant la maison de ville."""
    m = Module()
    m.boite(0, 0, -0.08, 2, 2, -0.006, "granit")
    gris = [(0.35, 0.55), (1.25, 0.25), (1.78, 0.95), (1.30, 1.65), (0.50, 1.45)]

    def dans(x, y):
        c = False
        for (x0, y0), (x1, y1) in zip(gris, gris[1:] + gris[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                c = not c
        return c

    pas = 0.10
    for j in range(20):
        for i in range(20):
            x, y = i * pas, j * pas + 0.035 * math.sin(math.pi * ((i % 8) + 0.5) / 8)
            if y + 0.092 > 2 or all(dans(x + dx, y + dy) for dx in (.004, .096) for dy in (.004, .092)):
                continue
            h = 0.002 * ((i * 7 + j * 13) % 4)
            m.boite(x + .004, y + .004, -0.006, x + pas - .004, y + pas - .008, h, "porphyre")
    m.prisme(gris, -0.006, 0.009, "dalle")  # recouvre les pavés coupés par son bord
    return m


KIT = (("SM_Rue_bouche_egout_Sion", bouche_egout, "DSC_0266"), ("SM_Rue_banc_fonte_bois", banc, "DSC_0355"),
       ("SM_Rue_lampadaire_cone", lampadaire, "DSC_0355"), ("SM_Rue_potelet", potelet, "DSC_0355"),
       ("SM_Rue_corbeille", corbeille, "DSC_0355"), ("SM_Rue_plaque_Tonneliers", plaque_rue, "DSC_0389"),
       ("SM_Rue_bordure_2m", bordure, "forme courante, SUPPOSÉE"), ("SM_Rue_trottoir_2x2", trottoir, "DSC_0355"))


def creer(collection):
    return {nom: f().objet(nom, collection, "J. Korom, CC BY-SA 2.0, " + src) for nom, f, src in KIT}


if __name__ != "__main__":
    pass  # importé par kit_jardin.py
elif ARGS[0] == "enregistrer":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from commun import enregistrer
    ancienne = bpy.data.collections.get("66_KIT_RUE")
    assert not ancienne, "66_KIT_RUE existe déjà"
    col = bpy.data.collections.new("66_KIT_RUE")
    bpy.context.scene.collection.children.link(col)
    for i, o in enumerate(creer(col).values()):
        o.location = (3000 + i * 3, -9100, 0)
        o.asset_mark()
    col.hide_render = True
    enregistrer()
    print("RESULTAT=OK modules", len(col.objects), flush=True)
else:
    sc = bpy.context.scene
    for o in list(sc.collection.all_objects):
        bpy.data.objects.remove(o)
    col = sc.collection
    o = creer(col)

    def pose(obj, x, y, z=0.0, rz=0.0):
        obj.location, obj.rotation_euler = (x, y, z), (0, 0, rz)

    def instance(nom, x, y, z=0.0, rz=0.0):
        c = bpy.data.objects.new(nom + "_i", o[nom].data)
        col.objects.link(c)
        pose(c, x, y, z, rz)

    # une petite rue assemblée avec les modules (instances)
    pose(o["SM_Rue_trottoir_2x2"], -4, 0)
    for x in (-2, 0, 2):
        instance("SM_Rue_trottoir_2x2", x, 0)
    pose(o["SM_Rue_bordure_2m"], -4, -0.15)
    for x in (-2, 0, 2):
        instance("SM_Rue_bordure_2m", x, -0.15)
    sol = Module()
    sol.boite(-9, -5, -0.4, 9, -0.15, -0.105, "dalle")
    sol.boite(-4.4, 2.0, -0.1, 4.4, 2.25, 2.7, "granit")
    sol.objet("fond", col, "support de la planche")
    pose(o["SM_Rue_lampadaire_cone"], -3.4, 0.55)
    pose(o["SM_Rue_banc_fonte_bois"], -1.5, 1.35)
    instance("SM_Rue_banc_fonte_bois", 1.25, 1.35)
    pose(o["SM_Rue_corbeille"], 2.85, 1.6)
    pose(o["SM_Rue_potelet"], -2.9, 0.25)
    for x in (-0.6, 1.0, 2.6):
        instance("SM_Rue_potelet", x, 0.25)
    pose(o["SM_Rue_plaque_Tonneliers"], -0.15, 2.0, 1.75)
    pose(o["SM_Rue_bouche_egout_Sion"], 0.4, -1.4, -0.105)

    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    monde = bpy.data.worlds.new("m")
    sc.world = monde
    monde.use_nodes = True
    fond = next(n for n in monde.node_tree.nodes if n.type == "BACKGROUND")
    fond.inputs["Color"].default_value = (0.55, 0.65, 0.8, 1)
    fond.inputs["Strength"].default_value = 0.8
    soleil = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    soleil.data.energy = 3.5
    soleil.rotation_euler = (math.radians(45), 0, math.radians(35))
    col.objects.link(soleil)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    col.objects.link(cam)
    sc.camera = cam
    sortie = Path(ARGS[1])
    for suffixe, pos, cible, focale, taille in (("", (3.6, -12.5, 5.0), (-0.3, 0.6, 2.4), 45, (1400, 1200)),
                                                ("_egout", (0.4, -1.9, 1.05), (0.4, -1.4, -0.1), 60, (800, 800)),
                                                ("_banc", (-3.9, -0.4, 1.15), (-1.55, 1.38, 0.45), 55, (1200, 800))):
        cam.location = pos
        cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = focale
        sc.render.resolution_x, sc.render.resolution_y = taille
        sc.render.filepath = str(sortie.with_name(sortie.stem + suffixe + ".png"))
        bpy.ops.render.render(write_still=True)
    for n, ob in o.items():
        print("RAPPORT", n, len(ob.data.polygons), "faces", tuple(round(d, 2) for d in ob.dimensions))
    print("RESULTAT=OK", flush=True)
