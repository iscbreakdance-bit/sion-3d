"""Corrections de la v1.0 issues de l'audit : arbres en double, dans un bâtiment ou décollés du sol rangés dans ARBRES_RETIRES (rien détruit) ;
murs OSM du centre absents (105_MURS_CENTRE) ; emprises de la commune sans volume (106_VOLUMES_MANQUANTS). Hauteurs ESTIMÉES.
© contributeurs OpenStreetMap. Usage : -- <audit.json> enregistrer ; ou « corr1=<audit.json> » dans le contrôle."""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

ICI = Path(__file__).resolve().parent
GEO = ICI.parent / "03_GEODATA"
BAS = Vector((0, 0, -1))


def poser(audit):
    from commun import couleur, maillage, sol_bvh
    from quartier_balcons import local

    R = json.loads(Path(audit).read_text())
    sol = sol_bvh()
    S, F = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type == "MESH" and not o.hide_render:
                base = len(S)
                S.extend(o.matrix_world @ v.co for v in o.data.vertices)
                F.extend([base + i for i in p.vertices] for p in o.data.polygons)
    volumes = BVHTree.FromPolygons(S, F)

    def dessus(x, y):
        h = volumes.ray_cast(Vector((x, y, 20000)), BAS)[0]
        return None if h is None else h.z

    # 1) arbres
    retires = bpy.data.collections.get("ARBRES_RETIRES")
    assert retires is not None
    nature = bpy.data.collections["19_NATURE_MOBILIER"]
    arbres = [o for o in nature.objects if o.type == "MESH" and not o.hide_render and o.data.name.startswith(("Arbre_", "PH_tree", "PH_island"))]
    cases, mauvais = defaultdict(list), []
    for o in arbres:
        x, y, z = o.matrix_world.translation
        s, h = sol(x, y), dessus(x, y)
        double = any((x - a) ** 2 + (y - b) ** 2 < 0.64 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cases.get((int(x // 2) + i, int(y // 2) + j), ()))
        if double or (h is not None and h > z + 1.0) or (s is not None and abs(z - s) > 1.5):
            mauvais.append(o)
        else:
            cases[(int(x // 2), int(y // 2))].append((x, y))
    assert len(mauvais) < 400, "trop d'arbres visés : " + str(len(mauvais))
    for o in mauvais:
        nature.objects.unlink(o)
        retires.objects.link(o)
    print("RAPPORT arbres retirés", len(mauvais), "sur", len(arbres), flush=True)

    # 2) murs du centre absents
    absents = {a["id"] for a in R["murs_centre"]["absents"]}
    assert not bpy.data.collections.get("105_MURS_CENTRE")
    col = bpy.data.collections.new("105_MURS_CENTRE")
    bpy.context.scene.collection.children.link(col)
    V, Q, faits = [], [], 0
    for e in json.loads((GEO / "OSM_commune/murs.json").read_text())["elements"]:
        if e.get("id") not in absents:
            continue
        t = e.get("tags", {})
        try:
            haut = float(str(t.get("height", 1.6)).replace("m", "").strip())
        except ValueError:
            haut = 1.6
        r = [local(g) for g in e["geometry"]]
        faits += 1
        for a, b in zip(r, r[1:]):
            n = max(1, int((b - a).length / 2.0 + 0.999))
            for i in range(n):
                p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n)
                zp, zq = sol(p.x, p.y), sol(q.x, q.y)
                if zp is None or zq is None or (q - p).length < 0.05:
                    continue
                d = (q - p).normalized()
                w = Vector((-d.y, d.x)) * 0.2
                c = [(p - w, zp), (q - w, zq), (q + w, zq), (p + w, zp)]
                k = len(V)
                V.extend(Vector((v.x, v.y, z - 0.4)) for v, z in c)
                V.extend(Vector((v.x, v.y, z + haut)) for v, z in c)
                Q.extend([[k + i for i in f] for f in ((4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7))])
    maillage(col, "murs_centre", V, Q, [couleur("OSM mur", (0.55, 0.5, 0.43), 0.95)])
    print("RAPPORT murs du centre ajoutés", faits, "faces", len(Q), flush=True)

    # 3) emprises de la commune sans volume
    limite = []

    def anneaux(o):
        if isinstance(o, dict):
            for v in o.values():
                anneaux(v)
        elif isinstance(o, list):
            if o and isinstance(o[0], list) and o[0] and isinstance(o[0][0], (int, float)):
                limite.append([local({"lon": c[0], "lat": c[1]}) if c[0] < 100 else Vector((c[0] - 2594000, c[1] - 1120000)) for c in o])
            else:
                for v in o:
                    anneaux(v)

    anneaux(json.loads((GEO / "OSM_amenagements_2027-01-01/commune.json").read_text()))
    assert limite

    def dans_sion(x, y):
        d = False
        for r in limite:
            for a, b in zip(r, r[1:] + r[:1]):
                if (a.y > y) != (b.y > y) and x < a.x + (y - a.y) / (b.y - a.y) * (b.x - a.x):
                    d = not d
        return d

    assert not bpy.data.collections.get("106_VOLUMES_MANQUANTS")
    col = bpy.data.collections.new("106_VOLUMES_MANQUANTS")
    bpy.context.scene.collection.children.link(col)
    V, Q, ajoutes, justifies = [], [], [], 0
    for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]:
        g, t = e.get("geometry") or [], e.get("tags", {})
        if len(g) < 4:
            continue
        r = [local(p) for p in g][:-1]
        c = sum(r, Vector((0, 0))) / len(r)
        if not dans_sion(c.x, c.y) or any(dessus(p.x, p.y) is not None for p in [c] + [c.lerp(p, 0.6) for p in r]):
            continue
        aire = sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2
        z = [sol(p.x, p.y) for p in r]
        if abs(aire) < 20 or t.get("building") in ("roof", "carport") or "layer" in t and str(t["layer"]).startswith("-") or any(v is None for v in z):
            justifies += 1
            continue
        if aire < 0:
            r, z = r[::-1], z[::-1]
        try:
            haut = float(t.get("building:levels", 0)) * 2.9 + 1.0 if t.get("building:levels") else (3.0 if abs(aire) < 60 or t.get("building") in ("garage", "shed", "hut") else 6.5)
        except ValueError:
            haut = 6.5
        k, m, toit = len(V), len(r), max(z) + haut
        V.extend(Vector((p.x, p.y, zz - 0.3)) for p, zz in zip(r, z))
        V.extend(Vector((p.x, p.y, toit)) for p in r)
        Q.extend([[k + i, k + (i + 1) % m, k + m + (i + 1) % m, k + m + i] for i in range(m)])
        Q.extend([[k + m + i for i in tri] for tri in tessellate_polygon([[Vector((p.x, p.y, 0)) for p in r]])])
        ajoutes.append((round(c.x), round(c.y), t.get("building"), t.get("name")))
    if Q:
        maillage(col, "volumes_manquants", V, Q, [couleur("VM enduit", (0.52, 0.49, 0.43), 0.9)])
    print("RAPPORT volumes ajoutés", len(ajoutes), "justifiés sans volume", justifies, ajoutes[:12], flush=True)
    return len(mauvais) + faits + len(ajoutes)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    args = sys.argv[sys.argv.index("--") + 1:]
    assert "enregistrer" in args
    from commun import enregistrer

    assert poser(args[0])
    enregistrer()
    print("RESULTAT=OK", flush=True)
