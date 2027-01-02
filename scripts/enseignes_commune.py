"""115_ENSEIGNES_COMMUNE : vrais noms des commerces, cafés, restaurants, banques, pharmacies et hôtels (OpenStreetMap) sur la façade la plus
proche ; vitrine ajoutée là où il n'y en avait pas. 116_ABRIS : abris OSM absents. Formes et dimensions ESTIMÉES.
Bureaux et cabinets médicaux laissés de côté (noms de personnes). Grand-Pont et avenue de la Gare déjà faits. © contributeurs OpenStreetMap.
Usage : -- enregistrer ; ou « enseignes » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
GEO = ICI.parent / "03_GEODATA"
GENRES = ("restaurant", "cafe", "bar", "pub", "fast_food", "bank", "pharmacy", "post_office", "cinema", "theatre", "library", "nightclub", "ice_cream")


def voulu(t):
    return bool(t.get("name")) and t.get("shop") != "vacant" and ("shop" in t or t.get("amenity") in GENRES
                                                                  or t.get("tourism") in ("hotel", "hostel", "museum", "gallery", "guest_house"))


def poser():
    from commun import couleur, sol_bvh
    from quartier_balcons import local

    sol = sol_bvh()
    assert not bpy.data.collections.get("115_ENSEIGNES_COMMUNE") and not bpy.data.collections.get("116_ABRIS")
    cols = []
    for n in ("115_ENSEIGNES_COMMUNE", "116_ABRIS"):
        cols.append(bpy.data.collections.new(n))
        bpy.context.scene.collection.children.link(cols[-1])

    def arbre(noms):
        S, F = [], []
        for n in noms:
            for o in bpy.data.collections[n].all_objects:
                if o.type == "MESH" and not o.hide_render:
                    b = len(S)
                    S.extend(o.matrix_world @ v.co for v in o.data.vertices)
                    F.extend([b + i for i in p.vertices] for p in o.data.polygons)
        return BVHTree.FromPolygons(S, F)

    murs = arbre(("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"))

    def facade(p, z, rayon):  # même règle que details_rue_osm.py, pour retomber sur ses vitrines
        loc, nor = murs.find_nearest(Vector((p.x, p.y, z + 1.5)), rayon)[:2]
        if loc is None:
            return None
        n = Vector((nor.x, nor.y))
        if n.length < 0.7:
            return None
        n.normalize()
        if (p - Vector((loc.x, loc.y))).dot(n) < 0:
            n = -n
        return Vector((loc.x, loc.y)), n

    # emprises au sol : un rayon vers le haut touchait les avant-toits et rejetait presque tout
    emprises, segs = {}, {}
    for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]:
        g = e.get("geometry") or []
        if len(g) < 4:
            continue
        r = [local(x) for x in g]
        for i in range(int(min(v.x for v in r) // 40), int(max(v.x for v in r) // 40) + 1):
            for j in range(int(min(v.y for v in r) // 40), int(max(v.y for v in r) // 40) + 1):
                emprises.setdefault((i, j), []).append(r)
    for e in json.loads((GEO / "Routes_fusion/osm_highway.json").read_text())["elements"]:
        r = [local(x) for x in (e.get("geometry") or [])]
        for a, b in zip(r, r[1:]):
            for i in range(int((b - a).length // 8) + 1):
                q = a.lerp(b, min(1.0, i * 8 / max((b - a).length, 0.01)))
                segs.setdefault((int(q.x // 40), int(q.y // 40)), []).append(q)

    def dedans(p):
        for r in emprises.get((int(p.x // 40), int(p.y // 40)), ()):
            d = False
            for a, b in zip(r, r[1:]):
                if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (p.y - a.y) / (b.y - a.y) * (b.x - a.x):
                    d = not d
            if d:
                return True
        return False

    def depuis_rue(p, z):
        """premier mur rencontré en venant de la rue la plus proche : forcément côté rue"""
        proches = [q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in segs.get((int(p.x // 40) + i, int(p.y // 40) + j), ())]
        if not proches:
            return None
        for rue in sorted(proches, key=lambda q: (q - p).length_squared)[:6]:
            d = p - rue
            if d.length < 0.5 or dedans(rue):
                continue
            h = murs.ray_cast(Vector((rue.x, rue.y, z + 1.5)), Vector((d.x, d.y, 0)).normalized(), d.length + 3)
            if h[0] is None or abs(h[1].z) > 0.3:
                continue
            n = Vector((h[1].x, h[1].y)).normalized()
            if n.dot(d) > 0:
                n = -n
            point = Vector((h[0].x, h[0].y))
            if (point - p).length < 25:
                return point, n
        return None

    axes = []
    for e in json.loads((GEO / "Routes_fusion/osm_highway.json").read_text())["elements"]:
        if e.get("tags", {}).get("name") in ("Avenue de la Gare", "Rue du Grand-Pont") and e.get("geometry"):
            r = [local(g) for g in e["geometry"]]
            axes.extend(zip(r, r[1:]))

    def deja_fait(p):
        for a, b in axes:
            u = b - a
            k = max(0, min(1, (p - a).dot(u) / max(u.length_squared, 1e-6)))
            if (p - a - u * k).length < 20:
                return True
        return False

    # vitrines déjà présentes dans 38_DETAILS_RUE : on refait le même calcul
    cat38 = {"restaurant", "cafe", "bar", "pub", "fast_food", "ice_cream", "bakery", "confectionery", "butcher", "deli", "supermarket", "convenience",
             "kiosk", "clothes", "shoes", "jewelry", "sports", "bag", "boutique", "fashion", "optician", "pharmacy", "hairdresser", "beauty",
             "massage", "chemist", "doctors", "bank", "estate_agent", "copyshop", "telecommunication", "computer", "travel_agency", "insurance"}
    vitrines = []  # [point, normale, nom ou None]
    for e in json.loads((GEO / "OSM_commune/details_rue.json").read_text())["elements"]:
        t = e.get("tags", {})
        if "lat" not in e or not (t.get("shop") or t.get("amenity") in cat38) or t.get("shop") == "vacant":
            continue
        if t.get("barrier") in ("bollard", "post") or t.get("emergency") or t.get("tourism") == "artwork":
            continue
        p = local(e)
        z = sol(p.x, p.y)
        if z is None:
            continue
        fa = facade(p, z, 10.0)
        if not fa or any((fa[0] - v[0]).length < 3.0 for v in vitrines):
            continue
        vitrines.append([fa[0], fa[1], t.get("name") if voulu(t) else None])

    pois = []
    for e in json.loads((GEO / "OSM_poi_2027-01-02/poi.json").read_text())["elements"]:
        t = e.get("tags", {})
        g = e if "lat" in e else e.get("center")
        if g and voulu(t):
            pois.append((local(g), t["name"][:28]))
    noms = {n for _, n in pois} | {v[2][:28] for v in vitrines if v[2]}

    tmp = bpy.data.scenes.new("EN_textes")
    objs = {}
    for mot in noms:
        cu = bpy.data.curves.new("en_txt", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.resolution_u = mot, 0.26, "CENTER", "CENTER", 2
        o = bpy.data.objects.new("en_txt", cu)
        tmp.collection.objects.link(o)
        objs[mot] = o
    couche = tmp.view_layers[0]
    couche.update()
    plats = {m: bpy.data.meshes.new_from_object(o.evaluated_get(couche.depsgraph), depsgraph=couche.depsgraph) for m, o in objs.items()}
    bpy.data.batch_remove(list(objs.values()) + [o.data for o in objs.values()])
    bpy.data.scenes.remove(tmp)

    fond = couleur("EN fond", (0.025, 0.03, 0.04), 0.5)
    lettre = couleur("EN lettres", (0.8, 0.78, 0.7), 0.6)
    cadre = couleur("EN cadre", (0.14, 0.13, 0.12), 0.7)
    verre = couleur("EN verre", (0.05, 0.09, 0.12), 0.3, 0.05)

    def objet(col, nom, V, P, I, mats, pos, n):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(V, [], P)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", I)
        me.update()
        o = bpy.data.objects.new(nom, me)
        o.location = pos
        o.rotation_euler.z = math.atan2(n.x, -n.y)
        col.objects.link(o)

    def boite(V, P, I, x0, x1, y0, y1, z0, z1, m):
        k = len(V)
        V.extend((x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            P.append([k + i for i in f])
            I.append(m)

    def enseigne(nom, point, n, avec_vitrine):
        z = sol(point.x, point.y)
        if z is None:
            z = sol(point.x + n.x, point.y + n.y)
        if z is None:
            return False
        tx = plats[nom].copy()
        tx.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        xs = [v.co.x for v in tx.vertices] or [0]
        k = min(1.0, 2.35 / max(max(xs) - min(xs), 0.01))
        V = [(v.co.x * k, v.co.y - 0.245, v.co.z + 2.82) for v in tx.vertices]
        P = [list(p.vertices) for p in tx.polygons]
        I = [1] * len(P)
        bpy.data.meshes.remove(tx)
        boite(V, P, I, -1.25, 1.25, -0.235, -0.01, 2.62, 3.02, 0)
        if avec_vitrine:
            boite(V, P, I, -1.25, 1.25, -0.1, 0.0, 0.3, 2.5, 2)
            boite(V, P, I, -1.1, 1.1, -0.125, -0.1, 0.45, 2.35, 3)
        objet(cols[0], "ens " + nom, V, P, I, (fond, lettre, cadre, verre), (point.x, point.y, z), n)
        return True

    pris, noms_poses, sur38, neuves, sans = [], set(), 0, 0, 0
    retournees = 0
    for point, n, nom in vitrines:
        z = sol(point.x, point.y)
        if z is None:
            continue
        ret = dedans(point + n * 0.8)
        if ret:
            d = depuis_rue(point, z)
            if not d:
                continue
            point, n = d
        retournees += ret
        if not ret:
            pris.append(point)
        # vitrine d'origine cachée dans le mur : on la refait du côté rue
        if nom and not deja_fait(point) and not (ret and any((point - a).length < 2.6 for a in pris)) and enseigne(nom[:28], point, n, ret):
            if ret:
                pris.append(point)
            sur38 += 1
            noms_poses.add((nom[:28], int(point.x // 40), int(point.y // 40)))
    print("RAPPORT vitrines d'origine tournées vers l'intérieur", retournees, "sur", len(vitrines), flush=True)
    for p, nom in pois:
        if deja_fait(p) or any((nom, int(p.x // 40) + i, int(p.y // 40) + j) in noms_poses for i in (-1, 0, 1) for j in (-1, 0, 1)):
            continue
        z = sol(p.x, p.y)
        fa = depuis_rue(p, z) if z is not None else None
        if not fa:
            sans += 1
            continue
        point, n = fa
        le_long = Vector((-n.y, n.x))
        for dec in (0.0, 2.7, -2.7, 5.4, -5.4, 8.1, -8.1):
            q = point + le_long * dec
            if any((q - a).length < 2.6 for a in pris):
                continue
            if dec:  # le mur doit continuer là
                h = murs.ray_cast(Vector((q.x + n.x, q.y + n.y, z + 1.5)), Vector((-n.x, -n.y, 0)), 1.4)
                if h[0] is None:
                    continue
            if enseigne(nom, q, n, True):
                pris.append(q)
                noms_poses.add((nom, int(p.x // 40), int(p.y // 40)))
                neuves += 1
            break
        else:
            sans += 1
    bpy.data.batch_remove(list(plats.values()))
    print("RAPPORT enseignes sur vitrines existantes", sur38, "nouvelles devantures", neuves, "sans façade libre", sans, flush=True)

    metal = couleur("AB metal", (0.14, 0.15, 0.17), 0.4, 0.6)
    toit = couleur("AB toit", (0.25, 0.3, 0.33), 0.3, 0.2)
    anciens = [local(e) for e in json.loads((GEO / "OSM_commune/mobilier.json").read_text())["elements"]
               if e.get("tags", {}).get("amenity") == "shelter" and "lat" in e]
    abris = 0
    for e in json.loads((GEO / "OSM_poi_2027-01-02/poi.json").read_text())["elements"]:
        t = e.get("tags", {})
        g = e if "lat" in e else e.get("center")
        if t.get("amenity") != "shelter" or not g:
            continue
        p = local(g)
        z = sol(p.x, p.y)
        if z is None or any((p - a).length < 8 for a in anciens) or murs.ray_cast(Vector((p.x, p.y, 20000)), Vector((0, 0, -1)))[0] is not None:
            continue
        V, P, I = [], [], []
        for x in (-1.5, 1.5):
            for y in (-0.7, 0.7):
                boite(V, P, I, x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 2.3, 0)
        boite(V, P, I, -1.75, 1.75, -0.95, 0.95, 2.3, 2.42, 1)
        boite(V, P, I, -1.5, 1.5, 0.68, 0.72, 0.4, 2.0, 1)
        fa = facade(p, z, 30.0)
        objet(cols[1], "abri", V, P, I, (metal, toit), (p.x, p.y, z), fa[1] if fa else Vector((0, -1)))
        abris += 1
    print("RAPPORT abris ajoutés", abris, flush=True)
    return sur38 + neuves


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
