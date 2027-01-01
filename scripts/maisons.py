"""Maisons des villages : porte avec auvent au nord, balcon sud sur une partie, cheminée sur le toit. Emprises © contributeurs
OpenStreetMap, volumes © swisstopo. Disposition et dimensions ESTIMÉES. Une collection par village.
Usage : -- enregistrer ; ou « maisons » dans le contrôle."""
import json
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
VILLAGES = ("Maragnenaz", "LaMuraz", "Turin", "Salins", "Agettes")


def poser():
    from commun import couleur, maillage, sol_bvh
    from quartier_balcons import QUARTIERS, local

    sommets, faces_v = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type != "MESH" or o.hide_render:
                continue
            base = len(sommets)
            sommets += [o.matrix_world @ v.co for v in o.data.vertices]
            faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    volume = BVHTree.FromPolygons(sommets, faces_v)
    sol = sol_bvh()
    M = [couleur("MV porte", (0.09, 0.045, 0.02), 0.7), couleur("MV auvent", (0.22, 0.07, 0.04), 0.8),
         couleur("MV balcon bois", (0.13, 0.065, 0.025), 0.8), couleur("MV cheminée", (0.36, 0.33, 0.29), 0.9),
         couleur("MV chapeau", (0.08, 0.08, 0.085), 0.6, 0.3)]
    elements = json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]
    faites = set()
    total = 0
    for q in VILLAGES:
        nom = f"{QUARTIERS[q][3]}_MAISONS_{q.upper()}"
        assert not bpy.data.collections.get(nom), nom + " existe déjà"
        lat, lon, rayon, num = QUARTIERS[q]
        centre = local({"lat": lat, "lon": lon})
        hasard = random.Random(num)
        V, F, I = [], [], []

        def boite(p, u, v, largeur, profondeur, z0, z1, m):
            k = len(V)
            coins = [p - u * largeur / 2, p + u * largeur / 2, p + u * largeur / 2 + v * profondeur, p - u * largeur / 2 + v * profondeur]
            V.extend(Vector((c.x, c.y, z)) for z in (z0, z1) for c in coins)
            for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                F.append([k + i for i in f])
                I.append(m)

        maisons = 0
        for n, e in enumerate(elements):
            if n in faites or e.get("tags", {}).get("building") not in ("house", "detached", "semidetached_house", "terrace", "residential", "apartments", "chalet", "yes"):
                continue
            if len(e.get("geometry", [])) < 4:
                continue
            r = [local(g) for g in e["geometry"]][:-1]
            c = sum(r, Vector((0, 0))) / len(r)
            aire = sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2
            if (c - centre).length > rayon or not 55 <= abs(aire) <= 400:
                continue
            if aire < 0:
                r = r[::-1]
            pieds = [sol(p.x, p.y) for p in r]
            toit = volume.ray_cast(Vector((c.x, c.y, 3000)), Vector((0, 0, -1)))[0]
            if toit is None or any(z is None for z in pieds) or toit.z - max(pieds) < 3.5:
                continue
            faites.add(n)
            maisons += 1
            murs = []
            for a, b in zip(r, r[1:] + r[:1]):
                d = b - a
                if d.length > 3.5:
                    u = d.normalized()
                    murs.append((d.length, Vector((u.y, -u.x)), u, (a + b) / 2, a, b))
            if not murs:
                continue
            nord = max(murs, key=lambda m: m[1].y * 10 + m[0] * 0.1)
            z = sol(nord[3].x + nord[1].x * 0.3, nord[3].y + nord[1].y * 0.3)
            if z is not None:
                boite(nord[3], nord[2], nord[1], 1.1, 0.12, z - 0.1, z + 2.2, 0)
                boite(nord[3], nord[2], nord[1], 1.9, 0.9, z + 2.4, z + 2.55, 1)
            suds = [m for m in murs if m[1].y < -0.5 and m[0] > 5]
            if suds and toit.z - max(pieds) > 6 and hasard.random() < 0.4:
                _, dehors, u, milieu, a, b = max(suds, key=lambda m: m[0])
                l = min((b - a).length - 1.0, 7.0)
                zb = max(pieds) + 3.0
                boite(milieu, u, dehors, l, 1.1, zb, zb + 0.15, 2)
                boite(milieu + dehors * 1.02, u, dehors, l, 0.08, zb + 0.15, zb + 1.1, 2)
            p = c + Vector((hasard.uniform(-1.5, 1.5), hasard.uniform(-1.5, 1.5)))
            h = volume.ray_cast(Vector((p.x, p.y, 3000)), Vector((0, 0, -1)))[0]
            if h is not None:
                boite(p, Vector((1, 0)), Vector((0, 1)), 0.6, 0.6, h.z - 0.4, h.z + 0.9, 3)
                boite(p + Vector((0, -0.08)), Vector((1, 0)), Vector((0, 1)), 0.8, 0.75, h.z + 0.9, h.z + 1.0, 4)
        col = bpy.data.collections.new(nom)
        bpy.context.scene.collection.children.link(col)
        if F:
            maillage(col, "maisons_" + q, V, F, M, indices=I)
        total += maisons
        print("RAPPORT village", q, "maisons", maisons, "faces", len(F), flush=True)
    return total


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
