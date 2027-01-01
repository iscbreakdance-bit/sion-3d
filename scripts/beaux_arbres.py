"""Arbres plus crédibles : les quelques maillages partagés (feuillu, sapin, arbuste) reçoivent une forme en plusieurs houppes, même hauteur,
même largeur, mêmes matériaux ; toutes les instances en profitent. Les anciennes formes sont gardées (maillages « ancien_… »).
Usage : -- enregistrer ; ou « beauxarbres » dans le contrôle."""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ICI = Path(__file__).resolve().parent


def forme(genre, haut, large, graine):
    """Maillage en mémoire : faces de feuillage (indice 0) et tronc (indice 1)."""
    rng = random.Random(graine)
    bm = bmesh.new()

    def houppe(c, rx, rz):
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(c))
        for v in ret["verts"]:
            d = v.co - c
            j = 1 + rng.uniform(-0.28, 0.22)
            v.co = c + Vector((d.x * rx * j, d.y * rx * j, d.z * rz * j))

    def anneau(z, r, n, tour, bruit):
        return [bm.verts.new((r * (1 + rng.uniform(-bruit, bruit)) * math.cos(math.tau * (i + tour) / n),
                              r * (1 + rng.uniform(-bruit, bruit)) * math.sin(math.tau * (i + tour) / n),
                              z + rng.uniform(-bruit, bruit) * 0.25)) for i in range(n)]

    def tronc(z1, r0, r1, n=6):
        a, b = anneau(-0.3, r0, n, 0, 0.0), anneau(z1, r1, n, 0, 0.0)
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).material_index = 1

    if genre == "sapin":
        tronc(haut * 0.3, large * 0.09, large * 0.06)
        etages = 5
        for k in range(etages):
            z = haut * (0.17 + 0.145 * k)
            bas = anneau(z, large * (1.0 - 0.15 * k), 9, 0.5 * (k % 2), 0.16)
            pointe = bm.verts.new((0, 0, min(haut, z + haut * 0.27)))
            centre = bm.verts.new((0, 0, z + haut * 0.04))
            for i in range(9):
                bm.faces.new((bas[i], bas[(i + 1) % 9], pointe))
                bm.faces.new((bas[(i + 1) % 9], bas[i], centre))
    else:
        bas = genre == "arbuste"
        tronc(haut * (0.2 if bas else 0.45), large * 0.09, large * 0.05)
        zc = haut * (0.55 if bas else 0.66)
        houppe(Vector((0, 0, zc)), large * 0.72, haut * (0.40 if bas else 0.30))
        for k in range(4 if bas else 6):
            a = math.tau * k / (4 if bas else 6) + rng.uniform(-0.3, 0.3)
            houppe(Vector((math.cos(a) * large * 0.52, math.sin(a) * large * 0.52, zc + rng.uniform(-0.14, 0.1) * haut)),
                   large * rng.uniform(0.38, 0.5), haut * rng.uniform(0.13, 0.2))
        houppe(Vector((0, 0, haut * 0.86)), large * 0.45, haut * 0.14)
    return bm


def poser():
    faits = []
    for me in list(bpy.data.meshes):
        base = me.name.split(".")[0]
        if base not in ("Arbre_feuillu", "Arbre_sapin", "Arbuste") or not me.users or len(me.materials) < 2:
            continue
        assert "ancien_" + me.name not in bpy.data.meshes, "déjà fait"
        haut = max(v.co.z for v in me.vertices)
        large = max(math.hypot(v.co.x, v.co.y) for v in me.vertices)
        ancien = me.copy()
        ancien.name = "ancien_" + me.name
        ancien.use_fake_user = True
        genre = {"Arbre_feuillu": "feuillu", "Arbre_sapin": "sapin", "Arbuste": "arbuste"}[base]
        bm = forme(genre, haut, large, len(faits) + 7)
        bm.to_mesh(me)
        bm.free()
        me.update()
        faits.append((me.name, me.users, len(me.polygons)))
    print("RAPPORT beaux arbres (maillage, instances, faces) :", faits, flush=True)
    autres = sorted({o.data.name for o in bpy.data.collections["19_NATURE_MOBILIER"].objects
                     if o.type == "MESH" and o.name.lower().startswith("arbre")} - {f[0] for f in faits})
    print("RAPPORT autres maillages d'arbres non touchés :", autres[:10], len(autres), flush=True)
    return len(faits)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
