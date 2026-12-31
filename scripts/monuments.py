"""Étape 4 (suite) : Tourbillon, Majorie, Tour des Sorciers, les deux églises, drapeau de Valère."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, maillage  # noqa: E402

col = collection("17_MONUMENTS")
pierre = couleur("Monument pierre claire", (0.33, 0.27, 0.19), variation=0.3, echelle=0.5)
enduit = couleur("Monument enduit", (0.55, 0.46, 0.32), variation=0.1)
molasse = couleur("Monument tuf eglise", (0.30, 0.24, 0.17), variation=0.25, echelle=0.4)
ardoise = couleur("Monument ardoise", (0.05, 0.045, 0.045), variation=0.2)
tuile = couleur("Monument tuile", (0.20, 0.075, 0.045), variation=0.25)
rouge = couleur("Drapeau rouge", (0.55, 0.005, 0.005), variation=0.0)
blanc = couleur("Drapeau blanc", (0.8, 0.8, 0.8), variation=0.0)

# Centre (local), rayon, altitude minimale, mur, toit. Positions : 02_CARTES/reperes.csv
# pour Majorie et Sorciers ; églises repérées sur la vue de dessus (approximatif).
SITES = {
    "majorie": ((32, 327), 45, 0, enduit, ardoise),
    "tour_des_sorciers": ((-251, 388), 14, 0, pierre, tuile),
    "cathedrale": ((-122, 296), 42, 0, molasse, ardoise),
    "saint_theodule": ((-150, 232), 36, 0, molasse, ardoise),
}
compte = {k: 0 for k in SITES}
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    if o.hide_render:
        continue
    me, emplacements = o.data, {}
    for p in me.polygons:
        for nom, ((x, y), r, z0, mur, toit) in SITES.items():
            if math.dist((p.center.x, p.center.y), (x, y)) < r and p.center.z > z0:
                m = toit if 0.3 < p.normal.z else mur
                if m.name not in emplacements:
                    emplacements[m.name] = len(me.materials)
                    me.materials.append(m)
                p.material_index = emplacements[m.name]
                compte[nom] += 1
                break

# Anciens modèles en doublon avec les volumes officiels : masqués, pas supprimés.
for nom in ("07_TOURBILLON_DETAILS", "08_MAJORIE_DETAILS"):
    for o in bpy.data.collections[nom].objects:
        o.hide_render = True
        o.hide_set(True)
# Sur une ruine, ni toit d'ardoise ni fenêtres peintes à plat : tout en pierre.
ruine = bpy.data.materials.get("Tourbillon pierre")
if ruine:
    for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
        for slot in o.material_slots:
            if slot.material and slot.material.name == "Tourbillon toit ardoise":
                slot.material = ruine

# Mât et drapeau à Valère (visible sur la photo de référence).
toits = [v for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects
         for v in (o.data.vertices) if math.dist((v.co.x, v.co.y), (245, 262)) < 12]
pied = max(toits, key=lambda v: v.co.z).co.copy() if toits else Vector((245, 262, 625))
p = pied
maillage(col, "Valere_mat", [p + Vector((dx, 0, dz)) for dx, dz in ((0, 0), (0.25, 0), (0.25, 9), (0, 9))],
         [(0, 1, 2, 3)], [blanc])
rect = lambda x0, x1, z0, z1, d: [p + Vector((x0, d, z0)), p + Vector((x1, d, z0)),
                                  p + Vector((x1, d, z1)), p + Vector((x0, d, z1))]
maillage(col, "Valere_drapeau", rect(0.25, 4.25, 5, 9, 0), [(0, 1, 2, 3)], [rouge])
for d in (-0.03, 0.03):
    maillage(col, "Valere_croix", rect(1.75, 2.75, 5.6, 8.4, d) + rect(0.85, 3.65, 6.5, 7.5, d),
             [(0, 1, 2, 3), (4, 5, 6, 7)], [blanc])

enregistrer()
print("RAPPORT monuments faces", compte)
