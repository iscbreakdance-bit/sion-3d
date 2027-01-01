"""Compléments tirés des données déjà présentes (© contributeurs OpenStreetMap, ODbL ; © swisstopo), chacun dans sa collection :
108_AEROPORT_MARQUAGES (piste, voies de circulation, héliports : marquage aviation courant, ESTIMÉ), 109_HANGARS_PORTES (grande porte
ESTIMÉE sur le mur tourné vers la piste), 110_JARDINS_PARCS (arbustes ESTIMÉS dans les jardins et parcs hors centre),
111_BOITES_LIVRES (positions OSM). Usage : -- enregistrer ; ou « v11 » dans le contrôle."""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
OSM = ICI.parent / "03_GEODATA" / "OSM_commune"


def lire(nom):
    return json.loads((OSM / nom).read_text())["elements"]


def poser():
    from commun import couleur, maillage, sol_bvh
    from quartier_balcons import local

    sol = sol_bvh()
    noms = ("108_AEROPORT_MARQUAGES", "109_HANGARS_PORTES", "110_JARDINS_PARCS", "111_BOITES_LIVRES")
    assert not any(bpy.data.collections.get(n) for n in noms)
    cols = {}
    for n in noms:
        cols[n] = bpy.data.collections.new(n)
        bpy.context.scene.collection.children.link(cols[n])
    V, F, I = [], [], []

    def z(p):
        h = sol(p.x, p.y)
        return None if h is None else h + 0.12

    def bande(a, b, largeur, m, pas=3.0):
        """trait peint de a vers b, plaqué au sol"""
        d = b - a
        L = d.length
        if L < 0.05:
            return
        u = d / L
        w = Vector((-u.y, u.x)) * largeur / 2
        n = max(1, int(L / pas + 0.999))
        for i in range(n):
            p, q = a + u * (L * i / n), a + u * (L * (i + 1) / n)
            pts = (p - w, q - w, q + w, p + w)
            hs = [z(x) for x in pts]
            if any(h is None for h in hs):
                continue
            k = len(V)
            V.extend(Vector((x.x, x.y, h)) for x, h in zip(pts, hs))
            F.append([k, k + 1, k + 2, k + 3])
            I.append(m)

    sols = lire("sol.json")
    pistes = [(e["tags"], [local(g) for g in e["geometry"]]) for e in sols
              if e.get("tags", {}).get("aeroway") == "runway" and e.get("geometry") and e["tags"].get("surface") == "asphalt"]
    tous = [p for _, r in pistes for p in r]
    seuils = max(((a, b) for a in tous for b in tous), key=lambda s: (s[1] - s[0]).length)
    ouest, est = sorted(seuils, key=lambda p: p.x)
    u = (est - ouest).normalized()
    w = Vector((-u.y, u.x))
    L = (est - ouest).length
    for cote in (-18.5, 18.5):
        bande(ouest + w * cote, est + w * cote, 0.9, 0)
    s = 90.0
    while s < L - 90:
        bande(ouest + u * s, ouest + u * (s + 30), 0.9, 0)
        s += 50.0
    voies = 0
    for e in sols:
        t = e.get("tags", {})
        if t.get("aeroway") == "taxiway" and e.get("geometry") and len(e["geometry"]) > 1:
            r = [local(g) for g in e["geometry"]]
            for a, b in zip(r, r[1:]):
                bande(a, b, 0.35, 1)
            voies += 1
    helis = 0
    for e in sols:
        if e.get("tags", {}).get("aeroway") != "helipad" or not e.get("geometry") or len(e["geometry"]) < 4:
            continue
        r = [local(g) for g in e["geometry"]]
        c = sum(r[:-1], Vector((0, 0))) / (len(r) - 1)
        rayon = max((p - c).length for p in r)
        for a, b in zip(r, r[1:]):
            bande(a, b, 0.4, 1)
        t = min(rayon * 0.45, 4.0)
        for dx in (-t * 0.6, t * 0.6):
            bande(c + Vector((dx, -t)), c + Vector((dx, t)), 0.6, 0)
        bande(c + Vector((-t * 0.6, 0)), c + Vector((t * 0.6, 0)), 0.6, 0)
        helis += 1
    maillage(cols[noms[0]], "AERO_marquages", V, F, [couleur("AERO blanc", (0.75, 0.75, 0.72), 0.7), couleur("AERO jaune", (0.65, 0.42, 0.02), 0.7)], I)
    print("RAPPORT aéroport : piste", round(L), "m, voies", voies, "héliports", helis, "quadrilatères", len(F), flush=True)

    # portes des hangars
    S, Fa = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type == "MESH" and not o.hide_render:
                base = len(S)
                S.extend(o.matrix_world @ v.co for v in o.data.vertices)
                Fa.extend([base + i for i in p.vertices] for p in o.data.polygons)
    bati = BVHTree.FromPolygons(S, Fa)
    V, F = [], []
    I = []
    portes = 0
    for e in lire("batiments_tous.json"):
        t = e.get("tags", {})
        if not (t.get("aeroway") == "hangar" or t.get("building") == "hangar") or len(e.get("geometry", [])) < 4:
            continue
        r = [local(g) for g in e["geometry"]][:-1]
        aire = sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2
        if abs(aire) < 150:
            continue
        if aire < 0:
            r.reverse()
        c = sum(r, Vector((0, 0))) / len(r)
        vers = min((ouest + u * k for k in range(0, int(L), 25)), key=lambda p: (p - c).length) - c
        cands = []
        for a, b in zip(r, r[1:] + r[:1]):
            l = (b - a).length
            if l < 9:
                continue
            d = (b - a) / l
            n = Vector((d.y, -d.x))
            cands.append((n.dot(vers.normalized()) + l / 200, a, d, n, l))
        if not cands:
            continue
        _, a, d, n, l = max(cands, key=lambda x: x[0])
        m = a + d * l / 2
        pied = sol(m.x + n.x, m.y + n.y)
        if pied is None:
            continue
        o = m + n * 4
        hit = bati.ray_cast(Vector((o.x, o.y, pied + 2.0)), Vector((-n.x, -n.y, 0)), 7.0)[0]
        if hit is None:
            continue
        large = min(l * 0.75, 24.0)
        haut = bati.ray_cast(Vector((hit.x - n.x * 0.5, hit.y - n.y * 0.5, 3000)), Vector((0, 0, -1)))[0]
        h = 5.0 if haut is None else max(3.0, min(6.5, haut.z - pied - 1.0))
        ref = Vector((hit.x, hit.y)) + n * 0.06
        vantaux = max(2, int(large // 4))
        for i in range(vantaux):
            s0 = -large / 2 + large * i / vantaux + 0.06
            s1 = -large / 2 + large * (i + 1) / vantaux - 0.06
            k = len(V)
            p0, p1 = ref + d * s0, ref + d * s1
            V.extend([Vector((p0.x, p0.y, pied)), Vector((p1.x, p1.y, pied)), Vector((p1.x, p1.y, pied + h)), Vector((p0.x, p0.y, pied + h))])
            F.append([k, k + 1, k + 2, k + 3])
            I.append(i % 2)
        portes += 1
    maillage(cols[noms[1]], "HANGAR_portes", V, F, [couleur("HG porte", (0.22, 0.25, 0.28), 0.6, 0.3), couleur("HG porte claire", (0.30, 0.33, 0.36), 0.6, 0.3)], I)
    print("RAPPORT portes de hangar", portes, flush=True)

    # jardins et parcs hors centre
    modeles = sorted({o.data for o in bpy.data.collections["19_NATURE_MOBILIER"].objects if o.type == "MESH" and o.data.name.startswith("Arbuste")},
                     key=lambda m: m.name)
    assert modeles, "modèle d'arbuste absent"
    hasard = random.Random(110)
    nb, polys = 0, 0
    for e in sols:
        t = e.get("tags", {})
        if e["type"] != "way" or not (t.get("leisure") in ("park", "garden") or t.get("landuse") == "allotments") or len(e.get("geometry", [])) < 4:
            continue
        r = [local(g) for g in e["geometry"]]
        x0, x1, y0, y1 = min(p.x for p in r), max(p.x for p in r), min(p.y for p in r), max(p.y for p in r)
        if abs((x0 + x1) / 2) < 1000 and abs((y0 + y1) / 2) < 1000:
            continue
        aire = abs(sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:]))) / 2
        polys += 1
        voulu, fait = min(60, int(aire / 90) + 1), 0
        for _ in range(voulu * 4):
            if fait >= voulu:
                break
            p = Vector((hasard.uniform(x0, x1), hasard.uniform(y0, y1)))
            dedans = sum((a.y > p.y) != (b.y > p.y) and p.x < a.x + (p.y - a.y) / (b.y - a.y) * (b.x - a.x) for a, b in zip(r, r[1:])) % 2
            h = sol(p.x, p.y)
            if not dedans or h is None or bati.ray_cast(Vector((p.x, p.y, 20000)), Vector((0, 0, -1)))[0] is not None:
                continue
            o = bpy.data.objects.new("jardin_arbuste", hasard.choice(modeles))
            o.location = (p.x, p.y, h)
            o.scale = (hasard.uniform(0.7, 1.2),) * 3
            o.rotation_euler.z = hasard.uniform(0, 6.28)
            cols[noms[2]].objects.link(o)
            fait += 1
            nb += 1
    print("RAPPORT jardins et parcs", polys, "arbustes", nb, flush=True)

    V, F, I = [], [], []
    boites = 0
    for e in lire("details_rue.json"):
        if e.get("tags", {}).get("amenity") != "public_bookcase" or e["type"] != "node":
            continue
        p = local(e)
        h = sol(p.x, p.y)
        if h is None:
            continue
        for z0, z1, dx, dy, m in ((0.0, 0.5, 0.05, 0.05, 0), (0.5, 1.7, 0.45, 0.2, 1), (1.7, 1.8, 0.55, 0.28, 0)):
            k = len(V)
            V.extend(Vector((p.x + sx * dx, p.y + sy * dy, h + zz)) for zz in (z0, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
            for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                F.append([k + i for i in f])
                I.append(m)
        boites += 1
    if F:
        maillage(cols[noms[3]], "boites_a_livres", V, F, [couleur("BL bois", (0.20, 0.11, 0.05), 0.8), couleur("BL vitre", (0.05, 0.08, 0.10), 0.2)], I)
    print("RAPPORT boîtes à livres", boites, flush=True)
    return nb + portes + helis + boites


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
