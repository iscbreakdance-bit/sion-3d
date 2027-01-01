"""Carrefour Porte-Neuve / rue Ritz : profil de route lissé, terrain 1 m raccordé, chaussée continue, rubans et mobilier recalés.
Axes : 03_GEODATA/Routes_fusion/reseau_routes.geojson (SwissTLM3D + OpenStreetMap). Largeurs de ce réseau : estimées.
Usage : creneau.sh lisser_rue.py <dossier>      essai en images, rien enregistré
        creneau.sh lisser_rue.py enregistrer    enregistre"""
import json
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

from commun import collection, couleur, credit, enregistrer, maillage, sol_bvh  # noqa: E402

CX, CY, R, FONDU = -197.0, 413.0, 55.0, 10.0  # zone traitée et largeur du bord en fondu (m)
RACCORD = 3.0  # transition terrain hors chaussée (m), 2 à 4 m
FENETRE = 7  # demi-fenêtre du lissage du profil (m)
NOM = "65_CHAUSSEES"
RUBANS = ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION", "39_BORDURES_LIGNES")
POSES = ("19_NATURE_MOBILIER", "33_MOBILIER_OSM", "37_LAMPADAIRES", "38_DETAILS_RUE", "60_RUES_SCANVAN")
AXES = ("route", "rue", "ruelle")


