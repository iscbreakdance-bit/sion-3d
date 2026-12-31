"""Prépare (SANS Blender) la zone test d'intégration des composants : cherche les objets OSM mobilier près de la rue du Grand-Pont
et écrit 07_SUIVI/zone_test/candidats_grand_pont.json. Rien n'est modifié dans SION_3D.blend."""
import json, math, os
from pathlib import Path
R = Path(__file__).resolve().parents[1]
def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000
det = json.load(open(R / '03_GEODATA/OSM_commune/details_rue.json'))['elements']
pts = [local(e['lat'], e['lon']) for e in det if e.get('lat') and 'Grand-Pont' in e.get('tags', {}).get('addr:street', '')]
cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
mob = json.load(open(R / '03_GEODATA/OSM_commune/mobilier.json'))['elements']
RAYON = 120.0
out = {"centre": [round(cx, 1), round(cy, 1)], "rayon_m": RAYON, "adresses_grand_pont": len(pts), "objets": []}
for e in mob:
    t = e.get('tags', {}); k = t.get('amenity') or t.get('leisure')
    if k in ('bench', 'waste_basket', 'bicycle_parking') and 'lat' in e:
        x, y = local(e['lat'], e['lon'])
        if math.hypot(x - cx, y - cy) <= RAYON:
            out["objets"].append({"osm_id": e['id'], "type": k, "x": round(x, 1), "y": round(y, 1), "tags": t})
os.makedirs(R / '07_SUIVI/zone_test', exist_ok=True)
json.dump(out, open(R / '07_SUIVI/zone_test/candidats_grand_pont.json', 'w'), ensure_ascii=False, indent=1)
import collections
print("centre", out["centre"], "adresses", len(pts), dict(collections.Counter(o["type"] for o in out["objets"])))
