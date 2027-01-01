"""Lecture seule : lampadaires et panneaux à moins de 1 m l'un de l'autre."""
import bpy
import numpy as np

LAMPES = ("37_LAMPADAIRES", "78_LAMPADAIRES_RUES")


def instances(noms):
    r = []
    for n in noms:
        for o in bpy.data.collections[n].all_objects:
            if o.type == "MESH" and not o.hide_render and len(o.data.vertices) < 5000:
                t = o.matrix_world.translation
                if t.length > 1:
                    r.append((t.x, t.y, n, o.name))
    return r


def doubles(l):
    cases, res = {}, []
    for x, y, col, nom in l:
        k = (int(x // 2), int(y // 2))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for a, b, c2, n2 in cases.get((k[0] + i, k[1] + j), ()):
                    if (x - a) ** 2 + (y - b) ** 2 < 1.0:
                        res.append((col, c2, nom, n2, round(x), round(y)))
        cases.setdefault(k, []).append((x, y, col, nom))
    return res


lampes = instances(LAMPES)
d = doubles(lampes)
paires = {}
for x in d:
    paires[(x[0], x[1])] = paires.get((x[0], x[1]), 0) + 1
print("RAPPORT lampes", len(lampes), "doublons à moins de 1 m", len(d), paires, d[:5], flush=True)
vieux = bpy.data.objects.get("Lampadaires")
if vieux is not None:
    co = np.array([vieux.matrix_world @ v.co for v in vieux.data.vertices])
    cases = {}
    for x, y, _ in co:
        cases.setdefault((int(x // 2), int(y // 2)), []).append((x, y))
    n = sum(any((x - a) ** 2 + (y - b) ** 2 < 1.0 for i in (-1, 0, 1) for j in (-1, 0, 1)
                for a, b in cases.get((int(x // 2) + i, int(y // 2) + j), ())) for x, y, _, _ in lampes)
    print("RAPPORT lampes posées sur l'ancien maillage « Lampadaires »", n, "caché", vieux.hide_render, flush=True)
for c in ("100_PANNEAUX_STOP",):
    for o in bpy.data.collections[c].all_objects:
        print("RAPPORT panneaux", o.name, len(o.data.vertices), flush=True)
print("RESULTAT=OK", flush=True)
