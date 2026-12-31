"""Télécharge des photos RÉELLES de Sion depuis Wikimedia Commons (1280 px) dans 01_REFERENCES/Photos_Sion_rues/<thème>/ et complète CREDITS.csv
(auteur, licence CC BY-SA / domaine public, page source) + INDEX.html. Ne retélécharge pas ce qui existe déjà. Citer l'auteur si republié."""
import csv, html, json, re, time, urllib.parse, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]
OUT = R / "01_REFERENCES" / "Photos_Sion_rues"; OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "sion3d-local/1.0 (reference images, local use)"}
API = "https://commons.wikimedia.org/w/api.php"
CATS = {"Rue du Grand-Pont (Sion)": "Grand-Pont", "Fountains in Sion": "Fontaines", "Rue de Conthey (Sion)": "Rue_de_Conthey", "Rue des Châteaux (Sion)": "Rue_des_Chateaux",
        "Streets in Sion": "Rues_diverses", "Rue de Lausanne (Sion)": "Rue_de_Lausanne", "Place de la Planta (Sion)": "Place_de_la_Planta", "Place du Midi (Sion)": "Place_du_Midi",
        "Rue du Vieux-Collège (Sion)": "Rue_du_Vieux-College", "Rue Saint-Théodule (Sion)": "Rue_Saint-Theodule", "Public art in Sion": "Art_public"}
def get(url):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except Exception:
            time.sleep(20 * (k + 1))
    raise RuntimeError(url)
cred = OUT / "CREDITS.csv"
rows = list(csv.DictReader(open(cred))) if cred.exists() else []
vus = {r["titre_commons"] for r in rows}
for c, theme in CATS.items():
    q = urllib.parse.urlencode({"action": "query", "generator": "categorymembers", "gcmtitle": "Category:" + c, "gcmtype": "file", "gcmlimit": 60, "prop": "imageinfo",
        "iiprop": "url|extmetadata", "iiurlwidth": 1280, "iiextmetadatafilter": "LicenseShortName|Artist", "format": "json"})
    time.sleep(5)
    try:
        pages = json.loads(get(API + "?" + q)).get("query", {}).get("pages", {})
    except Exception as e:
        print("catégorie échec", c, e); continue
    for p in pages.values():
        t = p["title"][5:]; i = p["imageinfo"][0]
        if t in vus or not t.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        vus.add(t)
        lic = i["extmetadata"].get("LicenseShortName", {}).get("value", "?")
        art = re.sub("<[^>]+>", "", i["extmetadata"].get("Artist", {}).get("value", "?")).strip()
        nom = re.sub(r"[^A-Za-z0-9._-]+", "_", t)
        d = OUT / theme; d.mkdir(exist_ok=True)
        try:
            time.sleep(3); (d / nom).write_bytes(get(i.get("thumburl") or i["url"]))
        except Exception as e:
            print("échec", t, str(e)[:60]); continue
        rows.append({"fichier": nom, "titre_commons": t, "auteur": art, "licence": lic, "page_source": i["descriptionurl"], "categorie": theme})
        print("OK", theme, nom)
with open(cred, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["fichier", "titre_commons", "auteur", "licence", "page_source", "categorie"]); w.writeheader(); w.writerows(rows)
# galerie
ancien = {"Grand-Pont (Sion)": "Grand-Pont"}
h = ['<!doctype html><meta charset=utf-8><title>Références photo — Sion</title><style>body{font:14px sans-serif;margin:20px;background:#222;color:#eee}img{height:220px;margin:4px;border-radius:4px}figure{display:inline-block;margin:6px;max-width:420px;vertical-align:top}figcaption{font-size:11px;color:#aaa}a{color:#8cf}</style><h1>Photos réelles de Sion (Wikimedia Commons)</h1><p>CC BY-SA / domaine public : citer l’auteur si republié. Détails : CREDITS.csv.</p>']
cur = None
def theme_de(r):
    c = r["categorie"]
    return CATS.get(c, c)
for r in sorted(rows, key=theme_de):
    t = theme_de(r)
    if t != cur:
        h.append(f'<h2>{t.replace("_", " ")}</h2>'); cur = t
    h.append(f'<figure><a href="{t}/{r["fichier"]}"><img src="{t}/{r["fichier"]}" loading=lazy></a><figcaption>{html.escape(r["auteur"][:60])} · {r["licence"]} · <a href="{r["page_source"]}">source</a></figcaption></figure>')
(OUT / "INDEX.html").write_text("\n".join(h))
print("TOTAL", len(rows))
