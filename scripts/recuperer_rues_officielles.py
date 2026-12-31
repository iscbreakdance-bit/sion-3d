"""Récupère les tronçons de routes officiels swissTLM3D dans le centre de Sion."""
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "03_GEODATA" / "Details_modernes" / "ruelles_swisstlm3d.geojson"
url = "https://api3.geo.admin.ch/rest/services/api/MapServer/identify?" + urllib.parse.urlencode({
    "layers": "all:ch.swisstopo.swisstlm3d-strassen",
    "geometry": "2593000,1119500,2595500,1121500",
    "sr": "2056",
    "geometryFormat": "geojson",
    "geometryType": "esriGeometryEnvelope",
    "imageDisplay": "100,100,96",
    "mapExtent": "2593000,1119500,2595500,1121500",
    "tolerance": "0",
    "returnGeometry": "true",
    "limit": "200",
})
req = urllib.request.Request(url, headers={"User-Agent": "SionModern3D/1.0"})
with urllib.request.urlopen(req, timeout=120) as r:
    data = r.read()
print(data[:160])
if not data.lstrip().startswith((b"{", b"<")):
    raise RuntimeError("Réponse WFS illisible")
out.write_bytes(data)
print("FICHIER", out, len(data))
