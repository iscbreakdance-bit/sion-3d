"""Rue du Grand-Pont : teinte de mur et de volets maison par maison, d'après 07_SUIVI/facades/grand_pont.json
(photos Wikimedia Commons, CREDITS.csv). Teintes ESTIMÉES : couleur lue sur la photo, luminosité corrigée à l'œil
(plusieurs photos sont prises à l'ombre). Hôtel de Ville, Grenette et casino ont leurs propres scripts : non touchés.
Volumes fusionnés chez swisstopo : le tri se fait face par face, d'après l'emprise OSM.
À relancer après facades_rues.py. Relançable, enregistre. © swisstopo · © OpenStreetMap contributors."""
import json, math, sys
from collections import Counter
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from largeur_rue import local

# id OSM : (mur, volets), linéaire
TEINTES = {
    223035760: ((0.74, 0.71, 0.63), (0.13, 0.035, 0.022)),   # n° 6, blanc crème, brun-rouge
    232620887: ((0.60, 0.44, 0.21), (0.13, 0.12, 0.085)),    # n° 14, jaune ocre, gris-olive
    321026296: ((0.72, 0.68, 0.64), (0.20, 0.17, 0.15)),     # voisin sud de la Grenette, blanc cassé, gris-brun
    232620927: ((0.62, 0.61, 0.50), (0.23, 0.23, 0.18)),     # n° 44, crème gris, gris-vert
    232620926: ((0.60, 0.48, 0.47), (0.15, 0.17, 0.16)),     # n° 42, rose gris, gris
    232620888: ((0.62, 0.33, 0.09), (0.035, 0.038, 0.042)),  # n° 48, ocre orangé, gris foncé
    232620874: ((0.62, 0.55, 0.41), (0.15, 0.17, 0.22)),     # n° 3, beige, gris-bleu
    233167877: ((0.66, 0.60, 0.56), (0.13, 0.03, 0.028)),    # n° 13, blanc rosé, brun-rouge
    233167876: ((0.66, 0.52, 0.45), (0.28, 0.30, 0.34)),     # n° 17, rose beige, gris-bleu clair
    233167870: ((0.70, 0.66, 0.65), (0.09, 0.012, 0.022)),   # angle rue de Conthey, blanc rosé, bordeaux
    233167864: ((0.70, 0.66, 0.57), (0.012, 0.075, 0.06)),   # incertain : blanc crème, vert foncé
    233167865: ((0.68, 0.45, 0.36), (0.24, 0.32, 0.26)),     # incertain : rose, vert pâle
}


def emprises():
    r = {}
    for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
        if e.get("id") in TEINTES and "geometry" in e:
            r[e["id"]] = [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
    return r


def dans(x, y, r):
    d = False
    for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            d = not d
    return d


def ecart(x, y, r):
    if dans(x, y, r):
        return 0.0
    m = 1e9
    for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
        ux, uy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * ux + (y - ay) * uy) / max(ux * ux + uy * uy, 1e-9)))
        m = min(m, math.hypot(x - ax - ux * t, y - ay - uy * t))
    return m


