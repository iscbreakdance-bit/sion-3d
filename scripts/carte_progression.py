"""Carte de progression de la maquette, par quartier, secteur (500 m) et bâtiment.
Sans Blender : ne lit que des fichiers du projet. Relançable : python3 06_SCRIPTS/carte_progression.py
Sorties : 07_SUIVI/CARTE_PROGRESSION.md, 07_SUIVI/carte_progression/{batiments.csv,secteurs.csv,carte.svg}.
© swisstopo · © OpenStreetMap contributors (ODbL)."""
import csv, datetime, gzip, io, json, math
from collections import Counter, defaultdict
from pathlib import Path

R = Path(__file__).resolve().parent.parent
G, S = R / "03_GEODATA", R / "07_SUIVI"
OUT = S / "carte_progression"
OUT.mkdir(exist_ok=True)


def lire(p):
    return json.loads(p.read_text())


def lv95(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e, n


def local(lat, lon):
    e, n = lv95(lat, lon)
    return e - 2594000, n - 1120000


def dedans(x, y, ring):
    d = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            d = not d
    return d


# limite communale (fragments : un point est dedans s'il est dans l'un d'eux)
limite = []
for f in lire(G / "Limites_communales/Sion_identification.json")["results"]:
    for poly in f["geometry"]["coordinates"]:
        ring = [(e - 2594000, n - 1120000) for e, n in poly[0]]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        limite.append((min(xs), min(ys), max(xs), max(ys), ring))


def commune(x, y):
    return any(a <= x <= c and b <= y <= d and dedans(x, y, r) for a, b, c, d, r in limite)


# noms de quartiers : points OSM dans la commune (rattachement au plus proche, approximatif)
quartiers = []
for e in lire(G / "OSM_commune/toponymes.json")["elements"]:
    t = e.get("tags", {})
    if t.get("place") in ("town", "village", "hamlet", "neighbourhood", "suburb", "quarter", "locality") and "lat" in e:
        x, y = local(e["lat"], e["lon"])
        if commune(x, y):
            quartiers.append((t.get("name", "?"), x, y))

# volumes officiels swissBUILDINGS3D (points tirés des tuiles locales)
officiels = defaultdict(list)
for l in csv.DictReader(open(S / "veille/BATIMENTS_COMMUNE_HAUTEURS.csv", encoding="utf-8")):
    x, y = local(float(l["lat"]), float(l["lon"]))
    officiels[(int(x // 100), int(y // 100))].append((x, y))

# immeubles ajoutés à la maquette faute de volume officiel (collection 44)
ajoutes = [(a[0], a[1]) for a in lire(S / "immeubles_manquants.json")]

# emprises OSM où la vue aérienne ne montre rien de construit : hors du décompte
ABSENTS = {int(k) for k, v in lire(S / "controle_aerien.json")["batiments"].items() if v["verdict"] == "absent"} \
    if (S / "controle_aerien.json").exists() else set()

# rues dont les façades sont teintées d'après des photos (facades_rues.py)
RUES = ("Rue de Lausanne", "Rue du Grand-Pont", "Rue de Conthey", "Rue du Vieux-Collège", "Rue Saint-Théodule",
        "Rue de Savièse", "Rue des Tanneries", "Place des Tanneries", "Rue du Midi", "Avenue de France")
segs = []
for e in lire(G / "Routes_fusion/osm_highway.json")["elements"]:
    if e.get("tags", {}).get("name") in RUES and e.get("geometry"):
        pts = [local(g["lat"], g["lon"]) for g in e["geometry"]]
        segs += list(zip(pts, pts[1:]))


def dist_seg(x, y, a, b):
    ux, uy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((x - a[0]) * ux + (y - a[1]) * uy) / max(ux * ux + uy * uy, 1e-9)))
    return math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)


# mesure faite dans le .blend (controle_batiments_absents.py), si elle existe
mesure = {}
if (OUT / "controle_blend.csv").exists():
    mesure = {int(l["id_osm"]): float(l["part_couverte"]) for l in csv.DictReader(open(OUT / "controle_blend.csv", encoding="utf-8"))}

NIVEAUX = {
    "N0": "sans volume dans la maquette (mesuré)" if mesure else "aucun volume repéré dans les données (maximum d'absents, à mesurer dans la maquette)",
    "N1": "volume ajouté : hauteur mesurée (swissSURFACE3D), officielle, OSM ou supposée (approximatif)",
    "N2": "volume officiel swisstopo, façade unie ou fenêtres génériques hors centre",
    "N3": "volume officiel dans le secteur fin (terrain 1 m, photo 10 cm) ; façade inventée ou générique",
    "N4": "volume officiel, teintes de façade prises sur des photos de la rue (estimé, pas maison par maison)",
}
COUL = {"N0": "#d62728", "N1": "#ff9900", "N2": "#9aa5b1", "N3": "#4c78a8", "N4": "#2ca02c"}

bats, dessins = [], []
for e in lire(G / "OSM_commune/batiments_tous.json")["elements"]:
    if e["type"] != "way" or "geometry" not in e or e["id"] in ABSENTS:
        continue
    t = e.get("tags", {})
    if t.get("building") in (None, "no", "roof", "ruins", "construction", "proposed", "bunker") \
            or t.get("location") == "underground" or str(t.get("layer", "")).startswith("-"):
        continue
    r = [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
    if len(r) < 3:
        continue
    cx, cy = sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
    if not commune(cx, cy):
        continue
    aire = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2
    xs, ys = [p[0] for p in r], [p[1] for p in r]
    off = any(
        (dedans(px, py, r) or math.hypot(px - cx, py - cy) < 4)
        for i in range(int((min(xs) - 4) // 100), int((max(xs) + 4) // 100) + 1)
        for j in range(int((min(ys) - 4) // 100), int((max(ys) + 4) // 100) + 1)
        for px, py in officiels.get((i, j), ())
    )
    fin = abs(cx) < 1000 and abs(cy) < 1000
    ajoute = any(math.hypot(ax - cx, ay - cy) < 2 for ax, ay in ajoutes)  # même emprise, pas le voisin
    if e["id"] in mesure:
        off = mesure[e["id"]] > 0.15
    elif not off and not ajoute and aire >= 200 and abs(r[0][0]) < 2995 and abs(r[0][1]) < 2995 and min(
            max(xs) - min(xs), max(ys) - min(ys)) > 8:
        # batiments_manquants.py a déjà tiré des rayons dans le .blend sur ces emprises et n'a rien eu à ajouter
        off = True
    if ajoute:  # ajouté faute de volume officiel : reste « approximatif » même si un point officiel est proche
        niv = "N1"
    elif off:
        niv = "N2"
        if fin:
            niv = "N3"
        if abs(cx) < 1500 and abs(cy) < 1500 and segs and min(dist_seg(cx, cy, a, b) for a, b in segs) < 20:
            niv = "N4"
    else:
        niv = "N0"
    q = min(quartiers, key=lambda z: (z[1] - cx) ** 2 + (z[2] - cy) ** 2)
    secteur = f"E{int((cx + 2594000) // 500 * 500)}_N{int((cy + 1120000) // 500 * 500)}"
    bats.append({"id_osm": e["id"], "nom": t.get("name", ""), "rue": t.get("addr:street", ""),
                 "no": t.get("addr:housenumber", ""), "E_LV95": round(cx + 2594000, 1), "N_LV95": round(cy + 1120000, 1),
                 "surface_m2": round(aire), "quartier_approx": q[0], "secteur_500m": secteur, "niveau": niv})
    dessins.append((r, niv))

with open(OUT / "batiments.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(bats[0]))
    w.writeheader()
    w.writerows(bats)

# objets posés (instances et objets séparés) par secteur, d'après le dernier contrôle du .blend
objets = Counter()
with gzip.open(S / "base/elements.csv.gz", "rt", encoding="utf-8") as f:
    for l in csv.DictReader(f):
        if l["visible_rendu"] == "1" and l["collection"] in ("19_NATURE_MOBILIER", "46_PLANTES"):
            e, n = float(l["E_LV95"]), float(l["N_LV95"])
            objets[f"E{int(e // 500 * 500)}_N{int(n // 500 * 500)}"] += 1


def tableau(cle):
    d = defaultdict(Counter)
    for b in bats:
        d[b[cle]][b["niveau"]] += 1
    return d


def ligne(nom, c):
    tot = sum(c.values())
    couv = 100 * (tot - c["N0"]) / tot
    fac = 100 * c["N4"] / tot
    return f"| {nom} | {tot} | {c['N0']} | {c['N1']} | {c['N2']} | {c['N3']} | {c['N4']} | {couv:.0f} % | {fac:.0f} % |"


ENTETE = ["| {} | Bâtiments | N0 | N1 | N2 | N3 | N4 | Volume présent | Façade d'après photo |",
          "|---|---|---|---|---|---|---|---|---|"]

sect = tableau("secteur_500m")
with open(OUT / "secteurs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["secteur", "batiments", *NIVEAUX, "arbres_et_plantes"])
    for k in sorted(set(sect) | set(objets)):
        c = sect.get(k, Counter())
        w.writerow([k, sum(c.values()), *[c[n] for n in NIVEAUX], objets[k]])

xs = [p[0] for r, _ in dessins for p in r]
ys = [p[1] for r, _ in dessins for p in r]
x0, x1, y0, y1 = min(xs) - 100, max(xs) + 100, min(ys) - 100, max(ys) + 100
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {-y1:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" width="1600" height="{1600 * (y1 - y0) / (x1 - x0):.0f}">',
       f'<rect x="{x0:.0f}" y="{-y1:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" fill="#111418"/>']
for r, niv in sorted(dessins, key=lambda d: d[1] != "N2"):
    svg.append(f'<polygon fill="{COUL[niv]}" points="' + " ".join(f"{x:.0f},{-y:.0f}" for x, y in r) + '"/>')
for nom, x, y in quartiers:
    svg.append(f'<text x="{x:.0f}" y="{-y:.0f}" fill="#fff" font-size="90" font-family="sans-serif">{nom.replace("&", "&amp;")}</text>')
for i, n in enumerate(NIVEAUX):
    svg.append(f'<rect x="{x0 + 100:.0f}" y="{-y1 + 100 + i * 150:.0f}" width="110" height="100" fill="{COUL[n]}"/>'
               f'<text x="{x0 + 250:.0f}" y="{-y1 + 180 + i * 150:.0f}" fill="#fff" font-size="90" font-family="sans-serif">{n}</text>')
svg.append(f'<text x="{x0 + 100:.0f}" y="{-y0 - 100:.0f}" fill="#fff" font-size="90" font-family="sans-serif">© swisstopo · © OpenStreetMap contributors</text></svg>')
(OUT / "carte.svg").write_text("\n".join(svg))

tot = Counter(b["niveau"] for b in bats)
n = len(bats)
L = [f"# Carte de progression — Sion 3D ({datetime.date.today():%d.%m.%Y})", "",
     "Produite par `06_SCRIPTS/carte_progression.py` (sans Blender). Carte : `carte_progression/carte.svg`. "
     "Détail : `carte_progression/batiments.csv` (un bâtiment par ligne) et `secteurs.csv`.", "",
     "## Comment lire",
     "- Base de comptage : emprises de bâtiments OpenStreetMap **dans la limite communale** (swissBOUNDARIES3D).",
     "- « Volume présent » est **déduit des données source** (tuiles swissBUILDINGS3D locales et liste des immeubles ajoutés), "
     + (f"complétées par la mesure dans `SION_3D.blend` ({len(mesure)} emprises)." if mesure else
        "**pas vérifié objet par objet dans `SION_3D.blend`** : le nombre N0 est un **maximum** (surtout sous 50 m², "
        "et la méthode par point rate des volumes). `06_SCRIPTS/controle_batiments_absents.py` (lecture seule) le mesurera."),
     "- Le quartier est le nom OSM le plus proche : **approximatif**, ce ne sont pas des limites officielles.",
     f"- {len(ABSENTS)} emprises sans rien de construit sur la vue aérienne sont exclues (`controle_aerien.json`).",
     "- Une emprise OSM n'est pas toujours un immeuble (couverts, annexes) : les N0 sont à contrôler avant d'agir.", "",
     "| Niveau | Sens | Bâtiments | Part |", "|---|---|---|---|"]
L += [f"| {k} | {v} | {tot[k]} | {100 * tot[k] / n:.1f} % |" for k, v in NIVEAUX.items()]
petits = sum(b["niveau"] == "N0" and b["surface_m2"] < 50 for b in bats)
L += [f"| **Total** | | **{n}** | |", "",
      f"Sur les {tot['N0']} N0, **{petits} font moins de 50 m²** (annexes, couverts) ; {tot['N0'] - petits} font 50 m² ou plus.", "",
      "Fiabilité : géométrie officielle = « vérifiée » à la source (N2 à N4) ; couleurs de toit d'après photo aérienne = "
      "« estimées » ; façades, fenêtres, intérieurs = « estimés » (N4) ou « approximatifs » (N1 à N3).", "",
      "## Par quartier (approximatif)", "", ENTETE[0].format("Quartier"), ENTETE[1]]
L += [ligne(k, c) for k, c in sorted(tableau("quartier_approx").items(), key=lambda kv: -sum(kv[1].values()))]
trous = sorted(sect.items(), key=lambda kv: -kv[1]["N0"])[:15]
L += ["", "## Trous de couverture : les 15 secteurs avec le plus de bâtiments sans volume repéré (à contrôler d'abord)", "",
      ENTETE[0].format("Secteur (coin sud-ouest LV95)"), ENTETE[1]]
L += [ligne(k, c) for k, c in trous]
fin = sorted(((k, c) for k, c in sect.items() if c["N3"] + c["N4"]), key=lambda kv: -sum(kv[1].values()))
L += ["", "## Secteurs du centre (terrain fin)", "", ENTETE[0].format("Secteur"), ENTETE[1]]
L += [ligne(k, c) for k, c in fin]
L += ["", "## Monuments et ouvrages (état repris du journal, à confirmer à l'œil)", "",
      "| Élément | Fiabilité | État |", "|---|---|---|",
      "| Valère | estimé (photos) | pierre, toits, 189 ouvertures ; créneaux sur trop de murs |",
      "| Tourbillon | estimé | habillage fait ; ancien modèle superposé à trier |",
      "| Majorie, Tour des Sorciers, Hôtel de Ville | estimé (photos) | fait, détails approximatifs |",
      "| Cathédrale, Saint-Théodule, Palais du Gouvernement | estimé, cotes supposées | complétés le 23.12 |",
      "| Église des Théâtres | approximatif | façade refaite ; clocher et fenêtres latérales manquants |",
      "| Planta, Grand-Pont (pavage, lampadaires, arcades 4) | estimé | partiel ; arcades du Grand-Pont à faire |",
      "| La Grenette (Grand-Pont) | estimé (cotes tirées d'une photo) | façade faite le 23.12 ; sol sous l'arcade et escalier à finir |",
      "| Stade de Tourbillon, tour de contrôle de l'aéroport | approximatif | fait le 23.12 |",
      "| Gare et quais, piscine/patinoire, hôpital | — | à faire (photos à prendre) |", "",
      "© swisstopo · © OpenStreetMap contributors"]
(S / "CARTE_PROGRESSION.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(n, dict(sorted(tot.items())), "quartiers", len(quartiers), "secteurs", len(sect))
