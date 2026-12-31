"""Teintes ajustées d'après les photos de l'auteur prises depuis Valère (07_SUIVI/references/vue_depuis_valere) :
toits en ardoise presque noire, ocres moins saturés, remparts de Valère en pierre grise. Valeurs ESTIMÉES à l'œil.
Valeurs absolues (relançable) ; les anciennes sont gardées sur le matériau (« avant_teintes »).
À relancer après toits_photo_appliquer.py. Enregistre."""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402

UNIES = {f"Toit photo {i}": (v, v * 1.02, v * 1.08) for i, v in enumerate([0.028, 0.042, 0.058, 0.075, 0.095, 0.118])}
RAMPES = {  # deux tons de la moucheture
    "Valere pierre": ((0.11, 0.10, 0.082), (0.27, 0.245, 0.20)),
    "Valère — pierre claire": ((0.14, 0.128, 0.105), (0.31, 0.28, 0.225)),
    "Mur 2": ((0.53, 0.43, 0.29), (0.61, 0.50, 0.34)),
    "Mur rue jaune ocre": ((0.60, 0.47, 0.24), (0.68, 0.54, 0.29)),
    "Mur rue ocre": ((0.55, 0.42, 0.25), (0.63, 0.49, 0.30)),
    "Mur 5": ((0.63, 0.53, 0.36), (0.72, 0.61, 0.42)),
    "Toit tuile 3": ((0.030, 0.029, 0.031), (0.048, 0.046, 0.048)),
}

faits = []
for nom, c in UNIES.items():
    m = bpy.data.materials.get(nom)
    if not m:
        continue
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED") if m.node_tree else None
    if b is None or b.inputs["Base Color"].is_linked:
        print("RAPPORT non touché (couleur liée)", nom)
        continue
    s = b.inputs["Base Color"]
    if "avant_teintes" not in m:
        m["avant_teintes"] = list(s.default_value[:3])
    s.default_value = (*c, 1)
    m.diffuse_color = (*c, 1)
    faits.append(nom)
for nom, (c0, c1) in RAMPES.items():
    m = bpy.data.materials.get(nom)
    if not m:
        continue
    rampe = next((x for x in m.node_tree.nodes if x.type == "VALTORGB"), None)
    if rampe is None:
        print("RAPPORT sans rampe, non touché", nom, sorted({x.type for x in m.node_tree.nodes}))
        continue
    e = rampe.color_ramp.elements
    if "avant_teintes" not in m:
        m["avant_teintes"] = [*e[0].color[:3], *e[-1].color[:3]]
    e[0].color, e[-1].color = (*c0, 1), (*c1, 1)
    faits.append(nom)
# remparts et bâtiments du rocher de Valère (volumes officiels) : crépi « Mur N » → pierre
pierre, journal = bpy.data.materials["Valere pierre"], {}
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if o.type != "MESH":
        continue
    me, mw = o.data, o.matrix_world
    noms = [m.name if m else "" for m in me.materials]
    faces = []
    for q in me.polygons:
        if q.material_index < len(noms) and noms[q.material_index].startswith("Mur ") \
                and not noms[q.material_index].startswith("Mur rue"):
            c = mw @ q.center
            if c.z > 575 and (c.x - 281) ** 2 + (c.y - 281) ** 2 < 150 ** 2:
                faces.append((q.index, noms[q.material_index]))
    if not faces:
        continue
    if pierre.name not in noms:
        me.materials.append(pierre)
    k = list(me.materials).index(pierre)
    for i, _ in faces:
        me.polygons[i].material_index = k
    me.update()
    journal[o.name] = faces
if journal:  # pour revenir en arrière ; une relance ne l'écrase pas (plus aucune face « Mur N »)
    f = Path(__file__).resolve().parent.parent / "07_SUIVI/teintes_valere_faces.json"
    f.write_text(json.dumps(journal))
print("RAPPORT faces de Valère passées en pierre", sum(map(len, journal.values())))
enregistrer()
print("RAPPORT teintes changées", len(faits), faits)
