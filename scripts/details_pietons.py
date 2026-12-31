"""Détails vus à hauteur d'homme : passants moins anguleux (mêmes emplacements), globes ronds à la place des
« losanges » et des blocs des candélabres, vraies chaises sous les anciens parasols. Formes FICTIVES, tailles ESTIMÉES.
Les géométries remplacées sont gardées (90_REMPLACES). Relançable ; à relancer après personnages.py,
apports_veille.py ou lampadaires_rues.py. Enregistre."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import couleur, enregistrer  # noqa: E402

remp = bpy.data.collections.get("90_REMPLACES")
if not remp:
    remp = bpy.data.collections.new("90_REMPLACES")
    bpy.context.scene.collection.children.link(remp)
    remp.hide_render = remp.hide_viewport = True


# ------------------------------------------------------------ passants
def passant(me, k):
    V, F, I, lisse = [], [], [], []

    def face(idx, mat, doux=True):
        F.append(idx), I.append(mat), lisse.append(doux)

    def tube(anneaux, mat, n=10):
        """anneaux : (x, y, z, rayon x, rayon y), de bas en haut."""
        b = len(V)
        for x, y, z, rx, ry in anneaux:
            V.extend((x + rx * math.cos(2 * math.pi * i / n), y + ry * math.sin(2 * math.pi * i / n), z) for i in range(n))
        for a in range(len(anneaux) - 1):
            for i in range(n):
                p, q = b + a * n + i, b + a * n + (i + 1) % n
                face([p, q, q + n, p + n], mat)
        face([b + i for i in range(n)][::-1], mat, False)
        face([b + (len(anneaux) - 1) * n + i for i in range(n)], mat, False)

    pas = 0.16 if k % 2 else 0.05
    for s in (-1, 1):
        y = -s * pas
        tube([(s * 0.095, y, 0.07, 0.05, 0.052), (s * 0.095, y * 0.7, 0.30, 0.066, 0.068),
              (s * 0.092, y * 0.45, 0.50, 0.058, 0.062), (s * 0.095, y * 0.15, 0.72, 0.082, 0.088),
              (s * 0.09, 0, 0.92, 0.092, 0.10)], 2)
        tube([(s * 0.095, y - 0.02, 0.0, 0.058, 0.12), (s * 0.095, y - 0.02, 0.05, 0.058, 0.12),
              (s * 0.095, y, 0.095, 0.05, 0.065)], 3)                                              # chaussure
        tube([(s * 0.285, -y * 0.5, 0.82, 0.033, 0.036), (s * 0.275, -y * 0.2, 1.10, 0.042, 0.046),
              (s * 0.235, 0, 1.38, 0.056, 0.062), (s * 0.19, 0, 1.45, 0.05, 0.06)], 1)             # bras
        tube([(s * 0.287, -y * 0.55, 0.74, 0.022, 0.032), (s * 0.285, -y * 0.5, 0.82, 0.03, 0.036)], 0, 8)  # main
    tube([(0, 0, 0.88, 0.165, 0.115), (0, 0, 1.02, 0.14, 0.10), (0, 0, 1.22, 0.17, 0.12), (0, 0, 1.36, 0.20, 0.12),
          (0, 0, 1.45, 0.17, 0.10), (0, 0, 1.50, 0.075, 0.07)], 1, 14)                             # buste
    tube([(0, 0, 1.49, 0.052, 0.052), (0, 0, 1.56, 0.05, 0.05)], 0)                                # cou

    def calotte(cz, rx, ry, rz, a0, a1, mat, n=14, m=8):
        tube([(0, 0.0, cz + rz * math.sin(a), rx * math.cos(a), ry * math.cos(a))
              for a in (a0 + (a1 - a0) * j / m for j in range(m + 1))], mat, n)

    calotte(1.645, 0.092, 0.10, 0.118, -1.35, 1.35, 0)                                             # tête
    calotte(1.66, 0.103, 0.112, 0.118, 0.05 if k % 3 else -0.45, 1.45, 4, m=6)                     # cheveux
    me.clear_geometry()
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("material_index", I)
    me.polygons.foreach_set("use_smooth", lisse)
    me.update()


CHEVEUX = [couleur("PASSANT cheveux %d" % i, c, 0.7, 0.1) for i, c in
           enumerate(((0.02, 0.012, 0.008), (0.12, 0.055, 0.02), (0.35, 0.25, 0.12), (0.3, 0.3, 0.31)))]
CHAUSSURE = couleur("PASSANT chaussure", (0.015, 0.012, 0.01), 0.6, 0.05)
nb = 0
for me in sorted((m for m in bpy.data.meshes if m.name.startswith("PASSANT_") and m.users and "ancien" not in m.name),
                 key=lambda m: m.name):
    k = int(me.name.split("_")[1].split(".")[0])
    if "PASSANT_ancien_%d" % k not in bpy.data.meshes:
        copie = me.copy()
        copie.name = "PASSANT_ancien_%d" % k
        copie.use_fake_user = True
    mats = list(me.materials)[:3]
    passant(me, k)
    for i, mat in enumerate((CHAUSSURE, CHEVEUX[k % 4])):
        if len(me.materials) > 3 + i:
            me.materials[3 + i] = mat
        else:
            me.materials.append(mat)
    assert list(me.materials)[:3] == mats
    nb += 1
print("RAPPORT passants refaits", nb, flush=True)


# ------------------------------------------------------------ îlots de faces
def ilots(bm):
    """Faces qui se touchent. Les boîtes d'apports_veille ont des sommets non soudés : on relie par la position."""
    cle = {v: (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3)) for v in bm.verts}
    autour = {}
    for f in bm.faces:
        for v in f.verts:
            autour.setdefault(cle[v], []).append(f)
    vus = set()
    for f in bm.faces:
        if f in vus:
            continue
        pile, groupe = [f], []
        vus.add(f)
        while pile:
            g = pile.pop()
            groupe.append(g)
            for v in g.verts:
                for h in autour[cle[v]]:
                    if h not in vus:
                        vus.add(h)
                        pile.append(h)
        yield groupe


