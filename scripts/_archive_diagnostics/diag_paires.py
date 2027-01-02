"""Lecture seule : écart entre les fenêtres de 71_COMPLEMENT et la fenêtre la plus proche de 70."""
import bpy
import numpy as np
from mathutils.kdtree import KDTree


def lire(nom, mat):
    r = []
    for o in bpy.data.collections[nom].objects:
        me = o.data
        for p in me.polygons:
            if len(p.vertices) == 4 and me.materials[p.material_index].name.endswith(mat):
                q = np.array([o.matrix_world @ me.vertices[v].co for v in p.vertices])
                u = q[1] - q[0]
                u = u[:2] / np.linalg.norm(u[:2])
                r.append((q.mean(axis=0), u, np.array((u[1], -u[0]))))
    return r


a, b = lire("70_FENETRES_COMMUNE", "vitre"), lire("71_COMPLEMENT", "vitre")
t = KDTree(len(a))
for i, (c, u, n) in enumerate(a):
    t.insert(c, i)
t.balance()
res = []
for c, u, n in b:
    p, i, d = t.find(c)
    e = c - a[i][0]
    res.append((d, abs(float(e[:2] @ u)), abs(float(e[2])), float(e[:2] @ n), float(n @ a[i][2])))
r = np.array(res)
for s in (0.5, 1, 2, 3, 5):
    m = r[r[:, 0] < s]
    print("RAPPORT paires à moins de", s, "m :", len(m), "sur", len(r), "| médianes du, dz, devant, cos", np.round(np.median(np.abs(m), axis=0)[1:], 2).tolist() if len(m) else None,
          "| cos signé", round(float(np.median(m[:, 4])), 2) if len(m) else None, flush=True)
print("RESULTAT=OK", flush=True)
