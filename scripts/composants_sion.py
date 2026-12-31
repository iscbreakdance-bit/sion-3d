"""Collection 40_COMPOSANTS : bibliothèque de composants 3D réutilisables de la maquette (mobilier, végétation, signalétique/voirie, architecture,
terrasses). 30 composants créés d'après les 30 concepts du pack ITK_SION_Assets_References_v1.0 (images GÉNÉRÉES PAR IA = aide au modelage, PAS des
références réelles). STATUT de chacun : MESH_DEV_CONCEPT_IA (forme générique, dimensions ESTIMÉES, non validé contre une photo réelle du modèle exact).
Chaque composant : origine au sol, face avant vers -Y, propriétés personnalisées (famille, statut, dimensions, concept IA, preuve), marqué « asset ».
Posés dans une salle d'exposition loin de la ville (SALLE) : la collection est exclue du rendu. Aucune géométrie existante modifiée ni dupliquée.
Relançable (les composants sont refaits). Usage : composants_sion.py [rendu <dossier>]  → rendu de contrôle (collection seule) si « rendu »."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage  # noqa: E402

NOM = "40_COMPOSANTS"
SALLE = (3000.0, -9000.0)  # hors de la ville ; la collection est exclue du rendu
MAT = {
    "bois": ((0.45, 0.30, 0.16), 0.8), "acier": ((0.12, 0.13, 0.14), 0.5), "corten": ((0.45, 0.22, 0.10), 0.9), "terre": ((0.18, 0.12, 0.08), 1.0),
    "pierre": ((0.55, 0.52, 0.47), 0.95), "granit": ((0.5, 0.5, 0.5), 0.9), "verre": ((0.05, 0.09, 0.12), 0.2), "tronc": ((0.25, 0.17, 0.10), 1.0),
    "feuille": ((0.20, 0.38, 0.12), 0.9), "feuille2": ((0.35, 0.50, 0.20), 0.9), "fleur": ((0.90, 0.60, 0.70), 0.9), "blanc": ((0.9, 0.9, 0.88), 0.4),
    "bleu": ((0.08, 0.22, 0.55), 0.7), "vert": ((0.10, 0.35, 0.15), 0.7), "rouge": ((0.6, 0.12, 0.1), 0.7), "jaune": ((0.9, 0.75, 0.05), 0.6),
    "gazon": ((0.45, 0.55, 0.25), 1.0), "paille": ((0.7, 0.6, 0.3), 1.0),
}
CLES = list(MAT)
MATS = [couleur("Comp " + k, v[0], v[1], 0.05) for k, v in MAT.items()]


class B:
    def __init__(self):
        self.V, self.F, self.I = [], [], []

    def _add(self, pts, faces, m):
        b = len(self.V)
        self.V.extend(pts)
        for f in faces:
            self.F.append([b + i for i in f])
            self.I.append(CLES.index(m))

    def box(self, x, y, z, w, d, h, m, ang=0.0):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca, z + dz) for dz in (0, h)
               for dx, dy in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
        self._add(pts, ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), m)

    def cyl(self, x, y, z, r, h, m, n=10, r2=None):
        r2 = r if r2 is None else r2
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n
            pts += [(x + r * math.cos(a), y + r * math.sin(a), z), (x + r2 * math.cos(a), y + r2 * math.sin(a), z + h)]
        faces = [[2 * k, 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1, 2 * k + 1] for k in range(n)]
        faces.append([2 * k + 1 for k in range(n)])
        faces.append([2 * k for k in reversed(range(n))])
        self._add(pts, faces, m)

    def ycyl(self, x, y, z, r, d, m, n=12):
        """Disque épais d'axe Y (arches, roues), centre en (x,y,z)."""
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n
            pts += [(x + r * math.cos(a), y - d / 2, z + r * math.sin(a)), (x + r * math.cos(a), y + d / 2, z + r * math.sin(a))]
        faces = [[2 * k, 2 * k + 1, 2 * ((k + 1) % n) + 1, 2 * ((k + 1) % n)] for k in range(n)]
        faces.append([2 * k for k in range(n)])
        faces.append([2 * k + 1 for k in reversed(range(n))])
        self._add(pts, faces, m)

    def ydemi(self, x, y, z, r, d, m, n=8):
        """Demi-disque supérieur épais d'axe Y (haut d'une arche), diamètre à la hauteur z."""
        pts = []
        for k in range(n + 1):
            a = math.pi * k / n
            pts += [(x + r * math.cos(a), y - d / 2, z + r * math.sin(a)), (x + r * math.cos(a), y + d / 2, z + r * math.sin(a))]
        faces = [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(n)]
        faces.append([2 * k for k in reversed(range(n + 1))])
        faces.append([2 * k + 1 for k in range(n + 1)])
        faces.append([0, 2 * n, 2 * n + 1, 1])
        self._add(pts, faces, m)

    def sph(self, x, y, z, r, m, seg=8, anneaux=5):
        pts = [(x, y, z - r)]
        for j in range(1, anneaux):
            t = math.pi * j / anneaux
            for k in range(seg):
                a = 2 * math.pi * k / seg
                pts.append((x + r * math.sin(t) * math.cos(a), y + r * math.sin(t) * math.sin(a), z - r * math.cos(t)))
        pts.append((x, y, z + r))
        faces = [[0, 1 + (k + 1) % seg, 1 + k] for k in range(seg)]
        for j in range(anneaux - 2):
            for k in range(seg):
                a, b = 1 + j * seg + k, 1 + j * seg + (k + 1) % seg
                faces.append([a, b, b + seg, a + seg])
        top = len(pts) - 1
        base = 1 + (anneaux - 2) * seg
        faces += [[top, base + k, base + (k + 1) % seg] for k in range(seg)]
        self._add(pts, faces, m)

    def pente(self, x, y, z, w, d, h0, h1, m):
        """Prisme à toit incliné (store) : bord arrière à h0, bord avant à h1 (vers -Y)."""
        pts = [(x - w / 2, y + d / 2, z + h0), (x + w / 2, y + d / 2, z + h0), (x + w / 2, y - d / 2, z + h1), (x - w / 2, y - d / 2, z + h1),
               (x - w / 2, y + d / 2, z + h0 - 0.05), (x + w / 2, y + d / 2, z + h0 - 0.05), (x + w / 2, y - d / 2, z + h1 - 0.05), (x - w / 2, y - d / 2, z + h1 - 0.05)]
        self._add(pts, ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2), (0, 1, 5, 4)), m)


