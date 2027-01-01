"""Masque au mètre des endroits où aucun arbre ne doit pousser : emprises des bâtiments et chaussées carrossables.
© contributeurs OpenStreetMap. Largeurs estimées, réduites pour garder les arbres de bord de route."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GEO = Path(__file__).resolve().parent.parent / "03_GEODATA"
X0, Y0, X1, Y1 = -9000, -9000, 9000, 9000
LARGEUR = {"motorway": 10, "trunk": 9, "primary": 8, "secondary": 7, "tertiary": 6, "residential": 4.5, "unclassified": 4, "living_street": 4}


def px(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return (e - 2594000 - X0, n - 1120000 - Y0)


bati = Image.new("L", (X1 - X0, Y1 - Y0))
d = ImageDraw.Draw(bati)
nb = 0
for e in json.loads((GEO / "OSM_commune/batiments_tous.json").read_text())["elements"]:
    if "building" in e.get("tags", {}) and len(e.get("geometry", [])) > 3:
        d.polygon([px(g) for g in e["geometry"]], fill=1)
        nb += 1
bati = bati.filter(ImageFilter.MinFilter(3))  # un mètre de tolérance au bord
d = ImageDraw.Draw(bati)
nr = 0
for e in json.loads((GEO / "Routes_fusion/osm_highway.json").read_text())["elements"]:
    t = e.get("tags", {})
    if t.get("highway") in LARGEUR and e.get("geometry") and not t.get("tunnel"):
        d.line([px(g) for g in e["geometry"]], fill=1, width=int(LARGEUR[t["highway"]]))
        nr += 1
np.save(Path(__file__).resolve().parent.parent / "03_GEODATA" / "masque_sans_arbres.npy", np.array(bati, bool))
print("bâtiments", nb, "routes", nr)
