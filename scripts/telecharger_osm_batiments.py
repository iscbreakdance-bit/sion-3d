"""Télécharge (une fois) toutes les empreintes de bâtiments OpenStreetMap de la commune de Sion.
Autorisé par l'auteur le 19.12.2026 (« Oui, télécharger »). Licence ODbL : « © OpenStreetMap contributors ».
Sortie : 03_GEODATA/OSM_commune/batiments_tous.json (+ entrée dans SOURCES.json)."""
import hashlib, json, time, urllib.parse, urllib.request
from pathlib import Path
SORTIE = Path(__file__).resolve().parents[1] / "03_GEODATA" / "OSM_commune"
src = json.loads((SORTIE / "SOURCES.json").read_text())
B = src["bbox_wgs84"]
Q = f'[out:json][timeout:180];(way["building"]({B});relation["building"]({B}););out geom;'
cible = SORTIE / "batiments_tous.json"
for url in ["https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass-api.de/api/interpreter"]:
    try:
        req = urllib.request.Request(url, urllib.parse.urlencode({"data": Q}).encode(), {"User-Agent": "sion3d-local/1.0"})
        data = urllib.request.urlopen(req, timeout=200).read(); n = len(json.loads(data)["elements"])
        cible.write_bytes(data)
        src["fichiers"]["batiments_tous"] = {"octets": len(data), "sha256": hashlib.sha256(data).hexdigest(), "miroir": url.split("/")[2], "date": time.strftime("%Y-%m-%d"), "elements": n}
        (SORTIE / "SOURCES.json").write_text(json.dumps(src, indent=1, ensure_ascii=False))
        print("OK", len(data), "octets", n, "elements", url.split("/")[2]); break
    except Exception as e:
        print("échec", url.split("/")[2], str(e)[:100]); time.sleep(5)
