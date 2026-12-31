"""Télécharge la liste d'images libres approuvée par l'auteur (31.12). Relançable : ne reprend pas ce qui existe."""
import csv, json, re, shutil, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

P = Path(__file__).resolve().parent.parent
LISTE = Path(sys.argv[1])  # copie figée de la liste approuvée
OUT = P / "01_REFERENCES/images_libres_2026-12-31"
UA = {"User-Agent": "Sion3D-references/1.0 (usage personnel)"}
HOTES = ("api.panoramax.xyz", "panoramax.openstreetmap.fr", "panoramax.mapcomplete.org", "panoramax.ign.fr", "commons.wikimedia.org",
         "upload.wikimedia.org", "thumb.wikimedia.org", "www.flickr.com", "live.staticflickr.com")
MAX = 60_000_000


def lire(url):
    for essai in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                data = r.read(MAX + 1)
                if len(data) > MAX:
                    raise ValueError("plus de 60 Mo")
                return data
        except urllib.error.HTTPError as e:
            if e.code != 429 or essai == 3:
                raise
            attente = int(e.headers.get("Retry-After") or 30)
            if attente > 300:
                raise
            time.sleep(attente)


def adresse(a):
    lien = a["lien"]
    if a["source"] == "Panoramax":
        assets = json.loads(lire(lien))["assets"]
        return (assets.get("hd") or assets["sd"])["href"]
    if a["source"] == "Wikimedia Commons":
        titre = urllib.parse.unquote(lien.split("/wiki/", 1)[1])
        q = urllib.parse.urlencode({"action": "query", "titles": titre, "prop": "imageinfo", "iiprop": "url", "iiurlwidth": 1920, "format": "json"})
        pages = json.loads(lire("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"]
        info = next(iter(pages.values()))["imageinfo"][0]
        time.sleep(15.0)
        return info.get("thumburl") or info["url"]
    q = urllib.parse.urlencode({"url": lien, "format": "json"})
    return json.loads(lire("https://www.flickr.com/services/oembed/?" + q))["url"]


def propre(t):
    return re.sub(r"[^\w\-]+", "_", t).strip("_")[:60] or "x"


OUT.mkdir(exist_ok=True)
lignes = list(csv.DictReader(LISTE.open(encoding="utf-8")))
total, echecs, refus = 0, [], {}
# images déjà prises par le lot A (autre dossier) : on ne les reprend pas
ailleurs = set()
for m in (P / "01_REFERENCES/photos_libres_lotA_2026-12-31").glob("MANIFEST.csv"):
    for r in csv.DictReader(m.open(encoding="utf-8")):
        ailleurs.update(v for v in r.values() if v and v.startswith("https://"))
with (OUT / "SOURCES.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["fichier", "quartier", "titre", "auteur", "licence", "date", "latitude", "longitude", "page"])
    for n, a in enumerate(lignes, 1):
        dossier = OUT / propre(a["quartier"])
        base = f"{n:03d}_{propre(a['lieu'])}"
        deja = list(dossier.glob(base + ".*"))
        if not deja and a["lien"] in ailleurs:
            continue
        try:
            if deja:
                f = deja[0]
            else:
                if shutil.disk_usage(OUT).free < 30e9:
                    sys.exit("arrêt : moins de 30 Go libres")
                hote = urllib.parse.urlparse(a["lien"]).netloc
                if refus.get(hote, 0) >= 2:
                    raise ValueError("source arrêtée après des refus")
                url = adresse(a)
                u = urllib.parse.urlparse(url)
                if u.scheme != "https" or u.netloc not in HOTES:
                    raise ValueError("hôte non prévu : " + u.netloc)
                data = lire(url)
                ext = ".jpg" if data[:2] == b"\xff\xd8" else ".png" if data[:8] == b"\x89PNG\r\n\x1a\n" else ".tif" if data[:4] in (b"II*\x00", b"MM\x00*") else None
                if not ext:
                    raise ValueError("pas une image jpg/png/tif")
                dossier.mkdir(exist_ok=True)
                f = dossier / (base + ext)
                f.write_bytes(data)
                time.sleep(15.0 if a["source"] == "Wikimedia Commons" else 1.0)
            total += f.stat().st_size
            w.writerow([f.relative_to(OUT), a["quartier"], a["lieu"], a["auteur"], a["licence"], a["date"], a["latitude"], a["longitude"], a["lien"]])
        except Exception as e:
            if isinstance(e, urllib.error.HTTPError) and e.code in (401, 403, 429):
                hote = urllib.parse.urlparse(a["lien"]).netloc
                refus[hote] = refus.get(hote, 0) + 1
            echecs.append((n, a["source"], a["lien"], str(e)[:120]))
        if n % 25 == 0:
            print(n, "/", len(lignes), round(total / 1e6), "Mo,", len(echecs), "échecs", flush=True)
with (OUT / "ECHECS.csv").open("w", newline="", encoding="utf-8") as fh:
    csv.writer(fh).writerows([["n", "source", "page", "erreur"], *echecs])
print("FINI", len(lignes) - len(echecs), "images", round(total / 1e6), "Mo,", len(echecs), "échecs")
