"""Identifie seulement les tuiles 3D qui intersectent la commune de Sion."""
import json
import math
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://3d.geo.admin.ch/ch.swisstopo.swissbuildings3d.3d/v1/20261116/sb2_0/"
CACHE = ROOT / "03_GEODATA" / "Batiments_3D" / "index"
CACHE.mkdir(parents=True, exist_ok=True)
# Zone communale avec marge, degrés WGS84.
ZONE = (7.285, 46.175, 7.445, 46.295)
trouves = []
vus = set()

def intersecte(region):
    if not region:
        return True
    ouest, sud, est, nord = region[:4]
    return not (est < math.radians(ZONE[0]) or ouest > math.radians(ZONE[2]) or nord < math.radians(ZONE[1]) or sud > math.radians(ZONE[3]))

def obtenir_json(url):
    if url in vus:
        return None
    vus.add(url)
    if len(vus) > 100:
        raise RuntimeError("Trop d'index : arrêt de sécurité")
    nom = url.removeprefix(BASE).replace("/", "_")
    req = urllib.request.Request(url, headers={"User-Agent": "SionModerne3D/1.0"})
    donnees = urllib.request.urlopen(req, timeout=60).read()
    (CACHE / nom).write_bytes(donnees)
    return json.loads(donnees)

def parcourir(noeud, base):
    if not intersecte(noeud.get("boundingVolume", {}).get("region")):
        return
    contenu = noeud.get("content")
    if contenu:
        url = urllib.parse.urljoin(base, contenu.get("uri", contenu.get("url", "")))
        if url.endswith(".json"):
            enfant = obtenir_json(url)
            if enfant:
                parcourir(enfant["root"], url)
        elif url.endswith(".b3dm"):
            trouves.append(url)
    for enfant in noeud.get("children", []):
        parcourir(enfant, base)

parcourir(obtenir_json(BASE + "tileset.json")["root"], BASE + "tileset.json")
sortie = ROOT / "07_SUIVI" / "moderne" / "tuiles_batiments_sion.json"
sortie.write_text(json.dumps({"version": "20261116", "zone_wgs84": ZONE, "tuiles": trouves}, indent=2), encoding="utf-8")
print("INDEX", len(vus), "TUILES", len(trouves))
print("\n".join(trouves))
