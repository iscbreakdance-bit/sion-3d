"""Télécharge ruelles OSM et orthophoto rapprochée pour le MASTER moderne."""
from pathlib import Path
import json
import urllib.parse
import urllib.request
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "03_GEODATA" / "Details_modernes"
D.mkdir(parents=True, exist_ok=True)

def obtenir(url, nom, donnees=None):
    destination = D / nom
    if destination.exists():
        print("EXISTANT", nom)
        return
    req = urllib.request.Request(url, data=donnees, headers={"User-Agent": "SionModerne3D/1.0"})
    with urllib.request.urlopen(req, timeout=180) as reponse:
        contenu = reponse.read()
    if len(contenu) > 100 * 1024**2:
        raise ValueError(f"Fichier trop grand : {nom}")
    destination.write_bytes(contenu)
    print(nom, len(contenu))

query = """[out:json][timeout:90];(way['highway'](46.215,7.335,46.255,7.405););out geom;"""
obtenir("https://overpass.kumi.systems/api/interpreter", "ruelles_centre_osm.json", urllib.parse.urlencode({"data": query}).encode())
params = {
    "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap",
    "LAYERS": "ch.swisstopo.swissimage-product", "STYLES": "", "CRS": "EPSG:2056",
    "BBOX": "2593000,1119500,2595500,1121500", "WIDTH": "4000", "HEIGHT": "3200",
    "FORMAT": "image/png", "TIME": "current",
}
url = "https://wms.geo.admin.ch/?" + urllib.parse.urlencode(params)
obtenir(url, "Sion_centre_haute_resolution.png")
(D / "Sion_centre_haute_resolution.pgw").write_text("0.625\n0\n0\n-0.625\n2593000.3125\n1121499.6875\n", encoding="ascii")
(D / "sources.json").write_text(json.dumps({"routes": "OpenStreetMap contributors, ODbL", "orthophoto": "swisstopo SWISSIMAGE current", "bbox_photo": [2593000,1119500,2595500,1121500], "resolution_photo_m": 0.625}, indent=2), encoding="utf-8")
