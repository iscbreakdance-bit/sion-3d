"""Télécharge les photos SOUS LICENCE OUVERTE de REFS_2026-12-23_facades.csv (mission du 23.12) vers
01_REFERENCES/PHOTOS_FACADES/<rue>/, avec CREDITS.csv (auteur, licence, page). Relançable : saute ce qui existe."""
import csv, html, re, subprocess, time, unicodedata, urllib.parse
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "01_REFERENCES"
OUT = REF / "PHOTOS_FACADES"
UA = "Mozilla/5.0 (reference-fetch)"


def net(u, dest=None):
    a = ["curl", "-sSL", "--fail", "--max-time", "90", "-A", UA]
    r = subprocess.run(a + (["-o", str(dest), u] if dest else [u]), capture_output=True)
    return r.returncode == 0, r.stdout if not dest else b""


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:40]


rows = list(csv.DictReader(open(REF / "REFS_2026-12-23_facades.csv", encoding="utf-8-sig"), delimiter=";"))
OUT.mkdir(exist_ok=True)
credits, ok, ko = [], 0, []
for n, r in enumerate(rows, 1):
    lic = r["licence"].strip()
    if not (lic.startswith("CC ") or lic.lower().startswith("public domain")):
        continue
    page = r["url_page"]
    d = OUT / slug(r["rue"])
    d.mkdir(exist_ok=True)
    f = d / f"f{n:03d}.jpg"
    if not f.exists():
        img = None
        if "commons.wikimedia.org" in page:
            name = page.split("/wiki/File:", 1)[1]
            img = "https://commons.wikimedia.org/wiki/Special:FilePath/" + name + "?width=1600"
        elif "flickr.com" in page:
            got, body = net(page)
            m = re.search(rb'<meta property="og:image" content="([^"]+)"', body) if got else None
            img = html.unescape(m.group(1).decode()) if m else None
        elif "panoramax" in page and page.endswith(".jpg"):
            img = page
        time.sleep(3)
        if not (img and net(img, f)[0] and f.stat().st_size > 5000 and f.read_bytes()[:3] in (b"\xff\xd8\xff", b"\x89PN")):
            f.unlink(missing_ok=True)
            ko.append((n, page))
            continue
        time.sleep(3)
    ok += 1
    credits.append([f.relative_to(OUT).as_posix(), r["rue"], r["auteur"], lic, page, r["description"]])
with open(OUT / "CREDITS.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h, delimiter=";")
    w.writerow(["fichier", "rue", "auteur", "licence", "url_page", "description"])
    w.writerows(credits)
print("RAPPORT photos", ok, "échecs", len(ko))
for n, p in ko:
    print("ECHEC", n, p)
