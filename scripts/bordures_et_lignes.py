"""Collection 39_BORDURES_LIGNES : bordures de trottoir et lignes blanches de rive.
- Bordures : sur le bord des trottoirs OSM tourné vers la route la plus proche (déduit des axes du réseau), liseré clair 0,15 m x 0,12 m.
  Sans route à moins de 12 m, ou en cas de doute : les deux bords.
- Lignes de rive : ligne blanche continue 0,12 m, à 0,25 m du bord, de chaque côté des routes et autoroutes (SwissTLM3D + OSM), à +5 cm du sol.
Ponts et tunnels ignorés. Relançable : ne vide que sa propre collection. Rien d'autre n'est touché.
Positions déduites des données de réseau (largeurs estimées) : pas relevées sur le terrain.
© swisstopo, © OpenStreetMap contributors (ODbL).
Après un passage : relancer pavage_osm.py, sinon des lignes reviennent sur les rues piétonnes."""
import json, math, sys
from pathlib import Path
import bpy
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh, sol_chaussee
DX, DY = 2594000.0, 1120000.0
NOM = "39_BORDURES_LIGNES"
data = json.loads((ICI.parent / "03_GEODATA/Routes_fusion/reseau_routes.geojson").read_text())
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
z_sol = sol_chaussee(sol_bvh())
mat_b = couleur("BORDURE_GRANIT", (0.62, 0.61, 0.58), rugosite=0.9, variation=0.10)
mat_l = couleur("LIGNE_BLANCHE", (0.92, 0.92, 0.90), rugosite=0.7, variation=0.04)

def densifier(pts, pas):
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        k = max(1, math.ceil(math.dist(a, b) / pas))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
    return out

def morceaux(centre):
    res, cur = [], []
    for q in centre:
        z = z_sol(*q)
        if z is None:
            if len(cur) > 1: res.append(cur)
            cur = []
        else: cur.append((q[0], q[1], z))
    if len(cur) > 1: res.append(cur)
    return res

def bande(V, F, m, decal, larg, haut, avec_cotes):
    """bande de largeur larg, décalée latéralement de decal, dessus à +haut ; avec_cotes : ajoute les deux flancs jusqu'à +0,01."""
    n = len(m); g = []; d = []
    for i, (x, y, z) in enumerate(m):
        a = m[max(i - 1, 0)]; b = m[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / l, dx / l
        for s, lst in ((1, g), (-1, d)):
            c = decal + s * larg / 2
            px, py = x + nx * c, y + ny * c
            zz = z_sol(px, py)
            lst.append((px, py, (z if zz is None else zz) + haut))
    base = len(V); V.extend(g); V.extend(d)
    for i in range(n - 1):
        F.append([base + i, base + i + 1, base + n + i + 1, base + n + i])
    if avec_cotes:
        bs = len(V)
        V.extend([(p[0], p[1], p[2] - haut + 0.01) for p in g]); V.extend([(p[0], p[1], p[2] - haut + 0.01) for p in d])
        for i in range(n - 1):
            F.append([base + i, bs + i, bs + i + 1, base + i + 1])            # flanc g
            F.append([base + n + i, base + n + i + 1, bs + n + i + 1, bs + n + i])  # flanc d

from mathutils import Vector, kdtree
axes = []
for f in data["features"]:
    p = f["properties"]
    if p["type"] in ("route", "rue", "ruelle", "autoroute") and not p.get("tunnel"):
        axes += densifier([(e - DX, n - DY) for e, n in f["geometry"]["coordinates"]], 1.0)
kd = kdtree.KDTree(len(axes))
for i, (x, y) in enumerate(axes): kd.insert(Vector((x, y, 0)), i)
kd.balance()

def cotes_route(m, demi):
    """côtés à border : celui qui est nettement plus près d'un axe de route ; les deux si aucune route à moins de 12 m ou doute."""
    moy = {}
    for s in (1, -1):
        d = []
        for i, (x, y, z) in enumerate(m):
            a = m[max(i - 1, 0)]; b = m[min(i + 1, len(m) - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1.0
            d.append(min(12.0, kd.find(Vector((x - dy / l * s * demi, y + dx / l * s * demi, 0)))[2]))
        moy[s] = sum(d) / len(d)
    if abs(moy[1] - moy[-1]) < 0.3 or min(moy.values()) >= 11.9: return (1, -1)
    return (min(moy, key=moy.get),)

VB, FB, VL, FL = [], [], [], []
nb = nl = 0
un = deux = 0
for f in data["features"]:
    p = f["properties"]
    if p.get("pont") or p.get("tunnel"): continue
    t = p["type"]; src = p["source"]
    pts = [(e - DX, n - DY) for e, n in f["geometry"]["coordinates"]]
    if t == "trottoir" and src == "osm":
        larg = float(p["largeur"])
        for m in morceaux(densifier(pts, 3.0)):
            cotes = cotes_route(m, larg / 2)
            un += len(cotes) == 1; deux += len(cotes) == 2
            for s in cotes:
                bande(VB, FB, m, s * (larg / 2 - 0.075), 0.15, 0.12, True)
        nb += 1
    elif t in ("route", "autoroute") and src in ("swisstlm3d", "osm") and float(p["largeur"]) >= 5.0:
        larg = float(p["largeur"])
        for m in morceaux(densifier(pts, 3.0)):
            for s in (1, -1):
                bande(VL, FL, m, s * (larg / 2 - 0.25 - 0.06), 0.12, 0.05, False)
        nl += 1
if FB: maillage(col, "BORDURES_TROTTOIR", VB, FB, [mat_b], [0] * len(FB), ombre=False)
if FL: maillage(col, "LIGNES_RIVE", VL, FL, [mat_l], [0] * len(FL), ombre=False)
print("RAPPORT morceaux un cote", un, "deux cotes", deux)
print("RAPPORT bordures troncons", nb, "faces", len(FB), "| lignes troncons", nl, "faces", len(FL))
enregistrer(); print("RAPPORT enregistre 39_BORDURES_LIGNES")
