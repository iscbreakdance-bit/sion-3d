"""Audit en lecture seule pour la v1.0 : emprises sans volume, murs du centre, doublons, collisions, toits, balcons, sols flottants,
matériaux. Écrit un JSON dans le dossier donné. Rien n'est enregistré."""
import json
import sys
import traceback
from collections import Counter, defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import sol_bvh
from quartier_balcons import local

sortie = Path(sys.argv[sys.argv.index("--") + 1])
R = {}
GEO = ICI.parent / "03_GEODATA"
BAS = Vector((0, 0, -1))


def objets(nom):
    c = bpy.data.collections.get(nom)
    return [] if c is None else [o for o in c.all_objects if o.type == "MESH" and not o.hide_render]


def coords(o):
    me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    m = np.array(o.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def bvh(noms):
    S, F = [], []
    for n in noms:
        for o in objets(n):
            base = len(S)
            S.extend(o.matrix_world @ v.co for v in o.data.vertices)
            F.extend([base + i for i in p.vertices] for p in o.data.polygons)
    return BVHTree.FromPolygons(S, F) if F else None


def etape(nom, f):
    try:
        R[nom] = f()
    except Exception:
        R[nom] = {"erreur": traceback.format_exc()[-900:]}
    print("RAPPORT", nom, json.dumps(R[nom], ensure_ascii=False)[:900], flush=True)
    (sortie / "audit.json").write_text(json.dumps(R, ensure_ascii=False, indent=1))


sortie.mkdir(parents=True, exist_ok=True)
etape("collections", lambda: {c.name: [len(c.all_objects), int(c.hide_render)] for c in bpy.data.collections})
volumes = bvh(("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"))
sol = sol_bvh()


def dessus(x, y):
    h = volumes.ray_cast(Vector((x, y, 20000)), BAS)[0]
    return None if h is None else h.z


def emprises():
    sans = []
    for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]:
        g = e.get("geometry") or []
        if len(g) < 4:
            continue
        r = [local(p) for p in g][:-1]
        c = sum(r, Vector((0, 0))) / len(r)
        pts = [c] + [c.lerp(p, 0.6) for p in r]
        if all(dessus(p.x, p.y) is None for p in pts):
            aire = abs(sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2)
            sans.append({"id": e.get("id"), "x": round(c.x), "y": round(c.y), "aire": round(aire), "tags": e.get("tags", {}),
                         "sol": sol(c.x, c.y) is not None})
    return {"nombre": len(sans), "plus_de_20m2": [s for s in sans if s["aire"] > 20 and s["sol"]][:80]}


etape("emprises_sans_volume", emprises)