# ---------------------------------------------------------------- composants (dimensions ESTIMÉES en m)
def banc(b, dossier=True, long=1.8):
    for sx in (-long / 2 + 0.2, long / 2 - 0.2):
        b.box(sx, 0, 0, 0.06, 0.4, 0.42, "acier")
    for i in range(3):
        b.box(0, -0.15 + i * 0.15, 0.42, long, 0.12, 0.04, "bois")
    if dossier:
        for sx in (-long / 2 + 0.2, long / 2 - 0.2):
            b.box(sx, 0.22, 0.42, 0.06, 0.05, 0.5, "acier")
        for i in range(3):
            b.box(0, 0.22, 0.58 + i * 0.13, long, 0.04, 0.1, "bois")


def banc_courbe(b):
    for i in range(7):
        a0 = math.radians(-35 + i * 11.67)
        x, y = 2.5 * math.sin(a0), 2.5 - 2.5 * math.cos(a0)
        b.box(x, y, 0.42, 0.55, 0.45, 0.05, "bois", a0)
        if i % 2 == 0:
            b.box(x, y, 0, 0.06, 0.35, 0.42, "acier", a0)


def poubelle(b):
    b.cyl(0, 0, 0, 0.27, 1.0, "acier", 12)
    b.cyl(0, 0, 1.0, 0.29, 0.06, "acier", 12)
    b.box(0, -0.28, 0.7, 0.3, 0.02, 0.2, "jaune")


