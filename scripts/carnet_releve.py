"""Carnet PDF pour le relevé sur place : une page par quartier rouge ou orange (vue aérienne + liste)."""
import re, unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]
src = (P / "06_SCRIPTS/carte_releve.py").read_text()
zones = re.findall(r'^    \("([^"]+)", [\d.]+, [\d.]+, (BON|PEU|RIEN), "([^"]*)"', src, re.M)
vues = {f.stem: f for f in (P / "07_SUIVI/quartiers/aerien").glob("*.jpg")}
def mots(t):
    t = unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()
    return set(re.findall(r"[a-z]+", t)) - {"de", "la", "les", "zone", "industrielle"}
def police(n): return ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", n)
COMMUN = ["2 rues : façades des deux côtés, de face", "Plaques de rue et numéros", "Lampadaires (entier + tête)",
          "Panneaux et marquages au sol", "Bancs, poubelles, bornes, hydrants", "Devantures et enseignes", "Sols, bordures, murs de près"]
pages, sans = [], []
for nom, niv, quoi in sorted((z for z in zones if z[1] != "BON"), key=lambda z: (z[1] != "RIEN", z[0])):
    m = mots(nom)
    cle = max(vues, key=lambda k: (len(m & mots(k)), -len(mots(k) - m)))
    page = Image.new("RGB", (1240, 1754), "white"); d = ImageDraw.Draw(page)
    d.text((60, 50), nom, font=police(54), fill="black")
    d.text((60, 125), ("Rouge : aucune vraie image" if niv == "RIEN" else "Orange : à compléter"), font=police(28), fill=(190, 30, 30) if niv == "RIEN" else (190, 110, 0))
    if m & mots(cle):
        v = Image.open(vues[cle]).convert("RGB"); v.thumbnail((1120, 1000)); page.paste(v, ((1240 - v.width) // 2, 180))
    else:
        sans.append(nom)
    y = 1215
    for i, ligne in enumerate(["En priorité : " + quoi] + COMMUN):
        if i == 0:
            while len(ligne) > 72:
                c = ligne.rfind(" ", 0, 72); d.text((60, y), ligne[:c], font=police(30), fill="black"); ligne = ligne[c + 1:]; y += 40
        d.rectangle((60, y + 6, 82, y + 28), outline="black", width=2) if i else None
        d.text((100 if i else 60, y), ligne, font=police(30), fill="black"); y += 55 if i == 0 else 48
    d.text((60, 1700), "Sion 3D, relevé sur place. Vue : © swisstopo, SWISSIMAGE 2023.", font=police(22), fill="gray")
    pages.append(page)
out = P / "07_SUIVI/carte/CARNET_RELEVE.pdf"
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150)
print(len(pages), "pages ; sans vue :", sans, round(out.stat().st_size / 1e6, 1), "Mo")
import os
pages[0].save(os.environ.get("APERCU", "/dev/null"), "JPEG")
