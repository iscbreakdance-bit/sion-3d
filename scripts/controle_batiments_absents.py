"""LECTURE SEULE (rien n'est enregistré). Pour chaque emprise OSM de 07_SUIVI/carte_progression/batiments.csv,
mesure dans SION_3D.blend la part couverte par un volume de bâtiment (03 et 44), par tir de rayons verticaux.
Écrit 07_SUIVI/carte_progression/controle_blend.csv. Relancer ensuite carte_progression.py.
Usage : sh 06_SCRIPTS/blender.sh 06_SCRIPTS/controle_batiments_absents.py   (session Blender seulement)"""
import csv, json
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

R = Path(__file__).resolve().parent.parent


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
            d = not d
    return d


voulus = {int(l["id_osm"]) for l in csv.DictReader(open(R / "07_SUIVI/carte_progression/batiments.csv", encoding="utf-8"))}
v, f = [], []
for nom in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS", "50_STADE_TOURBILLON"):  # 50 : tribunes remodelées
    for o in bpy.data.collections[nom].all_objects:
        if o.type != "MESH":
            continue
        n0, m = len(v), o.matrix_world
        v.extend(m @ s.co for s in o.data.vertices)
        f.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
bvh = BVHTree.FromPolygons(v, f)

lignes = []
for e in json.loads((R / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
    if e.get("id") not in voulus or "geometry" not in e:
        continue
    r = [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
    xs, ys = [p.x for p in r], [p.y for p in r]
    pts = [Vector((min(xs) + (max(xs) - min(xs)) * (i + 0.5) / 6, min(ys) + (max(ys) - min(ys)) * (j + 0.5) / 6))
           for i in range(6) for j in range(6)]
    pts = [p for p in pts if dedans(p, r)] or [sum(r, Vector((0, 0))) / len(r)]
    hit = sum(bvh.ray_cast(Vector((p.x, p.y, 3000)), Vector((0, 0, -1)))[0] is not None for p in pts)
    lignes.append((e["id"], round(hit / len(pts), 2)))

with open(R / "07_SUIVI/carte_progression/controle_blend.csv", "w", newline="", encoding="utf-8") as sortie:
    w = csv.writer(sortie)
    w.writerow(["id_osm", "part_couverte"])
    w.writerows(lignes)
print("RAPPORT contrôle bâtiments", len(lignes), "emprises,", sum(c <= 0.15 for _, c in lignes), "sans volume")
