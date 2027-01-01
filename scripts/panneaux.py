"""Panneaux STOP et cédez-le-passage aux emplacements relevés dans OpenStreetMap (© contributeurs OSM), à droite de la chaussée,
face au trafic. Sens : étiquette « direction », sinon vers le bout de voie le plus proche. Décalage latéral et dimensions ESTIMÉS.
Usage : -- enregistrer ; ou « panneaux » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
NOM = "100_PANNEAUX_STOP"
DEMI = {"primary": 4.2, "secondary": 3.8, "tertiary": 3.5, "residential": 3.0, "unclassified": 3.0, "service": 2.2, "living_street": 2.8}


def poser():
    from commun import couleur, maillage, sol_bvh
    from quartier_balcons import local

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    geo = ICI.parent / "03_GEODATA"
    noeuds = [e for e in json.loads((geo / "OSM_commune/details_rue.json").read_text())["elements"]
              if e.get("tags", {}).get("highway") in ("stop", "give_way")]
    index = {}
    for w in json.loads((geo / "Routes_fusion/osm_highway.json").read_text())["elements"]:
        g = w.get("geometry") or []
        for i, p in enumerate(g):
            index.setdefault((round(p["lat"], 7), round(p["lon"], 7)), (w, i))
    sol = sol_bvh()
    M = [couleur("PS mât", (0.35, 0.36, 0.37), 0.45, 0.8), couleur("PS rouge", (0.45, 0.012, 0.012), 0.45),
         couleur("PS blanc", (0.80, 0.80, 0.78), 0.45)]
    V, F, I = [], [], []
    poses, sans_voie = 0, 0

    def plaque(c, droite, avant, points, m, relief):
        k = len(V)
        V.extend(Vector((c.x + droite.x * u + avant.x * relief, c.y + droite.y * u + avant.y * relief, c.z + v)) for u, v in points)
        F.append(list(range(k, k + len(points))))
        I.append(m)

    for e in noeuds:
        trouve = index.get((round(e["lat"], 7), round(e["lon"], 7)))
        if not trouve:
            sans_voie += 1
            continue
        w, i = trouve
        g = [local(p) for p in w["geometry"]]
        sens = e["tags"].get("direction")
        if sens not in ("forward", "backward"):
            avant_l = sum((b - a).length for a, b in zip(g[:i], g[1:i + 1]))
            apres_l = sum((b - a).length for a, b in zip(g[i:], g[i + 1:]))
            sens = "forward" if apres_l <= avant_l else "backward"
        a, b = g[max(i - 1, 0)], g[min(i + 1, len(g) - 1)]
        d = (b - a).normalized() * (1 if sens == "forward" else -1)
        if d.length < 0.5:
            continue
        droite = Vector((d.y, -d.x))
        p = g[i] + droite * (DEMI.get(w.get("tags", {}).get("highway"), 3.0) + 0.5)
        z = sol(p.x, p.y)
        if z is None:
            continue
        face = -d
        u = Vector((-face.y, face.x))
        k = len(V)
        r = 0.035
        V.extend(Vector((p.x + r * math.cos(t), p.y + r * math.sin(t), h)) for h in (z - 0.1, z + 2.5) for t in (0, 1.57, 3.14, 4.71))
        for j in range(4):
            F.append([k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j])
            I.append(0)
        c = Vector((p.x, p.y, z + 2.45))
        if e["tags"]["highway"] == "stop":
            octo = lambda s: [(s * math.cos(math.pi / 8 + j * math.pi / 4), s * math.sin(math.pi / 8 + j * math.pi / 4)) for j in range(8)]
            plaque(c, u, face, octo(0.45), 2, 0.045)
            plaque(c, u, face, octo(0.41), 1, 0.05)
            plaque(c, u, face, [(-0.28, -0.07), (0.28, -0.07), (0.28, 0.07), (-0.28, 0.07)], 2, 0.055)
        else:
            tri = lambda s: [(-s, s * 0.577), (0, -s * 1.155), (s, s * 0.577)]
            plaque(c, u, face, tri(0.55), 1, 0.045)
            plaque(c, u, face, tri(0.38), 2, 0.05)
        poses += 1
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    maillage(col, "panneaux_stop_cedez", V, F, M, indices=I)
    print("RAPPORT panneaux posés", poses, "sans voie", sans_voie, "relevés", len(noeuds), flush=True)
    return poses


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
