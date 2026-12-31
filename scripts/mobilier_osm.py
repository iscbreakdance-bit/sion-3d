"""Collection 33_MOBILIER_OSM : détails de rue d'après OpenStreetMap (03_GEODATA/OSM_commune/mobilier.json, ODbL, © OpenStreetMap contributors) :
passages piétons (rayures blanches orientées selon la route la plus proche), arrêts de bus, bancs, fontaines, bornes d'eau, poubelles,
points de recyclage, parkings vélos, boîtes aux lettres, toilettes, bornes de recharge, mâts de drapeau, panneaux d'information,
croix et monuments. Formes simples, positions OSM (±5 m). Objets sous un bâtiment ignorés. Relançable (la collection est refaite).
Les lampadaires OSM (88) ne sont pas posés : 114 lampadaires existent déjà dans 19_NATURE_MOBILIER."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

OSM = ICI.parent / "03_GEODATA" / "OSM_commune" / "mobilier.json"
NOM = "33_MOBILIER_OSM"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
sol = sol_bvh()


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


# bâtiments (pour ignorer ce qui est dessous) et routes (orientation des passages piétons)
bv, bf = [], []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    b0, mw = len(bv), o.matrix_world
    bv.extend(mw @ v.co for v in o.data.vertices)
    bf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
bat = BVHTree.FromPolygons(bv, bf)
del bv, bf
routes = [(o, o.matrix_world) for o in list(bpy.data.collections["05_ROUTES_SWISSTLM3D"].objects) + list(bpy.data.collections["14_CHEMINS_SECTEUR"].objects)]
nf = sum(len(o.data.polygons) for o, _ in routes)
kd = KDTree(nf)
dirs = []
for o, mw in routes:
    me = o.data
    for p in me.polygons:
        vs = [mw @ me.vertices[i].co for i in p.vertices]
        best, bd = None, 0.0
        for a, c in zip(vs, vs[1:] + vs[:1]):
            d = (c - a)
            d.z = 0
            if d.length > bd:
                best, bd = d, d.length
        kd.insert(mw @ p.center, len(dirs))
        dirs.append(best.normalized() if best is not None and bd > 0 else Vector((1, 0, 0)))
kd.balance()
# surface des routes (les rayures doivent reposer sur le ruban de route, pas sous lui)
rv, rf = [], []
for o, mw in routes:
    b0 = len(rv)
    rv.extend(mw @ v.co for v in o.data.vertices)
    rf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
rbvh = BVHTree.FromPolygons(rv, rf)
del rv, rf


def z_route(x, y, z0):
    h = rbvh.ray_cast(Vector((x, y, z0 + 3)), Vector((0, 0, -1)), 8)[0]
    return h.z if h is not None else z0

M = {
    "blanc": couleur("Mobilier blanc", (0.8, 0.8, 0.78), 0.8, 0.05),
    "marquage": couleur("Marquage jaune", (0.8, 0.62, 0.08), 0.7, 0.05),
    "bois": couleur("Mobilier bois", (0.28, 0.17, 0.09), 0.9),
    "metal": couleur("Mobilier métal", (0.12, 0.13, 0.14), 0.5),
    "pierre": couleur("Mobilier pierre", (0.45, 0.43, 0.4), 0.95),
    "jaune": couleur("Mobilier jaune", (0.85, 0.65, 0.05), 0.6, 0.05),
    "vert": couleur("Mobilier vert", (0.1, 0.35, 0.15), 0.7),
    "bleu": couleur("Mobilier bleu", (0.1, 0.25, 0.6), 0.6),
    "rouge": couleur("Mobilier rouge", (0.75, 0.1, 0.08), 0.6),
}
CLES = list(M)
V, F, I = [], [], []
n = {}


def boite(x, y, z, w, d, h, mat, ang=0.0):
    """Boîte centrée en (x,y), posée en z, largeur w (selon l'angle), profondeur d, hauteur h."""
    ca, sa = math.cos(ang), math.sin(ang)
    b = len(V)
    for dz in (0, h):
        for dx, dy in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            V.append((x + dx * ca - dy * sa, y + dx * sa + dy * ca, z + dz))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        F.append([b + i for i in f])
        I.append(CLES.index(mat))


def cylindre(x, y, z, r, h, mat, pas=8):
    b = len(V)
    for k in range(pas):
        a = 2 * math.pi * k / pas
        V.append((x + r * math.cos(a), y + r * math.sin(a), z))
        V.append((x + r * math.cos(a), y + r * math.sin(a), z + h))
    for k in range(pas):
        k2 = (k + 1) % pas
        F.append([b + 2 * k, b + 2 * k2, b + 2 * k2 + 1, b + 2 * k + 1])
        I.append(CLES.index(mat))
    F.append([b + 2 * k + 1 for k in range(pas)])
    I.append(CLES.index(mat))


def pose(x, y):
    z = sol(x, y)
    if z is None:
        return None
    if bat.ray_cast(Vector((x, y, z + 0.3)), Vector((0, 0, 1)), 40)[0] is not None:
        return None  # sous un bâtiment
    return z


def banc(x, y, z, dossier=True, beton=False):
    """Banc à lames et pieds métal, parallèle à la route ou au chemin le plus proche, tourné vers lui (forme SUPPOSÉE)."""
    co, i, d = kd.find((x, y, z))
    ang, avant = 0.0, 1.0
    if co is not None and d < 25:
        ang = math.atan2(dirs[i].y, dirs[i].x)
        avant = 1.0 if (co.x - x) * -math.sin(ang) + (co.y - y) * math.cos(ang) >= 0 else -1.0
    nx, ny = -math.sin(ang) * avant, math.cos(ang) * avant  # vers la route
    ux, uy = math.cos(ang), math.sin(ang)
    mat = "pierre" if beton else "bois"
    for k in (-0.16, 0.0, 0.16):
        boite(x + nx * k, y + ny * k, z + 0.42, 1.8, 0.13, 0.05, mat, ang)
    for s_ in (-0.72, 0.72):
        boite(x + ux * s_, y + uy * s_, z, 0.07, 0.46, 0.42, "metal", ang)
        if dossier:
            boite(x + ux * s_ - nx * 0.26, y + uy * s_ - ny * 0.26, z + 0.42, 0.07, 0.05, 0.46, "metal", ang)
    if dossier:
        for h_ in (0.58, 0.75):
            boite(x - nx * 0.29, y - ny * 0.29, z + h_, 1.8, 0.04, 0.12, mat, ang)


def compte(k):
    n[k] = n.get(k, 0) + 1


for e in json.loads(OSM.read_text())["elements"]:
    t = e.get("tags", {})
    if "lat" not in e:
        continue
    x, y = local(e["lat"], e["lon"])
    if not (-4980 < x < 5480 and -6480 < y < 2990):
        continue
    am, hw, hi, to, mm = (t.get(k) for k in ("amenity", "highway", "historic", "tourism", "man_made"))
    if hw == "crossing":
        if max(abs(x), abs(y)) < 1000:
            continue  # secteur fin : marquages relevés sur la photo (marquages_route.py)
        z = pose(x, y)
        if z is None:
            continue
        _, idx, d = kd.find(Vector((x, y, z)))
        if d > 25:
            continue
        ang = math.atan2(dirs[idx].y, dirs[idx].x)  # direction de la route ; rayures le long de la route, étalées en travers
        ca, sa = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
        for k in range(-3, 4):
            px, py = x + ca * k * 0.9, y + sa * k * 0.9
            zz = sol(px, py)
            if zz is not None:
                boite(px, py, z_route(px, py, zz) + 0.03, 0.45, 3.0, 0.02, "marquage", ang)
        compte("passages piétons")
    elif hw == "traffic_signals":
        z = pose(x, y)
        if z is not None:
            cylindre(x, y, z, 0.07, 3.6, "metal", 6)
            boite(x, y, z + 2.6, 0.3, 0.25, 0.9, "metal")
            for k, c in enumerate(("rouge", "jaune", "vert")):
                boite(x, y - 0.14, z + 3.3 - 0.3 * k, 0.16, 0.03, 0.16, c)
            compte("feux")
    elif hw == "bus_stop" and t.get("public_transport") != "stop_position":
        z = pose(x, y)
        if z is None:
            continue
        cylindre(x, y, z, 0.05, 2.8, "metal", 6)
        boite(x, y, z + 2.4, 0.5, 0.05, 0.4, "jaune")
        compte("arrêts de bus")
    elif am == "bench":
        z = pose(x, y)
        if z is not None:
            banc(x, y, z, t.get("backrest") != "no", t.get("material") == "concrete")
            compte("bancs")
    elif am == "fountain":
        z = pose(x, y)
        if z is not None:
            if t.get("name") == "Fontaine du Lion":
                # d'après photo Commons (Grand-Pont) : grand bassin octogonal en pierre claire à volutes d'angle, colonne de marbre, lion de bronze
                cylindre(x, y, z, 2.35, 0.12, "metal", 8)  # semelle sombre
                cylindre(x, y, z + 0.12, 2.15, 1.05, "pierre", 8)  # bassin octogonal
                cylindre(x, y, z + 1.17, 2.2, 0.08, "blanc", 8)  # rebord
                cylindre(x, y, z + 0.95, 1.9, 0.02, "bleu", 8)  # eau
                cylindre(x, y, z + 0.2, 0.55, 1.4, "blanc", 10)  # fût de marbre
                cylindre(x, y, z + 1.6, 0.3, 1.7, "blanc", 8)  # colonne
                cylindre(x, y, z + 3.3, 0.38, 0.35, "blanc", 8)  # chapiteau
                boite(x, y, z + 3.65, 0.55, 0.35, 0.95, "metal")  # lion (bronze, volume simple)
                compte("fontaine du Lion")
                continue
            # d'après photo Commons (Place des Théâtres) : socle octogonal à 2 gradins en granit, bassin carré, jet central
            cylindre(x, y, z, 2.3, 0.16, "pierre", 8)
            cylindre(x, y, z + 0.16, 1.9, 0.16, "pierre", 8)
            boite(x, y, z + 0.32, 1.2, 1.2, 0.2, "pierre")  # pied
            boite(x, y, z + 0.52, 1.7, 1.7, 0.6, "pierre")  # bassin carré en granit
            cylindre(x, y, z + 1.12, 0.05, 0.5, "metal", 6)  # jet
            compte("fontaines")
    elif am == "drinking_water":
        z = pose(x, y)
        if z is not None:
            cylindre(x, y, z, 0.15, 1.0, "pierre", 6)
            compte("bornes d'eau")
    elif am == "waste_basket":
        z = pose(x, y)
        if z is not None:
            cylindre(x, y, z, 0.25, 0.9, "vert", 8)
            compte("poubelles")
    elif am == "recycling":
        z = pose(x, y)
        if z is not None:
            for k in (-0.6, 0, 0.6):
                cylindre(x + k, y, z, 0.28, 1.1, "vert" if k < 0 else ("bleu" if k == 0 else "jaune"), 8)
            compte("recyclage")
    elif am == "bicycle_parking":
        z = pose(x, y)
        if z is not None:
            boite(x, y, z, 1.8, 0.4, 0.8, "metal")
            compte("parkings vélos")
    elif am == "post_box":
        z = pose(x, y)
        if z is not None:
            boite(x, y, z, 0.4, 0.3, 1.1, "jaune")
            compte("boîtes aux lettres")
    elif am == "toilets":
        z = pose(x, y)
        if z is not None:
            boite(x, y, z, 2.2, 2.2, 2.4, "blanc")
            compte("toilettes")
    elif am in ("charging_station", "vending_machine"):
        z = pose(x, y)
        if z is not None:
            boite(x, y, z, 0.5, 0.4, 1.6, "bleu" if am == "charging_station" else "rouge")
            compte("bornes/distributeurs")
    elif am == "shelter":
        z = pose(x, y)
        if z is not None:
            boite(x, y, z + 2.2, 3.0, 2.0, 0.15, "metal")
            for dx in (-1.3, 1.3):
                cylindre(x + dx, y, z, 0.06, 2.2, "metal", 6)
            compte("abris")
    elif mm == "flagpole":
        z = pose(x, y)
        if z is not None:
            cylindre(x, y, z, 0.07, 9.0, "metal", 6)
            boite(x + 0.8, y, z + 7.8, 1.5, 0.03, 1.0, "rouge")
            # croix blanche des deux côtés (drapeau suisse SUPPOSÉ : à vérifier sur photo)
            boite(x + 0.8, y, z + 8.19, 0.6, 0.05, 0.22, "blanc")
            boite(x + 0.8, y, z + 7.99, 0.2, 0.05, 0.62, "blanc")
            compte("mâts de drapeau")
    elif to in ("information", "viewpoint"):
        z = pose(x, y)
        if z is not None:
            cylindre(x, y, z, 0.05, 1.5, "metal", 6)
            boite(x, y, z + 1.2, 0.7, 0.05, 0.5, "bleu")
            compte("panneaux d'information")
    elif hi in ("wayside_cross", "wayside_shrine", "memorial", "monument", "milestone") or to == "artwork":
        z = pose(x, y)
        if z is not None:
            if hi == "wayside_cross":
                boite(x, y, z, 0.2, 0.2, 2.4, "bois")
                boite(x, y, z + 1.7, 1.0, 0.2, 0.2, "bois")
            else:
                boite(x, y, z, 0.8, 0.8, 1.6, "pierre")
            compte("croix/monuments")
if V:
    maillage(col, "OSM_mobilier", V, F, [M[k] for k in CLES], I)
print("RAPPORT mobilier", n, "faces", len(F))
enregistrer()
print("RAPPORT enregistré")

if "rendus" in sys.argv:  # images de contrôle de deux bancs (rien n'est enregistré ensuite)
    sc = bpy.context.scene
    r = sc.render
    for a in dir(r):
        if a.startswith("use_stamp_"):
            setattr(r, a, False)
    r.use_stamp = r.use_stamp_note = True
    r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"
    r.image_settings.file_format = "JPEG"
    r.resolution_x, r.resolution_y = 1000, 700
    sc.cycles.samples = 20
    cam = bpy.data.cameras.new("V")
    oc = bpy.data.objects.new("V", cam)
    sc.collection.objects.link(oc)
    sc.camera, cam.clip_end, cam.lens = oc, 1e5, 30
    dg = bpy.context.evaluated_depsgraph_get()
    for nom, (bx, by) in (("BANC_1", (-209.3, 480.4)), ("BANC_2", (-60.0, 250.0))):
        bancs = [local(e["lat"], e["lon"]) for e in json.loads(OSM.read_text())["elements"] if "lat" in e and e.get("tags", {}).get("amenity") == "bench"]
        for px, py in sorted(bancs, key=lambda p: (p[0] - bx) ** 2 + (p[1] - by) ** 2):
            z = pose(px, py)
            if z is None:
                continue
            but = Vector((px, py, z + 0.5))
            libres = []
            for k in range(12):
                a = 2 * math.pi * k / 12
                d = Vector((math.cos(a) * 4.2, math.sin(a) * 4.2, 1.3))
                if not sc.ray_cast(dg, but, d.normalized(), distance=d.length + 0.5)[0]:
                    libres.append(d)
            if len(libres) >= 6:
                oc.location = but + libres[0]
                oc.rotation_euler = (-libres[0]).to_track_quat("-Z", "Y").to_euler()
                r.filepath = str(ICI.parent / "07_SUIVI" / "rendus_2026-12-24" / f"{nom}.jpg")
                bpy.ops.render.render(write_still=True)
                print("RAPPORT image", nom, round(px, 1), round(py, 1))
                break
