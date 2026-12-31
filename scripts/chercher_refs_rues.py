"""Cherche des photos libres autour des rues mal couvertes (Wikimedia Commons et Panoramax, recherche par coordonnées).
Écrit 01_REFERENCES/REFS_2026-12-24_rues.csv (liens, auteur, licence) ; ne télécharge aucune image."""
import csv, json, math, re, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

R = Path(__file__).resolve().parent.parent
RUES = ["Rue de la Porte-Neuve", "Rue du Scex", "Rue du Rhône", "Rue de Conthey", "Rue de la Lombardie",
        "Avenue de la Gare", "Rue de Lausanne", "Rue de Savièse", "Rue des Châteaux", "Rue Saint-Théodule"]

def lire(url):
    req = urllib.request.Request(url, headers={"User-Agent": "reference-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def points(nom):
    """Points le long de la rue (OSM, fichiers locaux), espacés d'environ 40 m."""
    pts = []
    for f in (R / "03_GEODATA/OSM_commune").glob("*.json"):
        j = json.loads(f.read_text())
        for e in j.get("elements", []) if isinstance(j, dict) else []:
            t = e.get("tags", {})
            if t.get("highway") and t.get("name") == nom:
                pts += [(g["lat"], g["lon"]) for g in e.get("geometry", [])]
    if not pts:  # service de recherche swisstopo
        q = urllib.parse.urlencode({"type": "locations", "origins": "address", "limit": 30, "searchText": nom + " Sion"})
        for x in lire("https://api3.geo.admin.ch/rest/services/api/SearchServer?" + q)["results"]:
            if x["attrs"]["label"].startswith(nom + " ") and "1950 Sion" in x["attrs"]["label"]:  # pas les rues voisines ni Bramois
                pts.append((x["attrs"]["lat"], x["attrs"]["lon"]))
    gardes = []
    for p in pts:
        if all(math.hypot((p[0] - g[0]) * 111000, (p[1] - g[1]) * 77000) > 40 for g in gardes):
            gardes.append(p)
    return gardes

def commons(url):
    """Une requête à la fois ; si le serveur dit « trop de requêtes », on attend le délai qu'il demande."""
    for essai in range(5):
        try:
            return lire(url)
        except urllib.error.HTTPError as ex:
            if ex.code != 429: raise
            d = ex.headers.get("Retry-After", "")
            time.sleep(max(int(d) if d.isdigit() else 0, 30 * (essai + 1)))
    raise RuntimeError("toujours limité après 5 essais")

def dist(a, b): return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 77000)

lignes, vus, tous, incomplets = [], set(), {}, []
for rue in RUES:
    pts = tous[rue] = points(rue)
    n_c = n_p = 0
    if not pts:
        incomplets.append(rue + " (rue introuvable)"); continue
    centre = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    rayon = min(10000, int(max(dist(centre, p) for p in pts)) + 40)
    try:
        q = urllib.parse.urlencode({"action": "query", "format": "json", "list": "geosearch", "gscoord": f"{centre[0]}|{centre[1]}",
                                    "gsradius": rayon, "gsnamespace": 6, "gslimit": 500, "maxlag": 5})
        trouves = commons("https://commons.wikimedia.org/w/api.php?" + q)["query"]["geosearch"]
        if len(trouves) == 500: incomplets.append(rue + " (plus de 500 images autour)")
        pres = [g for g in trouves if min(dist((g["lat"], g["lon"]), p) for p in pts) < 40]
        for i in range(0, len(pres), 50):
            time.sleep(5)
            lot = {g["pageid"]: g for g in pres[i:i + 50]}
            q = urllib.parse.urlencode({"action": "query", "format": "json", "pageids": "|".join(map(str, lot)), "prop": "imageinfo",
                                        "iiprop": "url|extmetadata", "iiurlwidth": 640, "maxlag": 5})
            for ident, p in commons("https://commons.wikimedia.org/w/api.php?" + q)["query"]["pages"].items():
                ii = p["imageinfo"][0]; m = ii["extmetadata"]; lic = m.get("LicenseShortName", {}).get("value", "")
                if ii["descriptionurl"] in vus or not (lic.startswith("CC") or "ublic domain" in lic): continue
                vus.add(ii["descriptionurl"]); n_c += 1
                g = lot[int(ident)]
                lignes.append([rue, "Commons", ii["descriptionurl"], ii.get("thumburl", ii["url"]), re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip()[:120],
                               lic, m.get("DateTimeOriginal", {}).get("value", "")[:10], g["lat"], g["lon"]])
    except Exception as ex:
        incomplets.append(f"{rue} (Commons : {ex})")
    for lat, lon in pts:
        d = 0.0003
        try:
            q = urllib.parse.urlencode({"bbox": f"{lon - d},{lat - d},{lon + d},{lat + d}", "limit": 40})
            for f in lire("https://api.panoramax.xyz/api/search?" + q).get("features", []):
                if f["id"] in vus: continue
                vus.add(f["id"]); n_p += 1
                pr = f["properties"]; lo, la = f["geometry"]["coordinates"][:2]
                lignes.append([rue, "Panoramax", "https://api.panoramax.xyz/#pic=" + f["id"], f.get("assets", {}).get("sd", {}).get("href", ""),
                               ", ".join(x.get("name", "") for x in f.get("providers", [])), pr.get("license", ""), pr.get("datetime", "")[:10], la, lo])
        except Exception as ex:
            incomplets.append(f"{rue} (Panoramax : {ex})")
        time.sleep(1)
    print(rue, "points", len(pts), "rayon", rayon, "Commons", n_c, "Panoramax", n_p, flush=True)
    time.sleep(8)
with open(R / "01_REFERENCES/REFS_2026-12-24_rues.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h, delimiter=";")
    w.writerow(["rue", "source", "url_page", "url_image", "auteur", "licence", "date", "lat", "lon"])
    w.writerows(lignes)
(R / "01_REFERENCES/REFS_2026-12-24_points.json").write_text(json.dumps(tous, ensure_ascii=False))
print("total", len(lignes), "INCOMPLET :", incomplets or "rien")
