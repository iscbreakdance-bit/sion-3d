"""Refait 106_VOLUMES_MANQUANTS sans les emprises déjà modélisées en détail (château de Tourbillon, stade…) : aucun bloc là où une
autre collection dépasse le sol de plus de 1,5 m. Usage : -- enregistrer ; ou « corr2 » dans le contrôle."""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ICI = Path(__file__).resolve().parent
GEO = ICI.parent / "03_GEODATA"
BAS = Vector((0, 0, -1))


def poser():
    from commun import couleur, maillage, sol_bvh
    from quartier_balcons import local

    sol = sol_bvh()
    ancien = bpy.data.collections["106_VOLUMES_MANQUANTS"]
    assert all(o.name.startswith("volumes_manquants") for o in ancien.objects), [o.name for o in ancien.objects]
    for o in list(ancien.objects):
        me = o.data
        bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.collections.remove(ancien)
    ecartees = ("TERRAIN", "NATURE", "ROUTES", "CHEMINS", "SOL", "ARBRES", "VEGETATION", "NAVIGATION", "PLACES", "PAVES", "LAMPADAIRE",
                "PARKINGS", "HAIES", "CLOTURES", "PORTAILS", "CAMERA", "EAU", "RAIL", "TOITS_CENTRE", "BALCONS", "MAISONS", "MURS", "VIGNE")
    rects, cases = [], {}
    for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]:
        g = e.get("geometry") or []
        if len(g) < 4:
            continue
        r = [local(p) for p in g]
        x0, y0, x1, y1 = min(p.x for p in r), min(p.y for p in r), max(p.x for p in r), max(p.y for p in r)
        s = sol((x0 + x1) / 2, (y0 + y1) / 2)
        if s is None:
            continue
        i = len(rects)
        rects.append((x0, y0, x1, y1, s))
        for cx in range(int(x0 // 50), int(x1 // 50) + 1):
            for cy in range(int(y0 // 50), int(y1 // 50) + 1):
                cases.setdefault((cx, cy), []).append(i)
    couverts = np.zeros(len(rects), bool)
    T = np.array(rects)
    for c in bpy.data.collections:
        if c.name.startswith(("03_", "44_")) or c.hide_render or any(k in c.name.upper() for k in ecartees):
            continue
        for o in c.objects:
            if o.type != "MESH" or o.hide_render or not o.data.vertices:
                continue
            me = o.data
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            m = np.array(o.matrix_world, np.float32)
            P = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            cle = np.floor(P[:, :2] / 50).astype(np.int64)
            uniq, inv = np.unique(cle, axis=0, return_inverse=True)
            for k, (cx, cy) in enumerate(uniq):
                ids = cases.get((int(cx), int(cy)))
                if not ids:
                    continue
                q = P[inv.ravel() == k]
                for i in ids:
                    if not couverts[i]:
                        x0, y0, x1, y1, s = T[i]
                        couverts[i] = bool(((q[:, 0] >= x0) & (q[:, 0] <= x1) & (q[:, 1] >= y0) & (q[:, 1] <= y1) & (q[:, 2] > s + 1.5)).any())

    S, F = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type == "MESH" and not o.hide_render:
                base = len(S)
                S.extend(o.matrix_world @ v.co for v in o.data.vertices)
                F.extend([base + i for i in p.vertices] for p in o.data.polygons)
    batis = BVHTree.FromPolygons(S, F)

    def dessus(x, y):
        if batis.ray_cast(Vector((x, y, 20000)), BAS)[0] is not None:
            return True
        for i in cases.get((int(x // 50), int(y // 50)), ()):
            x0, y0, x1, y1, _ = rects[i]
            if couverts[i] and x0 <= x <= x1 and y0 <= y <= y1:
                return True
        return None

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
    return len(ajoutes)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