def dims(o, groupe):
    pts = [o.matrix_world @ Vector(c) for c in {(round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3)) for f in groupe for v in f.verts}]
    mini = Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    maxi = Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    return maxi - mini, (maxi + mini) / 2, len(pts)


def garder(o, groupe_faces, prefixe):
    """Copie les faces retirées dans 90_REMPLACES, puis les supprime de l'objet (bmesh appelant)."""
    idx = {f.index for f in groupe_faces}
    copie = o.copy()
    copie.data = o.data.copy()
    copie.name = prefixe + o.name[:40]
    remp.objects.link(copie)
    bm = bmesh.new()
    bm.from_mesh(copie.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in idx], context="FACES")
    bm.to_mesh(copie.data)
    bm.free()


def boule(bm, centre_local, rayon, mat):
    neufs = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rayon)["verts"]
    bmesh.ops.translate(bm, verts=neufs, vec=centre_local)
    for f in {f for v in neufs for f in v.link_faces}:
        f.material_index, f.smooth = mat, True


def proche(a, b, tol=0.025):
    return abs(a - b) < tol


mes = bpy.data.meshes.get("REZ_chaise_noire")
boules = chaises = 0
# une seule passe sur les collections : « users_collection » parcourt tout à chaque appel, trop lent sur la ville
dans = {}
for c in [bpy.context.scene.collection] + list(bpy.data.collections):
    if c != remp:
        for o in c.objects:
            dans.setdefault(o, c)
