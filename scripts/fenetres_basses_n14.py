"""Grand-Pont 14 : les fenêtres génériques les plus basses passent derrière les stores et les arcs (rue en pente).
Retire les îlots de fenêtres, volets et menuiseries dont la fenêtre commence à moins de HAUT m au-dessus de la rue ;
les anciens maillages sont gardés sous <nom>_ancien_n14. Liste aussi les objets derrière les traits blancs.
  creneau.sh fenetres_basses_n14.py essai <dossier> | enregistrer"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import credit, enregistrer, sol_bvh, sol_chaussee

HAUT = 3.4
src = (ICI / "rez_grand_pont.py").read_text()
exec(src[src.index("def arete"):src.index("def placer")])
from largeur_rue import local
E = next(e for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"] if e.get("id") == 232620887)
(ox, oy), (ux, uy), (nx, ny), long_ = arete([local(g["lat"], g["lon"]) for g in E["geometry"]][:-1], (-25.5, 292.3))
O, U, N = Vector((ox, oy, 0)), Vector((ux, uy, 0)), Vector((nx, ny, 0))
sol = sol_chaussee(sol_bvh())


def rue(s):
    q = O + U * min(max(s, 0), long_) + N * 0.8
    return sol(q.x, q.y)


def ilots(o):
    """[(faces, s min, s max, z min, z max)] des îlots du maillage posés contre la façade."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    M, vu, r = o.matrix_world, set(), []
    for f in bm.faces:
        if f.index in vu:
            continue
        pile, lot = [f], []
        vu.add(f.index)
        while pile:
            g = pile.pop()
            lot.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h.index not in vu:
                        vu.add(h.index)
                        pile.append(h)
        P = [M @ v.co for g in lot for v in g.verts]
        s = [(p - O).dot(U) for p in P]
        a = [(p - O).dot(N) for p in P]
        if min(s) > -0.5 and max(s) < long_ + 0.5 and min(a) > -1.2 and max(a) < 1.0:
            r.append(([g.index for g in lot], min(s), max(s), min(p.z for p in P), max(p.z for p in P)))
    bm.free()
    return r


objets = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("_ancien_n14")
          and (o.name.startswith(("Facades_fenetres", "MENUIS_", "Volets_Grand_Pont")))]
listes = {o.name: ilots(o) for o in objets}
# la vitre (ou tout îlot de taille « fenêtre ») décide des baies à retirer
boites = []
for nom, L in listes.items():
    if not nom.startswith("Facades_fenetres"):
        continue
    for _, s0, s1, z0, z1 in L:
        sol_ici = rue((s0 + s1) / 2)
        if sol_ici is not None and 0.5 < s1 - s0 < 2.5 and 0.5 < z1 - z0 < 3.2 and z0 < sol_ici + HAUT:
            boites.append((s0 - 0.75, s1 + 0.75, z0 - 0.2, z1 + 0.3))
total = Counter()
for o in objets:
    retirer = set()
    for faces, s0, s1, z0, z1 in listes[o.name]:
        cs, cz = (s0 + s1) / 2, (z0 + z1) / 2
        if any(a <= cs <= b and c <= cz <= d for a, b, c, d in boites):
            retirer.update(faces)
    if not retirer:
        continue
    ancien = o.data.copy()
    ancien.name = o.name + "_ancien_n14"
    ancien.use_fake_user = True
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in retirer], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    total[o.name] = len(retirer)
print("RAPPORT baies basses", len(boites), "faces retirées", dict(total), flush=True)

args = sys.argv[sys.argv.index("--") + 1:]
if args[0] == "enregistrer":
    enregistrer()
    print("RAPPORT enregistré", flush=True)
else:
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    credit(sc)
    sc.view_settings.exposure += 1.0
    cam = bpy.data.cameras.new("V")
    cam.lens = 22
    oc = bpy.data.objects.new("V", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    z = rue(long_ / 2)
    oc.location = (-33, 293, z + 1.7)
    oc.rotation_euler = (Vector((-25.5, 292.3, z + 6)) - oc.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 10
    sc.render.resolution_x, sc.render.resolution_y = 1120, 750
    bpy.context.view_layer.update()
    # traits blancs : quel objet voit-on à ces pixels de l'ancienne vue ?
    coins = [oc.matrix_world @ c for c in cam.view_frame(scene=sc)]  # haut droite, bas droite, bas gauche, haut gauche
    for px, py in ((529, 450), (537, 120), (105, 420), (830, 500), (1045, 480)):
        fx, fy = px / 1120, py / 750
        haut = coins[3].lerp(coins[0], fx)
        bas = coins[2].lerp(coins[1], fx)
        d = (haut.lerp(bas, fy) - oc.location).normalized()
        hit, loc, _, i, o, _ = sc.ray_cast(dg, oc.location, d)
        mat = o.material_slots[o.data.polygons[i].material_index].material.name if hit and o.material_slots else ""
        print("RAPPORT pixel", (px, py), o.name if hit else None, mat, [round(v, 2) for v in loc] if hit else "", flush=True)
    sc.render.image_settings.file_format = "JPEG"
    sc.render.filepath = f"{args[1]}/n14.jpg"
    bpy.ops.render.render(write_still=True)
