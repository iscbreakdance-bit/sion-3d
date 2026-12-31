"""Collection 40_LIGNES_AXE : lignes d'axe blanches discontinues (traits de 3 m, vides de 6 m, 0,12 m de large, +5 cm)
sur les routes SwissTLM3D et OSM de largeur >= 5,5 m (hors ponts/tunnels, hors autoroutes). Relançable : ne vide que sa collection.
Positions déduites du réseau, pas relevées. © swisstopo, © OpenStreetMap contributors (ODbL).
Après un passage : relancer pavage_osm.py, sinon des lignes reviennent sur les rues piétonnes."""
import json, math, sys
from pathlib import Path
import bpy
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh, sol_chaussee
DX, DY = 2594000.0, 1120000.0
NOM = "40_LIGNES_AXE"
data = json.loads((ICI.parent / "03_GEODATA/Routes_fusion/reseau_routes.geojson").read_text())
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
z_sol = sol_chaussee(sol_bvh())
mat = couleur("LIGNE_BLANCHE", (0.92, 0.92, 0.90), rugosite=0.7, variation=0.04)
def densifier(pts, pas):
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        k = max(1, math.ceil(math.dist(a, b) / pas))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
    return out
V, F = [], []; nt = 0
for f in data["features"]:
    p = f["properties"]
    if p.get("pont") or p.get("tunnel") or p["type"] != "route" or p["source"] not in ("swisstlm3d", "osm"): continue
    if float(p["largeur"]) < 5.5: continue
    pts = [(e - DX, n - DY) for e, n in f["geometry"]["coordinates"]]
    d = densifier(pts, 1.0)
    i = 0
    while i + 3 < len(d):
        seg = []
        for q in d[i:i + 4]:
            z = z_sol(*q)
            if z is None: seg = []; break
            seg.append((q[0], q[1], z))
        if len(seg) == 4:
            n = len(seg); base = len(V)
            for j, (x, y, z) in enumerate(seg):
                a = seg[max(j - 1, 0)]; b = seg[min(j + 1, n - 1)]
                dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / l, dx / l
                for s in (1, -1):
                    px, py = x + nx * 0.06 * s, y + ny * 0.06 * s
                    zz = z_sol(px, py)
                    V.append((px, py, (z if zz is None else zz) + 0.05))
            for j in range(n - 1):
                F.append([base + 2 * j, base + 2 * j + 2, base + 2 * j + 3, base + 2 * j + 1])
            nt += 1
        i += 9
if F: maillage(col, "AXE_DISCONTINU", V, F, [mat], [0] * len(F), ombre=False)
print("RAPPORT axe traits", nt, "faces", len(F))
enregistrer(); print("RAPPORT enregistre 40_LIGNES_AXE")
