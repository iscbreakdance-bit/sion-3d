"""Carte de Sion en couleurs par quartier : ce qui est fait, en partie, pas fait (sans Blender).

usage : ~/.venvs/mflux/bin/python -I carte_zones.py
Sortie : 07_SUIVI/carte/CARTE_ZONES.jpg. Mettre à jour ZONES (état du modèle, fiche de recherche) puis relancer.
Les quartiers sont approximatifs : chaque bâtiment prend la couleur du repère le plus proche (ce ne sont pas des limites officielles).
"""
import csv
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

P = Path(__file__).resolve().parent.parent
FAIT, PARTIEL, VOLUMES = (46, 160, 67), (238, 140, 0), (205, 75, 65)
# nom, latitude, longitude, état du modèle, fiche de recherche (True = écrite, False = en cours), décalage du texte (px)
ZONES = [
    ("Vieille ville, Grand-Pont", 46.2334, 7.3598, FAIT, True, (-230, -5)),
    ("Valère", 46.2339, 7.3649, FAIT, True, (15, 12)),
    ("Tourbillon", 46.2365, 7.3669, FAIT, True, (15, -30)),
    ("Planta", 46.2318, 7.3585, PARTIEL, True, (22, -14)),
    ("Gare, Cour de Gare", 46.2278, 7.3592, FAIT, True, (-20, 14)),
    ("Stade de Tourbillon", 46.2334, 7.3760, FAIT, True, (-70, -38)),
    ("Grand-Champsec, hôpital", 46.2343, 7.3865, PARTIEL, True, (-30, 14)),
    ("Petit-Champsec", 46.2257, 7.3819, PARTIEL, True, (-40, 10)),
    ("Vissigen", 46.2292, 7.3725, PARTIEL, True, (-30, 14)),
    ("Maragnénaz", 46.2218, 7.3893, PARTIEL, True, (-20, 14)),
    ("Ancien Stand, patinoire", 46.2275, 7.3505, PARTIEL, True, (-150, 14)),
    ("St-Guérin", 46.2308, 7.3492, PARTIEL, True, (-120, -20)),
    ("Potences, Ronquoz", 46.2222, 7.3440, PARTIEL, True, (-60, 14)),
    ("Platta", 46.2383, 7.3640, PARTIEL, True, (10, -34)),
    ("Gravelone", 46.2362, 7.3515, PARTIEL, True, (-90, -30)),
    ("Sitterie", 46.2401, 7.3592, PARTIEL, True, (-40, -34)),
    ("La Muraz", 46.2346, 7.3336, PARTIEL, True, (-50, -30)),
    ("Aéroport", 46.2196, 7.3300, PARTIEL, True, (-40, 14)),
    ("Châteauneuf", 46.2190, 7.3045, PARTIEL, True, (-30, -34)),
    ("Pont-de-la-Morge", 46.2241, 7.3140, PARTIEL, True, (-40, -34)),
    ("Îles", 46.2125, 7.3260, PARTIEL, True, (-10, 14)),
    ("Bramois", 46.2322, 7.4039, PARTIEL, True, (-30, 14)),
    ("Uvrier", 46.2498, 7.4164, PARTIEL, True, (-60, -34)),
    ("Turin", 46.2155, 7.3558, PARTIEL, True, (-20, 14)),
    ("Salins", 46.2140, 7.3620, PARTIEL, True, (30, -10)),
    ("Les Agettes", 46.2050, 7.3770, PARTIEL, True, (-40, 14)),
]


# au-delà de ce rayon (m), un quartier vert ou orange redevient « volumes seulement »
RAYON = {"Vieille ville, Grand-Pont": 350, "Valère": 200, "Tourbillon": 220, "Planta": 220, "Gare, Cour de Gare": 260,
         "Stade de Tourbillon": 180, "Aéroport": 350, "Vissigen": 380, "Grand-Champsec, hôpital": 380, "Petit-Champsec": 380, "Châteauneuf": 500, "St-Guérin": 380, "Platta": 300, "Îles": 400, "Maragnénaz": 350, "La Muraz": 350, "Turin": 350, "Salins": 400, "Les Agettes": 500, "Ancien Stand, patinoire": 300, "Potences, Ronquoz": 450, "Gravelone": 400, "Sitterie": 350, "Bramois": 500, "Uvrier": 500, "Pont-de-la-Morge": 400}


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


pts = [local(z[1], z[2]) for z in ZONES]
x0, x1 = min(p[0] for p in pts) - 500, max(p[0] for p in pts) + 500
y0, y1 = min(p[1] for p in pts) - 350, max(p[1] for p in pts) + 350
W = 2400
k = W / (x1 - x0)
H = int((y1 - y0) * k)
TETE = 130
img = Image.new("RGB", (W, H + TETE), (246, 244, 238))
d = ImageDraw.Draw(img)


