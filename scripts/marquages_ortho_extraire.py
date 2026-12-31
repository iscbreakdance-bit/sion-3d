"""Détecte les marquages jaunes de chaussée (passages piétons, lignes) dans la photo aérienne 10 cm (Secteur_fin, ±1 km).
Cellules de 0,5 m dont >= 35 % des pixels sont jaunes -> 07_SUIVI/marquages/cellules_jaunes.npy (x, y en m, repère de la scène).
Hors Blender : ~/.venvs/blender-skills/bin/python 06_SCRIPTS/marquages_ortho_extraire.py"""
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
R = Path(__file__).resolve().parents[1]
d = R / "03_GEODATA/Secteur_fin"
out = []
blanc = []
for e in (2593, 2594):
    for n in (1119, 1120):
        a = np.asarray(Image.open(d / f"swissimage-dop10_2023_{e}-{n}_0.1_2056.tif").convert("RGB")).astype(np.int16)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        m = (r > 135) & (g > 120) & (r - b > 50) & (g - b > 40) & (np.abs(r - g) < 45)
        mw = (r > 185) & (g > 185) & (b > 175) & (np.abs(r - b) < 30)
        bw = mw.reshape(5000, 2, 5000, 2).mean(axis=(1, 3))
        yw, xw = np.nonzero(bw >= 0.6)
        blanc.append(np.stack([e * 1000 + (xw + 0.5) * 0.2 - 2594000, n * 1000 + 1000 - (yw + 0.5) * 0.2 - 1120000], axis=1))
        blocs = m.reshape(5000, 2, 5000, 2).mean(axis=(1, 3))  # cellules de 0,2 m, lignes = nord->sud
        ys, xs = np.nonzero(blocs >= 0.5)
        E = e * 1000 + (xs + 0.5) * 0.2
        N = n * 1000 + 1000 - (ys + 0.5) * 0.2
        out.append(np.stack([E - 2594000, N - 1120000], axis=1))
        print(e, n, len(xs))
res = np.concatenate(out)
(R / "07_SUIVI/marquages").mkdir(exist_ok=True)
np.save(R / "07_SUIVI/marquages/cellules_jaunes.npy", res.astype(np.float32))
print("total cellules", len(res))
np.save(R / "07_SUIVI/marquages/cellules_blanches.npy", np.concatenate(blanc).astype(np.float32))
print("blanches", sum(len(x) for x in blanc))
