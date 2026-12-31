"""Couleurs d'enduit et de volets des immeubles bordant les rues documentées (01_REFERENCES/RECHERCHE_2026-12-22_facades.md :
photos Wikimedia Commons de Tournasol7, Tiia Monto, Zairon, János Korom, Björn S., JoachimKohler-HB, licences CC BY-SA ;
teintes estimées à l'œil). Dans une rue, chaque immeuble reçoit une des teintes vues dans cette rue : ce n'est PAS la
couleur exacte de chaque maison. Les toits ne sont pas touchés (déjà d'après la photo aérienne).
Ne change que les murs « Mur … ». Relançable (à relancer après facades.py), enregistre."""
import json, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, ilots

C = {"saumon": (0.58, 0.30, 0.17), "ocre": (0.60, 0.38, 0.12), "gris rose": (0.45, 0.35, 0.33), "casse": (0.72, 0.69, 0.60),
     "rose pale": (0.66, 0.43, 0.37), "rose": (0.60, 0.31, 0.27), "creme": (0.74, 0.64, 0.40), "paille": (0.70, 0.54, 0.19),
     "mauve": (0.32, 0.26, 0.31), "beige": (0.55, 0.45, 0.29), "gris": (0.38, 0.38, 0.36), "blanc": (0.76, 0.75, 0.70),
     "jaune ocre": (0.62, 0.40, 0.08), "rose beige": (0.58, 0.39, 0.29), "beige rose": (0.62, 0.45, 0.35), "jaune pale": (0.74, 0.66, 0.32)}
V = {"vert gris": (0.11, 0.17, 0.13), "vert": (0.03, 0.12, 0.06), "bordeaux": (0.12, 0.012, 0.02), "brun rouge": (0.15, 0.035, 0.018),
     "brun": (0.09, 0.045, 0.022), "bleu": (0.035, 0.09, 0.23), "rouge": (0.32, 0.018, 0.012), "gris clair": (0.45, 0.46, 0.45),
     "prune": (0.10, 0.018, 0.065), "gris": (0.20, 0.21, 0.22)}
MURS = {k: couleur("Mur rue " + k, c, variation=0.07) for k, c in C.items()}
VOLETS = {k: couleur("Volet rue " + k, c, variation=0.04) for k, c in V.items()}

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))

# (noms OSM, filtre lat/lon, enduits, volets)
RUES = [
    (("Rue de Lausanne",), lambda la, lo: lo > 7.3575, ["ocre", "casse", "rose pale"], ["vert", "bordeaux", "vert gris"]),
    (("Rue du Grand-Pont",), None, ["creme", "paille", "rose", "mauve"], ["brun rouge", "vert gris"]),
    (("Rue de Conthey",), None, ["blanc", "gris", "rose", "beige"], ["brun"]),
    (("Rue du Vieux-Collège",), None, ["blanc", "ocre"], ["bleu", "rouge"]),
    (("Rue Saint-Théodule",), None, ["gris", "beige"], ["gris clair"]),
    (("Rue de Savièse",), lambda la, lo: la > 46.2342, ["rose", "ocre", "creme"], ["vert gris", "bordeaux"]),
    (("Rue des Tanneries", "Place des Tanneries"), None, ["jaune ocre"], ["prune"]),
    (("Rue du Midi",), None, ["creme"], ["gris"]),
    (("Avenue de France",), lambda la, lo: lo > 7.3555, ["rose beige"], ["gris"]),
]
segs = []
for e in json.loads((ICI.parent / "03_GEODATA/Routes_fusion/osm_highway.json").read_text())["elements"]:
    nom = e.get("tags", {}).get("name"); g = e.get("geometry")
    for i, (noms, filtre, _m, _v) in enumerate(RUES):
        if g and nom in noms:
            pts = [local(x["lat"], x["lon"]) for x in g if filtre is None or filtre(x["lat"], x["lon"])]
            segs += [(a, b, i) for a, b in zip(pts, pts[1:]) if (b - a).length < 80]
