"""Collection 35_PAVAGE : revêtement pavé (petits pavés / dalles gris) sur les rues OSM à surface sett / paving_stones / cobblestone
(03_GEODATA/OSM_commune/pavage.json, ODbL © OpenStreetMap contributors). Ruban brun-rouge de 4 ou 6,4 m (rue du Grand-Pont : de façade à façade, largeur_rue.py) posé à +2 cm sur le terrain/les rubans de route.
Relançable. D'après le relevé vidéo (rues piétonnes en petits pavés gris ; Grand-Pont dalles gris-rose)."""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh  # noqa: E402
from largeur_rue import largeurs, murs  # noqa: E402
from materiau_pave_grand_pont import pave_grand_pont  # noqa: E402

NOM = "35_PAVAGE"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
sol = sol_bvh()


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


# Rue du Grand-Pont : pavée d'une façade à l'autre, sans trottoir ni bordure (photos Commons f007, f008, f022 ; vue swisstopo)
GP = []  # (axe densifié, demi-largeurs gauche/droite)
for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/pavage.json").read_text())["elements"]:
    if e.get("tags", {}).get("name") == "Rue du Grand-Pont" and len(e.get("geometry") or ()) > 1:
        p = [local(q["lat"], q["lon"]) for q in e["geometry"]]
        d = []
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            k = max(1, int(math.hypot(x1 - x0, y1 - y0) // 1.5))
            d += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
        d.append(p[-1])
        xs, ys = [q[0] for q in d], [q[1] for q in d]
        GP.append((d, largeurs(d, murs(min(xs) - 60, min(ys) - 60, max(xs) + 60, max(ys) + 60))[0]))


def coupe(d, w, i, t):
    """Point de la section i, t de 0 (façade gauche) à 1 (façade droite)."""
    a, b = d[max(i - 1, 0)], d[min(i + 1, len(d) - 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    s = w[i][0] - t * (w[i][0] + w[i][1])
    return d[i][0] - dy / L * s, d[i][1] + dx / L * s


rue = set()  # cases de 0,5 m couvertes par le pavage du Grand-Pont
for d, w in GP:
    for i in range(len(d) - 1):
        for j in range(61):
            (xa, ya), (xb, yb) = coupe(d, w, i, j / 60), coupe(d, w, i + 1, j / 60)
            rue |= {(round((xa + (xb - xa) * k / 5) * 2), round((ya + (yb - ya) * k / 5) * 2)) for k in range(6)}
# avant de mesurer le sol : les trottoirs et bordures génériques n'existent pas dans cette rue
# CHEMINS_paves : ancien ruban du même pavé, il perçait le nouveau de 16 cm (mesuré le 24.12)
for nom in ("ROUTES_FUSION_trottoir", "BORDURES_TROTTOIR", "CHEMINS_paves"):
    o = bpy.data.objects.get(nom)
    if o:
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
        f = [f for f in bm.faces if tuple(round(c * 2) for c in (mw @ f.calc_center_median()).xy) in rue]
        # CHEMINS_paves : sommets gardés, d'autres scripts y lisent le niveau de la rue
        bmesh.ops.delete(bm, geom=f, context="FACES_ONLY" if nom == "CHEMINS_paves" else "FACES")
        bm.to_mesh(o.data); bm.free(); print("RAPPORT Grand-Pont,", nom, ": faces retirées", len(f))

rv, rf = [], []
for c in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION"):
    for o in bpy.data.collections[c].objects:
        b0, mw = len(rv), o.matrix_world
        rv.extend(mw @ v.co for v in o.data.vertices)
        rf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
rbvh = BVHTree.FromPolygons(rv, rf)


def z_at(x, y):
    z = sol(x, y)
    if z is None:
        return None
    h = rbvh.ray_cast(Vector((x, y, z + 3)), Vector((0, 0, -1)), 8)[0]
    return (h.z if h is not None else z) + 0.02


mat = couleur("Pavé brun-rouge Sion", (0.42, 0.29, 0.25), 0.95, 0.3, 45.0)  # d'après photos Commons Grand-Pont (pavés brun-rouge)
V, F = [], []
W = 2.0  # demi-largeur
n = 0
pietons = []  # axes de toutes les rues piétonnes pavées
COLS = 12
for d, w in GP:
    lignes = []
    for i in range(len(d)):
        pts = [coupe(d, w, i, j / COLS) for j in range(COLS + 1)]
        zs = [z_at(x, y) for x, y in pts]
        if None in zs:
            lignes.append(None)
            continue
        lignes.append(len(V)); V += [(x, y, z + 0.05) for (x, y), z in zip(pts, zs)]
    for a, b in zip(lignes, lignes[1:]):
        if a is not None and b is not None:
            F += [[a + j, a + j + 1, b + j + 1, b + j] for j in range(COLS)]
    n += 1
n_gp = len(F)  # ces faces portent les dalles grises (propres au Grand-Pont), les autres rues non
for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/pavage.json").read_text())["elements"]:
    g = e.get("geometry")
    if not g or len(g) < 2:
        continue
    if e.get("tags", {}).get("name") == "Rue du Grand-Pont":
        continue  # déjà posée ci-dessus
    pts = [local(p["lat"], p["lon"]) for p in g]
    # redécoupe tous les 3 m pour suivre le relief
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(L // 3))
        dense += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    dense.append(pts[-1])
    pieton = e.get("tags", {}).get("highway") == "pedestrian"
    # largeurs estimées, pas relevées : 6,4 m en rue piétonne (couvre le ruban de route dessous), 4 m ailleurs
    W, plus = (3.2, 0.01) if pieton else (2.0, 0.0)
    if pieton:
        pietons += list(zip(dense, dense[1:]))
    prev = None
    for i, (x, y) in enumerate(dense):
        a, b = dense[max(i - 1, 0)], dense[min(i + 1, len(dense) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * W, dx / L * W
        zl, zr = z_at(x + nx, y + ny), z_at(x - nx, y - ny)
        if zl is None or zr is None:
            prev = None
            continue
        b0 = len(V)
        V += [(x + nx, y + ny, zl + plus), (x - nx, y - ny, zr + plus)]
        if prev is not None:
            F.append([prev, prev + 1, b0 + 1, b0])
        prev = b0
    n += 1
if V:
    maillage(col, "OSM_pavage", V, F, [mat, pave_grand_pont("Pavé Grand-Pont Sion")],
             [1] * n_gp + [0] * (len(F) - n_gp), False)


def cellules(segments, d):
    """Cases de 0,5 m à moins de d d'un des segments (test ensuite immédiat, quel que soit le nombre de faces)."""
    c = set()
    for (x0, y0), (x1, y1) in segments:
        ux, uy = x1 - x0, y1 - y0
        for i in range(int((min(x0, x1) - d) * 2), int((max(x0, x1) + d) * 2) + 1):
            for j in range(int((min(y0, y1) - d) * 2), int((max(y0, y1) + d) * 2) + 1):
                x, y = i / 2, j / 2
                t = max(0.0, min(1.0, ((x - x0) * ux + (y - y0) * uy) / (ux * ux + uy * uy or 1.0)))
                if math.hypot(x - x0 - t * ux, y - y0 - t * uy) < d:
                    c.add((i, j))
    return c


zone = rue | cellules(pietons, 4.0)


# pas de lignes de circulation peintes sur les rues piétonnes
otes = {}
noms = [o for c in ("34_MARQUAGES", "40_LIGNES_AXE") for o in bpy.data.collections[c].objects]
noms.append(bpy.data.objects["LIGNES_RIVE"])
for o in noms:
    bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
    f = [f for f in bm.faces if tuple(round(c * 2) for c in (mw @ f.calc_center_median()).xy) in zone]
    bmesh.ops.delete(bm, geom=f, context="FACES")
    bm.to_mesh(o.data); bm.free(); otes[o.name] = len(f)
print("RAPPORT piétonnes : segments", len(pietons), "cases Grand-Pont", len(rue), "faces de lignes retirées", otes)
print("RAPPORT pavage rues", n, "faces", len(F))
enregistrer()
print("RAPPORT enregistré")