def jardiniere(b):
    b.box(0, 0, 0, 1.2, 0.5, 0.6, "corten")
    b.box(0, 0, 0.6, 1.1, 0.4, 0.04, "terre")
    for x in (-0.35, 0, 0.35):
        b.sph(x, 0, 0.9, 0.28, "feuille2")


def arceau(b):
    for x in (-0.3, 0.3):
        b.cyl(x, 0, 0, 0.025, 0.8, "acier", 8)
    b.box(0, 0, 0.78, 0.65, 0.05, 0.05, "acier")


def poteau_direction(b):
    b.cyl(0, 0, 0, 0.04, 2.6, "acier", 8)
    for z, w in ((2.3, 0.7), (2.0, 0.6), (1.7, 0.7)):
        b.box(w / 2 * 0.9, 0, z, w, 0.02, 0.2, "jaune")


def totem(b):
    b.box(0, 0, 0, 0.5, 0.15, 2.0, "acier")
    b.box(0, -0.08, 1.1, 0.4, 0.02, 0.7, "blanc")


def lampadaire_fin(b):
    b.cyl(0, 0, 0, 0.06, 5.0, "acier", 8)
    b.box(0, 0, 5.0, 0.55, 0.55, 0.12, "blanc")
    b.box(0, 0, 5.12, 0.4, 0.4, 0.05, "acier")


def candelabre(b):
    b.cyl(0, 0, 0, 0.06, 4.0, "acier", 8)
    b.cyl(0, 0, 4.0, 0.2, 0.4, "blanc", 8)
    for dx in (-0.55, 0.55):
        b.box(dx / 2, 0, 3.3, 0.55, 0.04, 0.04, "acier")
        b.cyl(dx, 0, 3.35, 0.18, 0.36, "blanc", 8)


def borne(b):
    b.cyl(0, 0, 0, 0.1, 0.9, "granit", 10)
    b.cyl(0, 0, 0.9, 0.1, 0.03, "acier", 10)


def grille(b):
    b.box(0, 0, 0, 0.5, 0.3, 0.03, "acier")
    for i in range(5):
        b.box(-0.2 + i * 0.1, 0, 0.03, 0.02, 0.26, 0.02, "terre")


def bordure(b):
    b.box(0, 0, 0, 1.0, 0.18, 0.15, "granit")
    for i in range(4):
        b.box(-0.375 + i * 0.25, -0.2, 0, 0.23, 0.2, 0.05, "pierre")


def devanture(b):
    b.box(0, 0, 0, 3.0, 0.15, 2.9, "bois")
    b.box(0, -0.08, 0.5, 2.6, 0.03, 1.8, "verre")
    b.box(0, -0.1, 2.5, 3.0, 0.15, 0.4, "rouge")
    b.pente(0, -0.5, 0, 2.8, 0.9, 2.45, 2.1, "bleu")


def porte(b):
    b.box(0, 0, 0, 1.6, 0.4, 2.0, "pierre")
    b.ydemi(0, 0, 2.0, 0.8, 0.4, "pierre")
    b.box(0, -0.22, 0, 1.1, 0.06, 2.0, "bois")
    b.ydemi(0, -0.22, 2.0, 0.55, 0.06, "bois")


def fenetre(b):
    b.box(0, 0, 0, 1.2, 0.2, 1.8, "pierre")
    b.box(0, -0.1, 0.1, 0.9, 0.03, 1.6, "verre")
    for sx in (-0.7, 0.7):
        b.box(sx, -0.12, 0.1, 0.4, 0.04, 1.6, "vert")


def store(b):
    b.pente(0, -0.5, 0, 2.5, 1.0, 0.45, 0.1, "bleu")
    b.box(0, 0.05, 0, 2.6, 0.08, 0.5, "acier")


