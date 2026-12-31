"""Immeuble neuf au sud de la gare (OSM 1151997202), resté sans volume : toit mesuré sur swissSURFACE3D (© swisstopo),
emprise © OpenStreetMap contributors. Fenêtres génériques SUPPOSÉES (trame 3 m x 3,1 m).
  python bloc_gare_sud.py mesurer    (Pillow, sans Blender) -> 07_SUIVI/bloc_gare_sud.json
  Blender : bloc_gare_sud.py essai <dossier> | enregistrer   -> objet dans la collection 44 (relancer après batiments_manquants.py)"""
import json
import math
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OSM, CELLE = 1151997202, 1.0
FICHIER = R / "07_SUIVI/bloc_gare_sud.json"


def lv95(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    return (2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3,
            1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3)


def dedans(x, y, r):
    d = False
    for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            d = not d
    return d


def mesurer():
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    e = next(e for e in json.loads((R / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"] if e.get("id") == OSM)
    r = [(x - 2594000, y - 1120000) for x, y in (lv95(g["lat"], g["lon"]) for g in e["geometry"][:-1])]
    a, b = max(zip(r, r[1:] + r[:1]), key=lambda s: math.dist(*s))  # grille alignée sur la plus longue façade
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    ca, sa = math.cos(ang), math.sin(ang)
    loc = [(x * ca + y * sa, -x * sa + y * ca) for x, y in r]
    u0, v0 = min(p[0] for p in loc), min(p[1] for p in loc)
    tuiles = {}

    def alt(x, y):
        E, N = x + 2594000, y + 1120000
        t = (int(E // 1000), int(N // 1000))
        if t not in tuiles:
            tuiles[t] = np.array(Image.open(next((R / "03_GEODATA/SurfaceModel").glob(f"*{t[0]}-{t[1]}*.tif"))))
        return float(tuiles[t][int(((t[1] + 1) * 1000 - N) / 0.5), int((E - t[0] * 1000) / 0.5)])

    cellules = {}
    for i in range(int((max(p[0] for p in loc) - u0) / CELLE) + 1):
        for j in range(int((max(p[1] for p in loc) - v0) / CELLE) + 1):
            u, v = u0 + (i + 0.5) * CELLE, v0 + (j + 0.5) * CELLE
            if dedans(u, v, loc):
                cellules[f"{i},{j}"] = round(alt(u * ca - v * sa, u * sa + v * ca), 2)
    FICHIER.write_text(json.dumps({"angle": ang, "u0": u0, "v0": v0, "emprise": r, "toit": cellules}))
    print("cellules", len(cellules), "altitudes", min(cellules.values()), max(cellules.values()))


def construire(enregistre, dossier=None):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from commun import couleur, enregistrer, maillage, sol_bvh
    d = json.loads(FICHIER.read_text())
    ca, sa = math.cos(d["angle"]), math.sin(d["angle"])
    sol = sol_bvh()
    V0, F0 = [], []
    for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].all_objects:
        k, M = len(V0), o.matrix_world
        V0.extend(M @ v.co for v in o.data.vertices)
        F0.extend([k + i for i in p.vertices] for p in o.data.polygons)
    officiel = BVHTree.FromPolygons(V0, F0)

    def monde(u, v):
        return u * ca - v * sa, u * sa + v * ca

    def pt(i, j):
        return monde(d["u0"] + i * CELLE, d["v0"] + j * CELLE)

    toit = {tuple(map(int, k.split(","))): z for k, z in d["toit"].items()}
    bas = [s for s in (sol(x, y) for x, y in d["emprise"]) if s is not None]
    z0, zs = min(bas) - 0.3, sorted(bas)[len(bas) // 2]
    brut = {}
    for c, z in toit.items():  # médiane 3x3 : cheminées, panneaux et bords
        vois = sorted(toit[(c[0] + a, c[1] + b)] for a in (-1, 0, 1) for b in (-1, 0, 1) if (c[0] + a, c[1] + b) in toit)
        brut[c] = vois[len(vois) // 2]
    bandes = {}
    for c, z in brut.items():
        x, y = pt(c[0] + 0.5, c[1] + 0.5)
        if z - zs < 2.5 or officiel.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))[0] is not None:
            continue  # cour ouverte, ou déjà couvert par un volume officiel
        bandes.setdefault(round((z - zs) / 3.0), []).append((c, z))
    haut = {}
    for liste in bandes.values():
        m = sorted(z for _, z in liste)[len(liste) // 2]
        for c, _ in liste:
            haut[c] = m
    mats = [couleur("Bloc gare sud mur", (0.62, 0.60, 0.56), 0.85, 0.05),
            couleur("Bloc gare sud toit", (0.10, 0.105, 0.11), 0.7, 0.05),
            couleur("Bloc gare sud vitre", (0.03, 0.045, 0.065), 0.15, 0.3)]
    V, F, I = [], [], []

    def face(pts, mat):
        k = len(V)
        V.extend(pts)
        F.append(list(range(k, k + len(pts))))
        I.append(mat)

    murs = {}  # (direction, ligne, z bas, z haut) -> positions, pour fusionner les pans
    for (i, j), h in haut.items():
        face([(*pt(i, j), h), (*pt(i + 1, j), h), (*pt(i + 1, j + 1), h), (*pt(i, j + 1), h)], 1)
        for sens, di, dj in (("E", 1, 0), ("O", -1, 0), ("N", 0, 1), ("S", 0, -1)):
            voisin = haut.get((i + di, j + dj), z0)
            if h - voisin > 0.5:
                ligne, pos = (i, j) if di else (j, i)
                murs.setdefault((sens, ligne, round(voisin, 1), round(h, 1)), []).append(pos)
    for (sens, ligne, zb, zh), positions in murs.items():
        positions.sort()
        debut = prec = positions[0]
        for p in positions[1:] + [None]:
            if p is not None and p == prec + 1:
                prec = p
                continue
            if sens in "EO":
                col = ligne + (1 if sens == "E" else 0)
                A, B = pt(col, debut), pt(col, prec + 1)
                if sens == "O":
                    A, B = B, A
            else:
                lig = ligne + (1 if sens == "N" else 0)
                A, B = pt(prec + 1, lig), pt(debut, lig)
                if sens == "S":
                    A, B = B, A
            face([(*A, zb), (*B, zb), (*B, zh), (*A, zh)], 0)
            L = math.dist(A, B)
            u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
            n = (u[1], -u[0])
            nb, etages = int(L // 3.0), int((zh - max(zb, zs)) // 3.1)
            for k in range(nb):
                s = (L - nb * 3.0) / 2 + k * 3.0 + 0.7
                for e in range(etages):
                    za = max(zb, zs) + e * 3.1 + 0.95
                    q = [(A[0] + u[0] * t + n[0] * 0.03, A[1] + u[1] * t + n[1] * 0.03) for t in (s, s + 1.6)]
                    face([(*q[0], za), (*q[1], za), (*q[1], za + 1.6), (*q[0], za + 1.6)], 2)
            if p is not None:
                debut = prec = p
    col = bpy.data.collections["44_BATIMENTS_MANQUANTS"] if "44_BATIMENTS_MANQUANTS" in bpy.data.collections else next(
        c for c in bpy.data.collections if c.name.startswith("44_"))
    if "BLOC_gare_sud" in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects["BLOC_gare_sud"])
    maillage(col, "BLOC_gare_sud", V, F, mats, I)
    print("RAPPORT bloc", len(haut), "m² ; niveaux", sorted({round(h - zs, 1) for h in haut.values()}), "; faces", len(F), "; collection", col.name, flush=True)
    if enregistre:
        enregistrer()
        print("RAPPORT enregistré", flush=True)
        return
    sc = bpy.context.scene
    from commun import credit
    credit(sc)
    cam = bpy.data.cameras.new("B")
    cam.lens = 35
    oc = bpy.data.objects.new("B", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    c = Vector((sum(p[0] for p in d["emprise"]) / len(d["emprise"]), sum(p[1] for p in d["emprise"]) / len(d["emprise"]), zs + 10))
    oc.location = c + Vector((90, -130, 80))
    oc.rotation_euler = (c - oc.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 10
    sc.render.resolution_x, sc.render.resolution_y = 1120, 750
    sc.render.image_settings.file_format = "JPEG"
    sc.render.filepath = f"{dossier}/bloc.jpg"
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and "--" not in sys.argv:
    mesurer()
else:
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        construire(args[0] == "enregistrer", args[1] if len(args) > 1 else None)
