"""Collection 31_MURS_OSM : murs de soutènement, murs, murs de ville et falaises (OSM, © OpenStreetMap contributors, ODbL),
rubans verticaux qui suivent le sol. Hors secteur fin pour les simples murs et les murs de ville (déjà traités au centre).
Relançable : la collection est refaite. Enregistre à la fin."""
import json
import math
import sys
from pathlib import Path

import bpy

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402

OSM = ICI.parent / "03_GEODATA" / "OSM_commune" / "murs.json"
NOM = "31_MURS_OSM"
if NOM in bpy.data.collections:
    c = bpy.data.collections[NOM]
    for o in list(c.objects):
        me = o.data
        bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)
else:
    c = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(c)
sol = sol_bvh()


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


def hauteur(t, defaut):
    try:
        return float(str(t.get("height", defaut)).replace("m", "").strip())
    except ValueError:
        return defaut


M = {
    "soutenement": couleur("OSM mur soutènement", (0.42, 0.38, 0.33), 0.95),
    "mur": couleur("OSM mur", (0.55, 0.5, 0.43), 0.95),
    "ville": couleur("OSM rempart", (0.5, 0.45, 0.38), 0.95),
    "falaise": couleur("OSM falaise", (0.36, 0.33, 0.3), 1.0, variation=0.25, echelle=2.0),
}
mats = list(M)
V, F, I = [], [], []
n = {k: 0 for k in M}
longueur = {k: 0.0 for k in M}
for e in json.loads(OSM.read_text())["elements"]:
    t = e.get("tags", {})
    if e["type"] != "way" or "geometry" not in e:
        continue
    if t.get("barrier") == "retaining_wall":
        cat, h, ep = "soutenement", hauteur(t, 2.5), 0.5
    elif t.get("barrier") == "wall":
        cat, h, ep = "mur", hauteur(t, 1.4), 0.3
    elif t.get("barrier") == "city_wall":
        cat, h, ep = "ville", hauteur(t, 7.0), 1.2
    # falaises OSM non posées depuis le 22.12 : le relief du terrain les montre déjà, les rubans gris ressemblaient à des remparts
    else:
        continue
    p = [local(g["lat"], g["lon"]) for g in e["geometry"]]
    # sous-division tous les 4 m
    q = []
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(d // 4))
        q += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    q.append(p[-1])
    pts = []
    for x, y in q:
        if not (-4980 < x < 5480 and -6480 < y < 2990):
            continue
        if cat in ("mur", "ville") and abs(x) < 1000 and abs(y) < 1000:
            continue
        z = sol(x, y)
        if z is None:
            continue
        pts.append((x, y, z))
    if len(pts) < 2:
        continue
    # falaises : le haut suit une altitude lissée (±16 m) pour éviter les dents de scie du maillage de terrain
    zs = [p3[2] for p3 in pts]
    if cat == "falaise":
        zs = [sum(zs[max(0, i - 4):i + 5]) / len(zs[max(0, i - 4):i + 5]) for i in range(len(zs))]
    b = len(V)
    for i, (x, y, z) in enumerate(pts):
        a, c2 = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dx, dy = c2[0] - a[0], c2[1] - a[1]
        ll = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ll * ep / 2, dx / ll * ep / 2
        zb = z - (1.0 if cat != "falaise" else 3.0)
        zt = zs[i] + h
        V += [(x + nx, y + ny, zb), (x + nx, y + ny, zt), (x - nx, y - ny, zt), (x - nx, y - ny, zb)]
    for i in range(len(pts) - 1):
        o0, o1 = b + 4 * i, b + 4 * (i + 1)
        for a, c2 in ((0, 1), (1, 2), (2, 3)):
            F.append([o0 + a, o0 + c2, o1 + c2, o1 + a])
            I.append(mats.index(cat))
    longueur[cat] += sum(math.hypot(b2[0] - a2[0], b2[1] - a2[1]) for a2, b2 in zip(pts, pts[1:]))
    n[cat] += 1
if V:
    maillage(c, "OSM_murs", V, F, [M[k] for k in mats], I)
print("RAPPORT murs", n, {k: round(v) for k, v in longueur.items()}, "faces", len(F))
enregistrer()
print("RAPPORT enregistré")
