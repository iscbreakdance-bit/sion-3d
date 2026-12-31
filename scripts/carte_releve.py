"""Carte du relevé sur place : où les images manquent (sans Blender).

usage : ~/.venvs/mflux/bin/python -I carte_releve.py
Sorties : 07_SUIVI/carte/CARTE_RELEVE.jpg, releve_sion.gpx (points pour le téléphone), A_PHOTOGRAPHIER.md.
Mettre à jour ZONES (niveau d'images, quoi photographier) quand des images arrivent ou après une visite, puis relancer.
Niveaux d'après catalogue_assets/IMAGES_PAR_QUARTIER.csv (31.12), sans contrôle photo par photo ni rue par rue.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

P = Path(__file__).resolve().parent.parent
BON, PEU, RIEN = 2, 1, 0
COULEUR = {BON: (46, 160, 67), PEU: (238, 140, 0), RIEN: (205, 60, 55)}
# nom, latitude, longitude, niveau d'images, à photographier en priorité
ZONES = [
    ("Aproz", 46.2105, 7.3120, RIEN, "village, façades, commerces, port et Rhône (position estimée)"),
    ("Sitterie", 46.2401, 7.3592, RIEN, "façades, piscine, écoles, lampadaires, panneaux"),
    ("La Muraz", 46.2346, 7.3336, RIEN, "rues du village, façades, église, panneaux"),
    ("Pont-de-la-Morge", 46.2241, 7.3140, RIEN, "rues, façades, commerces, pont"),
    ("Uvrier", 46.2498, 7.4164, RIEN, "village ancien, zone commerciale, enseignes"),
    ("Turin", 46.2155, 7.3558, RIEN, "rues, façades, chapelle"),
    ("Salins", 46.2140, 7.3620, RIEN, "village, église, façades"),
    ("Les Agettes", 46.2050, 7.3770, RIEN, "village, chalets, panneaux"),
    ("Vissigen", 46.2292, 7.3725, PEU, "immeubles (façades et balcons), écoles, mobilier"),
    ("Maragnénaz", 46.2218, 7.3893, RIEN, "rues, façades"),
    ("Blancherie", 46.2249, 7.3558, RIEN, "façades, abords de la piscine"),
    ("Corbassière", 46.2255, 7.3340, RIEN, "façades, enseignes, routes"),
    ("Ronquoz (zone industrielle)", 46.2205, 7.3480, RIEN, "halles, enseignes, routes, signalisation"),
    ("Platta", 46.2383, 7.3640, RIEN, "écoles et immeubles, façades"),
    ("Gravelone", 46.2362, 7.3515, RIEN, "villas, murs, escaliers, lampadaires"),
    ("Grand-Champsec, hôpital", 46.2343, 7.3865, PEU, "hôpital et extension, campus santé, immeubles"),
    ("Petit-Champsec", 46.2257, 7.3819, RIEN, "maisons et immeubles récents"),
    ("Potences", 46.2250, 7.3425, RIEN, "immeubles, commerces"),
    ("Ancien Stand, patinoire", 46.2275, 7.3505, RIEN, "patinoire, piscine couverte, terrains"),
    ("St-Guérin", 46.2308, 7.3492, RIEN, "commerces, immeubles (église déjà vue)"),
    ("Châteauneuf", 46.2190, 7.3045, RIEN, "école, immeubles, centre du village"),
    ("Aéroport", 46.2196, 7.3300, PEU, "aérogare, hangars, panneaux"),
    ("Îles", 46.2125, 7.3260, RIEN, "tennis, bassin à vagues, camping, plage"),
    ("Bramois", 46.2322, 7.4039, PEU, "commerces, façades, ponts de la Borgne"),
    ("Porte-Neuve, Remparts", 46.2320, 7.3615, PEU, "façades de face, devantures (voir CENTRE_FACADES, section 7)"),
    ("Cour de Gare", 46.2268, 7.3600, PEU, "bâtiments terminés, vus de près"),
    ("Stade de Tourbillon", 46.2334, 7.3760, PEU, "intérieur, tribunes, entrées, mâts"),
    ("Gare, avenue de la Gare", 46.2285, 7.3590, BON, "passages sous voies, horloges, panneaux, lampadaires"),
    ("Planta", 46.2318, 7.3585, BON, "façades de face, lampadaires"),
    ("Grand-Pont, vieille ville", 46.2334, 7.3598, BON, "enseignes, portes, détails, cours intérieures"),
    ("Valère, Tourbillon", 46.2352, 7.3660, BON, "détails de maçonnerie, sentiers"),
]


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


def police(t):
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", t)


pts = [local(z[1], z[2]) for z in ZONES]
x0, x1 = min(p[0] for p in pts) - 500, max(p[0] for p in pts) + 500
y0, y1 = min(p[1] for p in pts) - 350, max(p[1] for p in pts) + 350
W, LEGENDE = 2400, 620
k = W / (x1 - x0)
H, TETE = int((y1 - y0) * k), 90
img = Image.new("RGB", (W + LEGENDE, max(H + TETE, 1600)), (246, 244, 238))
d = ImageDraw.Draw(img)


def px(x, y):
    return (x - x0) * k, TETE + (y1 - y) * k


for f in json.loads((P / "03_GEODATA/Routes_fusion/reseau_routes.geojson").read_text())["features"]:
    g = f["geometry"]
    if g["type"] != "LineString":
        continue
    c = [(a[0] - 2594000, a[1] - 1120000) for a in g["coordinates"]]
    mx, my = c[len(c) // 2][:2]
    i = min(range(len(ZONES)), key=lambda i: (pts[i][0] - mx) ** 2 + (pts[i][1] - my) ** 2)
    proche = (pts[i][0] - mx) ** 2 + (pts[i][1] - my) ** 2 < 450 ** 2
    d.line([px(a, b) for a, b in c], fill=COULEUR[ZONES[i][3]] if proche else (200, 196, 188), width=3 if proche else 1)

# boucle photographiée à 360° par le projet ScanVan (EPFL, HES-SO Valais, CC BY 4.0), février 2020
traces = list((P / "01_REFERENCES/scanvan_sion_2020/contenu").glob("*/geodesy/*.csv"))
if traces:
    import csv
    boucle = [px(float(r["X"]) - 2594000, float(r["Y"]) - 1120000) for r in csv.DictReader(traces[0].open())]
    d.line(boucle, fill=(20, 90, 220), width=9)
    d.text((24, 96), "Bleu : boucle 360° ScanVan, 2020 (EPFL, CC BY 4.0)", font=police(24), fill=(20, 90, 220))

ordre = sorted(range(len(ZONES)), key=lambda i: (ZONES[i][3], -pts[i][1]))
for num, i in enumerate(ordre, 1):
    cx, cy = px(*pts[i])
    d.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), fill=COULEUR[ZONES[i][3]], outline="black", width=2)
    d.text((cx, cy), str(num), font=police(22), fill="white", anchor="mm")
    ly = 90 + (num - 1) * 47
    d.ellipse((W + 14, ly, W + 48, ly + 34), fill=COULEUR[ZONES[i][3]])
    d.text((W + 31, ly + 17), str(num), font=police(19), fill="white", anchor="mm")
    d.text((W + 62, ly + 8), ZONES[i][0], font=police(23), fill="black")

d.text((24, 14), "Sion : relevé sur place (images manquantes, estimation du 31.12.2026)", font=police(34), fill="black")
x = 24
for n, t in ((RIEN, "presque aucune image : à visiter"), (PEU, "quelques vues : à compléter"), (BON, "bien couvert : détails seulement")):
    d.rectangle((x, 56, x + 24, 80), fill=COULEUR[n])
    d.text((x + 34, 58), t, font=police(22), fill="black")
    x += 70 + d.textlength(t, font=police(22))
d.text((W - 640, img.height - 34), "© swisstopo · © OpenStreetMap contributors (ODbL)", font=police(20), fill=(60, 60, 60))
dossier = P / "07_SUIVI/carte"
img.save(dossier / "CARTE_RELEVE.jpg", quality=88)

gpx = ['<?xml version="1.0" encoding="UTF-8"?>', '<gpx version="1.1" creator="Sion 3D" xmlns="http://www.topografix.com/GPX/1/1">']
md = ["# À photographier sur place", "", "Carte : `CARTE_RELEVE.jpg`. Points pour le téléphone : `releve_sion.gpx` (positions approximatives du quartier).", "",
      "Pour chaque rue : façade de face, angles, devantures et enseignes, un lampadaire, un panneau, le sol et les marquages.", "",
      "| N° | Quartier | Images | À photographier | Fait |", "|---|---|---|---|---|"]
for num, i in enumerate(ordre, 1):
    nom, lat, lon, niveau, quoi = ZONES[i]
    gpx.append(f'<wpt lat="{lat}" lon="{lon}"><name>{num:02d} {nom}</name><desc>{quoi}</desc></wpt>')
    md.append(f"| {num} | {nom} | {('aucune', 'peu', 'bien')[niveau]} | {quoi} | ☐ |")
(dossier / "releve_sion.gpx").write_text("\n".join(gpx + ["</gpx>"]), encoding="utf-8")
(dossier / "A_PHOTOGRAPHIER.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(dossier / "CARTE_RELEVE.jpg", img.size)