def doux(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def poids_zone(x, y):
    return doux((R - math.hypot(x - CX, y - CY)) / FONDU)


def axes(sol):
    """Axes de la zone, un point par mètre : (points (x, y, z lissé), largeur)."""
    data = json.loads((ICI.parent / "03_GEODATA/Routes_fusion/reseau_routes.geojson").read_text())
    res = []
    for f in data["features"]:
        p, g = f["properties"], f["geometry"]
        if p["type"] not in AXES or p.get("pont") or p.get("tunnel") or g["type"] != "LineString":
            continue
        pts = [(e - 2594000.0, n - 1120000.0) for e, n in g["coordinates"]]
        fin = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            k = max(1, math.ceil(math.dist(a, b)))
            fin += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
        if not any(math.hypot(x - CX, y - CY) < R for x, y in fin):
            continue
        z = [sol(x, y) for x, y in fin]
        if any(v is None for v in z):
            continue
        lisse = []
        for i in range(len(z)):
            d = min(FENETRE, i, len(z) - 1 - i)  # fenêtre symétrique : la pente réelle et les extrémités restent
            lisse.append(sum(z[i - d:i + d + 1]) / (2 * d + 1))
        res.append(([(x, y, h) for (x, y), h in zip(fin, lisse)], float(p["largeur"])))
    return res


def aplanir(rayon=6.0, seuil=1.0):
    """Efface les bosses du sol sur le carrefour (moyenne locale, la pente reste). Les marches de plus de `seuil` m restent."""
    som = []
    for o in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects:
        mw, inv = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            if math.hypot(p.x - CX, p.y - CY) < R + rayon:
                som.append((o, v, inv, p))
    arbre = KDTree(len(som))
    for i, (*_, p) in enumerate(som):
        arbre.insert((p.x, p.y, 0), i)
    arbre.balance()
    nouveaux = []
    for o, v, inv, p in som:
        w = poids_zone(p.x, p.y)
        if not w:
            continue
        z = [som[i][3].z for _, i, _ in arbre.find_range((p.x, p.y, 0), rayon)]
        ecart = sum(z) / len(z) - p.z
        if abs(ecart) < seuil:
            nouveaux.append((v, inv, p, p.z + ecart * w))
    for v, inv, p, z in nouveaux:
        v.co = inv @ Vector((p.x, p.y, z))
    for o in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects:
        o.data.update()
    print("RAPPORT sol aplani : sommets", len(nouveaux), flush=True)


def terrain(lignes):
    """Déplace en z les sommets du terrain 1 m sur la chaussée et son raccord."""
    pts = [(q, larg) for ligne, larg in lignes for q in ligne]
    arbre = KDTree(len(pts))
    for i, (q, _) in enumerate(pts):
        arbre.insert((q[0], q[1], 0), i)
    arbre.balance()
    loin = max(larg for _, larg in lignes) / 2 + RACCORD
    n, dz = 0, []
    for o in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects:
        mw, inv = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            poids = poids_zone(p.x, p.y)
            if not poids:
                continue
            somme = total = fort = 0.0
            for _, i, d in arbre.find_range((p.x, p.y, 0), loin):
                q, larg = pts[i]
                w = doux((larg / 2 + RACCORD - d) / RACCORD)
                if w:
                    k = w / (0.3 + d * d)
                    somme, total, fort = somme + k * q[2], total + k, max(fort, w)
            if total:
                ecart = (somme / total - p.z) * fort * poids
                if abs(ecart) > 0.005:
                    p.z += ecart
                    v.co = inv @ p
                    n += 1
                    dz.append(abs(ecart))
        o.data.update()
    dz.sort()
    assert n, "aucun sommet de terrain modifié"
    print("RAPPORT terrain : sommets déplacés", n, "écart médian", round(dz[n // 2], 3), "90e", round(dz[int(n * .9)], 3), "max", round(dz[-1], 3), flush=True)


def recaler(avant, apres):
    nr = 0
    for nom in RUBANS:
        col = bpy.data.collections.get(nom)
        for o in (col.all_objects if col else []):
            if o.type != "MESH":
                continue
            assert o.data.users == 1, ("maillage de ruban partagé", o.name)
            mw, inv = o.matrix_world, o.matrix_world.inverted()
            for v in o.data.vertices:
                p = mw @ v.co
                if not poids_zone(p.x, p.y):
                    continue
                a, b = avant(p.x, p.y), apres(p.x, p.y)
                if a is None or b is None:
                    continue
                haut = p.z - a
                if nom == "14_CHEMINS_SECTEUR" and 0.1 < haut < 0.5:  # chemins à +17 cm : ramenés sous la chaussée
                    haut += (0.02 - haut) * poids_zone(p.x, p.y)
                p.z = b + haut
                v.co = inv @ p
                nr += 1
            o.data.update()
    no = 0
    for nom in POSES:
        col = bpy.data.collections.get(nom)
        for o in (col.all_objects if col else []):
            if o.parent:
                continue
            c = sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8
            if not poids_zone(c.x, c.y):
                continue
            a, b = avant(c.x, c.y), apres(c.x, c.y)
            if a is not None and b is not None and abs(b - a) > 0.005:
                o.location.z += b - a
                no += 1
    print("RAPPORT recalés : sommets de rubans", nr, "objets", no, flush=True)


def chaussee(lignes, sol):
    """Chaussée continue posée sur le terrain corrigé (routes et rues seulement)."""
    col = collection(NOM)
    V, F = [], []
    for j, (ligne, larg) in enumerate(lignes):
        prec = None
        for i, (x, y, _) in enumerate(ligne):
            if math.hypot(x - CX, y - CY) > R:
                prec = None
                continue
            a, b = ligne[max(i - 1, 0)], ligne[min(i + 1, len(ligne) - 1)]
            d = math.dist(a[:2], b[:2]) or 1.0
            nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
            base = len(V)
            for k in range(5):
                s = (k / 4 - 0.5) * larg
                px, py = x + nx * s, y + ny * s
                V.append((px, py, sol(px, py) + 0.04 + 0.0007 * (j % 8)))
            if prec is not None:
                F += [[prec + k, prec + k + 1, base + k + 1, base + k][::-1] for k in range(4)]
            prec = base
    maillage(col, "CHAUSSEE_porte_neuve", V, F, [couleur("ROUTE_FUSION_ASPHALTE", (0.13, 0.13, 0.14), 0.92, 0.10)], ombre=False)
    print("RAPPORT chaussée : faces", len(F), "axes", len(lignes), flush=True)


def appliquer():
    assert NOM not in bpy.data.collections, "chaussée déjà enregistrée"
    avant = sol_bvh()
    aplanir()
    lignes = axes(sol_bvh())
    assert lignes, "aucun axe dans la zone"
    terrain(lignes)
    apres = sol_bvh()
    recaler(avant, apres)
    chaussee(lignes, apres)
    return apres


def principal():
    args = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"]
    sol = appliquer()
    if "enregistrer" in args:
        enregistrer()
        print("RAPPORT enregistré", flush=True)
        print("RESULTAT=OK", flush=True)
        return
    import details_villages as dv

    def p(x, y, h):
        return Vector((x, y, sol(x, y) + h))

    vues = {"L_oeil": (p(-182.5, 419.5, 2.0), p(-200, 411, 2.0), 20), "L_haut": (p(-170, 350, 55), p(-197, 413, 0), 35)}
    sol = None
    dv.NOM = NOM
    dv.BATIMENTS = (*dv.BATIMENTS, *RUBANS, *POSES)
    dv.alleger({"rue": ((CX, CY), 30)})
    dv.vider()
    sc = bpy.context.scene
    credit(sc)
    cam = bpy.data.cameras.new("V_lisser")
    oc = bpy.data.objects.new("V_lisser", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 16
    sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
    sc.render.use_simplify = True
    sc.cycles.texture_limit_render = "1024"
    sc.view_settings.exposure += 0.6
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 640, 100
    sc.render.image_settings.file_format = "JPEG"
    for nom, (pos, but, cam.lens) in vues.items():
        oc.location = pos
        oc.rotation_euler = (but - pos).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(Path(args[0]) / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", sc.render.filepath, flush=True)
    print("RAPPORT contrôle terminé, rien enregistré")
    print("RESULTAT=OK", flush=True)


if __name__ == "__main__":
    principal()
