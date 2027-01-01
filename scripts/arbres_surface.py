"""Arbres réels du centre d'après la hauteur au-dessus du sol : swissSURFACE3D raster (2022) moins swissALTI3D (2024), 0,5 m.
Bâtiments OpenStreetMap écartés (marge 2 m) ; surfaces lisses écartées (seuil de rugosité ESTIMÉ). Position = sommet local, hauteur = mesurée ; essence INCONNUE.
Sorties : 07_SUIVI/arbres_surface.json (coordonnées de scène) et une image de contrôle (argument : son chemin).
Usage : ~/.venvs/blender-skills/bin/python -I arbres_surface.py <controle.jpg>   (© swisstopo ; © OpenStreetMap contributors)"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = 200_000_000
BASE = Path(__file__).resolve().parent.parent
G = BASE / "03_GEODATA"
def local(g):
    """WGS84 -> LV95 (formules approchées swisstopo, ~1 m)."""
    la, lo = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    return (2600072.37 + 211455.93 * lo - 10938.51 * lo * la - 0.36 * lo * la * la - 44.54 * lo ** 3,
            1200147.07 + 308807.95 * la + 3745.25 * lo * lo + 76.63 * la * la - 194.56 * lo * lo * la + 119.79 * la ** 3)


polys = []
for el in json.load(open(G / "OSM_commune/batiments_tous.json"))["elements"]:
    for g in [el.get("geometry")] + [m.get("geometry") for m in el.get("members", []) if m.get("role") == "outer"]:
        if g and len(g) > 2:
            polys.append([local(q) for q in g])
assert len(polys) > 1000, ("emprises illisibles", len(polys))

arbres = []
for e in (2593, 2594):
    for n in (1119, 1120):
        dsm = np.array(Image.open(next((G / "SurfaceModel").glob(f"*_{e}-{n}_0.5_*.tif"))), np.float32)
        dtm = np.array(Image.open(next((G / "Secteur_fin").glob(f"swissalti3d_*_{e}-{n}_0.5_*.tif"))), np.float32)
        assert dsm.shape == dtm.shape == (2000, 2000), (dsm.shape, dtm.shape)
        h = np.where((dsm > 0) & (dtm > 0), dsm - dtm, 0)
        bati = Image.new("1", (2000, 2000), 0)
        db = ImageDraw.Draw(bati)
        for poly in polys:
            pts = [((x - e * 1000) * 2, ((n + 1) * 1000 - y) * 2) for x, y in poly]
            if not (max(p[0] for p in pts) < 0 or min(p[0] for p in pts) > 2000 or max(p[1] for p in pts) < 0 or min(p[1] for p in pts) > 2000):
                db.polygon(pts, fill=1)
        haut = (h > 3.0) & (h < 35.0) & ~ndimage.binary_dilation(np.array(bati), iterations=4)
        haut = ndimage.binary_opening(haut, structure=np.ones((3, 3)))  # enlève fils, mâts, bords de mur
        # une couronne d'arbre est bosselée ; un toit ou un mur resté hors emprise est lisse ou plan
        brut = np.where(haut, dsm, 0)
        bosse = ndimage.uniform_filter(np.abs(ndimage.laplace(brut)), 7)
        haut &= bosse > 0.8
        lisse = ndimage.gaussian_filter(np.where(haut, h, 0), 1.5)
        sommets = (lisse == ndimage.maximum_filter(lisse, size=9)) & haut & (lisse > 2.0)
        densite = ndimage.uniform_filter(haut.astype(np.float32), 7)
        for r, c in zip(*np.nonzero(sommets & (densite > 0.45))):
            zone = h[max(r - 3, 0):r + 4, max(c - 3, 0):c + 4]
            arbres.append([round(e * 1000 + c / 2 - 2594000, 1), round((n + 1) * 1000 - r / 2 - 1120000, 1), round(float(zone.max()), 1)])
# place de la Planta, pavée et nue sur la photo : détections fausses (vérifié à l'image le 01.01)
EXCLUS = [(-248, 132, -203, 202)]
arbres = [a for a in arbres if not any(x0 <= a[0] <= x1 and y0 <= a[1] <= y1 for x0, y0, x1, y1 in EXCLUS)]
assert arbres, "aucun arbre trouvé"
(BASE / "07_SUIVI/arbres_surface.json").write_text(json.dumps({
    "source": "© swisstopo (swissSURFACE3D 2022, swissALTI3D 2024) ; © OpenStreetMap contributors (ODbL)",
    "champs": ["x_scene", "y_scene", "hauteur_m"], "arbres": arbres}))

# contrôle : centre (Planta, cathédrale), tuile 2593-1120
im = Image.open(G / "Secteur_fin/textures/ortho_2593-1120.jpg").crop((7500, 6500, 9900, 8900)).convert("RGB")
d = ImageDraw.Draw(im)
for x, y, _ in arbres:
    px, py = (x + 1000) * 10 - 7500, (1000 - y) * 10 - 6500
    if 0 <= px < 2400 and 0 <= py < 2400:
        d.ellipse((px - 14, py - 14, px + 14, py + 14), outline=(255, 0, 255), width=6)
im.resize((1200, 1200)).save(sys.argv[1], quality=88)
hs = sorted(a[2] for a in arbres)
print("RESULTAT=OK arbres", len(arbres), "hauteur médiane", hs[len(hs) // 2], "90e", hs[int(len(hs) * .9)])
