"""Abords de Cour de Gare : la vue aérienne date du chantier, on pose un sol de ruelles piétonnes clair et le mobilier du kit
(arbres sur grille, bacs, bancs, lampadaires, corbeilles) en instances. Contour relevé sur SWISSIMAGE (© swisstopo) ; disposition
ESTIMÉE. Nouvelle collection seulement. Usage : -- enregistrer ; ou « abords » dans le contrôle."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "74_ABORDS_COUR_DE_GARE"


def px(x, y):  # pixels de la découpe (x -110..180, y -440..-290) affichée en 1740 x 900
    return Vector((-110 + x / 6.0, -290 - y / 6.0))


CONTOUR = [px(*q) for q in ((20, 545), (480, 400), (600, 255), (1030, 140), (1110, 115), (1300, 100), (1460, 75), (1600, 400),
                            (1190, 520), (1180, 600), (600, 730), (320, 790), (215, 590), (30, 640))]
# allées (départ, arrivée) entre les barres
ALLEES = [(px(520, 425), px(990, 315)), (px(590, 585), px(1140, 450)), (px(1085, 250), px(1200, 500)), (px(110, 590), px(470, 500))]


def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
            d = not d
    return d


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    kit = {n: bpy.data.objects[n].data for n in ("SM_Jardin_arbre_grille", "SM_Jardin_bac_plante", "SM_Rue_banc_fonte_bois",
                                                 "SM_Rue_lampadaire_cone", "SM_Rue_corbeille")}
    sol = sol_bvh()
    o = bpy.data.objects["IMMEUBLES_MANQUANTS"]
    volume = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)

    def libre(p, marge):
        return all(volume.ray_cast(Vector((q.x, q.y, 3000)), Vector((0, 0, -1)))[0] is None
                   for q in (p, p + Vector((marge, 0)), p - Vector((marge, 0)), p + Vector((0, marge)), p - Vector((0, marge))))

    M = [couleur("CG sol mineral", (0.46, 0.43, 0.37), 0.9, 0.06), couleur("CG sol joint", (0.34, 0.32, 0.29), 0.9, 0.04)]
    V, F, I, pas = [], [], [], 2.0
    xs, ys = [p.x for p in CONTOUR], [p.y for p in CONTOUR]
    for i in range(int((max(xs) - min(xs)) / pas) + 1):
        for j in range(int((max(ys) - min(ys)) / pas) + 1):
            coins = [Vector((min(xs) + (i + di) * pas, min(ys) + (j + dj) * pas)) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
            if not dedans((coins[0] + coins[2]) / 2, CONTOUR):
                continue
            z = [sol(q.x, q.y) for q in coins]
            if any(s is None for s in z):
                continue
            n = len(V)
            V += [(q.x, q.y, s + 0.12) for q, s in zip(coins, z)]
            F.append([n, n + 1, n + 2, n + 3])
            I.append(1 if i % 5 == 0 else 0)
    maillage(col, "CG_sol_ruelles", V, F, M, I)
    compte = {}

    def pose(nom, p, angle=0.0):
        ob = bpy.data.objects.new("cg_" + nom, kit[nom])
        ob.location = (p.x, p.y, sol(p.x, p.y) + 0.12)
        ob.rotation_euler.z = angle
        col.objects.link(ob)
        compte[nom] = compte.get(nom, 0) + 1

    suite = ("SM_Jardin_arbre_grille", "SM_Rue_banc_fonte_bois", "SM_Jardin_bac_plante", "SM_Jardin_arbre_grille",
             "SM_Rue_lampadaire_cone", "SM_Rue_corbeille")
    for a, b in ALLEES:
        u = (b - a).normalized()
        angle = math.atan2(u.y, u.x)
        s, k = 2.0, 0
        while s < (b - a).length - 2:
            p = a + u * s
            if libre(p, 1.4):
                pose(suite[k % len(suite)], p, angle)
            k += 1
            s += 5.5
    print("RAPPORT abords : dalles", len(F), "mobilier", compte, flush=True)
    return len(col.objects)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
