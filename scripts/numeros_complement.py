"""114_NUMEROS_COMPLEMENT : les numéros OSM que plaques_rues.py n'a pas pu poser. Issu de 112_PLAQUES_RUES (vrais noms de rues OSM, sur façade ou sur poteau près des extrémités) et 113_NUMEROS_MAISONS (vrais numéros OSM,
sur le mur tourné vers la rue la plus proche). Forme et couleur des plaques ESTIMÉES. © contributeurs OpenStreetMap (ODbL).
Usage : -- enregistrer ; ou « plaques » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
GEO = ICI.parent / "03_GEODATA"


def limite_commune(local):
    anneaux = []

    def lire(o):
        if isinstance(o, dict):
            for v in o.values():
                lire(v)
        elif isinstance(o, list):
            if o and isinstance(o[0], list) and o[0] and isinstance(o[0][0], (int, float)):
                anneaux.append([local({"lon": c[0], "lat": c[1]}) if c[0] < 100 else Vector((c[0] - 2594000, c[1] - 1120000)) for c in o])
            else:
                for v in o:
                    lire(v)

    lire(json.loads((GEO / "OSM_amenagements_2027-01-01/commune.json").read_text()))

    def dedans(x, y):
        d = False
        for r in anneaux:
            for a, b in zip(r, r[1:] + r[:1]):
                if (a.y > y) != (b.y > y) and x < a.x + (y - a.y) / (b.y - a.y) * (b.x - a.x):
                    d = not d
        return d
    return dedans


def poser():
    from commun import couleur, sol_bvh
    from quartier_balcons import local

    sol = sol_bvh()
    dedans = limite_commune(local)
    noms_col = ("114_NUMEROS_COMPLEMENT",)
    assert not any(bpy.data.collections.get(n) for n in noms_col)
    cols = []
    for n in noms_col:
        cols.append(bpy.data.collections.new(n))
        bpy.context.scene.collection.children.link(cols[-1])
    S, F = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type == "MESH" and not o.hide_render:
                base = len(S)
                S.extend(o.matrix_world @ v.co for v in o.data.vertices)
                F.extend([base + i for i in p.vertices] for p in o.data.polygons)
    bati = BVHTree.FromPolygons(S, F)
    fond = couleur("PL fond bleu", (0.008, 0.03, 0.12), 0.35)
    blanc = couleur("PL blanc", (0.75, 0.75, 0.75), 0.5)
    poteau = couleur("PL poteau", (0.12, 0.13, 0.14), 0.5, 0.4)
    cache = {}

    plats = {}

    def preparer(mots):
        """tous les textes d'un coup : un seul recalcul de la scène (un par mot dépassait 10 minutes)"""
        tmp = bpy.data.scenes.new("PL_textes")  # petite scène à part : évaluer dans la ville coûtait 17 Go
        vus = {}
        for mot, haut in mots:
            if (mot, haut) in vus:
                continue
            cu = bpy.data.curves.new("pl_txt", "FONT")
            cu.body, cu.size, cu.align_x, cu.align_y, cu.resolution_u = mot, haut, "CENTER", "CENTER", 2
            o = bpy.data.objects.new("pl_txt", cu)
            tmp.collection.objects.link(o)
            vus[(mot, haut)] = o
        couche = tmp.view_layers[0]
        couche.update()
        dg = couche.depsgraph
        for cle, o in vus.items():
            plats[cle] = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        courbes = [o.data for o in vus.values()]
        bpy.data.batch_remove(list(vus.values()) + courbes)
        bpy.data.scenes.remove(tmp)

    def texte(mot, haut, maxi):
        """maillage plat du mot, centré, dans le plan XZ, face vers -Y"""
        me = plats[(mot, haut)].copy()
        xs = [v.co.x for v in me.vertices]
        large = max(xs, default=0) - min(xs, default=0)
        k = min(1.0, maxi / large) if large else 1.0
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((k, 1, 1, 1)))
        return me, large * k

    def plaque(mot, large_max, haut_txt, haut_pl, avec_poteau):
        cle = (mot, avec_poteau, haut_pl)
        if cle not in cache:
            tx, large = texte(mot, haut_txt, large_max)
            l = max(large + 0.08, haut_pl * 1.3)
            V = [(v.co.x, v.co.y - 0.032, v.co.z) for v in tx.vertices]
            P = [[i for i in p.vertices] for p in tx.polygons]
            I = [1] * len(P)
            bpy.data.meshes.remove(tx)

            def boite(x0, x1, y0, y1, z0, z1, m):
                k = len(V)
                V.extend((x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
                for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    P.append([k + i for i in f])
                    I.append(m)

            boite(-l / 2, l / 2, -0.03, 0.0, -haut_pl / 2, haut_pl / 2, 0)
            if avec_poteau:
                boite(-0.03, 0.03, 0.0, 0.06, -2.4, haut_pl / 2, 2)
            me = bpy.data.meshes.new("plaque_" + mot[:40])
            me.from_pydata(V, [], P)
            for m in (fond, blanc, poteau):
                me.materials.append(m)
            me.polygons.foreach_set("material_index", I)
            me.update()
            cache[cle] = me
        return cache[cle]

    def poser_obj(col, me, pos, n):  # n : direction vers laquelle la plaque regarde
        o = bpy.data.objects.new(me.name, me)
        o.location = pos
        o.rotation_euler.z = math.atan2(n.x, -n.y)
        col.objects.link(o)

    segments = []
    for e in json.loads((GEO / "Routes_fusion/osm_highway.json").read_text())["elements"]:
        g = e.get("geometry") or []
        if len(g) > 1:
            r = [local(p) for p in g]
            segments.extend(zip(r, r[1:]))
    numeros = {e["tags"]["addr:housenumber"][:8] for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]
               if e.get("tags", {}).get("addr:housenumber")}
    preparer([(n, 0.16) for n in numeros])
    deja = [o.location.xy.copy() for o in bpy.data.collections["113_NUMEROS_MAISONS"].objects]
    cases = {}
    for a, b in segments:
        for i in range(int((b - a).length // 10) + 1):
            p = a.lerp(b, min(1.0, i * 10 / max((b - a).length, 0.01)))
            cases.setdefault((int(p.x // 40), int(p.y // 40)), []).append(p)
    num = 0
    for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]:
        t, g = e.get("tags", {}), e.get("geometry") or []
        mot = t.get("addr:housenumber")
        if mot and len(g) >= 4:
            cc = sum((local(p) for p in g[:-1]), Vector((0, 0))) / (len(g) - 1)
            if any((cc - d).length < 12 for d in deja):
                continue
        if not mot or len(g) < 4:
            continue
        r = [local(p) for p in g][:-1]
        c = sum(r, Vector((0, 0))) / len(r)
        if not dedans(c.x, c.y):
            continue
        proches = [p for i in (-1, 0, 1) for j in (-1, 0, 1) for p in cases.get((int(c.x // 40) + i, int(c.y // 40) + j), ())]
        if not proches:
            continue
        aire = sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1]))
        if aire < 0:
            r.reverse()
        murs = []
        for a, b in zip(r, r[1:] + r[:1]):
            l = (b - a).length
            if l < 2.5:
                continue
            u = (b - a) / l
            n = Vector((u.y, -u.x))
            m = a + u * l / 2
            rue = min(proches, key=lambda p: (p - m).length)
            if n.dot(rue - m) > 0:
                murs.append(((rue - m).length - min(l, 10) / 2, m, u, n, l))
        for _, m, u, n, l in sorted(murs, key=lambda x: x[0]):
            pose = False
            for dec in (0.0, -0.25, 0.25):
                q = m + u * (l * dec)
                s = sol(q.x + n.x * 0.8, q.y + n.y * 0.8)
                if s is None:
                    continue
                h = bati.ray_cast(Vector((q.x + n.x * 3.0, q.y + n.y * 3.0, s + 2.1)), Vector((-n.x, -n.y, 0)), 6.0)
                if h[0] is None or abs(h[1].z) > 0.3:
                    continue
                nn = Vector((h[1].x, h[1].y)).normalized()
                if nn.dot(n) < 0:
                    nn = -nn
                if any((Vector((h[0].x, h[0].y)) - d).length < 1.0 for d in deja):
                    pose = True  # déjà numéroté là
                    break
                poser_obj(cols[0], plaque(mot[:8], 0.3, 0.16, 0.22, False), (h[0].x + nn.x * 0.01, h[0].y + nn.y * 0.01, h[0].z), nn)
                num += 1
                pose = True
                break
            if pose:
                break
    bpy.data.batch_remove(list(plats.values()))
    print("RAPPORT numéros de maison", num, "maillages", len(cache), flush=True)
    return num


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
