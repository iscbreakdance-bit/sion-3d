"""Ajouts « en gros » : rangées de tombes dans les cimetières d'OpenStreetMap, pylônes et mâts aux points cartographiés.
Emplacements réels ; formes, dimensions et disposition des tombes ESTIMÉES. Nouvelle collection seulement.
© contributeurs OpenStreetMap (ODbL). Usage : -- enregistrer ; ou importé par controle_enregistre.py (« cimetieres »)."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
NOM = "72_CIMETIERES_PYLONES"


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


def maillage_seul(nom, boites, mat):
    V, F = [], []
    for (x0, y0, z0), (x1, y1, z1) in boites:
        n = len(V)
        V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F += [[n + i for i in f] for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(V, [], F)
    me.materials.append(mat)
    return me


def poser():
    from commun import couleur, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sol = sol_bvh()
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    pierre = couleur("TOMBE pierre", (0.42, 0.40, 0.37), 0.85, 0.08)
    acier = couleur("PYLONE acier", (0.28, 0.30, 0.31), 0.45, 0.6)
    tombe = maillage_seul("tombe", [((-0.4, -0.9, -0.1), (0.4, 0.9, 0.12)), ((-0.32, 0.72, 0.1), (0.32, 0.88, 0.95))], pierre)

    def objet(nom, me, pos, angle=0.0):
        o = bpy.data.objects.new(nom, me)
        o.location, o.rotation_euler.z = pos, angle
        col.objects.link(o)
        return o

    racine = ICI.parent / "03_GEODATA/OSM_commune"
    tombes = 0
    for e in json.loads((racine / "sol.json").read_text())["elements"]:
        t = e.get("tags", {})
        if t.get("landuse") != "cemetery" or "geometry" not in e:
            continue
        r = [local(g) for g in e["geometry"]][:-1]
        if len(r) < 3:
            continue
        a, b = max(zip(r, r[1:] + r[:1]), key=lambda s: (s[1] - s[0]).length)
        angle = math.atan2(b.y - a.y, b.x - a.x)
        u, v = Vector((math.cos(angle), math.sin(angle))), Vector((-math.sin(angle), math.cos(angle)))
        us, vs = [p.dot(u) for p in r], [p.dot(v) for p in r]
        for i in range(int((max(us) - min(us)) / 1.3) + 1):
            for j in range(int((max(vs) - min(vs)) / 2.8) + 1):
                if i % 9 == 8:  # allée
                    continue
                p = u * (min(us) + 1.3 * i) + v * (min(vs) + 2.8 * j)
                if not all(dedans(p + d, r) for d in (u * 2, -u * 2, v * 2, -v * 2)):
                    continue
                z = sol(p.x, p.y)
                if z is not None:
                    objet("tombe", tombe, (p.x, p.y, z), angle)
                    tombes += 1

    def treillis(h, pied, tete):
        boites = []
        niveaux = 10
        for k in range(niveaux):
            z0, z1 = h * k / niveaux, h * (k + 1) / niveaux
            d = pied + (tete - pied) * k / niveaux
            for sx in (-1, 1):
                for sy in (-1, 1):
                    boites.append(((sx * d - 0.09, sy * d - 0.09, z0), (sx * d + 0.09, sy * d + 0.09, z1)))
            for s in (-1, 1):
                boites.append(((-d, s * d - 0.05, z1 - 0.1), (d, s * d + 0.05, z1)))
                boites.append(((s * d - 0.05, -d, z1 - 0.1), (s * d + 0.05, d, z1)))
        for z, large in ((h * 0.78, 7.0), (h * 0.9, 6.0), (h - 0.2, 4.0)):  # consoles
            boites.append(((-large, -0.15, z), (large, 0.15, z + 0.2)))
        return boites

    pylone = maillage_seul("pylone", treillis(32.0, 2.6, 0.6), acier)
    mat_ant = maillage_seul("mat", [((-0.18, -0.18, 0), (0.18, 0.18, 20)), ((-0.6, -0.1, 18), (0.6, 0.1, 19.4))], acier)
    poteaux = 0
    for f in ("details_rue.json", "arbres_points.json"):
        for e in json.loads((racine / f).read_text())["elements"]:
            t = e.get("tags", {})
            me = pylone if t.get("power") == "tower" else mat_ant if t.get("man_made") == "mast" else None
            if me is None or e.get("type") != "node":
                continue
            p = local(e)
            z = sol(p.x, p.y)
            if z is not None:
                objet(me.name, me, (p.x, p.y, z - 0.2))
                poteaux += 1
    print("RAPPORT cimetières : tombes", tombes, "pylônes et mâts", poteaux, flush=True)
    return len(col.objects)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
