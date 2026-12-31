"""Petite requête OpenStreetMap (ODbL, © OpenStreetMap contributors) : détails de rue du centre de Sion (±1,3 km autour de la vieille ville) :
bornes/potelets, bouches d'égout, bornes d'incendie, poteaux, armoires, bordures, œuvres/fresques, commerces (vitrines), arbres isolés.
Même source que les téléchargements OSM déjà acceptés par l'auteur. Sortie : 03_GEODATA/OSM_commune/details_rue.json"""
import hashlib, json, time, urllib.parse, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]
OUT = R / "03_GEODATA" / "OSM_commune"
def wgs(e, n):
    y, x = (e - 2600000) / 1e6, (n - 1200000) / 1e6
    lon = 2.6779094 + 4.728982 * y + 0.791484 * y * x + 0.1306 * y * x * x - 0.0436 * y ** 3
    lat = 16.9023892 + 3.238272 * x - 0.270978 * y * y - 0.002528 * x * x - 0.0447 * y * y * x - 0.0140 * x ** 3
    return lat * 100 / 36, lon * 100 / 36
s, w = wgs(2594000 - 1300, 1120000 - 1300); n, e = wgs(2594000 + 1300, 1120000 + 1300)
B = f"{s:.5f},{w:.5f},{n:.5f},{e:.5f}"
Q = (f'[out:json][timeout:120];(node["barrier"~"bollard|post|cycle_barrier|block"]({B});node["man_made"~"manhole|street_cabinet|utility_pole|surveillance"]({B});'
     f'node["manhole"]({B});node["emergency"~"fire_hydrant|defibrillator"]({B});node["power"~"pole|tower"]({B});node["tourism"~"artwork|information"]({B});'
     f'node["historic"]({B});node["shop"]({B});node["amenity"~"restaurant|cafe|bar|pub|bank|pharmacy|fast_food|ice_cream"]({B});node["kerb"]({B});'
     f'node["advertising"]({B});node["highway"~"stop|give_way|speed_camera"]({B});node["traffic_sign"]({B}););out;')
for url in ["https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass-api.de/api/interpreter"]:
    try:
        req = urllib.request.Request(url, urllib.parse.urlencode({"data": Q}).encode(), {"User-Agent": "sion3d-local/1.0"})
        d = urllib.request.urlopen(req, timeout=200).read(); json.loads(d)
        (OUT / "details_rue.json").write_bytes(d)
        S = json.loads((OUT / "SOURCES.json").read_text())
        S["fichiers"]["details_rue"] = {"octets": len(d), "sha256": hashlib.sha256(d).hexdigest(), "miroir": url.split("/")[2]}
        (OUT / "SOURCES.json").write_text(json.dumps(S, indent=1, ensure_ascii=False))
        print("OK", len(d), url.split("/")[2]); break
    except Exception as ex:
        print("échec", url.split("/")[2], str(ex)[:80]); time.sleep(5)