def px(x, y):
    return (x - x0) * k, TETE + (y1 - y) * k


def police(t):
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", t)


def lignes(chemin, couleur, largeur, filtre=lambda f: True):
    for e in json.loads((P / chemin).read_text())["elements"]:
        g = e.get("geometry")
        if g and filtre(e.get("tags", {})):
            d.line([px(*local(n["lat"], n["lon"])) for n in g], fill=couleur, width=largeur)


lignes("03_GEODATA/OSM_commune/eau.json", (120, 170, 215), 5, lambda t: t.get("waterway") in ("river", "canal"))
lignes("03_GEODATA/OSM_commune/rail.json", (110, 110, 110), 2, lambda t: t.get("railway") == "rail")
for f in json.loads((P / "03_GEODATA/Routes_fusion/reseau_routes.geojson").read_text())["features"]:
    if f["geometry"]["type"] == "LineString":
        d.line([px(c[0] - 2594000, c[1] - 1120000) for c in f["geometry"]["coordinates"]], fill=(205, 200, 190), width=2)

for b in csv.DictReader(open(P / "07_SUIVI/carte_progression/batiments.csv")):
    x, y = float(b["E_LV95"]) - 2594000, float(b["N_LV95"]) - 1120000
    i = min(range(len(ZONES)), key=lambda i: (pts[i][0] - x) ** 2 + (pts[i][1] - y) ** 2)
    r = max(2.0, min(7.0, float(b["surface_m2"]) ** 0.5 * k / 2))
    cx, cy = px(x, y)
    proche = (pts[i][0] - x) ** 2 + (pts[i][1] - y) ** 2 <= RAYON.get(ZONES[i][0], 1e9) ** 2
    d.rectangle((cx - r, cy - r, cx + r, cy + r), fill=ZONES[i][3] if proche else VOLUMES)

# ajouts du 02.01 comptés par zone (commerces nommés, haies), depuis les données OpenStreetMap utilisées par la maquette
NB = [[0, 0] for _ in ZONES]
for chemin, rang, garde in (("03_GEODATA/OSM_poi_2027-01-02/poi.json", 0, lambda t: "name" in t and ("shop" in t or t.get("amenity") in ("restaurant", "cafe", "bar", "pub", "fast_food", "bank", "pharmacy"))),
                            ("03_GEODATA/OSM_details2_2027-01-02/details.json", 1, lambda t: t.get("barrier") == "hedge")):
    for e in json.loads((P / chemin).read_text())["elements"]:
        g = e if "lat" in e else e.get("center") or (e.get("geometry") or [None])[0]
        if g and garde(e.get("tags", {})):
            ex, ey = local(g["lat"], g["lon"])
            NB[min(range(len(ZONES)), key=lambda i: (pts[i][0] - ex) ** 2 + (pts[i][1] - ey) ** 2)][rang] += 1

for (nom, _, _, etat, fiche, (dx, dy)), (x, y) in zip(ZONES, pts):
    cx, cy = px(x, y)
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=etat, outline="black", width=2)
    texte = nom + ("  (fiche)" if fiche else "  …")
    pos = (cx + dx, cy + dy)
    boite = d.textbbox(pos, texte, font=police(22))
    d.rounded_rectangle((boite[0] - 6, boite[1] - 4, boite[2] + 6, boite[3] + 4), 6, fill="white", outline=etat, width=3)
    d.text(pos, texte, font=police(22), fill="black")
    com, haies = NB[[z[0] for z in ZONES].index(nom)]
    ajout = " · ".join(s for s in (f"{com} commerces" if com else "", f"{haies} haies" if haies else "") if s)
    if nom == "Grand-Champsec, hôpital":
        ajout += " · parking et ibis d'après photo"
    if ajout:
        d.text((pos[0], boite[3] + 6), ajout, font=police(18), fill=(30, 60, 130), stroke_width=3, stroke_fill="white")

d.text((24, 16), "Sion 3D : avancement par quartier (02.01.2027, approximatif)", font=police(36), fill="black")
x = 24
for couleur, texte in ((FAIT, "modèle le plus avancé (d'après photos, estimé)"), (PARTIEL, "en partie détaillé"),
                       (VOLUMES, "volumes seulement, façades inventées ou génériques")):
    d.rectangle((x, 74, x + 26, 100), fill=couleur)
    d.text((x + 36, 76), texte, font=police(22), fill="black")
    x += 60 + d.textlength(texte, font=police(22))
d.text((x + 10, 76), "(fiche) recherche écrite      … recherche en cours", font=police(22), fill="black")
d.text((W - 620, H + TETE - 34), "© swisstopo · © OpenStreetMap contributors (ODbL)", font=police(20), fill=(60, 60, 60))
sortie = P / "07_SUIVI/carte/CARTE_ZONES.jpg"
img.save(sortie, quality=88)
print(sortie, img.size)
