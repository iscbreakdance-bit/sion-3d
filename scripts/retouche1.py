"""Retouche 1 : arbres hors des châteaux, fausses flaques, maisons hors terrain, ciel dégradé."""
from pathlib import Path
import math
import sys

import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, enregistrer, ilots, sol_bvh  # noqa: E402

hors = collection("20_HORS_TERRAIN_MASQUE")
z_sol = sol_bvh()

# 1. Arbres à l'intérieur ou contre les châteaux et églises.
CERCLES = [((268, 272), 55), ((470, 555), 75), ((32, 327), 45), ((-122, 296), 30), ((-150, 232), 25)]
retires = [o for o in bpy.data.collections["19_NATURE_MOBILIER"].objects
           if o.name.startswith("arbre") and any(math.dist(o.location.xy, c) < r for c, r in CERCLES)]
otes = len(retires)
bpy.data.batch_remove(retires)
print("arbres ok", otes, flush=True)

# 2. Eau : ne garder que les grandes surfaces continues (le Rhône, les lacs).
eau = bpy.data.objects["Eau"]
me = eau.data
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
grille = {}
for f in bm.faces:
    c = f.calc_center_median()
    grille[(round(c.x / 10), round(c.y / 10))] = grille.get((round(c.x / 10), round(c.y / 10)), []) + [f]
vus, petites = set(), []
for depart in grille:
    if depart in vus:
        continue
    pile, groupe = [depart], []
    vus.add(depart)
    while pile:
        i, j = pile.pop()
        groupe += grille[(i, j)]
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                v = (i + di, j + dj)
                if v in grille and v not in vus:
                    vus.add(v)
                    pile.append(v)
    if len(groupe) < 250:
        petites += groupe
bmesh.ops.delete(bm, geom=petites, context="FACES")
bm.to_mesh(me)
bm.free()
print("eau ok", flush=True)

# 3. Bâtiments sans terrain dessous : déplacés (pas effacés) dans une collection masquée.
flottants = 0
for o in list(bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects):
    if o.hide_render:
        continue
    me = o.data
    groupes = {}
    for p, g in zip(me.polygons, ilots(me)):
        groupes.setdefault(g, []).append(p.index)
    dehors = []
    for faces in groupes.values():
        c = sum((me.polygons[i].center for i in faces), Vector()) / len(faces)
        if z_sol(c.x, c.y) is None:
            dehors += faces
            flottants += 1
    if not dehors:
        continue
    copie = o.copy()
    copie.data = me.copy()
    copie.name = o.name + "_hors"
    hors.objects.link(copie)
    copie.hide_render = True
    copie.hide_set(True)
    for cible, garder in ((o.data, False), (copie.data, True)):
        bm = bmesh.new()
        bm.from_mesh(cible)
        bm.faces.ensure_lookup_table()
        choix = set(dehors)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.index in choix) != garder], context="FACES")
        bm.to_mesh(cible)
        bm.free()

# 4. Ciel : horizon pâle, zénith bleu.
m = bpy.context.scene.world.node_tree
fond = next(n for n in m.nodes if n.type == "BACKGROUND")
coord = m.nodes.new("ShaderNodeTexCoord")
xyz = m.nodes.new("ShaderNodeSeparateXYZ")
rampe = m.nodes.new("ShaderNodeValToRGB")
e = rampe.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.62, 0.68, 0.74, 1)
e[1].position, e[1].color = 0.45, (0.12, 0.26, 0.55, 1)
m.links.new(coord.outputs["Generated"], xyz.inputs[0])
m.links.new(xyz.outputs["Z"], rampe.inputs["Fac"])
m.links.new(rampe.outputs["Color"], fond.inputs["Color"])

enregistrer()
print("RAPPORT arbres_otes", otes, "faces_eau_otees", len(petites), "batiments_masques", flottants)
