"""Remplace les losanges verts « OSM_arbres_isoles_* » et « OSM_vergers_feuillus » (hors centre, posés par osm_commune.py)
par des instances du modèle Arbre_feuillu : même place, même hauteur. Anciens objets masqués, pas supprimés. Les forêts
restent fusionnées (trop nombreuses pour un gain visible). Espèce inconnue : modèle générique.
Relançable (objets « arbre_osm » refaits), enregistre. À relancer après osm_commune.py. © OpenStreetMap contributors."""
import math, random, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer

col = bpy.data.collections["19_NATURE_MOBILIER"]
bpy.data.batch_remove([o for o in col.objects if o.name.startswith("arbre_osm")])
modele = bpy.data.meshes["Arbre_feuillu"]
H = max(v.co.z for v in modele.vertices)
rng = random.Random(1869)
for nom, bas in (("OSM_arbres_isoles_feuillus", 0.2), ("OSM_vergers_feuillus", 0.2), ("OSM_arbres_isoles_conifères", None)):
    src = bpy.data.objects.get(nom)
    if src is None:
        print("RAPPORT", nom, "absent"); continue
    me = src.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ np.array(src.matrix_world.to_3x3()).T + np.array(src.matrix_world.translation)
    # osm_commune.arbres : 6 sommets par arbre, le premier en haut ; feuillu : le deuxième à 0,2 h du sol ; conifère : base à 0,3 m
    if len(co) % 6:
        print("RAPPORT", nom, "nombre de sommets inattendu", len(co), ": laissé tel quel"); continue
    g = co.reshape(-1, 6, 3)
    ecart = float(np.abs(g[:, 0, :2] - (g[:, 1, :2] if bas else g[:, 1:, :2].mean(axis=1))).max())
    if ecart > 0.2:
        print("RAPPORT", nom, "ordre des sommets inattendu, écart", round(ecart, 2), ": laissé tel quel"); continue
    n = 0
    for a in g:
        h = float(a[0, 2] - a[1, 2]) / 0.8 if bas else float(a[0, 2] - a[1, 2]) + 0.3
        if h < 0.5: continue
        e = h / H
        o = bpy.data.objects.new("arbre_osm", modele)
        o.matrix_world = Matrix.LocRotScale(Vector((float(a[0, 0]), float(a[0, 1]), float(a[0, 2]) - h)),
                                            Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z"),
                                            (e * rng.uniform(0.9, 1.2), e * rng.uniform(0.9, 1.2), e))
        col.objects.link(o); n += 1
    src.hide_render = src.hide_viewport = True
    print("RAPPORT", nom, len(g), "arbres remplacés", n)
enregistrer()
print("RAPPORT enregistré")
