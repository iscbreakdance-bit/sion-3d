"""Rue de Lausanne (partie vieille ville) et rue du Grand-Pont (vu sur les photos Korom 0292 et 0355, CC BY-SA 2.0) : remplace les lampadaires à tête plate par le modèle vu sur la photo
Sion_Svizzera_1.JPG (Luca Aless, CC BY-SA 3.0, utilisée comme référence) : mât sombre effilé à losanges, tête en cône
inversé, disque plat. UN maillage partagé (composant réutilisable), une instance par lampadaire. Hauteur ~5 m ESTIMÉE
sur la photo, positions inchangées. Relançable : sans effet si déjà fait. À relancer après lampadaires_rues.py."""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage  # noqa: E402

col = bpy.data.collections["37_LAMPADAIRES"]
rue = []  # segments de la rue de Lausanne entre la Planta et le haut de la rue
for f in json.loads((ICI.parent / "03_GEODATA/Routes_fusion/reseau_routes.geojson").read_text())["features"]:
    nom = str(f["properties"].get("nom"))
    gp = "Grand-Pont" in nom
    if not gp and "de Lausanne" not in nom:
        continue
    pts = [(c[0] - 2594000, c[1] - 1120000) for c in f["geometry"]["coordinates"]]
    rue += [(a, b) for a, b in zip(pts, pts[1:]) if gp or -320 < a[0] < 0]


def dist(p):
    d = 1e9
    for (ax, ay), (bx, by) in rue:
        vx, vy = bx - ax, by - ay
        t = max(0, min(1, ((p[0] - ax) * vx + (p[1] - ay) * vy) / (vx * vx + vy * vy or 1)))
        d = min(d, math.hypot(p[0] - ax - t * vx, p[1] - ay - t * vy))
    return d


def modele():
    mats = [couleur("Lampadaire mât", (0.10, 0.11, 0.12), 0.5, 0.05),
            couleur("Lampadaire verre", (0.78, 0.8, 0.8), 0.15, 0.04)]
    V, F, I, N = [], [], [], 12

    def anneau(z, r, decal=0.0, alterne=1.0):
        b = len(V)
        for k in range(N):
            a = 2 * math.pi * (k + decal) / N
            rr = r * (alterne if k % 2 else 1.0)
            V.append((rr * math.cos(a), rr * math.sin(a), z))
        return b

    def relier(a, b, mat):
        for k in range(N):
            k2 = (k + 1) % N
            F.append([a + k, a + k2, b + k2, b + k])
            I.append(mat)

    prec = anneau(0.0, 0.10)
    for i in range(1, 29):  # fût : anneaux décalés d'un demi-pas, rayon alterné = losanges
        a = anneau(3.9 * i / 28, 0.10 - 0.04 * i / 28, 0.5 * (i % 2), 0.86)
        relier(prec, a, 0)
        prec = a
    for z, r, mat in ((4.35, 0.045, 0), (4.45, 0.07, 0), (4.92, 0.27, 1), (4.94, 0.30, 0), (5.0, 0.29, 0)):
        a = anneau(z, r)
        relier(prec, a, mat)
        prec = a
    F.append([prec + k for k in range(N)])
    I.append(0)
    o = maillage(col, "Lampadaire_cone", V, F, mats, I)
    me = o.data
    bpy.data.objects.remove(o)
    return me


if True:  # relançable : les mâts déjà remplacés ne sont plus dans le maillage
    o = next(o for o in col.objects if o.name.split(".")[0] == "Lampadaires")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    vu, pieds, oter = set(), [], []
    for v0 in bm.verts:
        if v0.index in vu:
            continue
        pile, bloc = [v0], []
        vu.add(v0.index)
        while pile:
            v = pile.pop()
            bloc.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in vu:
                    vu.add(w.index)
                    pile.append(w)
        xs, ys, zs = zip(*(v.co for v in bloc))
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        if dist((cx, cy)) < 9 and max(xs) - min(xs) < 1.0:
            oter += bloc
            if len(bloc) == 16 and max(zs) - min(zs) > 4:  # le mât
                pieds.append((cx, cy, min(zs)))
    # garder seulement les blocs posés sur un mât retiré (jamais un globe de la Planta isolé)
    oter = [v for v in oter if any(math.hypot(v.co.x - x, v.co.y - y) < 0.6 for x, y, _ in pieds)]
    bmesh.ops.delete(bm, geom=oter, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    if pieds:
        me = bpy.data.meshes.get("Lampadaire_cone") or modele()
        for p in pieds:
            i = bpy.data.objects.new("Lampadaire_cone", me)
            i.location = p
            col.objects.link(i)
        enregistrer()
    print("RAPPORT lampadaires à cône posés", len(pieds), "positions", [(round(x), round(y)) for x, y, _ in pieds])

# Ancien jeu générique (19_NATURE_MOBILIER, « Lampadaires », 16 sommets par lampe) : sur ces deux rues il doublait les
# lampes ci-dessus. Retiré ; là où aucune lampe n'est à moins de 10 m, une lampe à cône prend sa place (densité gardée).
vieux = bpy.data.objects.get("Lampadaires")
if vieux and vieux.name not in col.objects:
    bm = bmesh.new()
    bm.from_mesh(vieux.data)
    bm.verts.ensure_lookup_table()
    la = [o.location.xy.copy() for o in col.objects if o.name.startswith("Lampadaire_cone")]
    me = bpy.data.meshes.get("Lampadaire_cone") or modele()
    oter, doubles, remplaces = [], 0, 0
    for i in range(0, len(bm.verts) - 15, 16):
        g = bm.verts[i:i + 16]
        x, y = sum(v.co.x for v in g[:8]) / 8, sum(v.co.y for v in g[:8]) / 8
        if dist((x, y)) >= 9:
            continue
        oter += g
        if any(math.hypot(x - q.x, y - q.y) < 10 for q in la):
            doubles += 1
        else:
            n = bpy.data.objects.new("Lampadaire_cone", me)
            n.location = (x, y, min(v.co.z for v in g))
            col.objects.link(n)
            la.append(n.location.xy.copy())
            remplaces += 1
    if oter:
        bmesh.ops.delete(bm, geom=oter, context="VERTS")
        bm.to_mesh(vieux.data)
        enregistrer()
    bm.free()
    print("RAPPORT anciens lampadaires : doubles retirés", doubles, "remplacés", remplaces)
