"""119_HAIES_CLOTURES, 120_GOLF, 121_PETITS_OUVRAGES d'après OpenStreetMap (03_GEODATA/OSM_details2_2027-01-02).
Hauteurs, formes et couleurs ESTIMÉES (sauf balise height). © contributeurs OpenStreetMap (ODbL). Usage : -- enregistrer ; ou « haies »."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOMS = ("119_HAIES_CLOTURES", "120_GOLF", "121_PETITS_OUVRAGES")


def poser():
    from commun import couleur, sol_bvh
    from quartier_balcons import local

    sol = sol_bvh()
    assert not any(bpy.data.collections.get(n) for n in NOMS)
    cols = []
    for n in NOMS:
        cols.append(bpy.data.collections.new(n))
        bpy.context.scene.collection.children.link(cols[-1])
    S, F = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type == "MESH" and not o.hide_render:
                b = len(S)
                S.extend(o.matrix_world @ v.co for v in o.data.vertices)
                F.extend([b + i for i in p.vertices] for p in o.data.polygons)
    bati = BVHTree.FromPolygons(S, F)

    def couvert(p):
        return bati.ray_cast(Vector((p.x, p.y, 20000)), Vector((0, 0, -1)))[0] is not None

    MATS = [couleur("HG haie", (0.035, 0.11, 0.025), 0.95), couleur("HG bois", (0.16, 0.1, 0.05), 0.8), couleur("HG metal", (0.25, 0.26, 0.28), 0.4, 0.6),
            couleur("HG green", (0.06, 0.3, 0.07), 0.9), couleur("HG fairway", (0.09, 0.24, 0.05), 0.95), couleur("HG sable", (0.6, 0.48, 0.28), 0.95),
            couleur("HG eau", (0.02, 0.09, 0.14), 0.1), couleur("HG rouge", (0.5, 0.02, 0.02), 0.6), couleur("HG pierre", (0.3, 0.28, 0.25), 0.85),
            couleur("HG cuve", (0.55, 0.56, 0.55), 0.35, 0.5)]
    HAIE, BOIS, METAL, GREEN, FAIRWAY, SABLE, EAU, ROUGE, PIERRE, CUVE = range(10)
    lots = {}

    def lot(i):
        return lots.setdefault(i, ([], [], []))

    def face(i, pts, m):
        V, P, I = lot(i)
        k = len(V)
        V.extend(pts)
        P.append(list(range(k, k + len(pts))))
        I.append(m)

    def boite(i, x, y, z, lx, ly, h, m, ang=0.0):
        ca, sa = math.cos(ang), math.sin(ang)
        c = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca) for dx, dy in ((-lx / 2, -ly / 2), (lx / 2, -ly / 2), (lx / 2, ly / 2), (-lx / 2, ly / 2))]
        bas = [(a, b, z) for a, b in c]
        haut = [(a, b, z + h) for a, b in c]
        face(i, bas[::-1], m)
        face(i, haut, m)
        for k in range(4):
            face(i, [bas[k], bas[(k + 1) % 4], haut[(k + 1) % 4], haut[k]], m)

    def cylindre(i, x, y, z, r, h, m, n=10):
        c = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        for k in range(n):
            (a, b), (d, e) = c[k], c[(k + 1) % n]
            face(i, [(a, b, z), (d, e, z), (d, e, z + h), (a, b, z + h)], m)
        face(i, [(a, b, z + h) for a, b in c], m)

    def nappe(i, r, dz, m, pas):
        """polygone posé sur le terrain, découpé en petits carrés"""
        x0, x1 = min(p.x for p in r), max(p.x for p in r)
        y0, y1 = min(p.y for p in r), max(p.y for p in r)

        def dans(x, y):
            d = False
            for a, b in zip(r, r[1:] + r[:1]):
                if (a.y > y) != (b.y > y) and x < a.x + (y - a.y) / (b.y - a.y) * (b.x - a.x):
                    d = not d
            return d

        hauteurs = {}

        def z(a, b):
            if (a, b) not in hauteurs:
                hauteurs[(a, b)] = sol(x0 + a * pas, y0 + b * pas)
            return hauteurs[(a, b)]

        for a in range(int((x1 - x0) / pas) + 1):
            for b in range(int((y1 - y0) / pas) + 1):
                if not dans(x0 + (a + 0.5) * pas, y0 + (b + 0.5) * pas):
                    continue
                coins = ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))
                if all(z(*c) is not None for c in coins):
                    pts = []
                    for c in coins:  # les coins hors du contour sont ramenés dessus : bord lisse au lieu d'escalier
                        q = Vector((x0 + c[0] * pas, y0 + c[1] * pas))
                        if not dans(q.x, q.y):
                            q = min((u + (v - u) * max(0, min(1, (q - u).dot(v - u) / max((v - u).length_squared, 1e-9))) for u, v in zip(r, r[1:] + r[:1])),
                                    key=lambda w: (w - q).length_squared)
                        pts.append((q.x, q.y, z(*c) + dz))
                    face(i, pts, m)

    n = dict(haies=0, clotures=0, golf=0, ouvrages=0)
    for e in json.loads((ICI.parent / "03_GEODATA/OSM_details2_2027-01-02/details.json").read_text())["elements"]:
        t = e.get("tags", {})
        if "geometry" in e:
            r = [local(g) for g in e["geometry"]]
        elif "lat" in e:
            r = [local(e)]
        else:
            continue
        c = sum(r, Vector((0, 0))) / len(r)
        bar, golf = t.get("barrier"), t.get("golf")
        if bar in ("hedge", "fence", "guard_rail"):
            try:
                h = min(3.0, float(t.get("height", "")))
            except ValueError:
                h = {"hedge": 1.3, "fence": 1.2, "guard_rail": 0.8}[bar]
            for a, b in zip(r, r[1:]):
                L = (b - a).length
                for k in range(max(1, int(L / 2.0 + 0.5))):
                    nb = max(1, int(L / 2.0 + 0.5))
                    p, q = a.lerp(b, k / nb), a.lerp(b, (k + 1) / nb)
                    m = (p + q) / 2
                    z = sol(m.x, m.y)
                    if z is None or couvert(m):
                        continue
                    ang, l = math.atan2((q - p).y, (q - p).x), (q - p).length
                    if bar == "hedge":
                        boite(0, m.x, m.y, z - 0.15, l + 0.05, 0.6, h + 0.15, HAIE, ang)
                    else:
                        mat = METAL if bar == "guard_rail" else BOIS
                        boite(0, p.x, p.y, z - 0.15, 0.09, 0.09, h + 0.15, mat, ang)
                        for hz in ((h - 0.2,) if bar == "guard_rail" else (h * 0.45, h - 0.1)):
                            boite(0, m.x, m.y, z + hz, l, 0.05, 0.2 if bar == "guard_rail" else 0.08, mat, ang)
            n["haies" if bar == "hedge" else "clotures"] += 1
        elif golf:
            ferme = len(r) > 3 and (r[0] - r[-1]).length < 0.5
            if golf in ("green", "tee", "fairway", "bunker", "water_hazard", "lateral_water_hazard") and ferme:
                dz, m, pas = {"green": (0.09, GREEN, 2.0), "tee": (0.11, GREEN, 1.5), "fairway": (0.06, FAIRWAY, 4.0),
                              "bunker": (0.1, SABLE, 1.5), "water_hazard": (0.1, EAU, 3.0), "lateral_water_hazard": (0.1, EAU, 3.0)}[golf]
                nappe(1, r[:-1], dz, m, pas)
                n["golf"] += 1
            elif golf == "pin":
                z = sol(c.x, c.y)
                if z is not None:
                    cylindre(1, c.x, c.y, z, 0.02, 2.1, CUVE, 6)
                    boite(1, c.x + 0.22, c.y, z + 1.75, 0.42, 0.02, 0.32, ROUGE)
                    n["golf"] += 1
        else:
            z = sol(c.x, c.y)
            if z is None or couvert(c):
                continue
            mm, hist = t.get("man_made"), t.get("historic")
            if mm == "storage_tank":
                ray = sum((p - c).length for p in r) / len(r) if len(r) > 3 else 2.0
                ray = max(0.8, min(ray, 25))
                cylindre(2, c.x, c.y, z - 0.2, ray, min(12.0, max(2.5, ray * 1.1)), CUVE, 20)
            elif mm in ("tower", "mast"):
                try:
                    h = float(t.get("height", ""))
                except ValueError:
                    h = 14.0
                for dx, dy in ((-0.7, -0.7), (0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)):
                    cylindre(2, c.x + dx, c.y + dy, z, 0.08, h, METAL, 6)
                for k in range(int(h // 3) + 1):
                    boite(2, c.x, c.y, z + min(h - 0.15, k * 3 + 1.5), 1.6, 1.6, 0.1, METAL)
            elif t.get("leisure") == "picnic_table":
                boite(2, c.x, c.y, z + 0.72, 1.8, 0.8, 0.07, BOIS)
                for dy in (-0.65, 0.65):
                    boite(2, c.x, c.y + dy, z + 0.42, 1.8, 0.28, 0.06, BOIS)
                for dx in (-0.7, 0.7):
                    boite(2, c.x + dx, c.y, z, 0.08, 1.4, 0.72, BOIS)
            elif t.get("leisure") == "fitness_station":
                for dx in (-0.9, 0.9):
                    cylindre(2, c.x + dx, c.y, z, 0.07, 2.2, METAL, 8)
                boite(2, c.x, c.y, z + 2.15, 1.9, 0.07, 0.07, METAL)
            elif hist in ("wayside_cross", "wayside_shrine"):
                boite(2, c.x, c.y, z, 0.16, 0.12, 2.2, BOIS)
                boite(2, c.x, c.y, z + 1.6, 0.9, 0.1, 0.14, BOIS)
            elif hist in ("memorial", "monument"):
                boite(2, c.x, c.y, z - 0.1, 1.0, 0.6, 0.35, PIERRE)
                boite(2, c.x, c.y, z + 0.25, 0.7, 0.3, 1.4, PIERRE)
            elif t.get("amenity") == "clock":
                cylindre(2, c.x, c.y, z, 0.07, 3.2, METAL, 8)
                boite(2, c.x, c.y, z + 3.0, 0.7, 0.2, 0.7, CUVE)
            else:
                continue
            n["ouvrages"] += 1
    for i, (V, P, I) in lots.items():
        me = bpy.data.meshes.new(NOMS[i][4:].lower())
        me.from_pydata(V, [], P)
        for m in MATS:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", I)
        me.update()
        cols[i].objects.link(bpy.data.objects.new(me.name, me))
    # arbres plantés sur un green, un départ ou un bunker : rangés (rien détruit)
    greens = []
    for e in json.loads((ICI.parent / "03_GEODATA/OSM_details2_2027-01-02/details.json").read_text())["elements"]:
        if e.get("tags", {}).get("golf") in ("green", "tee", "bunker") and len(e.get("geometry") or []) > 3:
            greens.append([local(g) for g in e["geometry"]])
    retires, nature = bpy.data.collections["ARBRES_RETIRES"], bpy.data.collections["19_NATURE_MOBILIER"]
    genants = []
    for o in nature.objects:
        if o.type != "MESH" or not o.data.name.startswith(("Arbre_", "PH_tree", "PH_island")):
            continue
        p = o.matrix_world.translation
        for r in greens:
            d = False
            for a, b in zip(r, r[1:]):
                if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (p.y - a.y) / (b.y - a.y) * (b.x - a.x):
                    d = not d
            if d:
                genants.append(o)
                break
    assert len(genants) < 60, "trop d'arbres visés : " + str(len(genants))
    for o in genants:
        nature.objects.unlink(o)
        retires.objects.link(o)
    print("RAPPORT arbres retirés des greens", len(genants), flush=True)
    print("RAPPORT haies", n["haies"], "clotures", n["clotures"], "golf", n["golf"], "petits ouvrages", n["ouvrages"], flush=True)
    return sum(n.values())


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
