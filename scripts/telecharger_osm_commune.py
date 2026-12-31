"""Télécharge (une fois) les données OpenStreetMap utiles à la commune de Sion : eau, rail, ponts/tunnels,
occupation du sol, bâtiments publics. Autorisé par l'auteur le 18.12.2026. Licence ODbL : « © OpenStreetMap contributors ».
Sortie : 03_GEODATA/OSM_commune/*.json + SOURCES.json. N'écrit rien d'autre."""
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "03_GEODATA" / "OSM_commune"
SORTIE.mkdir(parents=True, exist_ok=True)
MIROIRS = ["https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter",
           "https://overpass-api.de/api/interpreter"]


def wgs(e, n):  # formules approchées swisstopo (précision ~1 m)
    y, x = (e - 2600000) / 1e6, (n - 1200000) / 1e6
    lon = 2.6779094 + 4.728982 * y + 0.791484 * y * x + 0.1306 * y * x * x - 0.0436 * y ** 3
    lat = 16.9023892 + 3.238272 * x - 0.270978 * y * y - 0.002528 * x * x - 0.0447 * y * y * x - 0.0140 * x ** 3
    return lat * 100 / 36, lon * 100 / 36


s, w = wgs(2589000, 1113500)
nn, ee = wgs(2599500, 1123000)
B = f"{s:.5f},{w:.5f},{nn:.5f},{ee:.5f}"
REQ = {
    "eau": f'[out:json][timeout:120];(way["natural"="water"]({B});relation["natural"="water"]({B});way["waterway"~"river|canal|stream|drain|riverbank"]({B});way["landuse"="basin"]({B}););out geom;',
    "rail": f'[out:json][timeout:120];(way["railway"~"rail|light_rail|narrow_gauge|platform|siding|funicular"]({B});node["railway"~"station|halt"]({B});way["building"="train_station"]({B}););out geom;',
    "ponts_tunnels": f'[out:json][timeout:120];(way["bridge"]["highway"~"motorway|trunk|primary|secondary|tertiary|residential|pedestrian|footway|cycleway|track"]({B});way["bridge"="yes"]["railway"]({B});way["tunnel"]({B});way["man_made"="bridge"]({B}););out geom;',
    "sol": f'[out:json][timeout:180];(way["landuse"~"forest|vineyard|orchard|farmland|meadow|grass|industrial|cemetery|allotments|residential|commercial|retail|quarry"]({B});way["natural"~"wood|scrub|bare_rock|scree|grassland|heath"]({B});way["leisure"~"park|pitch|stadium|golf_course|sports_centre|garden|swimming_pool|playground"]({B});way["aeroway"]({B});relation["landuse"~"forest|vineyard|orchard"]({B}););out geom;',
    "batiments_publics": f'[out:json][timeout:180];(way["building"~"church|chapel|cathedral|school|kindergarten|hospital|university|civic|public|government|train_station|stadium|industrial|warehouse|hangar|castle|hotel|commercial|retail|supermarket"]({B});way["amenity"~"place_of_worship|school|hospital|townhall|university|college|theatre|library|museum|fire_station|police"]["building"]({B});way["historic"]["building"]({B});node["amenity"~"place_of_worship|school|hospital|townhall|university|theatre|museum"]({B});node["historic"]({B});node["tourism"~"museum|attraction|viewpoint"]({B}););out geom;',
    "toponymes": f'[out:json][timeout:120];(node["place"]["name"]({B});node["natural"~"peak|saddle|spring|cave_entrance|hill|rock"]["name"]({B});node["mountain_pass"]["name"]({B});node["tourism"~"alpine_hut|viewpoint|attraction"]["name"]({B});node["historic"~"castle|ruins|monument|memorial"]["name"]({B});way["natural"~"cliff|ridge"]["name"]({B}););out center;',
    "murs": f'[out:json][timeout:120];(way["barrier"~"retaining_wall|wall|city_wall"]({B});way["man_made"~"embankment|dyke|dike"]({B});way["natural"="cliff"]({B}););out geom;',
    "mobilier": f'[out:json][timeout:120];(node["amenity"~"bench|fountain|drinking_water|waste_basket|recycling|bicycle_parking|post_box|telephone|toilets|shelter|vending_machine|charging_station|fire_hydrant"]({B});node["highway"~"street_lamp|crossing|traffic_signals|bus_stop"]({B});node["historic"]({B});node["tourism"~"artwork|viewpoint|information"]({B});node["man_made"~"flagpole|street_cabinet|water_well|clock"]({B}););out;',
    "arbres_points": f'[out:json][timeout:120];(node["natural"="tree"]({B});node["man_made"~"tower|mast|chimney|water_tower|storage_tank"]({B}););out;',
}
info = {"licence": "ODbL, © OpenStreetMap contributors", "date": time.strftime("%Y-%m-%d"), "bbox_wgs84": B, "fichiers": {}}
for nom, q in REQ.items():
    cible = SORTIE / f"{nom}.json"
    if cible.exists():
        continue
    for url in MIROIRS:
        try:
            req = urllib.request.Request(url, urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "sion3d-local/1.0"})
            data = urllib.request.urlopen(req, timeout=200).read()
            json.loads(data)
            cible.write_bytes(data)
            info["fichiers"][nom] = {"octets": len(data), "sha256": hashlib.sha256(data).hexdigest(), "miroir": url.split("/")[2]}
            print("OK", nom, len(data), url.split("/")[2])
            break
        except Exception as e:
            print("échec", nom, url.split("/")[2], str(e)[:80])
            time.sleep(5)
    time.sleep(3)
(SORTIE / "SOURCES.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
