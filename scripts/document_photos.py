"""Fabrique 01_REFERENCES/PHOTOS_A_FAIRE.html : tournée photo de l'auteur (cartes swisstopo, liens d'itinéraire, cases à cocher).
À lancer avec un Python qui a Pillow. Relançable."""
import base64, html, io, json, math, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
rues = json.loads((R / "01_REFERENCES/REFS_2026-12-24_points.json").read_text())
aer = {b["n"]: b for b in json.loads((R / "07_SUIVI/controle_aerien.json").read_text())["batiments"].values()}
reg = {}
for k, b in json.loads((R / "07_SUIVI/controle_aerien.json").read_text())["batiments"].items():
    reg[b["n"]] = json.loads((R / "07_SUIVI/registre_batiments.json").read_text())["batiments"].get(k, {})

def wgs(e, n):
    y, x = (e - 2600000) / 1e6, (n - 1200000) / 1e6
    lon = 2.6779094 + 4.728982 * y + 0.791484 * y * x + 0.1306 * y * x * x - 0.0436 * y ** 3
    lat = 16.9023892 + 3.238272 * x - 0.270978 * y * y - 0.002528 * x * x - 0.0447 * y * y * x - 0.0140 * x ** 3
    return lat * 100 / 36, lon * 100 / 36

def lv(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    return (2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3,
            1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3)

def rue(nom):
    P = [lv(*p) for p in rues[nom]]
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    return min(P, key=lambda p: math.dist(p, c))

def bat(n): return aer[n]["e"], aer[n]["n_lv95"]
def info(n):
    r = reg.get(n) or {}
    return (r["adresses"][0] + f" ({r['etages']} étage(s) au registre)") if r else ""

FACADES = "Chaque façade de face, les deux côtés de la rue, puis une vue dans l'axe à chaque bout."
centre = [
 ("Cour de Gare", (2594030, 1119635), "Les 8 immeubles neufs", "Une façade de face par immeuble, une vue d'angle, la place, le mobilier. Compter les étages, surtout Mayennets 1 et Rail 1 : les sources ne sont pas d'accord."),
 ("Avenue de la Gare", rue("Avenue de la Gare"), "Presque aucune photo", FACADES),
 ("Rue du Scex", rue("Rue du Scex"), "Presque aucune photo", FACADES),
 ("Rue de la Porte-Neuve", rue("Rue de la Porte-Neuve"), "Presque aucune photo", FACADES + " Vitrines et stores."),
 ("Rue du Rhône", rue("Rue du Rhône"), "Peu de photos", FACADES),
 ("Grand-Pont, bord de la rue", (2593979, 1120250), "Une bande sombre et une ligne blanche sont douteuses dans la maquette", "Le sol en entier d'une façade à l'autre, la bordure et la rigole de près, puis une vue dans l'axe."),
 ("La Grenette, sous l'arcade", (2593972, 1120337), "Sol et escalier inconnus", "Le sol sous l'arcade, l'escalier (compter les marches), le plafond, l'inscription en chiffres romains."),
 ("Rue de Conthey", rue("Rue de Conthey"), "Peu de photos", FACADES),
 ("Rue de la Lombardie", rue("Rue de la Lombardie"), "Peu de photos", FACADES),
]
voiture = [
 ("École, rue des Casernes 1", bat(1), "Bâtiment neuf", "4 côtés si possible, entrée, cour. " + info(1)),
 ("Halle, rue des Casernes 46", bat(2), "Hauteur inconnue", "Une façade longue et un pignon, avec une personne à côté pour l'échelle."),
 ("Route de Préjeux 27 à 35", bat(11), "Immeubles neufs, absents de la vue aérienne", "Chaque immeuble de face et d'angle. " + info(11)),
 ("Rue Hermann-Geiger 25", bat(18), "Immeuble neuf", "Façade de face et angle. " + info(18)),
 ("Tour de contrôle de l'aérodrome", (2592095, 1118700), "Fenêtres du fût inconnues", "Depuis l'extérieur de la clôture : le fût et la vigie, deux côtés."),
 ("Stade de Tourbillon et ses mâts", (2595151, 1120214), "Hauteur des mâts supposée", "Un mât en entier avec une personne ou une voiture au pied, une tribune depuis la rue."),
 ("Route de Riddes 249", bat(23), "Immeuble neuf", "Façade de face et angle. " + info(23)),
 ("Chemin du Carolet 22", bat(20), "Bâtiment neuf, toit solaire", "Façade de face et angle. " + info(20)),
]

def wms(couche, e0, n0, e1, n1, w, h):
    q = urllib.parse.urlencode({"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": couche, "STYLES": "", "CRS": "EPSG:2056",
                                "BBOX": f"{e0},{n0},{e1},{n1}", "WIDTH": w, "HEIGHT": h, "FORMAT": "image/jpeg"})
    r = urllib.request.Request("https://wms.geo.admin.ch/?" + q, headers={"User-Agent": "reference-fetch/1.0"})
    return Image.open(io.BytesIO(urllib.request.urlopen(r, timeout=60).read())).convert("RGB")

def carte(arrets, debut, marge):
    E, N = [a[1][0] for a in arrets], [a[1][1] for a in arrets]
    e0, e1, n0, n1 = min(E) - marge, max(E) + marge, min(N) - marge, max(N) + marge
    ech = 1400 / max(e1 - e0, n1 - n0); w, h = int((e1 - e0) * ech), int((n1 - n0) * ech)
    im = wms("ch.swisstopo.pixelkarte-farbe", e0, n0, e1, n1, w, h); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
    for k, a in enumerate(arrets):
        x, y = (a[1][0] - e0) * ech, (n1 - a[1][1]) * ech
        d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(176, 32, 32), outline="white", width=4)
        d.text((x, y), str(debut + k), fill="white", font=f, anchor="mm")
    d.rectangle((0, h - 30, 190, h), fill="white"); d.text((8, h - 27), "© swisstopo", fill="black", font=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22))
    b = io.BytesIO(); im.save(b, "JPEG", quality=82)
    return base64.b64encode(b.getvalue()).decode()

