"""La parcelle OSM 239883997 (sport=skiing) est en terre sur SWISSIMAGE 2023 : ses faces passent de « SPORT resine rouge » à
« SPORT sable » dans 79_TERRAINS_SPORT. Rien d'autre ne change. Usage : -- enregistrer ; ou « terre » dans le contrôle."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent


def poser():
    from quartier_balcons import local

    r = next([local(g) for g in e["geometry"]] for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/sol.json").read_text())["elements"]
             if e["id"] == 239883997)

    def dans(x, y):
        d = False
        for a, b in zip(r, r[1:] + r[:1]):
            if (a.y > y) != (b.y > y) and x < a.x + (y - a.y) / (b.y - a.y) * (b.x - a.x):
                d = not d
        return d

    n = 0
    for o in bpy.data.collections["79_TERRAINS_SPORT"].all_objects:
        if o.type != "MESH":
            continue
        noms = [m.name if m else "" for m in o.data.materials]
        if "SPORT resine rouge" not in noms or "SPORT sable" not in noms:
            continue
        rouge, sable = noms.index("SPORT resine rouge"), noms.index("SPORT sable")
        for p in o.data.polygons:
            c = o.matrix_world @ p.center
            if p.material_index == rouge and dans(c.x, c.y):
                p.material_index = sable
                n += 1
        o.data.update()
    print("RAPPORT faces passées en terre", n, flush=True)
    return n


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
