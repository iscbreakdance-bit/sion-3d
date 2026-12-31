"""Échantillonne la photo aérienne 10 cm (Secteur_fin) sous chaque face de toit de faces_toits.json -> couleurs_ortho.json
(médiane RGB sur ±0,7 m). Hors Blender : ~/.venvs/blender-skills/bin/python 06_SCRIPTS/toits_echantillonner.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
R = Path(__file__).resolve().parents[1]
d = R / "03_GEODATA/Secteur_fin"
T = {(e, n): np.asarray(Image.open(d / f"swissimage-dop10_2023_{e}-{n}_0.1_2056.tif").convert("RGB")) for e in (2593, 2594) for n in (1119, 1120)}
F = json.loads((R / "07_SUIVI/toits/faces_toits.json").read_text())
res = []
for nom, idx, x, y, mat in F:
    E, N = 2594000 + x, 1120000 + y
    te, tn = int(E // 1000), int(N // 1000)
    a = T.get((te, tn))
    if a is None:
        res.append(None)
        continue
    px, py = int((E - te * 1000) * 10), int((tn * 1000 + 1000 - N) * 10)
    blk = a[max(py - 7, 0):py + 8, max(px - 7, 0):px + 8].reshape(-1, 3).astype(float)
    res.append([round(float(v), 1) for v in np.median(blk, axis=0)])
(R / "07_SUIVI/toits/couleurs_ortho.json").write_text(json.dumps(res))
print("faces", len(res))
