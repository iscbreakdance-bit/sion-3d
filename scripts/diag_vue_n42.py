"""Lecture seule, sans rendu : pourquoi la façade du 42, Grand-Pont paraît nue. Mêmes réglages de vue que controle_grand_pont.py."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import details_villages as dv
from essai_devantures_gp import _bvh

ici = lambda w: (w[:, 0] > -24) & (w[:, 0] < -14) & (w[:, 1] > 392) & (w[:, 1] < 414) & (w[:, 2] > 520.5) & (w[:, 2] < 537)  # noqa: E731
bat = _bvh([o for nom in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS") for o in bpy.data.collections[nom].objects])


def centres(o):
    n = len(o.data.polygons)
    c = np.empty(n * 3)
    o.data.polygons.foreach_get("center", c)
    M = np.array(o.matrix_world)
    return c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


suivis = []
for nom in ("18_FACADES", "54_MENUISERIES", "55_REZ_GRAND_PONT", "22_RUES_VIEILLE_VILLE", "90_REMPLACES"):
    for o in bpy.data.collections[nom].all_objects:
        if o.type != "MESH" or not o.data.polygons:
            continue
        w = centres(o)
        idx = np.nonzero(ici(w))[0]
        if not len(idx):
            continue
        suivis.append(o.name)
        par = defaultdict(list)
        for i in idx:
            q = Vector((-30.0, w[i][1], w[i][2]))
            t = bat.ray_cast(q, Vector((1, 0, 0)), 25)[0]
            if t is not None:
                m = o.data.materials[o.data.polygons[i].material_index] if o.data.materials else None
                par[m.name if m else "-"].append((w[i][0] - t.x) * 1000)
        for m, e in par.items():
            print("RAPPORT écart mm", nom, o.name, m, "| n", len(e), "| min méd max", *np.round(np.percentile(e, [0, 50, 100])).astype(int), flush=True)

dv.NOM = "53_CASINO"
dv.BATIMENTS = (*dv.BATIMENTS, "18_FACADES", "21_DETAILS_MONUMENTS", "22_RUES_VIEILLE_VILLE", "23_MAJORIE_PLANTA_CASINO", "26_LIEUX_VIEILLE_VILLE",
                "27_CORRECTIONS", "28_BALCONS_DRAPEAUX", "31_MURS_OSM", "33_MOBILIER_OSM", "35_PAVAGE", "37_LAMPADAIRES", "38_DETAILS_RUE",
                "39_BORDURES_LIGNES", "44_BATIMENTS_OSM_MANQUANTS", "46_PLANTES", "50_GRENETTE", "54_MENUISERIES", "55_REZ_GRAND_PONT")
dv.alleger({"GP": ((-22.0, 255.0), 45)})
vl = bpy.context.view_layer
for n in suivis:
    o = bpy.data.objects[n]
    print("RAPPORT état", n, "| caché au rendu", o.hide_render, "| dans la vue", n in vl.objects, "| visible", o.visible_get() if n in vl.objects else "-", flush=True)
dg = bpy.context.evaluated_depsgraph_get()
vus = Counter()
dep = Vector((-30, 392, 523.3))
for y in np.linspace(395, 412, 60):
    for z in np.linspace(521.5, 535, 50):
        ok, p, _, i, o, _ = bpy.context.scene.ray_cast(dg, dep, (Vector((-20.2, y, z)) - dep).normalized())
        if ok:
            me = o.data
            m = me.materials[me.polygons[i].material_index] if o.type == "MESH" and me.materials and i < len(me.polygons) else None
            vus[(o.name[:40], m.name if m else "-", o.hide_render)] += 1
for k, c in vus.most_common(15):
    print("RAPPORT vu par la caméra", c, *k, flush=True)
print("RAPPORT terminé, rien enregistré", flush=True)
