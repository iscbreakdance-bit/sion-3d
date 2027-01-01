"""Champsec, hôpital et cliniques : installations techniques sur les toits plats (caissons, gaines), comme on les voit sur la photo
aérienne ; positions et tailles ESTIMÉES. Emprises © contributeurs OpenStreetMap, volumes © swisstopo. Nouvelle collection.
Usage : -- enregistrer ; ou « tohopital » dans le contrôle."""
import json
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "90_TOITS_HOPITAL"


def poser():
    from commun import couleur, maillage
    from quartier_balcons import local

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sommets, faces_v = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type != "MESH" or o.hide_render:
                continue
            base = len(sommets)
            sommets += [o.matrix_world @ v.co for v in o.data.vertices]
            faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    volume = BVHTree.FromPolygons(sommets, faces_v)
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("TH caisson", (0.42, 0.43, 0.43), 0.6, 0.3), couleur("TH gaine", (0.55, 0.56, 0.55), 0.45, 0.6)]
    V, F, I = [], [], []
    hasard = random.Random(90)

    def boite(x, y, z, lx, ly, h, m):
        k = len(V)
        V.extend(Vector((x + sx * lx / 2, y + sy * ly / 2, z + dz)) for dz in (0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            F.append([k + i for i in f])
            I.append(m)

    def toit(x, y):
        h = volume.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))[0]
        return None if h is None else h.z

    batis = 0
    for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
        t = e.get("tags", {})
        if not (t.get("building") == "hospital" or t.get("amenity") == "clinic") or len(e.get("geometry", [])) < 4:
            continue
        r = [local(g) for g in e["geometry"]]
        xs, ys = [p.x for p in r], [p.y for p in r]
        posees = 0
        x = min(xs) + 4
        while x < max(xs) - 3:
            y = min(ys) + 4
            while y < max(ys) - 3:
                coins = [toit(x + dx, y + dy) for dx, dy in ((-3, -2.4), (3, -2.4), (3, 2.4), (-3, 2.4), (0, 0))]
                sol_autour = coins[4]
                if None not in coins and max(coins) - min(coins) < 0.15 and hasard.random() < 0.45:
                    lx, ly, h = hasard.uniform(2.0, 3.6), hasard.uniform(1.4, 2.6), hasard.uniform(0.8, 1.8)
                    boite(x, y, sol_autour - 0.05, lx, ly, h, 0)
                    if hasard.random() < 0.4:
                        boite(x + lx / 2 + 1.0, y, sol_autour - 0.05, 2.2, 0.6, 0.5, 1)
                    posees += 1
                y += 7.5
            x += 8.5
        batis += posees > 0
    if F:
        maillage(col, "toits_hopital", V, F, M, indices=I)
    print("RAPPORT toits hôpital : bâtiments", batis, "faces", len(F), flush=True)
    return len(F)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
