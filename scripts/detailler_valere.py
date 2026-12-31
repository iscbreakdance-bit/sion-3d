"""Étape 4 : Valère sur les volumes officiels (pierre, toits, ouvertures, créneaux).

Modifie SION_3D.blend sur place (aucune copie). Les blocs faits main de Kimi font
doublon avec les volumes officiels : ils sont masqués.
Usage : Blender -b SION_3D.blend --python detailler_valere.py
Les fenêtres, créneaux et l'horloge sont des approximations d'après photo.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ZONE = (205, 345, 205, 345)  # x0, x1, y0, y1 : Valère (E 2594267, N 1120249)
Z_MIN = 585                  # au-dessus : château et remparts, pas la vieille ville

if "16_VALERE" in bpy.data.collections:
    raise RuntimeError("Valère est déjà détaillé dans ce fichier.")

# Réparation : un premier passage avait visé la colline de Tourbillon (E 2594469).
# Son habillage convient à des ruines : on le garde sous le bon nom, sans l'horloge.
erreur = bpy.data.collections.get("15_VALERE")
if erreur:
    cadran_faux = bpy.data.objects.get("Valere_cadran")
    if cadran_faux:
        bpy.data.objects.remove(cadran_faux, do_unlink=True)
    erreur.name = "15_TOURBILLON"
    for bloc in list(erreur.objects) + list(bpy.data.materials):
        if bloc.name.startswith("Valere"):
            bloc.name = bloc.name.replace("Valere", "Tourbillon", 1)


def couleur(nom, c1, c2, echelle, rugosite=0.92, blocs=False):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, lien = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rugosite
    geo = n.new("ShaderNodeNewGeometry")
    bruit = n.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = echelle
    bruit.inputs["Detail"].default_value = 9
    bruit.inputs["Roughness"].default_value = 0.75
    rampe = n.new("ShaderNodeValToRGB")
    rampe.color_ramp.elements[0].position, rampe.color_ramp.elements[1].position = 0.36, 0.66
    rampe.color_ramp.elements[0].color = (*c1, 1)
    rampe.color_ramp.elements[1].color = (*c2, 1)
    lien.new(geo.outputs["Position"], bruit.inputs["Vector"])
    lien.new(bruit.outputs["Fac"], rampe.inputs["Fac"])
    lien.new(rampe.outputs["Color"], b.inputs["Base Color"])
    if blocs:
        grain = n.new("ShaderNodeTexVoronoi")
        grain.inputs["Scale"].default_value = 1.6
        relief = n.new("ShaderNodeBump")
        relief.inputs["Strength"].default_value = 0.5
        relief.inputs["Distance"].default_value = 0.25
        lien.new(geo.outputs["Position"], grain.inputs["Vector"])
        lien.new(grain.outputs["Distance"], relief.inputs["Height"])
        lien.new(relief.outputs["Normal"], b.inputs["Normal"])
    return m


pierre = couleur("Valere pierre", (0.17, 0.13, 0.085), (0.40, 0.32, 0.22), 0.35, blocs=True)
toit = couleur("Valere toit ardoise", (0.035, 0.028, 0.026), (0.085, 0.065, 0.052), 0.8, 0.8)
vitre = couleur("Valere ouvertures", (0.006, 0.006, 0.008), (0.015, 0.014, 0.014), 1.0, 0.4)
cadran = couleur("Valere cadran", (0.6, 0.58, 0.5), (0.7, 0.68, 0.6), 1.0, 0.6)

col = bpy.data.collections.new("16_VALERE")
bpy.context.scene.collection.children.link(col)


def objet(nom, sommets, faces, mat):
    me = bpy.data.meshes.new(nom)
    me.from_pydata(sommets, [], faces)
    me.materials.append(mat)
    me.update()
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    return o


# 1. Matériaux sur les volumes officiels de la colline.
choisies = []  # (sommets, normale)
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if o.hide_render:
        continue
    me, idx = o.data, []
    for p in me.polygons:
        c = p.center
        if ZONE[0] < c.x < ZONE[1] and ZONE[2] < c.y < ZONE[3] and c.z > Z_MIN:
            idx.append(p.index)
    if not idx:
        continue
    base = len(me.materials)
    me.materials.append(pierre)
    me.materials.append(toit)
    for i in idx:
        p = me.polygons[i]
        pts = [me.vertices[v].co.copy() for v in p.vertices]
        haut_large = 0.3 < abs(p.normal.z) < 0.97  # pans inclinés = toiture
        p.material_index = base + (1 if haut_large else 0)
        choisies.append((pts, p.normal.copy()))
assert choisies, "Aucune face officielle trouvée à Valère"

sommets, faces = [], []
for pts, _ in choisies:
    faces.append(list(range(len(sommets), len(sommets) + len(pts))))
    sommets.extend(pts)
bvh = BVHTree.FromPolygons(sommets, faces)

# 2. Façades : regrouper les triangles verticaux par plan.
plans = {}
for pts, n in choisies:
    if abs(n.z) > 0.15:
        continue
    h = Vector((n.x, n.y, 0)).normalized()
    cle = (round(math.degrees(math.atan2(h.y, h.x)) / 4), round(h.dot(pts[0]) / 0.5))
    plans.setdefault(cle, {"n": h, "pts": []})["pts"].extend(pts)


def libre(centre, n, u, largeur, hauteur):
    """La baie tient entièrement sur le mur et rien ne la masque."""
    for du, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)):
        p = centre + u * (du * largeur * 0.8) + Vector((0, 0, dz * hauteur * 0.6))
        t = bvh.ray_cast(p + n * 0.4, -n, 0.8)[0]
        if t is None or abs((t - p).dot(n)) > 0.15:
            return False
        if bvh.ray_cast(p + n * 0.2, n, 4.0)[0] is not None:
            return False
    return True


nb_fenetres, v_vitre, f_vitre, grandes = 0, [], [], []
for plan in plans.values():
    n = plan["n"]
    u = Vector((-n.y, n.x, 0))
    us = [p.dot(u) for p in plan["pts"]]
    zs = [p.z for p in plan["pts"]]
    large, haut = max(us) - min(us), max(zs) - min(zs)
    if large < 4 or haut < 5:
        continue
    d = sum(p.dot(n) for p in plan["pts"]) / len(plan["pts"])
    grandes.append((large * haut, n, u, d, (max(us) + min(us)) / 2, min(zs), max(zs)))
    eglise = haut > 14
    lw, lh = (0.55, 1.7) if eglise else (0.4, 0.6)
    rangees = [min(zs) + haut * 0.62] if eglise else [min(zs) + z for z in (2.2, 5.4, 8.6) if z < haut - 1.2]
    pas = 5.5 if eglise else 3.2
    k = max(1, int((large - 2) / pas))
    for z in rangees:
        for i in range(k):
            s = min(us) + large * (i + 0.5) / k
            centre = n * d + u * s + Vector((0, 0, z))
            if not libre(centre, n, u, lw, lh):
                continue
            base = len(v_vitre)
            forme = [(-lw, -lh), (lw, -lh), (lw, lh * 0.55)]
            forme += [(lw * math.cos(a), lh * 0.55 + lw * math.sin(a)) for a in (math.pi / 4, math.pi / 2, 3 * math.pi / 4)]
            forme += [(-lw, lh * 0.55)]
            v_vitre.extend(centre + n * 0.06 + u * x + Vector((0, 0, y)) for x, y in forme)
            f_vitre.append(list(range(base, len(v_vitre))))
            nb_fenetres += 1
if f_vitre:
    objet("Valere_ouvertures", v_vitre, f_vitre, vitre)

# 3. Horloge sur la plus grande façade tournée vers l'ouest.
horloge = False
for _, n, u, d, s, z0, z1 in sorted((g for g in grandes if g[1].x < -0.6), key=lambda g: -g[0]):
    centre = n * d + u * s + Vector((0, 0, z0 + (z1 - z0) * 0.72))
    if libre(centre, n, u, 1.5, 1.8):
        ring = [centre + n * 0.1 + u * (1.4 * math.cos(a)) + Vector((0, 0, 1.4 * math.sin(a)))
                for a in (math.tau * i / 32 for i in range(32))]
        objet("Valere_cadran", ring, [list(range(32))], cadran)
        horloge = True
        break

# 4. Créneaux : le long des arêtes hautes des murs étroits (remparts).
aretes = {}
for pts, n in choisies:
    if n.z < 0.95:
        continue
    for a, b in zip(pts, pts[1:] + pts[:1]):
        cle = tuple(sorted((tuple(round(c, 1) for c in a), tuple(round(c, 1) for c in b))))
        aretes.setdefault(cle, []).append((a, b, pts))
poses, merlons_v, merlons_f = [], [], []
cube = [Vector((x, y, z)) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (0, 1)]
cube_f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
for liste in aretes.values():
    if len(liste) != 1:
        continue  # arête intérieure
    a, b, pts = liste[0]
    d = b - a
    long = d.xy.length
    if long < 1.5 or abs(d.z) > long * 0.5:
        continue
    u = d / long
    travers = Vector((-u.y, u.x, 0)).normalized()
    largeur = max(abs((p - a).dot(travers)) for p in pts)
    if largeur > 2.2:
        continue  # toit plat, pas un mur
    k = int(long / 2.2)
    for i in range(k):
        p = a + d * ((i + 0.5) / k)
        if any((p - q).length < 1.6 for q in poses):
            continue
        poses.append(p)
        rot = Matrix.Rotation(math.atan2(u.y, u.x), 3, "Z")
        base = len(merlons_v)
        merlons_v.extend(p + rot @ Vector((c.x * 1.1, c.y * 0.6, c.z * 0.9)) for c in cube)
        merlons_f.extend([base + j for j in f] for f in cube_f)
if merlons_f:
    objet("Valere_creneaux", merlons_v, merlons_f, pierre)

# 5. Ancien modèle en doublon : masqué, et caméra replacée sur la vraie basilique.
for o in bpy.data.collections["06_VALERE_DETAILS"].objects:
    o.hide_render = True
    o.hide_set(True)
cam = bpy.data.objects.get("CAMERA_VALERE")
if cam:
    cam.location = (110, 60, 720)
    cam.rotation_euler = (Vector((275, 275, 620)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55

for nom in ("07_TOURBILLON_DETAILS", "08_MAJORIE_DETAILS"):
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.collections[nom].objects
           if o.type == "MESH" for c in o.bound_box]
    centre = sorted(p.x for p in pts)[len(pts) // 2], sorted(p.y for p in pts)[len(pts) // 2]
    print("POSITION", nom, [round(v) for v in centre])

bpy.context.preferences.filepaths.save_version = 0  # pas de fichier .blend1
bpy.ops.wm.save_mainfile(relative_remap=False)
print("RAPPORT faces", len(choisies), "fenetres", nb_fenetres, "creneaux", len(poses), "horloge", horloge)
