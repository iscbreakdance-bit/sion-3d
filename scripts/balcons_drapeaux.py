"""Balcons en fer forgé et drapeaux le long du Grand-Pont (d'après la veille, placement approximatif). Relançable."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, maillage, sol_bvh  # noqa: E402

NOM = "28_BALCONS_DRAPEAUX"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection(NOM)
ici = Path(__file__).resolve().parent
source = (ici / "details_monuments.py").read_text()
exec(source[source.index('BAT = bpy.data.collections'):source.index('# ---------------------------------------------------------------- Cathédrale')])
source = (ici / "apports_veille.py").read_text()
exec(source[source.index('X, Y = Vector'):source.index('def fontaine(')])
for nom, rgb in (("fer", (0.012, 0.012, 0.014)), ("rouge", (0.55, 0.01, 0.01)), ("blanc", (0.8, 0.8, 0.8)),
                 ("dalle", (0.35, 0.32, 0.27))):
    M["bd " + nom] = couleur("Balcon " + nom, rgb, variation=0.05)
sol = sol_bvh()
pave = [v.co.copy() for v in bpy.data.objects["CHEMINS_paves"].data.vertices]
AXE = [Vector((x, y)) for x, y in ((-26, 188), (-24, 215), (-22, 250), (-22, 285), (-18, 315))]
balcons = drapeaux = k = 0
for a, b in zip(AXE, AXE[1:]):
    u2 = (b - a).normalized()
    for i in range(int((b - a).length // 7)):
        p2 = a + u2 * (3.5 + 7 * i)
        q = min(pave, key=lambda v: (v.x - p2.x) ** 2 + (v.y - p2.y) ** 2)
        for cote in (-1, 1):
            k += 1
            d = Vector((u2.y, -u2.x, 0)) * cote
            depart = Vector((p2.x, p2.y, q.z + 6.0))
            hit, normale = MONDE.ray_cast(depart, d, 11)[:2]
            if hit is None:
                continue
            n = Vector((normale.x, normale.y, 0))
            if n.length < 0.5:
                continue
            n.normalize()
            if n.dot(d) > 0:
                n = -n
            u = Vector((-n.y, n.x, 0))
            # Le mur doit continuer sur la largeur du balcon.
            if any(MONDE.ray_cast(hit + u * s + n * 0.5, -n, 0.9)[0] is None for s in (-1.1, 1.1)):
                continue
            if k % 3 == 0:
                boite(M["bd fer"], hit + n * 0.9 + HAUT * 0.6, u, n, 0.07, 0.07, 1.9)
                boite(M["bd rouge"], hit + n * 1.45 - HAUT * 0.15, n, u, 0.85, 1.3, 0.04)
                boite(M["bd blanc"], hit + n * 1.45 - HAUT * 0.15, n, u, 0.5, 0.17, 0.06)
                boite(M["bd blanc"], hit + n * 1.45 - HAUT * 0.15, n, u, 0.17, 0.5, 0.06)
                drapeaux += 1
            elif k % 3 == 1:
                pied = hit - HAUT * 1.0
                boite(M["bd dalle"], pied + n * 0.35, u, n, 2.4, 0.12, 0.7)
                boite(M["bd fer"], pied + n * 0.68 + HAUT * 1.05, u, n, 2.4, 0.05, 0.05)
                for j in range(13):
                    boite(M["bd fer"], pied + u * (-1.18 + j * 0.197) + n * 0.68 + HAUT * 0.55, u, n, 0.03, 1.0, 0.03)
                balcons += 1
for mat, (v, f) in sacs.items():
    maillage(col, "BD_" + mat.name, v, f, [mat])
enregistrer()
print("RAPPORT balcons", balcons, "drapeaux", drapeaux)
