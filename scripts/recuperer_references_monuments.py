"""Télécharge des références Commons légères et les rues OSM, sans modifier Blender."""
from pathlib import Path
import json
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "03_GEODATA" / "Details_modernes"
REF = D / "References_chateaux"
REF.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "SionModern3D/1.0 (projet local de modelisation)"}
photos = [
    {
        "fichier": "Valere_Giles_Laurent_1600.jpg",
        "nom_commons": "Valère castle in Sion, Switzerland, Photo by Giles Laurent.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Val%C3%A8re_castle_in_Sion,_Switzerland,_Photo_by_Giles_Laurent.jpg",
        "auteur": "Giles Laurent",
        "licence": "CC BY-SA 4.0",
        "date": "2019-07-21",
    },
    {
        "fichier": "Tourbillon_Kateryna_Baiduzha_1600.jpg",
        "nom_commons": "Château de Tourbillon, Sion.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Ch%C3%A2teau_de_Tourbillon,_Sion.jpg",
        "auteur": "Kateryna Baiduzha",
        "licence": "CC BY-SA 4.0",
        "date": "2018-10-23",
    },
]
for p in photos:
    url = "https://commons.wikimedia.org/wiki/Special:Redirect/file/" + urllib.parse.quote(p["nom_commons"]) + "?width=1600"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    if not data.startswith(b"\xff\xd8"):
        raise RuntimeError(f"Image JPEG non reçue pour {p['fichier']}")
    (REF / p["fichier"]).write_bytes(data)
    p["url_telechargement"] = url
    p["octets"] = len(data)
    print("PHOTO", p["fichier"], len(data), flush=True)
(REF / "sources.json").write_text(json.dumps(photos, ensure_ascii=False, indent=2), encoding="utf-8")

query = "[out:json][timeout:90];(way['highway'](46.215,7.335,46.255,7.405););out geom;"
req = urllib.request.Request(
    "https://overpass.private.coffee/api/interpreter",
    data=urllib.parse.urlencode({"data": query}).encode(),
    headers=HEADERS,
)
try:
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read()
    data = json.loads(raw)
    if not isinstance(data.get("elements"), list):
        raise RuntimeError("Réponse Overpass sans elements")
    (D / "ruelles_centre_osm.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("RUES_OSM", len(data["elements"]), flush=True)
except Exception as exc:
    print("RUES_OSM_ECHEC", repr(exc), flush=True)