def principal():
    import bpy
    from commun import couleur, enregistrer, maillage
    E = emprises()
    xs = [p[0] for r in E.values() for p in r]; ys = [p[1] for r in E.values() for p in r]
    b = min(xs) - 2, max(xs) + 2, min(ys) - 2, max(ys) + 2
    mats = {i: (couleur(f"Mur Grand-Pont {i}", m, variation=0.07), couleur(f"Volet Grand-Pont {i}", v, variation=0.04))
            for i, (m, v) in TEINTES.items()}

    def maison(x, y, maxi):
        if not (b[0] < x < b[1] and b[2] < y < b[3]):
            return None
        d, i = min((ecart(x, y, r), i) for i, r in E.items())
        return i if d <= maxi else None

    def peindre(o, prefixe, rang, recul, maxi):
        me, mw, n = o.data, o.matrix_world, Counter()
        noms = [m.name if m else "" for m in me.materials]
        for p in me.polygons:
            if p.material_index >= len(noms) or not noms[p.material_index].startswith(prefixe):
                continue
            c = mw @ p.center
            v = (mw.to_3x3() @ p.normal) * recul
            i = maison(c.x - v.x, c.y - v.y, maxi)
            if i is None and recul: i = maison(c.x + v.x, c.y + v.y, 0.0)  # normale vers l'intérieur
            if i is None:
                continue
            m = mats[i][rang]
            if m.name not in noms:
                me.materials.append(m); noms.append(m.name)
            p.material_index = noms.index(m.name); n[i] += 1
        return n

    murs = Counter()
    for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
        if o.type == "MESH" and not o.hide_render:
            murs += peindre(o, "Mur ", 0, 0.6, 0.3)  # point pris 60 cm derrière le mur : dans la maison
    volets = peindre(bpy.data.objects["Facades_fenetres_secteur"], "Volet ", 1, 0.0, 1.2)
    # maisons absentes de swissBUILDINGS3D, montées d'après OSM (batiments_manquants.py) : murs « NEUF mur clair », sans volets
    neuf = bpy.data.objects["IMMEUBLES_MANQUANTS"]
    murs += peindre(neuf, "NEUF mur clair", 0, 0.6, 0.3)
    V, F, I, liste = [], [], [], []
    noms = [m.name for m in neuf.data.materials]
    for p in neuf.data.polygons:
        if noms[p.material_index] != "NEUF vitre" or len(p.vertices) != 4: continue
        a, b_, c_, d_ = (neuf.matrix_world @ neuf.data.vertices[k].co for k in p.vertices)  # bas gauche, bas droit, haut droit, haut gauche
        m = (a + c_) / 2
        i = maison(m.x, m.y, 0.3)
        if i is None: continue
        large = (b_ - a).length
        if large > 1.1:  # fenêtres génériques de 1,6 m : ramenées à 1,0 m (estimé, proportions des photos f008, f009, f017)
            retrait = (b_ - a) * ((large - 1.0) / 2 / large)
            a, b_, c_, d_ = a + retrait, b_ - retrait, c_ - retrait, d_ + retrait
            inv = neuf.matrix_world.inverted()
            for k, q in zip(p.vertices, (a, b_, c_, d_)): neuf.data.vertices[k].co = inv @ q
        u = (b_ - a).normalized(); n = u.cross(d_ - a).normalized() * 0.04
        if i not in liste: liste.append(i)
        for bas, sens in ((a, -1), (b_, 1)):
            h = d_ - a
            q = [bas + u * (sens * 0.03) + n, bas + u * (sens * 0.53) + n]
            if sens < 0: q.reverse()
            k = len(V); V += [q[0], q[1], q[1] + h, q[0] + h]
            F.append([k, k + 1, k + 2, k + 3]); I.append(liste.index(i)); volets[i] += 1
    vieux = bpy.data.objects.get("Volets_Grand_Pont_ouest")
    if vieux: bpy.data.objects.remove(vieux)
    if F: maillage(bpy.data.collections["18_FACADES"], "Volets_Grand_Pont_ouest", V, F, [mats[i][1] for i in liste], I, ombre=False)
    # chant de la terrasse de la Grenette (z 525,95 à 526,1) : pierre, pas l'enduit de la maison
    pierre, chant = bpy.data.materials.get("Grenette granit"), 0
    for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
        if o.hide_render or not pierre: continue
        noms = [m.name if m else "" for m in o.data.materials]
        for p in o.data.polygons:
            if not noms[p.material_index].startswith("Mur "): continue
            zs = [(o.matrix_world @ o.data.vertices[k].co) for k in p.vertices]
            if all(525.9 < q.z < 526.3 and -27.5 < q.x < -17 and 320 < q.y < 353 for q in zs):
                if pierre.name not in noms: o.data.materials.append(pierre); noms.append(pierre.name)
                p.material_index = noms.index(pierre.name); chant += 1
    print("RAPPORT chant de terrasse", chant)
    print("RAPPORT Grand-Pont murs", dict(murs), "volets", dict(volets))
    print("RAPPORT maisons sans mur trouvé", [i for i in TEINTES if not murs[i]])
    enregistrer()
    print("RAPPORT enregistré")


if __name__ == "__main__":
    principal()