def murs():
    cols = [c.name for c in bpy.data.collections if any(k in c.name.upper() for k in ("MUR", "REMPART", "VIEILLE_VILLE", "CHATEAU", "VALERE", "TOURBILLON", "MAJORIE", "MONUMENT"))]
    grille = set()
    for n in cols:
        for o in objets(n):
            co = coords(o)
            for x, y in np.unique(np.floor(co[:, :2] / 2).astype(np.int64), axis=0):
                grille.add((int(x), int(y)))
            for p in o.data.polygons:
                if p.area > 4:
                    c = o.matrix_world @ p.center
                    grille.add((int(c.x // 2), int(c.y // 2)))
    absents, total = [], 0
    for e in json.loads((GEO / "OSM_commune/murs.json").read_text())["elements"]:
        t, g = e.get("tags", {}), e.get("geometry") or []
        if len(g) < 2 or not (t.get("barrier") in ("wall", "city_wall", "retaining_wall") or t.get("historic") == "citywalls"):
            continue
        r = [local(p) for p in g]
        c = sum(r, Vector((0, 0))) / len(r)
        if abs(c.x - 0) > 1200 or abs(c.y - 0) > 1200:
            continue
        total += 1
        pts = [a.lerp(b, i / n) for a, b in zip(r, r[1:]) for n in [max(1, int((b - a).length / 2))] for i in range(n + 1)]
        couvert = sum(any((int(p.x // 2) + i, int(p.y // 2) + j) in grille for i in (-1, 0, 1) for j in (-1, 0, 1)) for p in pts) / len(pts)
        if couvert < 0.5:
            absents.append({"id": e.get("id"), "type": t.get("barrier") or t.get("historic"), "x": round(c.x), "y": round(c.y),
                            "longueur": round(sum((b - a).length for a, b in zip(r, r[1:]))), "couvert": round(couvert, 2)})
    return {"collections": cols, "murs_du_centre": total, "absents": absents}


etape("murs_centre", murs)


def arbres():
    pos, noms, collections = [], [], []
    for o in bpy.data.collections["19_NATURE_MOBILIER"].all_objects:
        if o.type == "MESH" and not o.hide_render and o.data.name.startswith(("Arbre_", "PH_tree", "PH_island")):
            t = o.matrix_world.translation
            pos.append((t.x, t.y, t.z))
            noms.append(o.name)
    p = np.array(pos)
    cases = defaultdict(list)
    for i, (x, y, z) in enumerate(p):
        cases[(int(x // 2), int(y // 2))].append(i)
    doubles = []
    for (a, b), l in cases.items():
        voisins = [j for i in (-1, 0, 1) for k in (-1, 0, 1) for j in cases.get((a + i, b + k), ())]
        for i in l:
            if any(j < i and (p[i, 0] - p[j, 0]) ** 2 + (p[i, 1] - p[j, 1]) ** 2 < 0.64 for j in voisins):
                doubles.append(noms[i])
    dans, flottants = [], []
    for i, (x, y, z) in enumerate(p):
        h = dessus(x, y)
        if h is not None and h > z + 1.0:
            dans.append(noms[i])
        s = sol(x, y)
        if s is not None and abs(z - s) > 1.5:
            flottants.append((noms[i], round(float(z - s), 1), round(float(x)), round(float(y))))
    (sortie / "arbres_a_retirer.json").write_text(json.dumps({"doublons": doubles, "dans_batiment": dans}))
    return {"arbres": len(p), "doublons_0m8": len(doubles), "dans_un_volume": len(dans), "decolles_1m5": len(flottants), "exemples": flottants[:8]}


etape("arbres", arbres)


def mats_de_lampe():
    res = {}
    tous = []
    for n in ("37_LAMPADAIRES", "78_LAMPADAIRES_RUES"):
        pts = []
        for o in objets(n):
            co = coords(o)
            cle = np.unique(np.round(co[:, :2] / 0.6).astype(np.int64), axis=0)
            res[o.name] = [len(co), len(cle)]
            if len(o.data.polygons) < 400:
                t = o.matrix_world.translation
                pts.append((t.x, t.y))
        tous.append((n, len(objets(n)), pts[:0]))
        res[n] = {"objets": len(objets(n)), "maillages": len({o.data.name for o in objets(n)})}
    return {k: v for k, v in list(res.items())[:30]}


etape("lampadaires", mats_de_lampe)


def toits():
    res = {}
    for o in objets("77_TOITS_CENTRE"):
        me, co = o.data, coords(o)
        bas, n, vol = 0, 0, 0
        parent = list(range(len(co)))

        def r(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for p in me.polygons:
            a = r(p.vertices[0])
            for v in p.vertices[1:]:
                parent[r(v)] = a
        groupes = defaultdict(list)
        for i in range(len(co)):
            groupes[r(i)].append(i)
        for g in groupes.values():
            q = co[g]
            cx, cy = q[:, 0].mean(), q[:, 1].mean()
            h = dessus(cx, cy)
            n += 1
            if h is None:
                bas += 1
            elif q[:, 2].min() - h > 0.6:
                vol += 1
        res[o.name] = {"pieces": n, "sans_toit_dessous": bas, "en_l_air": vol}
    return res


etape("toits_centre", toits)


def balcons():
    total, caches, par_col = 0, 0, Counter()
    for c in bpy.data.collections:
        if "_BALCONS_" not in c.name and "_MAISONS_" not in c.name:
            continue
        for o in objets(c.name):
            co = coords(o)
            mi = np.empty(len(o.data.polygons), np.int32)
            o.data.polygons.foreach_get("material_index", mi)
            for p in o.data.polygons[::]:
                if p.normal.z < 0.9:
                    continue
                m = o.data.materials[p.material_index].name
                if m not in ("QB dalle", "MV balcon bois"):
                    continue
                q = o.matrix_world @ p.center
                total += 1
                touche = volumes.ray_cast(Vector((q.x, q.y, 20000)), BAS)[0]
                if touche is not None and touche.z > q.z + 0.5:
                    caches += 1
                    par_col[c.name] += 1
    return {"dalles": total, "sous_un_volume": caches, "par_quartier": dict(par_col)}


etape("balcons", balcons)


def sols():
    res = {}
    for n in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION"):
        haut, bas, tot, ex = 0, 0, 0, []
        for o in objets(n):
            co = coords(o)
            for x, y, z in co[:: max(1, len(co) // 4000)]:
                s = sol(x, y)
                if s is None:
                    continue
                tot += 1
                if z - s > 1.0:
                    haut += 1
                    if len(ex) < 6:
                        ex.append((o.name, round(float(x)), round(float(y)), round(float(z - s), 1)))
                elif s - z > 0.3:
                    bas += 1
        res[n] = {"points": tot, "au_dessus_1m": haut, "sous_le_sol_30cm": bas, "exemples": ex}
    return res


etape("routes", sols)


def materiaux():
    sans, images = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.hide_render and o.data.polygons and not any(s.material for s in o.material_slots):
            sans.append(o.name)
    for i in bpy.data.images:
        if i.source == "FILE" and not i.packed_file and i.users and not Path(bpy.path.abspath(i.filepath)).is_file():
            images.append(i.filepath)
    return {"objets_sans_materiau": len(sans), "exemples": sans[:15], "images_introuvables": len(images), "images": images[:10]}


etape("materiaux", materiaux)
print("RESULTAT=OK", flush=True)