def lanterne(b):
    b.box(0, 0.12, 0.2, 0.05, 0.3, 0.05, "acier")  # potence
    b.box(0, 0.25, 0.0, 0.05, 0.05, 0.6, "acier")  # platine murale
    b.box(0, -0.03, 0.0, 0.2, 0.2, 0.3, "verre")
    b.box(0, -0.03, 0.3, 0.26, 0.26, 0.05, "acier")
    b.box(0, -0.03, -0.04, 0.12, 0.12, 0.04, "acier")


def escalier(b):
    for i in range(6):
        b.box(0, 0.3 * i, 0, 1.4, 0.3, 0.17 * (i + 1), "pierre")


def table_chaises(b):
    b.cyl(0, 0, 0.7, 0.35, 0.03, "blanc", 12)
    b.cyl(0, 0, 0, 0.03, 0.7, "acier", 8)
    for a in (0, 90, 180, 270):
        r = math.radians(a)
        x, y = 0.65 * math.cos(r), 0.65 * math.sin(r)
        b.box(x, y, 0.42, 0.4, 0.4, 0.03, "acier", r)
        b.box(x * 1.2, y * 1.2, 0.45, 0.4 if a in (90, 270) else 0.03, 0.4 if a in (0, 180) else 0.03, 0.4, "acier")
        for dx, dy in ((-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)):
            b.cyl(x + dx, y + dy, 0, 0.012, 0.42, "acier", 6)


def parasol(b):
    b.cyl(0, 0, 0, 0.03, 2.8, "acier", 8)
    b.cyl(0, 0, 2.2, 1.5, 0.6, "blanc", 10, r2=0.05)


def etal(b):
    b.box(0, 0, 0.8, 2.0, 0.9, 0.05, "bois")
    for x in (-0.9, 0.9):
        for y in (-0.4, 0.4):
            b.cyl(x, y, 0, 0.03, 0.8, "bois", 6)
            b.cyl(x, y, 0.85, 0.02, 1.4, "bois", 6)
    b.pente(0, 0, 0, 2.2, 1.1, 2.3, 2.1, "bleu")
    b.box(0, 0, 0.85, 1.6, 0.6, 0.1, "paille")


def fontaine_gen(b):
    b.cyl(0, 0, 0, 2.3, 0.16, "pierre", 8)
    b.cyl(0, 0, 0.16, 1.9, 0.16, "pierre", 8)
    b.box(0, 0, 0.32, 1.2, 1.2, 0.2, "pierre")
    b.box(0, 0, 0.52, 1.7, 1.7, 0.6, "pierre")
    b.cyl(0, 0, 1.12, 0.05, 0.5, "acier", 6)


def mur(b):
    b.box(0, 0, 0, 3.0, 0.5, 1.5, "pierre")
    for i in range(3):
        b.box(-1.0 + i, 0, 1.5, 0.95, 0.55, 0.1, "granit")


def portail(b):
    for x in (-0.9, 0.9):
        b.box(x, 0, 0, 0.3, 0.3, 2.0, "pierre")
    for i in range(6):
        b.box(-0.6 + i * 0.24, 0, 0.1, 0.18, 0.05, 1.7, "bois")


def arbre(b, h=3.0, r=1.4, m="feuille", tronc=0.12):
    b.cyl(0, 0, 0, tronc, h, "tronc", 8, r2=tronc * 0.7)
    b.sph(0, 0, h + r * 0.6, r, m, 10, 6)
    b.sph(r * 0.5, 0, h + r * 0.2, r * 0.7, m, 8, 5)
    b.sph(-r * 0.5, r * 0.2, h + r * 0.3, r * 0.7, "feuille2" if m == "feuille" else m, 8, 5)


def massif(b):
    b.box(0, 0, 0, 1.6, 1.0, 0.1, "terre")
    for x in (-0.5, 0, 0.5):
        for y in (-0.2, 0.2):
            b.sph(x, y, 0.35, 0.22, "feuille2" if (x + y) > 0 else "fleur", 6, 4)


def arbuste(b):
    b.sph(0, 0, 0.55, 0.55, "feuille", 8, 5)