def bloc(titre, arrets, debut, marge):
    s = f'<h2>{titre}</h2><img alt="Carte des arrêts, {titre}" src="data:image/jpeg;base64,{carte(arrets, debut, marge)}">'
    for k, (nom, (e, n), pourquoi, quoi) in enumerate(arrets):
        la, lo = wgs(e, n)
        s += (f'<section><h3><label><input type="checkbox"> {debut + k}. {html.escape(nom)}</label></h3><p class="p">{html.escape(pourquoi)}</p>'
              f'<p>{html.escape(quoi)}</p><p><a href="https://www.google.com/maps/dir/?api=1&destination={la:.6f},{lo:.6f}">Itinéraire</a></p></section>')
    return s

page = f"""<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sion 3D : photos à faire</title><style>
body{{font:17px/1.5 -apple-system,Helvetica,sans-serif;max-width:760px;margin:0 auto;padding:20px 16px 60px;color:#1c1c1c;background:#fff}}
h1{{font-size:28px;line-height:1.2;margin:8px 0}}h2{{font-size:22px;margin:36px 0 12px}}h3{{font-size:18px;margin:0 0 4px}}
img{{width:100%;height:auto;border:1px solid #ccc}}section{{border-top:1px solid #d5d5d5;padding:14px 0}}section p{{margin:4px 0}}
.p{{color:#8c1f1f}}input{{width:20px;height:20px;vertical-align:-3px}}a{{color:#0b57a4}}li{{margin:4px 0}}@media print{{section{{break-inside:avoid}}}}</style>
<h1>Sion 3D : photos à faire</h1><p>Seulement ce que je n'ai pas trouvé en photo libre. Commence par le centre : c'est la zone pilote.</p>
<h2>Comment prendre les photos</h2><ul>
<li>Localisation activée pour l'appareil photo : elle me sert à placer chaque image.</li>
<li>Objectif normal (1x), pas l'ultra grand-angle. Téléphone droit, façade bien en face.</li>
<li>La façade entière, du trottoir au toit. Si elle est trop longue, plusieurs photos qui se chevauchent d'un tiers.</li>
<li>Pour l'échelle, une photo avec une personne ou un mètre contre le mur.</li>
<li>Ciel couvert de préférence. Évite les visages et les plaques ; reste sur la voie publique.</li>
<li>Envoie les originaux, sans passer par WhatsApp qui efface la localisation. Dépose-les dans <b>01_REFERENCES/PHOTOS_TERRAIN</b>, je les trierai.</li></ul>
{bloc("Tournée 1 : centre, à pied", centre, 1, 90)}
{bloc("Tournée 2 : autour, en voiture ou à vélo", voiture, len(centre) + 1, 350)}
</html>"""
(R / "01_REFERENCES/PHOTOS_A_FAIRE.html").write_text(page, encoding="utf-8")
print("arrêts", len(centre) + len(voiture), "Ko", len(page) // 1024)
