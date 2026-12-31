"""Parcelles de vigne OSM en coordonnées locales, avec l'orientation des rangs mesurée sur la photo aérienne 10 cm
quand elle couvre la parcelle. Hors Blender : ~/.venvs/blender-skills/bin/python 06_SCRIPTS/vignes_parcelles.py"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
R = Path(__file__).resolve().parents[1]

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return (e - 2594000, n - 1120000)

def anneaux(e):
    if e["type"] == "way":
        return [[local(g["lat"], g["lon"]) for g in e.get("geometry", [])]]
    # relation : recoller les chemins extérieurs
    bouts = [[local(g["lat"], g["lon"]) for g in m["geometry"]] for m in e.get("members", []) if m.get("role") == "outer" and m.get("geometry")]
    res = []
    while bouts:
        a = bouts.pop()
        while a[0] != a[-1]:
            for i, b in enumerate(bouts):
                if a[-1] == b[0]: a += b[1:]; bouts.pop(i); break
                if a[-1] == b[-1]: a += b[::-1][1:]; bouts.pop(i); break
            else: break
        res.append(a)
    return res

parcelles = []
for e in json.loads((R / "03_GEODATA/OSM_commune/sol.json").read_text())["elements"]:
    if e.get("tags", {}).get("landuse") != "vineyard": continue
    for r in anneaux(e):
        if len(r) > 3: parcelles.append({"p": r[:-1] if r[0] == r[-1] else r})

d = R / "03_GEODATA/Secteur_fin"
photos = {(x, y): d / f"swissimage-dop10_2023_{x}-{y}_0.1_2056.tif" for x in (2593, 2594) for y in (1119, 1120)}
ouvertes = {}
for q in parcelles:
    r = q["p"]; xs, ys = [p[0] for p in r], [p[1] for p in r]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    q["aire"] = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2
    q["c"] = [cx, cy]
    cle = (int((2594000 + cx) // 1000), int((1120000 + cy) // 1000))
    if cle not in photos: continue
    if cle not in ouvertes: ouvertes[cle] = np.asarray(Image.open(photos[cle]).convert("L"), dtype=np.float32)
    a = ouvertes[cle]
    px = [((2594000 + x - cle[0] * 1000) * 10, (cle[1] * 1000 + 1000 - 1120000 - y) * 10) for x, y in r]
    x0, y0 = max(0, int(min(p[0] for p in px))), max(0, int(min(p[1] for p in px)))
    x1, y1 = min(10000, int(max(p[0] for p in px))), min(10000, int(max(p[1] for p in px)))
    if x1 - x0 < 60 or y1 - y0 < 60: continue
    bloc = a[y0:y1, x0:x1]
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).polygon([(u - x0, v - y0) for u, v in px], fill=1)
    masque = np.asarray(m, dtype=bool)
    if masque.sum() < 3000: continue
    # spectre : les rangs espacés de 1,2 à 3 m donnent un pic net
    z = np.where(masque, bloc - bloc[masque].mean(), 0)
    F = np.abs(np.fft.rfft2(z, s=(2048, 2048))) ** 2 if max(z.shape) <= 2048 else np.abs(np.fft.rfft2(z[:2048, :2048], s=(2048, 2048))) ** 2
    fy = np.fft.fftfreq(2048, d=0.1)[:, None]; fx = np.fft.rfftfreq(2048, d=0.1)[None, :]
    f = np.hypot(fx, fy); bande = (f > 1 / 3.0) & (f < 1 / 1.2)
    B = np.where(bande, F, 0)
    i, j = np.unravel_index(np.argmax(B), B.shape)
    net = B[i, j] / (F[bande].mean() + 1e-9)
    if net > 25:
        kx, ky = fx[0, j], -fy[i, 0]          # y image vers le bas -> nord vers le haut
        q["angle"] = math.atan2(ky, kx) + math.pi / 2   # les rangs sont perpendiculaires à l'onde
        q["pas"] = float(1 / math.hypot(kx, ky)); q["net"] = float(net)
(R / "07_SUIVI/vignes_parcelles.json").write_text(json.dumps(parcelles))
mes = [q for q in parcelles if "angle" in q]
print("parcelles", len(parcelles), "surface ha", round(sum(q["aire"] for q in parcelles) / 1e4), "orientation mesurée", len(mes), "pas médian", round(float(np.median([q["pas"] for q in mes])), 2) if mes else None)
for rayon in (1000, 1500, 2500):
    s = sum(q["aire"] for q in parcelles if math.hypot(*q["c"]) < rayon)
    print("rayon", rayon, "ha", round(s / 1e4))
