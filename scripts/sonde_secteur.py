"""LECTURE SEULE. Qu'y a-t-il sous ces points ? BVH limité au secteur demandé (un tir sur la scène entière
prend plus de 10 min). Usage : creneau.sh sonde_secteur.py x y [x y …]   (coordonnées de scène, z ignoré)
Affiche pour chaque point les 4 surfaces les plus hautes sous 540 m d'altitude : objet, matériau, z.
Pour sonder depuis une caméra ou tirer une grille : exec ce fichier puis appeler secteur() et dessous()."""
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MARGE, Z_HAUT, Z_TOIT = 8.0, 640.0, 540.0  # Z_TOIT : tout ce qui est plus haut est ignoré (vieille ville basse)


def secteur(x0, x1, y0, y1):
    """[(BVH, nom, matériau par face, bornes)] des maillages visibles qui touchent le rectangle."""
    cols = {}
    for c in bpy.data.collections:
        for o in c.objects:
            cols.setdefault(o.name, []).append(c)
    dg, arbres = bpy.context.evaluated_depsgraph_get(), []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render or (cols.get(o.name) and all(c.hide_render for c in cols[o.name])):
            continue
        q = [o.matrix_world @ Vector(c) for c in o.bound_box]
        bx0, bx1 = min(v.x for v in q), max(v.x for v in q)
        by0, by1 = min(v.y for v in q), max(v.y for v in q)
        if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        vs = [o.matrix_world @ v.co for v in me.vertices]
        faces, mats = [], []
        for p in me.polygons:
            px = [vs[i].x for i in p.vertices]
            py = [vs[i].y for i in p.vertices]
            if max(px) < x0 or min(px) > x1 or max(py) < y0 or min(py) > y1:
                continue
            faces.append(list(p.vertices))
            s = o.material_slots
            mats.append(s[p.material_index].material.name if s and s[p.material_index].material else "")
        if faces:
            arbres.append((BVHTree.FromPolygons(vs, faces), o.name, mats, (bx0, bx1, by0, by1)))
        ev.to_mesh_clear()
    return arbres


def dessous(arbres, x, y, n=4):
    """[(z, objet, matériau)] du plus haut au plus bas."""
    r = []
    for t, nom, mats, (x0, x1, y0, y1) in arbres:
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            continue
        loc, _, i, _ = t.ray_cast(Vector((x, y, Z_HAUT)), Vector((0, 0, -1)), 300)
        while loc is not None and loc.z > Z_TOIT:
            loc, _, i, _ = t.ray_cast(loc + Vector((0, 0, -0.001)), Vector((0, 0, -1)), 200)
        if loc is not None:
            r.append((round(loc.z, 3), nom, mats[i]))
    return sorted(r, reverse=True)[:n]


if __name__ == "__main__" and "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2:
    a = [float(v) for v in sys.argv[sys.argv.index("--") + 1:]]
    points = list(zip(a[::2], a[1::2]))
    A = secteur(min(p[0] for p in points) - MARGE, max(p[0] for p in points) + MARGE,
                min(p[1] for p in points) - MARGE, max(p[1] for p in points) + MARGE)
    for x, y in points:
        print("RAPPORT sonde", (x, y), dessous(A, x, y), flush=True)
