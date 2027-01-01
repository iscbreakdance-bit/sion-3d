"""Immeubles d'un quartier : balcons avec garde-corps sur les façades sud, auvent et porte d'entrée au nord, posés contre les volumes.
Emprises © contributeurs OpenStreetMap, volumes © swisstopo. Disposition, teintes et dimensions ESTIMÉES (pas de relevé façade par façade).
Nouvelle collection par quartier. Usage : -- <Quartier> enregistrer ; ou « quartier=<Quartier> » dans le contrôle."""
import json
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
# nom : (latitude, longitude, rayon m, numéro de collection)
QUARTIERS = {"Vissigen": (46.2292, 7.3725, 380, 81), "PetitChampsec": (46.2257, 7.3819, 380, 82), "GrandChampsec": (46.2343, 7.3865, 380, 83),
             "StGuerin": (46.2308, 7.3492, 380, 84), "AncienStand": (46.2275, 7.3505, 300, 85), "Potences": (46.2222, 7.3440, 450, 86),
             "Platta": (46.2383, 7.3640, 300, 87), "Gravelone": (46.2362, 7.3515, 400, 88), "Sitterie": (46.2401, 7.3592, 350, 89),
             "Chateauneuf": (46.2190, 7.3045, 500, 91),
             "Bramois": (46.2322, 7.4039, 500, 92), "Uvrier": (46.2498, 7.4164, 500, 93), "PontDeLaMorge": (46.2241, 7.3140, 400, 94),
             "Maragnenaz": (46.2218, 7.3893, 350, 95), "LaMuraz": (46.2346, 7.3336, 350, 96), "Turin": (46.2155, 7.3558, 350, 97),
             "Salins": (46.2140, 7.3620, 400, 98), "Agettes": (46.2050, 7.3770, 500, 99)}


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def nom_collection(q):
    return f"{QUARTIERS[q][3]}_BALCONS_{q.upper()}"


def immeubles(q):
    lat, lon, rayon, _ = QUARTIERS[q]
    centre = local({"lat": lat, "lon": lon})
    for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
        t = e.get("tags", {})
        if t.get("building") not in ("apartments", "residential", "yes") or len(e.get("geometry", [])) < 4:
            continue
        r = [local(g) for g in e["geometry"]][:-1]
        c = sum(r, Vector((0, 0))) / len(r)
        aire = sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2
        if (c - centre).length <= rayon and abs(aire) > 220:
            yield r if aire > 0 else r[::-1], c


def poser(q):
    from commun import couleur, maillage, sol_bvh

    nom = nom_collection(q)
    assert not bpy.data.collections.get(nom), nom + " existe déjà"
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
    col = bpy.data.collections.new(nom)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("QB dalle", (0.60, 0.58, 0.53), 0.85, 0.04), couleur("QB garde-corps blanc", (0.74, 0.72, 0.68), 0.7),
         couleur("QB garde-corps ocre", (0.38, 0.22, 0.08), 0.75), couleur("QB garde-corps gris", (0.20, 0.21, 0.22), 0.6, 0.2),
         couleur("QB garde-corps brique", (0.24, 0.07, 0.04), 0.75), couleur("QB porte", (0.03, 0.035, 0.045), 0.3)]
    V, F, I, faits, balcons = [], [], [], 0, 0
    hasard = random.Random(QUARTIERS[q][3])

    def face(pts, m):
        k = len(V)
        V.extend(pts)
        F.append(list(range(k, k + len(pts))))
        I.append(m)

    for r, c in immeubles(q):
        haut = volume.ray_cast(Vector((c.x, c.y, 3000)), Vector((0, 0, -1)))[0]
        pieds = [sol(p.x, p.y) for p in r]
        if haut is None or any(z is None for z in pieds):
            continue
        z0 = max(pieds)
        etages = int((haut.z - z0 - 1.0) / 2.9)
        if etages < 3:
            continue
        faits += 1
        teinte = hasard.randint(1, 4)
        entree = False
        for a, b in sorted(zip(r, r[1:] + r[:1]), key=lambda s: -(s[1] - s[0]).length):
            L = (b - a).length
            if L < 7:
                continue
            u = (b - a) / L
            n = Vector((u.y, -u.x))

            def mur(s, z):  # point du mur réel à l'abscisse s, ou None
                o = a + u * s + n * 3.0
                h = volume.ray_cast(Vector((o.x, o.y, z)), Vector((-n.x, -n.y, 0)), 5.0)
                return h[0] if h[0] is not None and h[3] > 1.5 else None

            def boite(s0, s1, d0, d1, za, zb, m, ref):
                def pt(s, d, z):
                    p = ref + Vector((u.x, u.y, 0)) * s + Vector((n.x, n.y, 0)) * d
                    return (p.x, p.y, z)
                face([pt(s0, d1, za), pt(s1, d1, za), pt(s1, d1, zb), pt(s0, d1, zb)], m)
                face([pt(s0, d0, za), pt(s0, d1, za), pt(s0, d1, zb), pt(s0, d0, zb)], m)
                face([pt(s1, d1, za), pt(s1, d0, za), pt(s1, d0, zb), pt(s1, d1, zb)], m)
                face([pt(s0, d1, zb), pt(s1, d1, zb), pt(s1, d0, zb), pt(s0, d0, zb)], m)
                face([pt(s0, d0, za), pt(s1, d0, za), pt(s1, d1, za), pt(s0, d1, za)], m)

            if n.y < -0.35:
                nb = int((L - 1.0) // 4.4)
                for i in range(nb):
                    s = (L - nb * 4.4) / 2 + 4.4 * i + 2.2
                    for k in range(1, etages):
                        z = z0 + k * 2.9
                        h = mur(s, z + 0.5)
                        if h is None:
                            continue
                        boite(-1.6, 1.6, -0.05, 1.3, z - 0.18, z, 0, Vector((h.x, h.y, 0)))
                        boite(-1.6, 1.6, 1.22, 1.3, z, z + 1.0, teinte, Vector((h.x, h.y, 0)))
                        balcons += 1
            elif n.y > 0.35 and not entree:
                h = mur(L / 2, z0 + 1.5)
                if h is not None:
                    entree = True
                    ref = Vector((h.x, h.y, 0))
                    boite(-0.9, 0.9, 0.0, 0.12, z0 - 0.1, z0 + 2.4, 5, ref)
                    boite(-1.5, 1.5, 0.0, 1.2, z0 + 2.65, z0 + 2.8, 0, ref)
    if F:
        maillage(col, "QB_" + q, V, F, M, I)
    print("RAPPORT quartier", q, "immeubles", faits, "balcons", balcons, "faces", len(F), flush=True)
    return balcons


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    args = sys.argv[sys.argv.index("--") + 1:]
    assert "enregistrer" in args
    from commun import enregistrer

    assert poser(args[0])
    enregistrer()
    print("RESULTAT=OK", flush=True)
