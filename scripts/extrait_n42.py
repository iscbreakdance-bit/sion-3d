"""Lecture seule, sans rendu : copie la géométrie autour du 42, Grand-Pont (dessinée et telle que rendue) dans un .npz, pour l'étudier sans Blender.
Usage : creneau.sh extrait_n42.py <fichier.npz>"""
import sys

import bpy
import numpy as np

X0, X1, Y0, Y1, Z0, Z1 = -34.0, -10.0, 384.0, 422.0, 518.0, 540.0
sortie = sys.argv[sys.argv.index("--") + 1]
dg = bpy.context.evaluated_depsgraph_get()
donnees, noms = {}, []


def extrait(me, M):
    """Triangles (monde) dont le centre est dans la boîte, et indice de matière."""
    me.calc_loop_triangles()
    nt, nv = len(me.loop_triangles), len(me.vertices)
    if not nt:
        return None
    c, t, m = np.empty(nv * 3), np.empty(nt * 3, dtype=np.int64), np.empty(nt, dtype=np.int64)
    me.vertices.foreach_get("co", c)
    me.loop_triangles.foreach_get("vertices", t)
    me.loop_triangles.foreach_get("material_index", m)
    T = (c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[t.reshape(-1, 3)]
    a, b = T.min(1), T.max(1)
    k = (b[:, 0] > X0) & (a[:, 0] < X1) & (b[:, 1] > Y0) & (a[:, 1] < Y1) & (b[:, 2] > Z0) & (a[:, 2] < Z1)
    return (T[k], m[k]) if k.any() else None


vue = set(bpy.context.view_layer.objects.keys())
for o in bpy.data.objects:
    if o.type != "MESH" or not o.data.polygons:
        continue
    M = np.array(o.matrix_world)
    bb = np.array(o.bound_box) @ M[:3, :3].T + M[:3, 3]
    if bb[:, 0].max() < X0 - 1 or bb[:, 0].min() > X1 + 1 or bb[:, 1].max() < Y0 - 1 or bb[:, 1].min() > Y1 + 1:
        continue
    brut = extrait(o.data, M)
    rendu = None
    if o.name in vue:
        oe = o.evaluated_get(dg)
        em = oe.to_mesh()
        rendu = extrait(em, np.array(oe.matrix_world))
        oe.to_mesh_clear()
    if brut is None and rendu is None:
        continue
    i = len(noms)
    noms.append("|".join((o.name, ",".join(c.name for c in o.users_collection), "vue" if o.name in vue else "hors_vue", "cache" if o.hide_render else "rendu",
                          ";".join(f"{s.type}:{s.show_render}" for s in o.modifiers), ";".join(m.name if m else "-" for m in o.data.materials))))
    for cle, r in (("brut", brut), ("rendu", rendu)):
        if r:
            donnees[f"{cle}_{i}"], donnees[f"{cle}_m_{i}"] = r
np.savez_compressed(sortie, noms=np.array(noms), **donnees)
print("RAPPORT objets extraits", len(noms), "| RESULTAT=OK, rien enregistré", flush=True)
