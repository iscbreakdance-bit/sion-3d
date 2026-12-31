"""Retire sols, escaliers, cloisons et portes de la maison (empreinte OSM) qui contient chaque point donné : maisons ouvertes
ou avec passage, où l'intérieur inventé se voit de la rue. À relancer après interieurs.py. Enregistre.
Usage : retirer_interieur.py <x,y> [<x,y> …]"""
import json, sys
from pathlib import Path
import bmesh, bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))

def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: d = not d
    return d

cibles = [Vector(tuple(map(float, a.split(",")))) for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"]
rings = []
for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
    if e["type"] == "way" and "geometry" in e:
        r = [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
        if len(r) > 2 and any(dedans(c, r) for c in cibles): rings.append(r)
print("RAPPORT maisons trouvées", len(rings))
for nom in ("INT_PLANCHERS", "INT_ESCALIERS", "INT_CLOISONS", "INT_PORTES"):
    o = bpy.data.objects[nom]; mw = o.matrix_world
    bm = bmesh.new(); bm.from_mesh(o.data)
    f = [f for f in bm.faces if any(dedans((mw @ f.calc_center_median()).xy, r) for r in rings)]
    bmesh.ops.delete(bm, geom=f, context="FACES"); bm.to_mesh(o.data); bm.free()
    print("RAPPORT", nom, "faces retirées", len(f))
if rings: enregistrer(); print("RAPPORT enregistré")
