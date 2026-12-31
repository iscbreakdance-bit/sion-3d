"""Collection 51_BORNES_GRAND_PONT : bornes de pierre et chaînes devant l'Hôtel de Ville, d'après la photo f008
(01_REFERENCES/PHOTOS_FACADES/Grand_Pont, CREDITS.csv). Façade : emprise OSM 223035761, côté rue (23,8 m).
ESTIMÉ à l'œil, rien n'est relevé : recul 1,8 m, écart 2,6 m, hauteur 0,85 m, passage de 4,4 m au milieu pour le perron.
Posées sur le pavage : à relancer après pavage_osm.py. Relançable, enregistre. © OpenStreetMap contributors."""
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

A, B = (-20.4, 274.5), (-18.3, 250.7)  # façade sur rue, du nord au sud ; la rue est à l'ouest
RECUL, ECART, PASSAGE = 1.8, 2.6, 4.4


def places():
    """Deux files de bornes, de part et d'autre du perron."""
    L = math.dist(A, B); u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L); n = (u[1], -u[0])
    if n[0] > 0: n = (-n[0], -n[1])
    files = []
    for t0, t1 in ((0.6, L / 2 - PASSAGE / 2), (L / 2 + PASSAGE / 2, L - 0.6)):
        k = max(1, round((t1 - t0) / ECART))
        files.append([(A[0] + u[0] * t + n[0] * RECUL, A[1] + u[1] * t + n[1] * RECUL)
                      for t in (t0 + (t1 - t0) * i / k for i in range(k + 1))])
    return files


def tour(V, F, I, x, y, profil, mat, n=12):
    """Solide de révolution : profil = [(rayon, z)] de bas en haut."""
    b0 = len(V)
    for r, z in profil:
        V += [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    for i in range(len(profil) - 1):
        for k in range(n):
            a, b = b0 + i * n + k, b0 + i * n + (k + 1) % n
            F.append([a, b, b + n, a + n]); I.append(mat)
    F.append([b0 + (len(profil) - 1) * n + k for k in range(n)]); I.append(mat)


def chaine(V, F, I, p, q, mat, fleche=0.28, seg=10, r=0.028, n=6):
    """Chaîne pendante, simplifiée en tube."""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); cx, cy = -dy / L, dx / L
    b0 = len(V)
    for i in range(seg + 1):
        t = i / seg; z = p[2] + (q[2] - p[2]) * t - 4 * fleche * t * (1 - t)
        for k in range(n):
            a = 2 * math.pi * k / n
            V.append((p[0] + dx * t + cx * r * math.cos(a), p[1] + dy * t + cy * r * math.cos(a), z + r * math.sin(a)))
    for i in range(seg):
        for k in range(n):
            a, b = b0 + i * n + k, b0 + i * n + (k + 1) % n
            F.append([a, b, b + n, a + n]); I.append(mat)


def principal():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from commun import couleur, enregistrer, maillage, sol_bvh
    nom = "51_BORNES_GRAND_PONT"
    col = bpy.data.collections.get(nom)
    if col:
        bpy.data.batch_remove(list(col.objects))
    else:
        col = bpy.data.collections.new(nom); bpy.context.scene.collection.children.link(col)
    pav = bpy.data.objects["OSM_pavage"]; mw = pav.matrix_world
    bvh = BVHTree.FromPolygons([mw @ v.co for v in pav.data.vertices], [list(p.vertices) for p in pav.data.polygons])
    sol = sol_bvh()
    V, F, I, nb, hors = [], [], [], 0, 0
    for file in places():
        prec = None
        for x, y in file:
            h = bvh.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))[0]
            hors += h is None
            z = h.z if h is not None else sol(x, y)
            tour(V, F, I, x, y, [(0.24, z - 0.1), (0.24, z + 0.12), (0.17, z + 0.18), (0.14, z + 0.62), (0.17, z + 0.66), (0.15, z + 0.72)], 0)
            tour(V, F, I, x, y, [(0.03, z + 0.72), (0.075, z + 0.76), (0.075, z + 0.82), (0.02, z + 0.87)], 1, 8)
            haut = (x, y, z + 0.78); nb += 1
            if prec: chaine(V, F, I, prec, haut, 1)
            prec = haut
    maillage(col, "Bornes_Hotel_de_Ville", V, F, [couleur("Borne granit clair", (0.42, 0.40, 0.36), 0.85, 0.2, 9.0),
                                                 couleur("Chaine fer noir", (0.02, 0.02, 0.022), 0.45, 0.1)], I)
    print("RAPPORT bornes", nb, "faces", len(F), "hors pavage", hors)
    enregistrer(); print("RAPPORT enregistré")


if __name__ == "__main__":
    principal()
