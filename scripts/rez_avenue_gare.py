"""Rez-de-chaussée de l'avenue de la Gare : vitrines, portes, stores et enseignes des commerces cartographiés, posés sur les murs
qui regardent la rue (trouvés par lancer de rayons depuis l'axe). Noms et positions des commerces : © contributeurs OpenStreetMap.
Dimensions, teintes et disposition ESTIMÉES. Nouvelle collection seulement. Usage : -- enregistrer ; ou « avenue » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "75_REZ_AVENUE_GARE"
GEO = ICI.parent / "03_GEODATA"


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sommets, faces_v = [], []
    for nom in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[nom].all_objects:
            if o.type != "MESH" or o.hide_render:
                continue
            base = len(sommets)
            sommets += [o.matrix_world @ v.co for v in o.data.vertices]
            faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    volume = BVHTree.FromPolygons(sommets, faces_v)
    sol = sol_bvh()
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("AG vitre", (0.02, 0.03, 0.04), 0.1), couleur("AG cadre sombre", (0.05, 0.05, 0.055), 0.4, 0.5),
         couleur("AG pierre", (0.42, 0.38, 0.31), 0.85, 0.08), couleur("AG store bordeaux", (0.16, 0.015, 0.02), 0.8),
         couleur("AG store bleu", (0.02, 0.05, 0.14), 0.8), couleur("AG store vert", (0.02, 0.1, 0.06), 0.8),
         couleur("AG store creme", (0.55, 0.47, 0.3), 0.8), couleur("AG enseigne fond", (0.03, 0.03, 0.035), 0.5),
         couleur("AG lettres", (0.85, 0.83, 0.76), 0.6)]
    commerces = []
    for e in json.loads((GEO / "OSM_commune/details_rue.json").read_text())["elements"]:
        t = e.get("tags", {})
        if e["type"] == "node" and t.get("name") and ("shop" in t or t.get("amenity") in ("restaurant", "cafe", "bar", "bank", "pharmacy")):
            commerces.append((local(e), t["name"]))
    axes = [[local(g) for g in e["geometry"]] for e in json.loads((GEO / "Routes_fusion/osm_highway.json").read_text())["elements"]
            if e.get("tags", {}).get("name") == "Avenue de la Gare" and e.get("geometry")]
    V, F, I, poses, textes, pris = [], [], [], [], [], set()

    def face(pts, m):
        n = len(V)
        V.extend(pts)
        F.append(list(range(n, n + len(pts))))
        I.append(m)

    for axe in axes:
        for a, b in zip(axe, axe[1:]):
            L = (b - a).length
            if L < 0.5:
                continue
            u = (b - a) / L
            for i in range(int(L / 3.2) + 1):
                p = a + u * min(L, 1.6 + 3.2 * i)
                z = sol(p.x, p.y)
                if z is None:
                    continue
                for cote in (1, -1):
                    d = Vector((-u.y * cote, u.x * cote, 0))
                    hit, nor = volume.ray_cast(Vector((p.x, p.y, z + 1.6)), d, 28)[:2]
                    if hit is None or abs(nor.z) > 0.3:
                        continue
                    n = Vector((nor.x, nor.y, 0)).normalized()
                    if n.dot(d) > 0:
                        n = -n
                    if -n.dot(d) < 0.6 or any((hit.xy - q).length < 2.9 for q in poses):
                        continue
                    s = Vector((-n.y, n.x, 0))
                    # le mur doit continuer sur toute la largeur de la baie
                    bords = [volume.ray_cast(hit + s * k + n * 1.0 + Vector((0, 0, 0)), -n, 1.6)[0] for k in (-1.45, 1.45)]
                    if any(h is None for h in bords):
                        continue
                    sol_mur = sol(hit.x + n.x, hit.y + n.y)
                    if sol_mur is None:
                        continue
                    poses.append(hit.xy.copy())
                    rang = len(poses)

                    def pt(x, h, av):
                        q = hit + s * x + n * av
                        return (q.x, q.y, sol_mur + h)

                    def quad(x0, x1, h0, h1, av, m):
                        face([pt(x0, h0, av), pt(x1, h0, av), pt(x1, h1, av), pt(x0, h1, av)], m)

                    quad(-1.6, 1.6, -0.2, 3.6, 0.26, 2)  # habillage de pierre
                    porte = rang % 5 == 0
                    x0, x1 = (-0.65, 0.65) if porte else (-1.3, 1.3)
                    quad(x0 - 0.08, x1 + 0.08, 0.0, 2.75, 0.27, 1)
                    quad(x0, x1, 0.05 if porte else 0.4, 2.65, 0.28, 0)
                    for x in ([0.0] if porte else [-0.45, 0.45]):
                        quad(x - 0.025, x + 0.025, 0.05 if porte else 0.4, 2.65, 0.29, 1)
                    proche = min(commerces, key=lambda c: (c[0] - hit.xy).length, default=None)
                    nom = proche[1] if proche and (proche[0] - hit.xy).length < 9 else None
                    if nom and not porte and rang % 2 == 0:
                        m = 3 + (sum(map(ord, nom)) % 4)  # store incliné
                        face([pt(-1.45, 2.95, 0.3), pt(1.45, 2.95, 0.3), pt(1.45, 2.55, 1.35), pt(-1.45, 2.55, 1.35)], m)
                        face([pt(-1.45, 2.55, 1.35), pt(1.45, 2.55, 1.35), pt(1.45, 2.35, 1.35), pt(-1.45, 2.35, 1.35)], m)
                    if nom and nom not in pris:
                        pris.add(nom)
                        quad(-1.45, 1.45, 3.05, 3.5, 0.3, 7)
                        textes.append((nom, Vector(pt(0, 3.27, 0.32)), n))
    maillage(col, "AG_rez", V, F, M, I)
    for nom, pos, n in textes:
        c = bpy.data.curves.new("ag_txt", "FONT")
        c.body, c.align_x, c.align_y = nom[:28], "CENTER", "CENTER"
        c.size = min(0.32, 4.4 / max(1, len(c.body)))
        c.materials.append(M[8])
        o = bpy.data.objects.new("enseigne " + nom[:28], c)
        o.location = pos
        o.rotation_euler = (math.radians(90), 0, math.atan2(n.x, -n.y))
        col.objects.link(o)
    print("RAPPORT avenue : baies", len(poses), "enseignes", len(textes), flush=True)
    return len(poses)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
