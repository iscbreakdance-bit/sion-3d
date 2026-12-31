#!/usr/bin/env python3
"""Télécharge les sources V01 autorisées, avec plafond et sans écrasement."""
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BUDGET = 200 * 1024**2
LOG = ROOT / "07_SUIVI" / "telechargements_v01_20261214.json"
if LOG.exists():
    raise SystemExit(f"Journal déjà présent, aucun écrasement : {LOG}")

stac = json.loads((ROOT / "07_SUIVI" / "stac_manifest.json").read_text(encoding="utf-8"))
photos = json.loads((ROOT / "07_SUIVI" / "photos_historiques_inventaire.json").read_text(encoding="utf-8"))
config = json.loads((ROOT / "02_CARTES" / "config.json").read_text(encoding="utf-8"))
tasks = []
for record in stac:
    if record.get("collection") == "ch.swisstopo.swissalti3d" and record.get("etat") == "identifié":
        tasks.append({
            "kind": "terrain_actuel",
            "url": record["url"],
            "path": record["fichier"],
            "license": "Attribution-Swisstopo",
            "date_donnee": record.get("date"),
        })
for record in photos:
    tasks.append({
        "kind": "photo_originale_1946",
        "url": record["url_originale"],
        "path": str(Path("01_REFERENCES/Photos_historiques") / record["titre"]),
        "license": record["licence"],
        "date_donnee": record["date_archive"],
        "source": record["source"],
    })

bbox = config["zones"]["ville"]["bbox_lv95"]
base_wms = "https://wms.geo.admin.ch/?"
for year in [1946, 1950, 1951, 1952, 1953, 1954, 1955]:
    layer = "ch.swisstopo.swissimage-product_1946" if year == 1946 else "ch.swisstopo.swissimage-product"
    params = {
        "SERVICE": "WMS",
        "VERSION": "1.3.0",
        "REQUEST": "GetMap",
        "LAYERS": layer,
        "STYLES": "",
        "CRS": "EPSG:2056",
        "BBOX": ",".join(str(value) for value in bbox),
        "WIDTH": "4000",
        "HEIGHT": "4000",
        "FORMAT": "image/png",
        "TIME": str(year),
    }
    tasks.append({
        "kind": "orthophoto_wms",
        "url": base_wms + urllib.parse.urlencode(params),
        "path": f"03_GEODATA/Orthophotos_historiques/Sion_{year}_4000.png",
        "license": "Attribution-Swisstopo",
        "date_donnee": str(year),
        "date_locale_verifiee": False,
        "bbox_lv95": bbox,
        "crs": "EPSG:2056",
    })

results = []
new_bytes = 0
for task in tasks:
    path = ROOT / task["path"]
    result = dict(task)
    if path.exists() and path.stat().st_size > 0:
        result["etat"] = "existant"
        result["bytes"] = path.stat().st_size
        results.append(result)
        print("EXISTANT", path.name)
        continue
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    digest = hashlib.sha256()
    try:
        request = urllib.request.Request(task["url"], headers={"User-Agent": "Sion1950Research/1.0"})
        with urllib.request.urlopen(request, timeout=120) as response, temporary.open("wb") as output:
            content_type = response.headers.get("Content-Type", "")
            if task["kind"] == "orthophoto_wms" and "image/png" not in content_type.lower():
                raise ValueError(f"Réponse WMS inattendue : {content_type}")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                if new_bytes + len(chunk) > BUDGET:
                    raise ValueError("Plafond global de 200 Mio dépassé")
                output.write(chunk)
                digest.update(chunk)
                new_bytes += len(chunk)
        size = temporary.stat().st_size
        if size == 0:
            raise ValueError("Fichier vide")
        if task["kind"] == "orthophoto_wms":
            with temporary.open("rb") as source:
                if source.read(8) != b"\x89PNG\r\n\x1a\n":
                    raise ValueError("La réponse n'est pas une image PNG")
            world = path.with_suffix(".pgw")
            if not world.exists():
                xmin, ymin, xmax, ymax = bbox
                world.write_text(
                    f"{(xmax-xmin)/4000}\n0\n0\n{-(ymax-ymin)/4000}\n{xmin+(xmax-xmin)/8000}\n{ymax-(ymax-ymin)/8000}\n",
                    encoding="ascii",
                )
        temporary.replace(path)
        result.update({"etat": "telecharge", "bytes": size, "sha256": digest.hexdigest()})
        print("TELECHARGE", path.name, size)
    except Exception as error:
        if temporary.exists():
            temporary.unlink()
        result["etat"] = "echec"
        result["erreur"] = str(error)
        print("ECHEC", path.name, error)
    results.append(result)
    LOG.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

print("NOUVEAUX_OCTETS", new_bytes)
print("JOURNAL", LOG)
if any(item["etat"] == "echec" for item in results):
    raise SystemExit(2)
