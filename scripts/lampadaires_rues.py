"""Lampadaires le long des rues habitées de toute la commune (instances du kit), un côté tous les 32 m, là où il n'y en a pas déjà.
Rues : © contributeurs OpenStreetMap. Emplacements des mâts ESTIMÉS. Nouvelle collection seulement.
Usage : -- enregistrer ; ou « lampes » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "78_LAMPADAIRES_RUES"
GEO = ICI.parent / "03_GEODATA"
LARGEUR = {"primary": 9.0, "secondary": 8.0, "tertiary": 7.0, "residential": 5.5, "unclassified": 5.5, "living_street": 5.0}


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def poser():
    from commun import sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    mat = bpy.data.objects["SM_Rue_lampadaire_cone"].data
    sol = sol_bvh()
    bati = set()
    for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]:
        if "building" in e.get("tags", {}) and e.get("geometry"):
            for g in e["geometry"][::3]:
                q = local(g)
                bati.add((int(q.x // 40), int(q.y // 40)))
    pris = {}

    def voisin(p, d):
        cx, cy = int(p.x // 24), int(p.y // 24)
        return any((p - q).length < d for i in (-1, 0, 1) for j in (-1, 0, 1) for q in pris.get((cx + i, cy + j), ()))

    def noter(p):
        pris.setdefault((int(p.x // 24), int(p.y // 24)), []).append(p)

    for o in bpy.data.objects:
        n = o.name.lower()
        if ("lampadaire" in n or "candelabre" in n or "lanterne" in n) and o.users:
            noter(o.matrix_world.translation.xy.copy())
    deja = sum(map(len, pris.values()))
    chaussees = []
    routes = [(e.get("tags", {}), [local(g) for g in e["geometry"]]) for e in
              json.loads((GEO / "Routes_fusion/osm_highway.json").read_text())["elements"]
              if e.get("tags", {}).get("highway") in LARGEUR and e.get("geometry")]
    for t, pts in routes:
        for a, b in zip(pts, pts[1:]):
            chaussees.append((a, b, LARGEUR[t["highway"]] / 2))
    grille = {}
    for a, b, d in chaussees:
        for k in range(int((b - a).length // 10) + 2):
            q = a + (b - a) * min(1.0, k * 10 / max((b - a).length, 0.1))
            grille.setdefault((int(q.x // 30), int(q.y // 30)), []).append((a, b, d))

    def sur_chaussee(p):
        cx, cy = int(p.x // 30), int(p.y // 30)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for a, b, d in grille.get((cx + i, cy + j), ()):
                    ab = b - a
                    s = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-6)))
                    if (p - a - ab * s).length < d + 0.2:
                        return True
        return False

    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    nombre = 0
    for t, pts in routes:
        if t.get("tunnel") or t.get("bridge"):
            continue
        reste = 12.0
        for a, b in zip(pts, pts[1:]):
            L = (b - a).length
            if L < 0.1:
                continue
            u = (b - a) / L
            n = Vector((-u.y, u.x))
            while reste < L:
                p = a + u * reste + n * (LARGEUR[t["highway"]] / 2 + 0.9)
                reste += 32.0
                cx, cy = int(p.x // 40), int(p.y // 40)
                if not any((cx + i, cy + j) in bati for i in (-1, 0, 1) for j in (-1, 0, 1)) or voisin(p, 22) or sur_chaussee(p):
                    continue
                z = sol(p.x, p.y)
                if z is None:
                    continue
                o = bpy.data.objects.new("rue_lampe", mat)
                o.location = (p.x, p.y, z)
                o.rotation_euler.z = math.atan2(-n.y, -n.x)
                col.objects.link(o)
                noter(p)
                nombre += 1
            reste -= L
    print("RAPPORT lampadaires :", nombre, "ajoutés,", deja, "déjà présents", flush=True)
    return nombre


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
