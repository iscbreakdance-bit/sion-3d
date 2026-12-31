"""Recolore les toits du centre (|x|,|y| < 1000 m) d'après la photo aérienne : couleur médiane de la photo sous chaque face de toit
(07_SUIVI/toits/couleurs_ortho.json, fait par toits_export.py + échantillonnage). Rouge-bleu >= 12 : tuile (matériau « Toit tuile N »
existant) ; sinon ardoise/gris en 6 niveaux (matériaux « Toit photo 0..5 »). Seules les faces en « Toit ardoise » ou « Toit tuile N »
sont touchées (pas les monuments, pas les toits plats). Relançable."""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402

D = Path(__file__).resolve().parents[1] / "07_SUIVI" / "toits"
F = json.loads((D / "faces_toits.json").read_text())
C = json.loads((D / "couleurs_ortho.json").read_text())
SEUILS = [55, 85, 110, 135, 160]
NIV = [0.07, 0.11, 0.15, 0.19, 0.23, 0.28]
mats = []
for i, v in enumerate(NIV):
    nom = f"Toit photo {i}"
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (v, v * 1.01, v * 1.06, 1)
    b.inputs["Roughness"].default_value = 0.85
    mats.append(m)
tuile0 = bpy.data.materials["Toit tuile 0"]
par_obj = {}
for (nom, idx, x, y, mat), c in zip(F, C):
    if c is None or not mat or mat == "Toit plat" or not (mat == "Toit ardoise" or mat.startswith("Toit tuile")):
        continue
    par_obj.setdefault(nom, []).append((idx, mat, c))
n_t = n_g = 0
for nom, faces in par_obj.items():
    o = bpy.data.objects[nom]
    slots = [s.material for s in o.material_slots]

    def slot(m):
        if m not in slots:
            o.data.materials.append(m)
            slots.append(m)
        return slots.index(m)

    for idx, mat, c in faces:
        if c[0] - c[2] >= 12:
            if mat.startswith("Toit tuile"):
                continue
            o.data.polygons[idx].material_index = slot(tuile0)
            n_t += 1
        else:
            lum = sum(c) / 3
            k = sum(lum >= s for s in SEUILS)
            o.data.polygons[idx].material_index = slot(mats[k])
            n_g += 1
    o.data.update()
print("RAPPORT toits recolorés : gris/ardoise", n_g, "tuile ajoutées", n_t, "objets", len(par_obj))
enregistrer()
print("RAPPORT enregistré")