def graminees(b):
    for i in range(7):
        a = 2 * math.pi * i / 7
        b.cyl(0.25 * math.cos(a), 0.25 * math.sin(a), 0, 0.12, 0.8, "paille", 6, r2=0.01)


COMPOSANTS = [
    ("ITK_SION_01_01_Banc_dossier", "01_MOBILIER", lambda b: banc(b, True), "1.8 x 0.6 x 0.9"),
    ("ITK_SION_01_02_Banc_sans_dossier", "01_MOBILIER", lambda b: banc(b, False), "1.8 x 0.45 x 0.46"),
    ("ITK_SION_01_03_Banc_courbe", "01_MOBILIER", banc_courbe, "rayon 2.5 m, arc 70 deg, assise 0.47"),
    ("ITK_SION_01_04_Poubelle", "01_MOBILIER", poubelle, "diam 0.55 x 1.06"),
    ("ITK_SION_01_05_Jardiniere_corten", "01_MOBILIER", jardiniere, "1.2 x 0.5 x 1.2"),
    ("ITK_SION_01_06_Arceau_velo", "01_MOBILIER", arceau, "0.65 x 0.05 x 0.83"),
    ("ITK_SION_02_01_Arbre_alignement", "02_VEGETATION", lambda b: arbre(b, 3.5, 1.2), "haut. ~5.3"),
    ("ITK_SION_02_02_Arbre_large_couronne", "02_VEGETATION", lambda b: arbre(b, 3.0, 2.4, tronc=0.2), "haut. ~6, couronne 5 m"),
    ("ITK_SION_02_03_Arbre_floraison", "02_VEGETATION", lambda b: arbre(b, 2.5, 1.5, "fleur"), "haut. ~4.5"),
    ("ITK_SION_02_04_Massif_vivaces", "02_VEGETATION", massif, "1.6 x 1.0 x 0.6"),
    ("ITK_SION_02_05_Arbuste_arrondi", "02_VEGETATION", arbuste, "diam 1.1"),
    ("ITK_SION_02_06_Graminees", "02_VEGETATION", graminees, "diam 0.6 x 0.8"),
    ("ITK_SION_03_01_Poteau_directionnel", "03_SIGNALISATION_VOIRIE", poteau_direction, "2.6 haut."),
    ("ITK_SION_03_02_Totem_information", "03_SIGNALISATION_VOIRIE", totem, "0.5 x 0.15 x 2.0"),
    ("ITK_SION_03_03_Lampadaire_ancien", "03_SIGNALISATION_VOIRIE", lampadaire_fin, "5.2 haut. (style Grand-Pont, photo réelle)"),
    ("ITK_SION_03_04_Borne_urbaine", "03_SIGNALISATION_VOIRIE", borne, "diam 0.2 x 0.93"),
    ("ITK_SION_03_05_Grille_evacuation", "03_SIGNALISATION_VOIRIE", grille, "0.5 x 0.3"),
    ("ITK_SION_03_06_Bordure_paves", "03_SIGNALISATION_VOIRIE", bordure, "1.0 x 0.4 x 0.15"),
    ("ITK_SION_04_01_Devanture_bois", "04_ARCHITECTURE", devanture, "3.0 x 0.9 x 2.9"),
    ("ITK_SION_04_02_Porte_arquee", "04_ARCHITECTURE", porte, "1.6 x 0.4 x 2.8"),
    ("ITK_SION_04_03_Fenetre_volets", "04_ARCHITECTURE", fenetre, "1.2 + volets, haut. 1.8"),
    ("ITK_SION_04_04_Store_toile", "04_ARCHITECTURE", store, "2.6 x 1.0"),
    ("ITK_SION_04_05_Lanterne_murale", "04_ARCHITECTURE", lanterne, "0.2 x 0.3"),
    ("ITK_SION_04_06_Escalier_ruelle", "04_ARCHITECTURE", escalier, "1.4 x 1.8 x 1.0"),
    ("ITK_SION_05_01_Table_chaises_cafe", "05_TERRASSES_ET_PATRIMOINE", table_chaises, "1.6 x 1.6"),
    ("ITK_SION_05_02_Parasol", "05_TERRASSES_ET_PATRIMOINE", parasol, "diam 3.0 x 2.8"),
    ("ITK_SION_05_03_Etal_marche", "05_TERRASSES_ET_PATRIMOINE", etal, "2.0 x 0.9 x 2.3"),
    ("ITK_SION_05_04_Fontaine_generique_NON_NOMMEE", "05_TERRASSES_ET_PATRIMOINE", fontaine_gen, "diam 4.6 x 1.6 (cf. Place des Théâtres)"),
    ("ITK_SION_05_05_Mur_pierre", "05_TERRASSES_ET_PATRIMOINE", mur, "3.0 x 0.5 x 1.6"),
    ("ITK_SION_05_06_Portail_bois", "05_TERRASSES_ET_PATRIMOINE", portail, "2.1 x 0.3 x 2.0"),
]

