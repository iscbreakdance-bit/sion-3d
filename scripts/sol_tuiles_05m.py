"""Vues aériennes 10 cm (swisstopo 2023) réduites à 0,5 m par pixel, une image par tuile de 1 km.
Lecture seule sur les sources ; index.json donne le coin sud-ouest de chaque tuile en coordonnées de scène.
Usage : python3 -I sol_tuiles_05m.py   (PIL requis, Blender inutile)"""
import json
import re
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = 200_000_000
BASE = Path(__file__).resolve().parent.parent / "03_GEODATA"
SORTIE = BASE / "Orthophotos_actuelles" / "tuiles_05m"
SORTIE.mkdir(exist_ok=True)

index = []
for f in sorted((BASE / "swissimage_2023_10cm").glob("*.tif")):
    e, n = map(int, re.search(r"_(\d{4})-(\d{4})_", f.name).groups())
    cible = SORTIE / f"sol_{e}-{n}.jpg"
    if not cible.exists():
        with Image.open(f) as im:
            im.convert("RGB").reduce(5).save(cible, quality=90)
    with Image.open(cible) as im:
        assert im.size == (2000, 2000), (cible.name, im.size)
    index.append({"fichier": cible.name, "x0": e * 1000 - 2594000, "y0": n * 1000 - 1120000, "taille_m": 1000})
(SORTIE / "index.json").write_text(json.dumps({"source": "© swisstopo, SWISSIMAGE 10 cm 2023", "tuiles": index}, indent=1))
print("RESULTAT=OK", len(index), "tuiles,", round(sum(f.stat().st_size for f in SORTIE.glob("*.jpg")) / 1e6), "Mo")
