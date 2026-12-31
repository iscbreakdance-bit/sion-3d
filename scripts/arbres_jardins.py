"""Remplace les pyramides vertes « Vegetation_zones_vertes_orthophoto » (positions tirées de la photo aérienne) par des
instances des arbres existants (Arbre_feuillu, Arbuste) : même place, même hauteur. L'ancien objet est masqué, pas supprimé.
Aucune instance dans une emprise de bâtiment OSM. L'espèce n'est pas connue : modèle générique.
Relançable (objets « arbre_jardin » refaits), enregistre. À relancer après nature_mobilier.py. © swisstopo · © OpenStreetMap contributors."""
import json, math, random, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer, ilots
from largeur_rue import local

src = bpy.data.objects["Vegetation_zones_vertes_orthophoto"]
col = bpy.data.collections["19_NATURE_MOBILIER"]
bpy.data.batch_remove([o for o in col.objects if o.name.startswith("arbre_jardin")])
me = src.data
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3) @ np.array(src.matrix_world.to_3x3()).T + np.array(src.matrix_world.translation)
groupes = {}
for p, g in zip(me.polygons, ilots(me)):
    groupes.setdefault(int(g), set()).update(p.vertices)

grille = {}
for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
    if e["type"] != "way" or "geometry" not in e or e.get("tags", {}).get("building") in (None, "no", "roof"): continue
    r = [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
    if len(r) < 3: continue
    xs, ys = [p[0] for p in r], [p[1] for p in r]
    for i in range(int(min(xs) // 25), int(max(xs) // 25) + 1):
        for j in range(int(min(ys) // 25), int(max(ys) // 25) + 1): grille.setdefault((i, j), []).append(r)


def dans(x, y, r):
    d = False
    for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: d = not d
    return d


def hauteur(m):
    z = [v.co.z for v in m.vertices]
    return max(z)


feuillu, arbuste = bpy.data.meshes["Arbre_feuillu"], bpy.data.meshes["Arbuste"]
HF, HA = hauteur(feuillu), hauteur(arbuste)
rng = random.Random(1912)
poses, refuses, hs = [0, 0], 0, []
for idx in groupes.values():
    p = co[list(idx)]
    z0, h = float(p[:, 2].min()), float(np.ptp(p[:, 2]))
    x, y = float(p[:, 0].mean()), float(p[:, 1].mean())
    if h < 0.5: continue
    if any(dans(x, y, r) for r in grille.get((int(x // 25), int(y // 25)), ())):
        refuses += 1; continue
    grand = h >= 3.5
    e = h / (HF if grand else HA)
    o = bpy.data.objects.new("arbre_jardin", feuillu if grand else arbuste)
    o.matrix_world = Matrix.LocRotScale(Vector((x, y, z0)), Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z"),
                                        (e * rng.uniform(0.9, 1.2), e * rng.uniform(0.9, 1.2), e))
    col.objects.link(o); poses[0 if grand else 1] += 1; hs.append(h)
src.hide_render = True
src.hide_viewport = True
hs.sort()
print("RAPPORT pyramides", len(groupes), "arbres", poses[0], "arbustes", poses[1], "dans un bâtiment", refuses,
      "hauteur médiane", round(hs[len(hs) // 2], 1) if hs else None, "max", round(hs[-1], 1) if hs else None)
enregistrer()
print("RAPPORT enregistré")
