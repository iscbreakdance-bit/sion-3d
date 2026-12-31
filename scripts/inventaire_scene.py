"""Inventaire en lecture seule de SION_3D.blend (rien n'est enregistré).
Écrit 07_SUIVI/inventaire/INVENTAIRE_SCENE.json et .md : collections, nombres d'objets, emprises,
et une grille de 1 km sur la commune (bâtiments, détails, routes, arbres) pour voir les zones vides."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy

RACINE = Path(bpy.data.filepath).resolve().parents[2]
SORTIE = RACINE / "07_SUIVI" / "inventaire"
SORTIE.mkdir(parents=True, exist_ok=True)

CELL = 1000.0


def bbox_monde(o):
    pts = [o.matrix_world @ __import__("mathutils").Vector(c) for c in o.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)


def parcourir(col, out, profondeur=0):
    objs = list(col.objects)
    meshes = [o for o in objs if o.type == "MESH"]
    nv = sum(len(o.data.vertices) for o in meshes)
    nf = sum(len(o.data.polygons) for o in meshes)
    emprise = None
    if objs:
        bs = []
        for o in objs[:4000]:
            try:
                bs.append(bbox_monde(o))
            except Exception:
                pass
        if bs:
            emprise = [round(min(b[0] for b in bs)), round(min(b[1] for b in bs)),
                       round(max(b[3] for b in bs)), round(max(b[4] for b in bs))]
    out.append({"nom": col.name, "profondeur": profondeur, "objets": len(objs), "meshes": len(meshes),
                "sommets": nv, "faces": nf, "emprise_xy": emprise,
                "masque_vue": bool(bpy.context.view_layer.layer_collection.children.get(col.name)
                                   and bpy.context.view_layer.layer_collection.children[col.name].exclude),
                "masque_rendu": col.hide_render})
    for e in col.children:
        parcourir(e, out, profondeur + 1)


cols = []
for c in bpy.context.scene.collection.children:
    parcourir(c, cols)

# grille : qui est présent, où (centre de l'objet)
grille = defaultdict(lambda: defaultdict(int))
bornes = [1e9, 1e9, -1e9, -1e9]
for c in bpy.data.collections:
    if c.hide_render or c.name.startswith("20_HORS"):
        continue
    for o in c.objects:
        if o.type not in {"MESH", "CURVE"}:
            continue
        p = o.matrix_world.translation
        # l'origine d'un objet peut être à (0,0,0) : on prend le centre de l'emprise
        try:
            b = bbox_monde(o)
            cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        except Exception:
            cx, cy = p.x, p.y
        k = (int(cx // CELL), int(cy // CELL))
        grille[k][c.name] += 1
        bornes = [min(bornes[0], cx), min(bornes[1], cy), max(bornes[2], cx), max(bornes[3], cy)]

cellules = [{"x_km": k[0], "y_km": k[1], "total": sum(v.values()), "par_collection": dict(v)}
            for k, v in sorted(grille.items())]

terrain = []
for o in bpy.data.objects:
    if o.type == "MESH" and ("terrain" in o.name.lower() or "sol" in o.name.lower()) and len(o.data.polygons) > 1000:
        b = bbox_monde(o)
        terrain.append({"nom": o.name, "emprise": [round(x) for x in b], "faces": len(o.data.polygons)})

res = {"collections": cols, "cellules_1km": cellules, "bornes_objets_xy": [round(x) for x in bornes],
       "terrain": terrain[:20], "nb_objets": len(bpy.data.objects), "nb_materiaux": len(bpy.data.materials)}
(SORTIE / "INVENTAIRE_SCENE.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

L = ["# Inventaire de la scène (généré, lecture seule)", "", "| Collection | Objets | Faces | Emprise X,Y (min→max) | Masquée |", "|---|---|---|---|---|"]
for c in cols:
    L.append(f"| {'  ' * c['profondeur']}{c['nom']} | {c['objets']} | {c['faces']} | {c['emprise_xy']} | "
             f"{'vue' if c['masque_vue'] else ''} {'rendu' if c['masque_rendu'] else ''} |")
L += ["", f"Objets : {res['nb_objets']} · matériaux : {res['nb_materiaux']} · bornes des objets : {res['bornes_objets_xy']}", "",
      "## Grille 1 km (x,y en km, repère scène)", "", "| x_km | y_km | objets |", "|---|---|---|"]
for c in cellules:
    L.append(f"| {c['x_km']} | {c['y_km']} | {c['total']} |")
(SORTIE / "INVENTAIRE_SCENE.md").write_text("\n".join(L))
print("RAPPORT inventaire", len(cols), "collections", len(cellules), "cellules")
