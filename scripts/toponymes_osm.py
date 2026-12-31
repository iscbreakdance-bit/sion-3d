"""Collection 30_TOPONYMES : noms de lieux (quartiers, villages, sommets, cours d'eau, bâtiments publics) en texte debout,
lisible depuis le sud. Source OpenStreetMap (© OpenStreetMap contributors, ODbL). Masquée au rendu par défaut
(collection.hide_render = True) pour ne pas changer les images ; à activer pour une vue annotée. Relançable."""
import json
import math
import sys
from pathlib import Path

import bpy

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, sol_bvh  # noqa: E402

OSM = ICI.parent / "03_GEODATA" / "OSM_commune"
NOM = "30_TOPONYMES"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    for o in list(col.objects):
        c = o.data
        bpy.data.objects.remove(o)
        if c.users == 0:
            bpy.data.curves.remove(c)
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
col.hide_render = True
sol = sol_bvh()


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


mat = bpy.data.materials.get("Toponyme")
if mat is None:
    mat = bpy.data.materials.new("Toponyme")
    mat.use_nodes = True
    b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.95, 0.9, 0.5, 1)
    b.inputs["Emission Color"].default_value = (0.95, 0.9, 0.5, 1)
    b.inputs["Emission Strength"].default_value = 1.0

# Exclus : avions exposés à l'aéroport et noms sans intérêt pour la maquette. Voisins : affichés en petit.
EXCLUS = {"Real Fly", "Hawker Hunter", "Abandonned Aircraft", "De Havilland Hunter"}
VOISINS = {"Nendaz", "Basse-Nendaz", "Veysonnaz", "Vex", "Savièse", "Nax", "Mase", "Hérémence", "Vernamiège", "Chandolin",
           "Daillon", "Plan-Conthey", "Les Agettes", "Saint-Léonard", "Aproz", "Sensine", "Pont de la Morge", "Granois",
           "Roumaz", "Saint-Germain", "Sornard", "Châteauneuf", "Uvrier"}
elements = []
for e in json.loads((OSM / "toponymes.json").read_text())["elements"]:
    t = e.get("tags", {})
    pos = (e["lat"], e["lon"]) if "lat" in e else (e["center"]["lat"], e["center"]["lon"])
    pl = t.get("place")
    if pl in ("town", "city"):
        taille, haut = 170, 60
    elif pl == "village":
        taille, haut = 110, 50
    elif pl in ("suburb", "quarter", "neighbourhood"):
        taille, haut = 70, 40
    elif pl in ("hamlet", "locality", "farm", "square", "isolated_dwelling"):
        taille, haut = 50, 35
    elif t.get("natural") in ("peak", "saddle", "hill", "rock", "cliff", "ridge", "spring"):
        taille, haut = 80, 30
    else:
        taille, haut = 45, 30
    if t["name"] in EXCLUS:
        continue
    if t["name"] in VOISINS:  # communes voisines : petit et en dernier, pour ne pas écraser les noms de Sion
        taille, haut = taille * 0.55, haut * 0.8
    elements.append((t["name"], pos, taille, haut))
for e in json.loads((OSM / "eau.json").read_text())["elements"]:
    t = e.get("tags", {})
    if e["type"] == "way" and t.get("name") and t.get("waterway") in ("river", "canal", "stream") and "geometry" in e:
        g = e["geometry"][len(e["geometry"]) // 2]
        elements.append((t["name"], (g["lat"], g["lon"]), 60 if t["waterway"] == "river" else 40, 25))
for e in json.loads((OSM / "batiments_publics.json").read_text())["elements"]:
    t = e.get("tags", {})
    if e["type"] == "way" and t.get("name") and (t.get("building") in ("hospital", "stadium", "university", "castle", "train_station", "cathedral")
                                              or t.get("amenity") in ("hospital", "university", "townhall", "theatre", "museum")):
        g = e["geometry"][len(e["geometry"]) // 2]
        elements.append((t["name"], (g["lat"], g["lon"]), 38, 45))

vus, n, poses = set(), 0, []
# priorité aux grands noms ; un nom qui chevauche un nom déjà posé (même zone vue du sud) est sauté
elements.sort(key=lambda e: -e[2])
for nom, (lat, lon), taille, haut in elements:
    x, y = local(lat, lon)
    larg = len(nom) * taille * 0.5
    if any(abs(x - px) < (larg + pl) / 2 and abs(y - py) < 120 and abs((haut) - ph) < taille for px, py, pl, ph in poses):
        continue
    poses.append((x, y, larg, haut))
    if not (-4980 < x < 5480 and -6480 < y < 2990) or (nom, round(x / 30), round(y / 30)) in vus:
        continue
    z = sol(x, y)
    if z is None:
        continue
    vus.add((nom, round(x / 30), round(y / 30)))
    cu = bpy.data.curves.new("T_" + nom[:30], "FONT")
    cu.body, cu.size, cu.align_x, cu.extrude = nom, taille, "CENTER", taille * 0.02
    o = bpy.data.objects.new("T_" + nom[:30], cu)
    o.location = (x, y, z + haut)
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.visible_shadow = False
    cu.materials.append(mat)
    col.objects.link(o)
    n += 1
print("RAPPORT toponymes", n)
enregistrer()
print("RAPPORT enregistré")
