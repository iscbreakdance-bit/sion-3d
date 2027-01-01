"""Bouche les endroits où le relief à 10 m dépasse des terrains de sport (losanges clairs) : petits carreaux du même revêtement posés
juste au-dessus. Nouvelle collection seulement. Usage : -- enregistrer ; ou « retouche » dans le contrôle."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from terrains_sport import dedans, terrains  # noqa: E402

NOM = "80_RETOUCHE_TERRAINS"


def poser():
    from commun import maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sol = sol_bvh()
    o = bpy.data.objects["SION_TERRAIN_MODERNE_10m"]
    haut = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    noms = {"soccer": "SPORT gazon", "": "SPORT gazon", "tennis": "SPORT terre battue", "basketball": "SPORT resine rouge",
            "beachvolleyball": "SPORT sable", "equestrian": "SPORT sable", "boules": "SPORT gravier"}
    M = [bpy.data.materials[n] for n in ("SPORT gazon", "SPORT terre battue", "SPORT resine rouge", "SPORT sable", "SPORT gravier")]
    V, F, I = [], [], []

    def releve(p):  # hauteur à dépasser, ou None si le relief à 10 m reste sous le revêtement
        h = haut.ray_cast(Vector((p.x, p.y, 3000)), Vector((0, 0, -1)))[0]
        s = sol(p.x, p.y)
        if h is None or s is None:
            return None, s
        return (h.z + 0.08 if h.z > s + 0.1 else None), s

    for sport, r in terrains():
        m = [x.name for x in M].index(noms.get(sport, "SPORT resine rouge"))
        x = min(p.x for p in r)
        while x < max(p.x for p in r):
            y = min(p.y for p in r)
            while y < max(p.y for p in r):
                coins = [Vector((x + a, y + b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                if all(dedans(q, r) for q in coins):
                    rel = [releve(q) for q in coins]
                    if any(h is not None for h, _ in rel) and all(s is not None for _, s in rel):
                        n = len(V)
                        V += [(q.x, q.y, max(h or 0, s + 0.14)) for q, (h, s) in zip(coins, rel)]
                        F.append([n, n + 1, n + 2, n + 3])
                        I.append(m)
                y += 1.0
            x += 1.0
    if F:
        maillage(col, "SPORT_retouches", V, F, M, I)
    print("RAPPORT retouche : carreaux", len(F), flush=True)
    return len(F)


if __name__ == "__main__":
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