PLANTA = (local(46.2325, 7.3579), 70, ["rose", "jaune pale"], ["bleu", "gris"])
PRECIS = [(local(46.23252, 7.35919), "saumon", "vert gris"), (local(46.23237, 7.35887), "gris rose", "bordeaux"),
          (local(46.23501, 7.36320), "beige rose", "vert"), (local(46.23494, 7.36331), "blanc", "rouge")]

def dist(p, a, b):
    u = b - a; t = max(0, min(1, (p - a).dot(u) / max(u.length_squared, 1e-9)))
    return (p - a - u * t).length

# 1. immeubles : sommets de mur par îlot
imm = []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if o.hide_render: continue
    me = o.data; m = o.matrix_world
    noms = [x.name if x else "" for x in me.materials]
    groupes = {}
    for p, g in zip(me.polygons, ilots(me)):
        if p.material_index < len(noms) and noms[p.material_index].startswith("Mur "):
            groupes.setdefault(g, []).append(p)
    for faces in groupes.values():
        pts = [(m @ me.vertices[v].co).xy for p in faces for v in p.vertices]
        c = sum(pts, Vector((0, 0))) / len(pts)
        if abs(c.x) < 1500 and abs(c.y) < 1500:
            imm.append((o, faces, pts, c))

# 2. choix des teintes : adresse précise, sinon rue à moins de 15 m, sinon place de la Planta
choix = {}
for point, mur, volet in PRECIS:
    d, i = min((min((q - point).length for q in pts), i) for i, (_o, _f, pts, _c) in enumerate(imm))
    if d < 15: choix[i] = (mur, volet, "adresse")
for i, (_o, _f, pts, c) in enumerate(imm):
    if i in choix or (not segs): continue
    echant = pts[:: max(1, len(pts) // 40)]
    d, r = min((min(dist(p, a, b) for p in echant), r) for a, b, r in segs if (a - c).length < 140) if any((a - c).length < 140 for a, b, r in segs) else (1e9, 0)
    rng = random.Random(int(c.x * 7) * 10007 + int(c.y * 7))
    if d < 15:
        choix[i] = (rng.choice(RUES[r][2]), rng.choice(RUES[r][3]), RUES[r][0][0])
    elif (c - PLANTA[0]).length < PLANTA[1]:
        choix[i] = (rng.choice(PLANTA[2]), rng.choice(PLANTA[3]), "Planta")

# 3. murs
V3, F3, lab = [], [], []
compte = {}
for i, (o, faces, _p, _c) in enumerate(imm):
    me = o.data; m = o.matrix_world
    if i in choix:
        mur, volet, ou = choix[i]
        mat = MURS[mur]
        if mat.name not in [x.name for x in me.materials if x]: me.materials.append(mat)
        k = [x.name if x else "" for x in me.materials].index(mat.name)
        for p in faces: p.material_index = k
        compte[ou] = compte.get(ou, 0) + 1
    for p in faces:
        n0 = len(V3); V3 += [m @ me.vertices[v].co for v in p.vertices]
        F3.append(list(range(n0, len(V3)))); lab.append(i)
bvh = BVHTree.FromPolygons(V3, F3)

# 4. volets : chaque volet prend la teinte de l'immeuble sur lequel il est posé
fe = bpy.data.objects["Facades_fenetres_secteur"]; me = fe.data
noms = [x.name for x in me.materials]
ids = {}
for k, mat in VOLETS.items():
    if mat.name not in noms: me.materials.append(mat); noms.append(mat.name)
    ids[k] = noms.index(mat.name)
nv = 0
for p in me.polygons:
    if not noms[p.material_index].startswith("Volet "): continue
    hit = bvh.find_nearest(fe.matrix_world @ p.center, 0.25)
    if hit[2] is not None and lab[hit[2]] in choix:
        p.material_index = ids[choix[lab[hit[2]]][1]]; nv += 1
print("RAPPORT immeubles recolorés", sum(compte.values()), compte, "volets", nv)
enregistrer()
print("RAPPORT enregistré")
