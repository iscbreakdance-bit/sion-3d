"""Volumes flottants (audit n°9) : les petits groupes de 03_BATIMENTS_OFFICIELS_3D dont la base est 1,5 à 8 m au-dessus du sol
sont prolongés vers le bas jusqu'à sol - 0,3 m. Les gros groupes (> 300 faces : halles, serres, voûtes) et ceux à plus de 8 m
(ponts, auvents possibles) ne sont PAS touchés. Usage : volumes_flottants.py [appliquer]  (sans argument : mesure seulement, rien enregistré).
Relançable (un volume déjà prolongé n'est plus flottant)."""
import sys
from pathlib import Path

import bpy
import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer, ilots, sol_bvh  # noqa: E402

APPLIQUER = "appliquer" in sys.argv
sol = sol_bvh()
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]

# 1. îlots (objet, faces, sommets, boîte)
I = []
for o in col.objects:
    me = o.data
    mw = o.matrix_world
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    if not mw.is_identity:
        m = np.array(mw)
        co = co @ m[:3, :3].T + m[:3, 3]
    g = {}
    for p, i in zip(me.polygons, ilots(me)):
        g.setdefault(i, []).append(p)
    for faces in g.values():
        vs = sorted({v for p in faces for v in p.vertices})
        P = co[vs]
        I.append({"o": o, "vs": vs, "P": P, "n": len(faces), "mn": P.min(0), "mx": P.max(0)})

# 2. groupes : boîtes qui se touchent (marge 0,3 m)
par = list(range(len(I)))


def rac(i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


grille = {}
for i, b in enumerate(I):
    for gx in range(int(b["mn"][0] // 25), int(b["mx"][0] // 25) + 1):
        for gy in range(int(b["mn"][1] // 25), int(b["mx"][1] // 25) + 1):
            grille.setdefault((gx, gy), []).append(i)
for l in grille.values():
    for a, i in enumerate(l):
        for j in l[a + 1:]:
            if np.all(I[i]["mn"] <= I[j]["mx"] + 0.3) and np.all(I[j]["mn"] <= I[i]["mx"] + 0.3):
                par[rac(i)] = rac(j)
G = {}
for i in range(len(I)):
    G.setdefault(rac(i), []).append(i)

# 3. groupes flottants
traites, gros, hauts, faibles = 0, 0, 0, 0
modifs = {}  # objet -> {indice sommet: nouveau z local}
for membres in G.values():
    zmin = min(I[i]["mn"][2] for i in membres)
    nf = sum(I[i]["n"] for i in membres)
    bas = [p for i in membres for p in I[i]["P"] if p[2] < zmin + 0.3]
    sols = [sol(float(p[0]), float(p[1])) for p in bas[:40]]
    sols = [s for s in sols if s is not None]
    if not sols:
        continue
    ecart = zmin - min(sols)
    if ecart <= 1.5:
        continue
    if ecart > 8:
        hauts += 1
        continue
    if nf > 300:
        gros += 1
        continue
    traites += 1
    for i in membres:
        b = I[i]
        for v, p in zip(b["vs"], b["P"]):
            if p[2] < zmin + 0.3:
                s = sol(float(p[0]), float(p[1]))
                if s is not None and s < p[2]:
                    modifs.setdefault(b["o"], {})[v] = s - 0.3
print("RAPPORT flottants groupes", len(G), "à prolonger", traites, "gros laissés", gros, "> 8 m laissés", hauts, "faibles", faibles)
if APPLIQUER:
    n = 0
    for o, d in modifs.items():
        inv = o.matrix_world.inverted()
        for v, z in d.items():
            c = o.data.vertices[v].co
            w = o.matrix_world @ c
            w.z = z
            o.data.vertices[v].co = inv @ w
            n += 1
        o.data.update()
    print("RAPPORT sommets abaissés", n)
    enregistrer()
    print("RAPPORT enregistré")
else:
    print("RAPPORT mesure seulement (rien enregistré)")
