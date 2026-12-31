"""Étape 3 : routes, ruelles, sentiers, escaliers et ponts du secteur, collés au terrain 1 m.

Usage : Blender -b SION_V05_TERRAIN.blend --python construire_chemins_v06.py
Source locale : swissTLM3D (routes_commune_swisstlm3d.geojson). Largeurs d'après la classe,
escaliers déduits de la pente : ce sont des approximations.
"""
from pathlib import Path
import json
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "03_GEODATA" / "Details_modernes" / "routes_commune_swisstlm3d.geojson"
SORTIE = ROOT / "05_BLENDER" / "moderne" / "SION_V06_CHEMINS.blend"
RAPPORT = ROOT / "07_SUIVI" / "moderne" / "chemins_v06.json"
if SORTIE.exists():
    raise FileExistsError(f"Refus d'écraser : {SORTIE}")

LARGEUR = {2: 7.0, 6: 4.0, 8: 10.0, 9: 6.0, 10: 4.5, 11: 3.0, 12: 4.0, 15: 2.0, 16: 1.2, 20: 1.0}
VIEILLE_VILLE = (150.0, 250.0, 230.0)  # x, y, rayon (approximation)

sommets, faces = [], []
for o in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects:
    base = len(sommets)
    sommets.extend(v.co.copy() for v in o.data.vertices)
    faces.extend([base + i for i in p.vertices] for p in o.data.polygons)
sol = BVHTree.FromPolygons(sommets, faces)
del sommets, faces


def z_sol(x, y):
    p = sol.ray_cast(Vector((x, y, 20000)), Vector((0, 0, -1)))[0]
    return None if p is None else p.z


def dedans(x, y):
    return -1000 < x < 1000 and -1000 < y < 1000


def couleur(nom, rgb, rugosite=0.9):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rugosite
    return m


MATS = {
    "asphalte": couleur("Chemin asphalte", (0.07, 0.07, 0.075)),
    "paves": couleur("Chemin paves vieille ville", (0.23, 0.19, 0.15)),
    "pietons": couleur("Chemin pieton", (0.30, 0.28, 0.25)),
    "terre": couleur("Chemin terre", (0.27, 0.19, 0.11)),
    "escaliers": couleur("Escalier pierre", (0.42, 0.39, 0.33)),
    "pont": couleur("Pont beton", (0.33, 0.32, 0.30)),
}
geo = {k: ([], []) for k in MATS}
stats = {"troncons": 0, "longueur_m": 0.0, "marches": 0, "longueur_ponts_m": 0.0}


def ajouter(cle, rangees):
    """rangees : liste de listes de points de même taille -> bande de quadrilatères."""
    v, f = geo[cle]
    n, base = len(rangees[0]), len(v)
    for r in rangees:
        v.extend(r)
    for i in range(len(rangees) - 1):
        for j in range(n - 1):
            a = base + i * n + j
            f.append((a, a + 1, a + n + 1, a + n))


def densifier(pts, pas):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        for k in range(1, max(1, math.ceil(d / pas)) + 1):
            t = k / max(1, math.ceil(d / pas))
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def fermeture(z, demi):
    """Comble les creux étroits d'un profil (rivière sous un pont)."""
    haut = np.array([z[max(0, i - demi):i + demi + 1].max() for i in range(len(z))])
    return np.array([haut[max(0, i - demi):i + demi + 1].min() for i in range(len(z))])


