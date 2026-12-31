"""Télécharge relief et orthophoto modernes pour toute la commune de Sion."""
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SUIVI = ROOT / "07_SUIVI" / "moderne"
SUIVI.mkdir(parents=True, exist_ok=True)
JOURNAL = SUIVI / "telechargements_commune.json"
if JOURNAL.exists():
    raise FileExistsError(f"Refus d'écraser : {JOURNAL}")
BBOX = [2589000, 1113500, 2599500, 1123000]
LIMITE = 300 * 1024**2
resultats = []
total = 0

def telecharger(url, destination):
    global total
    if destination.exists() and destination.stat().st_size:
        return {"etat": "existant", "octets": destination.stat().st_size}
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(destination.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "SionModerne3D/1.0"})
    try:
        sha = hashlib.sha256()
        with urllib.request.urlopen(req, timeout=120) as reponse, temp.open("wb") as sortie:
            while bloc := reponse.read(1024**2):
                total += len(bloc)
                if total > LIMITE:
                    raise ValueError("Plafond de 300 Mio dépassé")
                sortie.write(bloc)
                sha.update(bloc)
        temp.replace(destination)
        return {"etat": "telecharge", "octets": destination.stat().st_size, "sha256": sha.hexdigest()}
    except Exception:
        if temp.exists():
            temp.unlink()
        raise

for e in range(BBOX[0] // 1000, (BBOX[2] - 1) // 1000 + 1):
    for n in range(BBOX[1] // 1000, (BBOX[3] - 1) // 1000 + 1):
        nom = f"swissalti3d_2024_{e}-{n}_2_2056_5728.tif"
        url = f"https://data.geo.admin.ch/ch.swisstopo.swissalti3d/swissalti3d_2024_{e}-{n}/{nom}"
        destination = ROOT / "03_GEODATA" / "Terrain_commune" / nom
        resultat = {"type": "relief_2024", "url": url, "fichier": str(destination.relative_to(ROOT))}
        try:
            resultat.update(telecharger(url, destination))
        except Exception as erreur:
            resultat.update({"etat": "echec", "erreur": str(erreur)})
        resultats.append(resultat)
        print(nom, resultat["etat"])

params = {
    "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap",
    "LAYERS": "ch.swisstopo.swissimage-product", "STYLES": "", "CRS": "EPSG:2056",
    "BBOX": ",".join(map(str, BBOX)), "WIDTH": "4096", "HEIGHT": "3687",
    "FORMAT": "image/png", "TIME": "current",
}
url = "https://wms.geo.admin.ch/?" + urllib.parse.urlencode(params)
image = ROOT / "03_GEODATA" / "Orthophotos_actuelles" / "Sion_commune_actuelle.png"
resultat = {"type": "orthophoto_actuelle", "url": url, "fichier": str(image.relative_to(ROOT)), "date_exacte_prise_vue": "non verifiee"}
try:
    resultat.update(telecharger(url, image))
    image.with_suffix(".pgw").write_text(
        f"{(BBOX[2]-BBOX[0])/4096}\n0\n0\n{-(BBOX[3]-BBOX[1])/3687}\n"
        f"{BBOX[0]+(BBOX[2]-BBOX[0])/8192}\n{BBOX[3]-(BBOX[3]-BBOX[1])/7374}\n", encoding="ascii")
except Exception as erreur:
    resultat.update({"etat": "echec", "erreur": str(erreur)})
resultats.append(resultat)
JOURNAL.write_text(json.dumps({"bbox": BBOX, "total_nouveaux_octets": total, "resultats": resultats}, ensure_ascii=False, indent=2), encoding="utf-8")
print("TOTAL", total, "JOURNAL", JOURNAL)
if any(r["etat"] == "echec" for r in resultats):
    raise SystemExit(2)
