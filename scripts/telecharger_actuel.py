"""Télécharge une orthophoto actuelle swisstopo, sans écrasement."""
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "03_GEODATA" / "Orthophotos_actuelles"
DOSSIER.mkdir(parents=True, exist_ok=True)
image = DOSSIER / "Sion_actuel_2000.png"
monde = DOSSIER / "Sion_actuel_2000.pgw"
journal = DOSSIER / "source_actuelle.json"
for fichier in (image, monde, journal):
    if fichier.exists():
        raise FileExistsError(f"Refus d'écraser : {fichier}")
params = {
    "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap",
    "LAYERS": "ch.swisstopo.swissimage-product", "STYLES": "",
    "CRS": "EPSG:2056", "BBOX": "2592000,1118000,2596000,1122000",
    "WIDTH": "2000", "HEIGHT": "2000", "FORMAT": "image/png", "TIME": "current",
}
url = "https://wms.geo.admin.ch/?" + urllib.parse.urlencode(params)
requete = urllib.request.Request(url, headers={"User-Agent": "Sion1950Research/1.0"})
part = image.with_suffix(".png.part")
try:
    digest = hashlib.sha256()
    with urllib.request.urlopen(requete, timeout=120) as reponse, part.open("wb") as sortie:
        if "image/png" not in reponse.headers.get("Content-Type", "").lower():
            raise ValueError("La réponse n'est pas une image PNG")
        while bloc := reponse.read(1024 * 1024):
            sortie.write(bloc)
            digest.update(bloc)
    if part.stat().st_size > 40 * 1024**2:
        raise ValueError("Image supérieure au plafond de 40 Mio")
    part.replace(image)
    monde.write_text("2\n0\n0\n-2\n2592001\n1121999\n", encoding="ascii")
    info = {
        "source": "swisstopo WMS ch.swisstopo.swissimage-product",
        "url": url, "date_requete": "2026-12-14", "time_wms": "current",
        "date_exacte_prise_vue": "non verifiee",
        "crs": "EPSG:2056", "bbox_lv95": [2592000, 1118000, 2596000, 1122000],
        "resolution_m": 2, "statut": "REFERENCE_MODERNE_PAS_PREUVE_1950",
        "octets": image.stat().st_size, "sha256": digest.hexdigest(),
    }
    journal.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print("TELECHARGE", image, image.stat().st_size)
except Exception:
    if part.exists():
        part.unlink()
    raise
