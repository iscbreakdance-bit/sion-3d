#!/usr/bin/env python3
"""Inventaire Wikimedia des photos historiques, sans télécharger les images."""
import html
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "07_SUIVI" / "photos_historiques_inventaire.json"
if OUTPUT.exists():
    raise SystemExit(f"Inventaire déjà présent, aucun écrasement : {OUTPUT}")

targets = [
    item for item in json.loads((ROOT / "01_REFERENCES" / "photos_cibles.json").read_text(encoding="utf-8"))
    if item.get("group") == "historique"
]
params = {
    "action": "query",
    "format": "json",
    "titles": "|".join("File:" + item["title"] for item in targets),
    "prop": "imageinfo",
    "iiprop": "url|extmetadata|size|mime",
    "iiurlwidth": "2000",
}
url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
request = urllib.request.Request(url, headers={"User-Agent": "Sion1950Research/1.0"})
with urllib.request.urlopen(request, timeout=90) as response:
    payload = json.load(response)

def clean(value):
    return html.unescape(re.sub(r"<[^>]+>", "", str(value))).strip()

records = []
for page in payload.get("query", {}).get("pages", {}).values():
    info = page.get("imageinfo", [{}])[0]
    metadata = info.get("extmetadata", {})
    value = lambda key: clean(metadata.get(key, {}).get("value", ""))
    record = {
        "titre": page.get("title", "").removeprefix("File:"),
        "largeur_px": info.get("width"),
        "hauteur_px": info.get("height"),
        "mime": info.get("mime"),
        "date_archive": value("DateTimeOriginal"),
        "auteur": value("Artist"),
        "credit": value("Credit"),
        "licence": value("LicenseShortName"),
        "licence_url": value("LicenseUrl"),
        "source": info.get("descriptionurl"),
        "url_originale": info.get("url"),
        "url_apercu_2000": info.get("thumburl"),
        "fichier_telecharge": None,
    }
    records.append(record)

OUTPUT.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
for record in records:
    print(record["titre"])
    print("  date:", record["date_archive"] or "non renseignée")
    print("  dimensions:", record["largeur_px"], "x", record["hauteur_px"])
    print("  licence:", record["licence"] or "non renseignée")
print("Inventaire:", OUTPUT)
