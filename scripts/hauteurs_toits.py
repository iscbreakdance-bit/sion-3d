"""Altitudes de toit des bâtiments ajoutés depuis OpenStreetMap, mesurées sur swissSURFACE3D raster (© swisstopo).
  python hauteurs_toits.py telecharger   # tuiles des bâtiments situés dans la commune de Sion
  python hauteurs_toits.py mesurer       # écrit 07_SUIVI/hauteurs_toits.json {id_osm: {h, pixels, annee}} (h : hauteur sur le sol)
Python avec numpy et Pillow (pas besoin de Blender)."""
import datetime, json, sys, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parent.parent
DOSSIER = R / "03_GEODATA/SurfaceModel"
Image.MAX_IMAGE_PIXELS = None

def lv95(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    return (2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3,
            1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3)

def dedans(x, y, r):
    d = False
    for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: d = not d
    return d

def commune():
    j = json.loads((R / "03_GEODATA/Limites_communales/Sion_identification.json").read_text())
    anneaux = []
    for f in j["results"]:
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            anneaux.append([(p[0], p[1]) for p in poly[0]])
    return anneaux

def batiments():
    """Emprises OSM retenues par batiments_manquants.py, dans la commune de Sion."""
    ajoutes = {(x, y) for x, y, _, _ in json.loads((R / "07_SUIVI/immeubles_manquants.json").read_text())}
    anneaux, sortie = commune(), []
    for e in json.loads((R / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
        if e["type"] != "way" or "geometry" not in e: continue
        r = [lv95(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
        if len(r) < 3: continue
        cx, cy = sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
        if (round(cx - 2594000), round(cy - 1120000)) not in ajoutes: continue
        if any(dedans(cx, cy, a) for a in anneaux): sortie.append((e["id"], r))
    return sortie

def tuiles(r):
    return {(int(x // 1000), int(y // 1000)) for x, y in r}

def telecharger():
    liste = json.loads((R / "07_SUIVI/hauteurs_tuiles_a_telecharger.json").read_text())
    bats = batiments()
    voulu = set().union(*(tuiles(r) for _, r in bats))
    choix = [t for t in liste if tuple(t["tuile"]) in voulu]
    print("bâtiments", len(bats), "tuiles", len(choix), "Mo", round(sum(t["octets"] for t in choix) / 1e6),
          "absentes de la liste", sorted(voulu - {tuple(t["tuile"]) for t in liste}), flush=True)
    DOSSIER.mkdir(exist_ok=True)
    echecs = []
    for t in choix:
        cible = DOSSIER / Path(t["fichier"]).name
        if cible.exists() and cible.stat().st_size == t["octets"]: continue
        if not t["url"].startswith("https://data.geo.admin.ch/"): echecs.append(cible.name); continue
        try:
            urllib.request.urlretrieve(t["url"], cible)
        except Exception as ex:
            print("échec", cible.name, ex, flush=True)
        if not cible.exists() or cible.stat().st_size != t["octets"]: echecs.append(cible.name)
    (DOSSIER / "SOURCE.json").write_text(json.dumps({"source": "swisstopo swissSURFACE3D raster, data.geo.admin.ch",
        "mention": "© swisstopo", "telecharge_le": datetime.date.today().isoformat(), "fichiers": [t["url"] for t in choix]}, ensure_ascii=False, indent=1))
    print("fichiers présents", len(list(DOSSIER.glob("*.tif"))), "échecs", echecs)

def mesurer():
    """Hauteur au-dessus du sol = médiane (surface - terrain) dans l'emprise."""
    surf = {tuple(map(int, f.name.split("_")[2].split("-"))): f for f in DOSSIER.glob("swisssurface3d-raster_*.tif")}
    sol = {tuple(map(int, f.name.split("_")[2].split("-"))): f for f in (R / "03_GEODATA").glob("Terrain*/swissalti3d*.tif")}
    par_tuile, bats = {}, batiments()
    for ident, r in bats:
        for t in tuiles(r):
            par_tuile.setdefault(t, []).append((ident, r))
    valeurs, annees = {}, {}
    for t, groupe in par_tuile.items():
        if t not in surf or t not in sol: continue
        a = np.array(Image.open(surf[t]), dtype=np.float32)
        h, w = a.shape
        d = a - np.array(Image.open(sol[t]).resize((w, h), Image.BILINEAR), dtype=np.float32)
        pas = 1000 / w
        for ident, r in groupe:
            px = [((x - t[0] * 1000) / pas, ((t[1] + 1) * 1000 - y) / pas) for x, y in r]
            x0, y0 = max(int(min(p[0] for p in px)), 0), max(int(min(p[1] for p in px)), 0)
            x1, y1 = min(int(max(p[0] for p in px)) + 1, w), min(int(max(p[1] for p in px)) + 1, h)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("1", (x1 - x0, y1 - y0))
            ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in px], fill=1)
            valeurs.setdefault(ident, []).append(d[y0:y1, x0:x1][np.array(m)])
            annees[ident] = int(surf[t].name.split("_")[1])
    res = {}
    for ident, v in valeurs.items():
        v = np.concatenate(v)
        if len(v) >= 6: res[str(ident)] = {"h": round(float(np.median(v)), 2), "pixels": int(len(v)), "annee": annees[ident]}
    (R / "07_SUIVI/hauteurs_toits.json").write_text(json.dumps(res))
    print("bâtiments", len(bats), "mesurés", len(res), "avec volume visible (2 à 45 m)", sum(2 <= x["h"] <= 45 for x in res.values()))

{"telecharger": telecharger, "mesurer": mesurer}[sys.argv[1]]()