# ---------------------------------------------------------------- création
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
col.hide_render = True
reg = {}
rj = ICI.parent / "01_REFERENCES" / "PACK_ASSETS_IA_v1" / "ASSET_REGISTRY.json"
if rj.exists():
    for r in json.loads(rj.read_text(encoding="utf-8")):
        reg[r["id"]] = r
cur = {}
objs = []
for ident, fam, fn, dims in COMPOSANTS:
    b = B()
    fn(b)
    i = cur.get(fam, 0)
    cur[fam] = i + 1
    o = maillage(col, ident, b.V, b.F, MATS, b.I)
    o.location = (SALLE[0] + i * 7.0, SALLE[1] + list(dict.fromkeys(c[1] for c in COMPOSANTS)).index(fam) * 12.0, 0.0)
    o["famille"] = fam
    o["statut"] = "MESH_DEV_CONCEPT_IA"
    o["dimensions_m_estimees"] = dims
    o["concept_ia"] = reg.get(ident, {}).get("image", ident + ".png")
    o["preuve_reelle"] = "aucune (forme générique) ; validation photo à faire"
    o.asset_mark()
    objs.append(o)
print("RAPPORT composants", len(objs), "sommets", sum(len(o.data.vertices) for o in objs))
enregistrer()
print("RAPPORT enregistré")

# ---------------------------------------------------------------- rendu de contrôle (collection seule), non enregistré
if "rendu" in sys.argv:
    sortie = Path(sys.argv[-1])
    sortie.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    r = sc.render
    r.use_stamp = False
    r.image_settings.file_format = "PNG"
    r.resolution_x = r.resolution_y = 512
    sc.cycles.samples = 24
    col.hide_render = False
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = lc.name != NOM
    # sol clair provisoire (non enregistré)
    sol = bpy.data.meshes.new("sol_tmp")
    sol.from_pydata([(-1e4 + 3000, -1e4 - 9000, -0.01), (1e4 + 3000, -1e4 - 9000, -0.01), (1e4 + 3000, 1e4 - 9000, -0.01), (-1e4 + 3000, 1e4 - 9000, -0.01)], [], [[0, 1, 2, 3]])
    so = bpy.data.objects.new("sol_tmp", sol)
    col.objects.link(so)
    cam = bpy.data.cameras.new("C")
    cam.lens = 50
    cam.clip_end = 1e5
    co = bpy.data.objects.new("C", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    for o in objs:
        for p in objs:
            p.hide_render = p is not o
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        ctr, taille = (mn + mx) / 2, max((mx - mn).length, 0.5)
        co.location = ctr + Vector((0.8, -1.2, 0.7)).normalized() * taille * 1.5
        co.rotation_euler = (ctr - co.location).to_track_quat("-Z", "Y").to_euler()
        r.filepath = str(sortie / (o.name + ".png"))
        bpy.ops.render.render(write_still=True)
    print("RAPPORT rendu composants ok")
