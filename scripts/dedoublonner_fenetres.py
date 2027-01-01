"""Retire les fenêtres superposées : deux quadrilatères qui se chevauchent sur le même mur (mur officiel découpé en plusieurs plans).
On garde le premier de chaque paire. Collections visées : 70_FENETRES_COMMUNE (posée par facades_commune.py).
Usage : -- enregistrer ; ou « dedoub » dans le contrôle."""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

ICI = Path(__file__).resolve().parent


def dedoublonner(noms=("70_FENETRES_COMMUNE", "71_COMPLEMENT")):
    """70 : tout le maillage est fait de fenêtres ; 71 : seuls les quadrilatères de matériau « NEUF vitre » sont des fenêtres."""
    lots, C, U, L, H = [], [], [], [], []
    for nom in noms:
        for o in bpy.data.collections[nom].objects:
            me = o.data
            ids = [p.index for p in me.polygons if len(p.vertices) == 4 and me.materials[p.material_index].name.endswith("vitre")]
            if not ids:
                continue
            co = np.array([v.co for v in me.vertices], np.float64)
            q = co[np.array([me.polygons[i].vertices[:] for i in ids])]
            u = q[:, 1] - q[:, 0]
            larg = np.linalg.norm(u[:, :2], axis=1)
            lots.append((o, ids, len(C)))
            C.extend(q.mean(axis=1))
            U.extend(u[:, :2] / np.maximum(larg, 1e-6)[:, None])
            L.extend(larg)
            H.extend(np.ptp(q[:, :, 2], axis=1))
    C, U = np.array(C), np.array(U)
    N = np.stack([U[:, 1], -U[:, 0]], axis=1)  # vers l'extérieur
    ote = np.zeros(len(C), bool)
    cases = {}
    for i in range(len(C)):
        k = (int(C[i, 0] // 3), int(C[i, 1] // 3), int(C[i, 2] // 3))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for d in (-1, 0, 1):
                    for j in cases.get((k[0] + a, k[1] + b, k[2] + d), ()):
                        if ote[i] or ote[j]:
                            continue
                        e = C[i] - C[j]
                        devant = float(e[:2] @ N[j])
                        if (float(N[i] @ N[j]) > 0.9 and abs(devant) < 1.0
                                and abs(float(e[:2] @ U[j])) < (L[i] + L[j]) / 2 + 0.1
                                and abs(float(e[2])) < (H[i] + H[j]) / 2 + 0.1):
                            ote[j if devant > 0.02 else i] = True  # on garde la fenêtre la plus en avant
        cases.setdefault(k, []).append(i)
    for o, ids, debut in lots:
        jeter = [f for n, f in enumerate(ids) if ote[debut + n]]
        if not jeter:
            continue
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[f] for f in jeter], context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.update()
    print("RAPPORT fenêtres superposées retirées", int(ote.sum()), "sur", len(C), flush=True)
    return int(ote.sum())


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert dedoublonner()
    enregistrer()
    print("RESULTAT=OK", flush=True)
