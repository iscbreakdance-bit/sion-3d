"""Collection 36_ROUTES_FUSION : routes, rues, ruelles, chemins, sentiers et trottoirs du réseau fusionné
(03_GEODATA/Routes_fusion/reseau_routes.geojson : SwissTLM3D + OpenStreetMap + photo aérienne).
Coordonnées scène = LV95 moins E 2594000 / N 1120000 ; altitude = terrain via sol_bvh() ; rubans à +2 cm.
Matériaux : asphalte / pavé / gravier (couleur() de commun.py). Relançable : vide et reconstruit seulement 36_ROUTES_FUSION.
Ne touche à aucune autre collection.
Lancer :  06_SCRIPTS/blender.sh 06_SCRIPTS/routes_fusion.py
© swisstopo, © OpenStreetMap contributors (ODbL)."""
import json
import math
import sys
from pathlib import Path

import bpy

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

# ---- réglages ----
# Par défaut seulement ce que les collections 05_ROUTES_SWISSTLM3D / 14_CHEMINS_SECTEUR n'ont pas (OSM) : évite deux rubans
# superposés (scintillement). Ajouter "swisstlm3d" pour reconstruire aussi tout le réseau SwissTLM3D.
SOURCES = {"osm"}
INCLURE_PHOTO = False      # tronçons détectés sur photo, confiance faible : à vérifier avant de les activer
DECAL_X, DECAL_Y = 2594000.0, 1120000.0
HAUTEUR = 0.02             # ruban à +2 cm du sol
# quelques mm de plus par type : là où deux rubans se croisent, ils ne sont pas à la même hauteur (pas de scintillement)
DECALAGE = {"sentier": 0.000, "chemin": 0.001, "ruelle": 0.002, "rue": 0.003, "route": 0.004, "autoroute": 0.005,
            "pieton": 0.006, "trottoir": 0.008}
PAS = {"autoroute": 3.0, "route": 2.0, "rue": 2.0, "ruelle": 1.5, "chemin": 1.5, "sentier": 1.5, "pieton": 1.5, "trottoir": 1.5}
NOM = "36_ROUTES_FUSION"
SRC = ICI.parent / "03_GEODATA/Routes_fusion/reseau_routes.geojson"

data = json.loads(SRC.read_text())
MATS = {"asphalte": couleur("ROUTE_FUSION_ASPHALTE", (0.13, 0.13, 0.14), rugosite=0.92, variation=0.10),
        "pave": couleur("ROUTE_FUSION_PAVE", (0.36, 0.34, 0.31), rugosite=0.95, variation=0.18, echelle=2.5),
        "gravier": couleur("ROUTE_FUSION_GRAVIER", (0.50, 0.45, 0.36), rugosite=1.0, variation=0.15, echelle=1.5)}
IDX = {"asphalte": 0, "pave": 1, "gravier": 2}

if NOM in bpy.data.collections:  # relance : on ne vide que notre propre collection
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)

z_sol = sol_bvh()


def densifier(pts, pas):
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        d = math.dist(a, b)
        k = max(1, math.ceil(d / pas))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
    return out


# un maillage par type de voie ; trois matériaux dans chacun
geo = {}
stats = {"lignes": 0, "ignorees_pont_tunnel": 0, "ignorees_hors_terrain": 0, "longueur_m": 0.0}
par_type = {}
for f in data["features"]:
    p = f["properties"]
    if p["source"] not in SOURCES and not (INCLURE_PHOTO and p["source"] == "photo"):
        continue
    if p.get("pont") or p.get("tunnel"):
        stats["ignorees_pont_tunnel"] += 1
        continue
    typ, larg = p["type"], float(p["largeur"])
    pts = [(e - DECAL_X, n - DECAL_Y) for e, n in f["geometry"]["coordinates"]]
    centre = densifier(pts, PAS.get(typ, 2.0))
    # hauteurs ; on coupe la ligne là où le terrain manque
    morceau = []
    morceaux = []
    for q in centre:
        z = z_sol(*q)
        if z is None:
            if len(morceau) > 1:
                morceaux.append(morceau)
            morceau = []
        else:
            morceau.append((q[0], q[1], z))
    if len(morceau) > 1:
        morceaux.append(morceau)
    if not morceaux:
        stats["ignorees_hors_terrain"] += 1
        continue
    V, F = geo.setdefault(typ, ([], [], []))[:2]
    mats = geo[typ][2]
    for m in morceaux:
        n = len(m)
        gauche, droite = [], []
        for i, (x, y, z) in enumerate(m):
            a = m[max(i - 1, 0)]
            b = m[min(i + 1, n - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / d * larg / 2, dx / d * larg / 2
            for s, lst in ((1, gauche), (-1, droite)):
                px, py = x + s * nx, y + s * ny
                zz = z_sol(px, py)
                lst.append((px, py, (z if zz is None else zz) + HAUTEUR + DECALAGE.get(typ, 0.0)))
        base = len(V)
        V.extend(gauche)
        V.extend(droite)
        for i in range(n - 1):
            F.append([base + n + i, base + n + i + 1, base + i + 1, base + i])  # normale vers le haut
            mats.append(IDX.get(p.get("rev", "asphalte"), 0))
        stats["longueur_m"] += sum(math.dist(a[:2], b[:2]) for a, b in zip(m, m[1:]))
    stats["lignes"] += 1
    par_type[typ] = par_type.get(typ, 0) + 1

for typ, (V, F, mats) in geo.items():
    if not F:
        continue
    o = maillage(col, f"ROUTES_FUSION_{typ}", V, F, [MATS["asphalte"], MATS["pave"], MATS["gravier"]], mats, ombre=False)
    o["largeur_note"] = "largeurs estimées (classe de route ou balise OSM width)"

stats["longueur_m"] = round(stats["longueur_m"])
stats["par_type"] = par_type
rapport = ICI.parent / "03_GEODATA/Routes_fusion/construction_blender.json"
rapport.write_text(json.dumps(stats, indent=2))
print("RAPPORT", json.dumps(stats))
enregistrer()
