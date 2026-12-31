"""Retire les arbres de 19_NATURE_MOBILIER qui se trouvent posés sur l'eau ou sur la voie ferrée de 29_OSM_COMMUNE
(rayon vertical < 3 m de la surface). Compte d'abord les noms. Enregistre seulement s'il y a quelque chose à retirer."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402

cibles = [o for o in bpy.data.collections["29_OSM_COMMUNE"].objects
          if o.name in ("OSM_eau_lignes", "OSM_eau_surfaces", "OSM_voie_ferree")]
V, F = [], []
for o in cibles:
    b = len(V)
    V += [o.matrix_world @ v.co for v in o.data.vertices]
    F += [[b + i for i in p.vertices] for p in o.data.polygons]
bvh = BVHTree.FromPolygons(V, F)
col = bpy.data.collections["19_NATURE_MOBILIER"]
noms = Counter(re.sub(r"[\._ ]?\d+$", "", o.name) for o in col.objects)
print("RAPPORT noms", noms.most_common(12))
motif = re.compile(r"arbre|tree|conif|feuillu|buisson|haie", re.I)
# axes des voies OSM (hors tunnels) : les rails visibles ne coïncident pas tous avec le ruban OSM_voie_ferree
def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


grille = {}
for el in json.loads((Path(__file__).resolve().parent.parent / "03_GEODATA/OSM_commune/rail.json").read_text())["elements"]:
    t = el.get("tags", {})
    if t.get("railway") not in ("rail", "siding", "light_rail", "narrow_gauge") or t.get("tunnel"):
        continue
    pts = [local(g["lat"], g["lon"]) for g in el.get("geometry", [])]
    for a, b in zip(pts, pts[1:]):
        for k in range(int((b - a).length // 10) + 2):
            c = a.lerp(b, min(1, k * 10 / max((b - a).length, 0.01)))
            grille.setdefault((int(c.x // 20), int(c.y // 20)), set()).add((a.to_tuple(), b.to_tuple()))


def sur_voie(p):
    i, j = int(p.x // 20), int(p.y // 20)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for a, b in grille.get((i + di, j + dj), ()):
                c, f = geometry.intersect_point_line(p, Vector(a), Vector(b))
                c = Vector(a) if f < 0 else Vector(b) if f > 1 else c
                if (p - c).length < 3.0:
                    return True
    return False


sup = []
for o in col.objects:
    if not motif.search(o.name):
        continue
    p = o.matrix_world.translation
    h = bvh.ray_cast(Vector((p.x, p.y, p.z + 60)), Vector((0, 0, -1)), 120)[0]
    if sur_voie(p.xy) or (h is not None and abs(h.z - p.z) < 3.0):
        sup.append(o)
print("RAPPORT à retirer", len(sup))
if sup:
    bpy.data.batch_remove(sup)
    enregistrer()
    print("RAPPORT enregistré")
