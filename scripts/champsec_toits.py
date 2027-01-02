"""Grand-Champsec d'après SWISSIMAGE 2023 (© swisstopo) : sapins retirés de la fouille de chantier (rangés dans ARBRES_RETIRES) ;
122_TOITS_CHAMPSEC : panneaux solaires du parking couvert et verrières du bâtiment est, posés sur les toits (positions relevées à l'œil,
à quelques mètres près ; dimensions ESTIMÉES). Usage : -- enregistrer ; ou « champsec » dans le contrôle."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent


def poser():
    from commun import couleur
    from quartier_balcons import local

    c = local({"lat": 46.2343, "lon": 7.3865})

    def monde(px, py):  # pixel de la vue aérienne de la fiche (1800 px = 600 m, nord en haut)
        return Vector((c.x + (px - 900) / 3, c.y + (900 - py) / 3))

    def dans(p, r):
        d = False
        for a, b in zip(r, r[1:] + r[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (p.y - a.y) / (b.y - a.y) * (b.x - a.x):
                d = not d
        return d

    fouille = [monde(*q) for q in ((300, 1180), (900, 1165), (1030, 1290), (720, 1540), (470, 1540), (270, 1220))]
    retires, nature = bpy.data.collections["ARBRES_RETIRES"], bpy.data.collections["19_NATURE_MOBILIER"]
    genants = [o for o in nature.objects if o.type == "MESH" and o.data.name.startswith(("Arbre_", "PH_tree", "PH_island"))
               and dans(o.matrix_world.translation, fouille)]
    assert len(genants) < 120, "trop d'arbres visés : " + str(len(genants))
    for o in genants:
        nature.objects.unlink(o)
        retires.objects.link(o)
    print("RAPPORT arbres retirés du chantier", len(genants), flush=True)

    S, F = [], []
    for o in [o for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS", "106_VOLUMES_MANQUANTS") for o in bpy.data.collections[n].all_objects]:
        if o.type == "MESH" and not o.hide_render:
            b = len(S)
            S.extend(o.matrix_world @ v.co for v in o.data.vertices)
            F.extend([b + i for i in p.vertices] for p in o.data.polygons)
    toits = BVHTree.FromPolygons(S, F)
    assert not bpy.data.collections.get("122_TOITS_CHAMPSEC")
    col = bpy.data.collections.new("122_TOITS_CHAMPSEC")
    bpy.context.scene.collection.children.link(col)
    mats = [couleur("CH panneau", (0.012, 0.02, 0.05), 0.25, 0.5), couleur("CH verriere", (0.7, 0.72, 0.74), 0.35), couleur("CH cadre", (0.3, 0.31, 0.32), 0.5)]
    V, P, I = [], [], []
    nb = [0, 0]

    def dalle(centre, u, v, lu, lv, haut, m, ecart=1.2):
        """plaque de lu x lv posée sur le toit (ignorée si un coin tombe hors du toit ou sur un autre niveau)"""
        coins = [centre + u * (a * lu / 2) + v * (b * lv / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hits = [toits.ray_cast(Vector((q.x, q.y, 3000)), Vector((0, 0, -1)))[0] for q in coins + [centre]]
        if any(h is None for h in hits) or max(h.z for h in hits) - min(h.z for h in hits) > ecart:
            return 0
        z = max(h.z for h in hits) + 0.12
        k = len(V)
        V.extend((q.x, q.y, z) for q in coins)
        V.extend((q.x, q.y, z + haut) for q in coins)
        for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            P.append([k + i for i in f])
            I.append(m)
        return 1

    # parking couvert : deux bandes de panneaux le long du bâtiment
    for depart, fin, rangs in ((monde(575, 425), monde(845, 190), 4), (monde(465, 550), monde(560, 465), 2)):
        u = (fin - depart).normalized()
        v = Vector((-u.y, u.x))
        for i in range(int((fin - depart).length / 2.2)):
            for j in range(rangs):
                nb[0] += dalle(depart + u * (i * 2.2 + 1) + v * ((j - (rangs - 1) / 2) * 2.4), u, v, 1.9, 2.0, 0.08, 0)
    # bâtiment est : verrières blanches en bandes
    for k in range(9):
        nb[1] += dalle(monde(1403, 285 + k * 27), Vector((1, 0)), Vector((0, 1)), 13.0, 6.2, 0.35, 1, 4.0)
    for k in (0, 4, 8):
        q = monde(1403, 285 + k * 27)
        h = toits.ray_cast(Vector((q.x, q.y, 3000)), Vector((0, 0, -1)))[0]
        print("RAPPORT toit est", k, None if h is None else round(h.z, 1), flush=True)
    me = bpy.data.meshes.new("toits_champsec")
    me.from_pydata(V, [], P)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", I)
    me.update()
    col.objects.link(bpy.data.objects.new(me.name, me))
    print("RAPPORT panneaux", nb[0], "verrières", nb[1], flush=True)
    return nb[0] + nb[1]


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