utiles = {m for m in bpy.data.materials if m.name in ("Globe blanc", "Detail ouverture") or "blanc" in m.name.lower() or "noir" in m.name.lower()}
cibles = [o for o in dans if o.type == "MESH" and o.data.users == 1 and any(m in utiles for m in o.data.materials)]
print("RAPPORT objets à examiner", len(cibles), flush=True)
for o in cibles:
    mats = [m.name.lower() if m else "" for m in o.data.materials]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.index_update()
    globes, assises, dossiers = [], [], []
    for g in ilots(bm):
        if len(g) > 20:
            continue
        d, c, n = dims(o, g)
        nom = mats[g[0].material_index] if g[0].material_index < len(mats) else ""
        if "blanc" in nom and n == 24 and 0.4 < d.x < 0.5 and abs(d.z - d.x) < 0.02:
            globes.append((g, c, d.x / 2 - 0.01, g[0].material_index))  # losange (apports_veille, majorie_planta_casino)
        elif nom == "globe blanc" and n == 16 and 0.33 < d.x < 0.42 and 0.33 < d.z < 0.42:
            globes.append((g, c, d.x / 2 + 0.01, g[0].material_index))  # « bloc » des candélabres
        elif nom == "detail ouverture" and n == 8 and proche(d.z, 0.05) and 0.41 < d.x < 0.43 and 0.41 < d.y < 0.43:
            assises.append((g, c))
        elif nom == "detail ouverture" and n == 8 and proche(d.z, 0.45) and 0.08 < d.x < 0.12:
            dossiers.append((g, c))
    poses = []
    for g, c in assises:
        voisins = [q for q in dossiers if (q[1].xy - c.xy).length < 0.3]
        if not voisins or not mes:
            continue
        dg, dc = min(voisins, key=lambda q: (q[1].xy - c.xy).length)
        poses.append((g, dg, c, (dc.xy - c.xy).normalized()))
    otes = [f for g, *_ in globes for f in g] + [f for p in poses for f in p[0] + p[1]]
    if not otes:
        bm.free()
        continue
    garder(o, otes, "DETAIL_ancien_")
    inv = o.matrix_world.inverted()
    bmesh.ops.delete(bm, geom=otes, context="FACES")
    for _, c, r, mat in globes:
        boule(bm, inv @ c, r, mat)
        boules += 1
    bm.to_mesh(o.data)
    bm.free()
    for _, _, c, dehors in poses:  # dossier de la chaise : côté -y du maillage REZ
        ch = bpy.data.objects.new("DETAIL_chaise", mes)
        ch.location = (c.x, c.y, c.z - 0.45)
        ch.rotation_euler.z = math.atan2(dehors.y, dehors.x) + math.pi / 2
        dans[o].objects.link(ch)
        chaises += 1
print("RAPPORT globes ronds", boules, "chaises", chaises, "objets examinés", len(cibles))
# ------------------------------------------------------------ fuseaux verts (lieux_vieille_ville.py) → arbres et touffes
# La rangée de 7 près de la cathédrale et les 12 bacs de la Planta. Essences et formes FICTIVES, positions inchangées.
import random  # noqa: E402

from mathutils import noise  # noqa: E402


def vegetal(nom, tronc, masses):
    """tronc : (hauteur, rayon bas, rayon haut) ou None ; masses : (x, y, z, rayon, écrasement, matériau)."""
    me = bpy.data.meshes.get(nom)
    if me:
        return me
    bm = bmesh.new()
    rnd = random.Random(nom)
    if tronc:
        h, r0, r1 = tronc
        bas = bmesh.ops.create_cone(bm, cap_ends=False, segments=8, radius1=r0, radius2=r1, depth=h + 0.3)["verts"]
        bmesh.ops.translate(bm, verts=bas, vec=(0, 0, (h - 0.3) / 2))
        for f in bm.faces:
            f.material_index = 0
    for x, y, z, r, ecrase, mat in masses:
        verts = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)["verts"]
        decal = Vector((rnd.random(), rnd.random(), rnd.random())) * 10
        for v in verts:
            k = 1 + 0.55 * noise.noise(v.co * (2.6 / r) * 0.8 + decal)
            v.co = Vector((v.co.x * k + x, v.co.y * k + y, v.co.z * k * ecrase + z))
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index, f.smooth = mat, False
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for m in ("Tronc", "Feuillage clair", "Feuillage sombre"):
        me.materials.append(bpy.data.materials[m])
    return me


