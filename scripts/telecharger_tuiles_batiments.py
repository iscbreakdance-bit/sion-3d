"""Télécharge les tuiles de bâtiments déjà identifiées, sans écrasement."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
LISTE = json.loads((ROOT / "07_SUIVI" / "moderne" / "tuiles_batiments_sion.json").read_text())["tuiles"]
DOSSIER = ROOT / "03_GEODATA" / "Batiments_3D" / "tuiles"
DOSSIER.mkdir(parents=True, exist_ok=True)
LIMITE = 120 * 1024**2

def telecharger(url):
    nom = url.split("/sb2_0/")[-1].replace("/", "_")
    fichier = DOSSIER / nom
    if fichier.exists():
        return (url, fichier.stat().st_size, "existant")
    req = urllib.request.Request(url, headers={"User-Agent": "SionModerne3D/1.0"})
    donnees = urllib.request.urlopen(req, timeout=60).read()
    if not donnees.startswith(b"b3dm"):
        raise ValueError(f"Pas un b3dm : {url}")
    fichier.write_bytes(donnees)
    return (url, len(donnees), "telecharge")

with ThreadPoolExecutor(max_workers=6) as pool:
    resultats = list(pool.map(telecharger, LISTE))
total = sum(r[1] for r in resultats)
if total > LIMITE:
    raise RuntimeError(f"Plafond dépassé après téléchargement : {total}")
(ROOT / "07_SUIVI" / "moderne" / "tuiles_batiments_controle.json").write_text(json.dumps({"nombre": len(resultats), "octets": total, "resultats": resultats}, indent=2))
print("TUILES", len(resultats), "OCTETS", total)
