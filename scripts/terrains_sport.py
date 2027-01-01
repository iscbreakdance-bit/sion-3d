"""Terrains de sport cartographiés : revêtement posé sur le relief, lignes, buts, filets et paniers.
Contours et sports : © contributeurs OpenStreetMap. Couleurs, tracé et équipements ESTIMÉS. Nouvelle collection seulement.
Usage : -- enregistrer ; ou « sports » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "79_TERRAINS_SPORT"
GEO = ICI.parent / "03_GEODATA" / "OSM_commune"


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
            d = not d
    return d


def terrains():
    for e in json.loads((GEO / "sol.json").read_text())["elements"]:
        t = e.get("tags", {})
        if t.get("leisure") == "pitch" and e.get("geometry"):
            r = [local(g) for g in e["geometry"]][:-1]
            if len(r) >= 3:
                yield t.get("sport", "").split(";")[0], r


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sol = sol_bvh()
    sommets, faces_v = [], []
    for nom in ("03_BATIMENTS_OFFICIELS_3D", "50_STADE_TOURBILLON"):
        c = bpy.data.collections.get(nom)
        for o in (c.all_objects if c else ()):
            if o.type != "MESH" or o.hide_render:
                continue
            base = len(sommets)
            sommets += [o.matrix_world @ v.co for v in o.data.vertices]
            faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    bati = BVHTree.FromPolygons(sommets, faces_v)
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("SPORT gazon", (0.055, 0.17, 0.035), 0.95, 0.06), couleur("SPORT terre battue", (0.33, 0.10, 0.035), 0.95, 0.05),
         couleur("SPORT resine rouge", (0.25, 0.055, 0.035), 0.8, 0.03), couleur("SPORT sable", (0.52, 0.40, 0.22), 1.0, 0.08),
         couleur("SPORT gravier", (0.34, 0.31, 0.26), 1.0, 0.08), couleur("SPORT ligne", (0.8, 0.8, 0.76), 0.7),
         couleur("SPORT metal", (0.65, 0.66, 0.64), 0.4, 0.6), couleur("SPORT filet", (0.05, 0.05, 0.055), 0.8)]
    V, F, I, compte = [], [], [], {}

    def face(pts, m):
        n = len(V)
        V.extend(pts)
        F.append(list(range(n, n + len(pts))))
        I.append(m)

    for sport, r in terrains():
        c = sum(r, Vector((0, 0))) / len(r)
        if sol(c.x, c.y) is None or bati.ray_cast(Vector((c.x, c.y, 3000)), Vector((0, 0, -1)))[0] is not None:
            continue
        a, b = max(zip(r, r[1:] + r[:1]), key=lambda s: (s[1] - s[0]).length)
        u = (b - a).normalized()
        v = Vector((-u.y, u.x))
        us, vs = [p.dot(u) for p in r], [p.dot(v) for p in r]
        u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
        if u1 - u0 < v1 - v0:
            u, v, u0, u1, v0, v1 = v, -u, v0, v1, -u1, -u0
        long_, large = u1 - u0, v1 - v0
        centre = u * (u0 + u1) / 2 + v * (v0 + v1) / 2

        def z(p, dz=0.0):
            s = sol(p.x, p.y)
            return (p.x, p.y, (s if s is not None else sol(c.x, c.y)) + dz)

        revet = {"soccer": 0, "": 0, "equestrian": 3, "tennis": 1, "basketball": 2, "beachvolleyball": 3, "boules": 4}.get(sport, 2)
        pas = max(1.0, long_ / 90)
        for i in range(int(long_ / pas) + 1):
            for j in range(int(large / pas) + 1):
                coins = [u * min(u1, u0 + (i + di) * pas) + v * min(v1, v0 + (j + dj) * pas) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
                if dedans((coins[0] + coins[2]) / 2, r):
                    face([z(q, 0.13) for q in coins], revet)

        def ligne(p, q, large_l=0.1):
            d = q - p
            if d.length < 0.2:
                return
            w = Vector((-d.y, d.x)).normalized() * large_l / 2
            n = int(d.length // 1.5) + 1
            for k in range(n):
                s, t = p + d * (k / n), p + d * ((k + 1) / n)
                face([z(s - w, 0.17), z(t - w, 0.17), z(t + w, 0.17), z(s + w, 0.17)], 5)

        def pt(x, y):  # repère du terrain, origine au centre
            return centre + u * x + v * y

        def poteau(p, h, e=0.05, m=6):
            q = [p + Vector((dx, dy)) for dx, dy in ((-e, -e), (e, -e), (e, e), (-e, e))]
            bas, haut = [z(s) for s in q], [(s.x, s.y, z(p)[2] + h) for s in q]
            for i in range(4):
                face([bas[i], bas[(i + 1) % 4], haut[(i + 1) % 4], haut[i]], m)

        def barre(p, q, h, e=0.08, m=6):
            face([(p.x, p.y, z(p)[2] + h), (q.x, q.y, z(q)[2] + h), (q.x, q.y, z(q)[2] + h + e), (p.x, p.y, z(p)[2] + h + e)], m)

        hl, hw = long_ / 2 - 0.5, large / 2 - 0.5
        if revet in (0, 1, 2) and sport != "equestrian":
            for s, t in (((-hl, -hw), (hl, -hw)), ((hl, -hw), (hl, hw)), ((hl, hw), (-hl, hw)), ((-hl, hw), (-hl, -hw)), ((0, -hw), (0, hw))):
                ligne(pt(*s), pt(*t))
        if sport in ("soccer", "") and long_ > 20:
            rc = min(9.15, hw * 0.4)
            for k in range(28):
                ligne(pt(rc * math.cos(k / 28 * math.tau), rc * math.sin(k / 28 * math.tau)),
                      pt(rc * math.cos((k + 1) / 28 * math.tau), rc * math.sin((k + 1) / 28 * math.tau)))
            but = min(3.66, hw * 0.35)
            for s in (-1, 1):
                sx, sw = min(16.5, long_ * 0.17), min(20.0, hw * 0.75)
                for p_, q_ in (((s * hl, -sw), (s * (hl - sx), -sw)), ((s * (hl - sx), -sw), (s * (hl - sx), sw)), ((s * (hl - sx), sw), (s * hl, sw))):
                    ligne(pt(*p_), pt(*q_))
                for y in (-but, but):
                    poteau(pt(s * hl, y), 2.44, 0.07)
                    poteau(pt(s * (hl + 1.2), y), 1.0, 0.04)
                barre(pt(s * hl, -but), pt(s * hl, but), 2.4, 0.1)
                barre(pt(s * (hl + 1.2), -but), pt(s * (hl + 1.2), but), 1.0)
        elif sport in ("tennis", "beachvolleyball"):
            h = 1.0 if sport == "tennis" else 2.35
            bord = min(hw, 6.0)
            for y in (-bord, bord):
                poteau(pt(0, y), h + 0.15)
            for k in range(6):
                barre(pt(0, -bord), pt(0, bord), (h - 0.9) + k * 0.16, 0.03, 7)
            barre(pt(0, -bord), pt(0, bord), h, 0.07)
        elif sport == "basketball":
            for s in (-1, 1):
                p0 = pt(s * hl, 0)
                poteau(p0, 3.2, 0.08)
                barre(p0 - v * 0.9 - u * s * 0.5, p0 + v * 0.9 - u * s * 0.5, 2.9, 1.05)
                for k in range(10):
                    ang = k / 10 * math.tau
                    centre_h = p0 - u * s * 0.9
                    barre(centre_h + u * 0.23 * math.cos(ang) + v * 0.23 * math.sin(ang),
                          centre_h + u * 0.23 * math.cos(ang + 0.63) + v * 0.23 * math.sin(ang + 0.63), 3.03, 0.03)
        compte[sport or "?"] = compte.get(sport or "?", 0) + 1
    maillage(col, "SPORT_terrains", V, F, M, I)
    print("RAPPORT sports :", compte, "faces", len(F), flush=True)
    return len(F)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