o = next((x for x in dans if x.type == "MESH" and x.name.startswith("LIEU_Lieu lierre")), None)
arbres = touffes = 0
if o:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.index_update()
    pieds = []
    for g in ilots(bm):
        if len(g) > 40:
            continue
        d, c, n = dims(o, g)
        if n == 32 and abs(d.z - 4.6) < 0.05:
            pieds.append((g, Vector((c.x, c.y, c.z - 2.3)), "arbre"))
        elif n == 24 and abs(d.z - 0.75) < 0.05:
            pieds.append((g, Vector((c.x, c.y, c.z - 0.375)), "touffe"))
    if pieds:
        otes = [f for p in pieds for f in p[0]]
        garder(o, otes, "FUSEAU_ancien_")
        bmesh.ops.delete(bm, geom=otes, context="FACES")
        bm.to_mesh(o.data)
        arbre_me = vegetal("ITK_arbre_ville", (2.3, 0.14, 0.08),
                           [(0, 0, 3.35, 0.95, 0.9, 1), (0.5, 0.15, 2.85, 0.65, 0.85, 2), (-0.48, -0.2, 3.0, 0.68, 0.85, 1),
                            (0.05, -0.45, 3.6, 0.6, 0.85, 1), (-0.15, 0.42, 3.75, 0.62, 0.85, 2), (0.1, 0.05, 4.15, 0.55, 0.85, 1)])
        touffe_me = vegetal("ITK_touffe", None,
                            [(0, 0, 0.25, 0.3, 0.85, 1), (0.18, 0.08, 0.16, 0.2, 0.9, 2), (-0.17, -0.1, 0.18, 0.22, 0.9, 1),
                             (-0.05, 0.17, 0.3, 0.18, 0.9, 2)])
        tirage = random.Random(12)
        for _, p, genre in pieds:
            i = bpy.data.objects.new("DETAIL_" + genre, arbre_me if genre == "arbre" else touffe_me)
            i.location = p
            i.rotation_euler.z = tirage.uniform(0, 6.28)
            k = tirage.uniform(0.9, 1.12)
            i.scale = (k, k, k)
            dans[o].objects.link(i)
            arbres += genre == "arbre"
            touffes += genre == "touffe"
    bm.free()
print("RAPPORT fuseaux remplacés : arbres", arbres, "touffes", touffes, flush=True)


# ------------------------------------------------------------ ruelles piétonnes pavées : l'asphalte y est une erreur
# (OSM : highway=pedestrian, surface=sett). Seul le matériau des faces change ; rien n'est supprimé.
import json  # noqa: E402

from largeur_rue import local  # noqa: E402

axes = []
for e in json.loads((Path(__file__).resolve().parent.parent / "03_GEODATA/Routes_fusion/osm_highway.json").read_text())["elements"]:
    t = e.get("tags", {})
    if t.get("highway") == "pedestrian" and t.get("surface") == "sett" and "geometry" in e:
        pts = [Vector(local(g["lat"], g["lon"])[:2]) for g in e["geometry"]]
        axes += list(zip(pts, pts[1:]))


def pres(p):
    for a, b in axes:
        v = b - a
        t = max(0.0, min(1.0, (p - a).dot(v) / (v.length_squared or 1.0)))
        if (p - a - v * t).length < 4.5:
            return True
    return False


pave = bpy.data.materials.get("Pavé brun-rouge Sion")
repaves = 0
for o in ([x for c in ("36_ROUTES_FUSION", "14_CHEMINS_SECTEUR") for x in bpy.data.collections[c].all_objects] if pave else []):
    if o.type != "MESH":
        continue
    asphalte = {i for i, m in enumerate(o.data.materials) if m and "ASPHALTE" in m.name.upper()}
    if not asphalte:
        continue
    faces = [q for q in o.data.polygons if q.material_index in asphalte and pres((o.matrix_world @ q.center).xy)]
    if not faces:
        continue
    if pave.name not in [m.name for m in o.data.materials if m]:
        o.data.materials.append(pave)
    k = [m.name if m else "" for m in o.data.materials].index(pave.name)
    for q in faces:
        q.material_index = k
    repaves += len(faces)
print("RAPPORT axes pavés", len(axes), "faces d'asphalte repavées", repaves)
enregistrer()
print("RAPPORT enregistré")