def construire(pts, art, naturel, rang):
    w = LARGEUR.get(art, 2.0)
    escalier_possible = art in (15, 16) and not naturel
    z = np.array([z_sol(x, y) for x, y in pts])
    pont = np.zeros(len(pts), bool)
    if art in (8, 9, 10, 11) and len(pts) > 4:
        comble = fermeture(z, 45)
        # Ponts seulement dans le couloir du Rhône (x > 500) : ailleurs les creux
        # du relief donnaient de faux ponts dans la vieille ville.
        pont = (comble - z > 2.5) & (np.array([p[0] for p in pts]) > 500)
        z = np.where(pont, comble, z)
    # Direction et normale de la ligne.
    xy = np.array(pts)
    d = np.gradient(xy, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    nrm = np.column_stack((-d[:, 1], d[:, 0]))
    pente = np.abs(np.gradient(z)) / np.maximum(np.linalg.norm(np.gradient(xy, axis=0), axis=1), 1e-9)
    marche = (pente > 0.24) if escalier_possible else np.zeros(len(pts), bool)
    travers = np.linspace(-w / 2, w / 2, max(2, math.ceil(w) + 1))
    leve = 0.12 + (20 - min(art, 20)) * 0.004 + (rang % 7) * 0.002

    rangees, cle_courante = [], None
    for i, ((x, y), n) in enumerate(zip(pts, nrm)):
        if pont[i]:
            cle = "pont"
        elif marche[i]:
            cle = "escaliers"
        elif naturel:
            cle = "terre"
        elif math.dist((x, y), VIEILLE_VILLE[:2]) < VIEILLE_VILLE[2]:
            cle = "paves"
        elif art >= 12:
            cle = "pietons"
        else:
            cle = "asphalte"
        rangee = []
        for t in travers:
            px, py = x + n[0] * t, y + n[1] * t
            h = z_sol(px, py)
            if pont[i]:
                h = z[i]
            elif h is None:
                h = z[i]
            else:
                h = max(h, z[i])  # plat en travers, jamais enterré
            rangee.append(Vector((px, py, h + leve)))
        if marche[i]:
            haut = math.ceil(max(p.z for p in rangee) / 0.25) * 0.25
            for p in rangee:
                p.z = haut
        if cle_courante is None:
            cle_courante = cle
        if marche[i] and rangees and cle_courante == "escaliers" and rangee[0].z != rangees[-1][0].z:
            # contremarche verticale au milieu des deux points
            avant = rangees[-1]
            milieu = [(a.xy + b.xy) / 2 for a, b in zip(avant, rangee)]
            rangees.append([Vector((m.x, m.y, a.z)) for m, a in zip(milieu, avant)])
            rangees.append([Vector((m.x, m.y, b.z)) for m, b in zip(milieu, rangee)])
            stats["marches"] += 1
        rangees.append(rangee)
        if cle != cle_courante:
            ajouter(cle_courante, rangees)
            rangees, cle_courante = [rangee], cle
        if pont[i]:
            stats["longueur_ponts_m"] += 1
    if len(rangees) > 1:
        ajouter(cle_courante, rangees)


donnees = json.loads(SRC.read_text())
for num, f in enumerate(donnees["features"]):
    art = f["properties"].get("objektart")
    naturel = f["properties"].get("belagsart") == 200
    for ligne in f["geometry"]["coordinates"]:
        local = [(p[0] - 2594000, p[1] - 1120000) for p in ligne]
        if len(local) < 2 or not any(dedans(*p) for p in local):
            continue
        pas = 0.6 if art in (15, 16) else 1.0
        morceau = []
        for p in densifier(local, pas) + [(1e9, 1e9)]:
            if dedans(*p) and z_sol(*p) is not None:
                if not morceau or math.dist(morceau[-1], p) > 0.05:
                    morceau.append(p)
                continue
            if len(morceau) > 2:
                construire(morceau, art, naturel, num)
                stats["troncons"] += 1
                stats["longueur_m"] += sum(math.dist(a, b) for a, b in zip(morceau, morceau[1:]))
            morceau = []

# Retirer les anciens rubans à l'intérieur du secteur.
retires = 0
for o in bpy.data.collections["05_ROUTES_SWISSTLM3D"].objects:
    if o.type != "MESH":
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    mw = o.matrix_world
    vieux = [fc for fc in bm.faces if dedans(*(mw @ fc.calc_center_median()).xy)]
    retires += len(vieux)
    bmesh.ops.delete(bm, geom=vieux, context="FACES")
    bm.to_mesh(o.data)
    bm.free()

col = bpy.data.collections.new("14_CHEMINS_SECTEUR")
bpy.context.scene.collection.children.link(col)
for cle, (v, fc) in geo.items():
    if not v:
        continue
    me = bpy.data.meshes.new(f"CHEMINS_{cle}")
    me.from_pydata(v, [], fc)
    me.materials.append(MATS[cle])
    me.update()
    o = bpy.data.objects.new(f"CHEMINS_{cle}", me)
    o.visible_shadow = False  # évite les taches aux croisements
    col.objects.link(o)

stats = {k: round(v) for k, v in stats.items()}
stats["anciennes_faces_retirees"] = retires
RAPPORT.write_text(json.dumps(stats, indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(SORTIE), check_existing=False, relative_remap=False)
print("RAPPORT", json.dumps(stats))
