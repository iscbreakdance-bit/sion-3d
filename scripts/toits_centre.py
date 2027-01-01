"""Cheminées et lucarnes sur les toits en pente de la vieille ville et du centre, posées par lancer de rayons sur les volumes officiels
(© swisstopo). Positions et formes ESTIMÉES. Nouvelle collection seulement. Usage : -- enregistrer ; ou « lucarnes » dans le contrôle."""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "77_TOITS_CENTRE"
X0, X1, Y0, Y1 = -420, 330, -150, 620


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sommets, faces_v = [], []
    for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].all_objects:
        if o.type != "MESH" or o.hide_render:
            continue
        base = len(sommets)
        sommets += [o.matrix_world @ v.co for v in o.data.vertices]
        faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    volume = BVHTree.FromPolygons(sommets, faces_v)
    sol = sol_bvh()
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("TC crepi", (0.38, 0.33, 0.26), 0.9, 0.06), couleur("TC chapeau", (0.09, 0.08, 0.075), 0.8, 0.05),
         couleur("TC tuile", (0.22, 0.075, 0.04), 0.85, 0.07), couleur("TC vitre", (0.02, 0.03, 0.04), 0.12),
         couleur("TC bois", (0.11, 0.06, 0.03), 0.7, 0.05)]
    V, F, I = [], [], []
    hasard = random.Random(1950)

    def face(pts, m):
        n = len(V)
        V.extend(pts)
        F.append(list(range(n, n + len(pts))))
        I.append(m)

    def bloc(c, u, v, du, dv, z0, z1, m, dessus=None):
        q = [c + u * a + v * b for a, b in ((-du, -dv), (du, -dv), (du, dv), (-du, dv))]
        bas, haut = [(p.x, p.y, z0) for p in q], [(p.x, p.y, z1) for p in q]
        face(haut, m if dessus is None else dessus)
        for i in range(4):
            face([bas[i], bas[(i + 1) % 4], haut[(i + 1) % 4], haut[i]], m)

    def toit(x, y):
        hit, nor = volume.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))[:2]
        if hit is None:
            return None, None
        return hit, nor if nor.z > 0 else -nor

    chemis, lucarnes = [], []
    y = Y0
    while y < Y1:
        x = X0
        while x < X1:
            px, py = x + hasard.uniform(-1.2, 1.2), y + hasard.uniform(-1.2, 1.2)
            x += 3.5
            hit, nor = toit(px, py)
            if hit is None or not 0.55 < nor.z < 0.92:
                continue
            base = sol(px, py)
            if base is None or base > 545 or hit.z - base < 6:
                continue
            v = Vector((nor.x, nor.y)).normalized()  # vers le bas de la pente
            u = Vector((-v.y, v.x))
            pente = math.hypot(nor.x, nor.y) / nor.z

            def plan(a, b):  # le versant continue-t-il, même plan, à (a le long, b vers le bas) ?
                h, n = toit(px + u.x * a + v.x * b, py + u.y * a + v.y * b)
                return h is not None and n.dot(nor) > 0.97 and abs(h.z - (hit.z - pente * b)) < 0.25

            centre = Vector((px, py))
            if hasard.random() < 0.45 and plan(-0.9, 0) and plan(0.9, 0) and plan(0, 1.0) and plan(0, -2.2) \
                    and all((centre - q).length > 4.5 for q in lucarnes):
                lucarnes.append(centre)
                haut = hit.z + 1.25
                fond = 1.25 / pente + 0.15
                c = centre - v * (fond / 2)
                bloc(c, u, v, 0.65, fond / 2, hit.z - pente * 0.05 - 0.9, haut, 0)
                avant = centre + v * 0.02
                for du, h0, h1, m in ((0.48, 0.12, 1.1, 4), (0.38, 0.22, 1.0, 3)):
                    d = v * (0.02 if m == 3 else 0.01)
                    face([((avant + d - u * du).x, (avant + d - u * du).y, hit.z + h0), ((avant + d + u * du).x, (avant + d + u * du).y, hit.z + h0),
                          ((avant + d + u * du).x, (avant + d + u * du).y, hit.z + h1), ((avant + d - u * du).x, (avant + d - u * du).y, hit.z + h1)], m)
                fa, ar = centre + v * 0.25, centre - v * (fond + 0.5 / pente)
                for s in (-1, 1):  # petit toit à deux pans
                    face([((fa + u * 0.85 * s).x, (fa + u * 0.85 * s).y, haut - 0.05), (fa.x, fa.y, haut + 0.45),
                          (ar.x, ar.y, haut + 0.45), ((ar + u * 0.85 * s).x, (ar + u * 0.85 * s).y, haut - 0.05)], 2)
                face([((centre - u * 0.65).x, (centre - u * 0.65).y, haut), ((centre + u * 0.65).x, (centre + u * 0.65).y, haut),
                      (centre.x, centre.y, haut + 0.42)], 0)
            elif hasard.random() < 0.35 and plan(0, 0.5) and all((centre - q).length > 6 for q in chemis) \
                    and all((centre - q).length > 2.5 for q in lucarnes):
                chemis.append(centre)
                du, dv = hasard.uniform(0.25, 0.45), hasard.uniform(0.22, 0.32)
                sommet = hit.z + hasard.uniform(0.8, 1.5)
                bloc(centre, u, v, du, dv, hit.z - pente * dv - 0.2, sommet, 0)
                bloc(centre, u, v, du + 0.08, dv + 0.08, sommet, sommet + 0.12, 1)
        y += 3.5
    maillage(col, "TC_toits", V, F, M, I)
    print("RAPPORT toits : cheminées", len(chemis), "lucarnes", len(lucarnes), "faces", len(F), flush=True)
    return len(chemis)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
