"""Collection 60_MURS_COUVERTS_MO : murs et couverts indépendants de la mensuration officielle à moins de 2,5 km du centre,
et toits OpenStreetMap (building=roof) non posés ailleurs.
Source : mensuration officielle, canton du Valais, via geodienste.ch (voir 03_GEODATA/2026-12-28_officiel/SOURCE.md) ;
© OpenStreetMap contributors (ODbL) ; © swisstopo. La commune de Sion n'est PAS dans la mensuration : communes voisines seulement.
TOUTES les hauteurs, épaisseurs de dalle et poteaux sont SUPPOSÉS (absents des données). Emprises : données.
Relançable : seule la collection 60 est vidée puis refaite.
  creneau.sh murs_couverts_mo.py essai <dossier absolu> | enregistrer
Sans Blender (lecture des données, rien écrit) : python3 murs_couverts_mo.py"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

try:
    import bpy
except ImportError:  # essai à blanc des lectures
    bpy = None

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import details_villages as dv  # noqa: E402  terrain, projection et vues de contrôle partagés

GEO = ICI.parent / "03_GEODATA"
MO = GEO / "2026-12-28_officiel" / "mensuration"
OSM = GEO / "OSM_commune"
NOM = "60_MURS_COUVERTS_MO"
SOURCE = "Source : mensuration officielle, canton du Valais, via geodienste.ch"
RAYON = 2500.0
PAS = 4.0  # arête maximale des murs, pour suivre le terrain
H_MUR = 1.2  # SUPPOSÉ : la mensuration ne donne ni hauteur ni type de mur
ENFOUI = 1.0  # base sous le terrain
TOL_OSM = 2.5  # un mur MO dont la moitié du contour est à moins de TOL_OSM d'un mur OSM posé est un doublon
DALLE = 0.2  # SUPPOSÉ : épaisseur des couverts
POTEAU = 0.14  # SUPPOSÉ : côté des poteaux
GARE_ROUTIERE = 34977372  # déjà posée par gare_routiere.py (52_GARE_ROUTIERE)


def hauteur_couvert(surface, tags=None):
    """SUPPOSÉ : dessus du couvert au-dessus du sol (m)."""
    if tags and tags.get("amenity") == "fuel":
        return 4.8
    return 2.4 if surface < 15 else 3.0


def nettoyer(anneau):
    """Retire le point de fermeture et les points confondus."""
    r = []
    for p in anneau:
        if not r or math.dist(r[-1], p) > 0.02:
            r.append(p)
    if len(r) > 1 and math.dist(r[0], r[-1]) <= 0.02:
        r.pop()
    return r


def densifier(r, pas):
    q = []
    for a, b in zip(r, r[1:] + r[:1]):
        k = max(1, math.ceil(math.dist(a, b) / pas))
        q += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return q


def orienter(anneaux):
    """Contour extérieur en sens direct, trous en sens inverse : les faces latérales regardent dehors."""
    return [r if (dv.signe(r) > 0) == (i == 0) else r[::-1] for i, r in enumerate(anneaux)]


def dans_polygone(x, y, anneaux):
    return sum(dv.dedans(x, y, r) for r in anneaux) % 2 == 1


def murs_osm_poses():
    """Grille des points (tous les mètres) des murs que murs_osm.py pose dans 31_MURS_OSM (mêmes filtres)."""
    grille = {}
    for e in json.loads((OSM / "murs.json").read_text())["elements"]:
        genre = e.get("tags", {}).get("barrier")
        if e["type"] != "way" or "geometry" not in e or genre not in ("retaining_wall", "wall", "city_wall"):
            continue
        p = [dv.local(g["lat"], g["lon"]) for g in e["geometry"]]
        for a, b in zip(p, p[1:]):
            k = max(1, math.ceil(math.dist(a, b)))
            for i in range(k + 1):
                x, y = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k
                if genre != "retaining_wall" and abs(x) < 1000 and abs(y) < 1000:
                    continue
                grille.setdefault((math.floor(x / 5), math.floor(y / 5)), []).append((x, y))
    return grille


def part_proche(anneaux, grille):
    pts = [p for r in anneaux for p in densifier(r, 1.0)]
    n = 0
    for x, y in pts:
        i, j = math.floor(x / 5), math.floor(y / 5)
        n += any(math.dist((x, y), q) <= TOL_OSM
                 for di in (-1, 0, 1) for dj in (-1, 0, 1) for q in grille.get((i + di, j + dj), ()))
    return n / len(pts)


def parcelles_vignes():
    """Contours des parcelles de 47_VIGNES (qui porte des murets SUPPOSÉS), pour signaler les recoupements."""
    f = ICI.parent / "07_SUIVI" / "vignes_parcelles.json"
    grille = {}
    if f.exists():
        for q in json.loads(f.read_text()):
            if math.hypot(*q["c"]) > RAYON or q["aire"] < 100:
                continue
            for x, y in densifier([tuple(p) for p in q["p"]], 1.0):
                grille.setdefault((math.floor(x / 5), math.floor(y / 5)), []).append((x, y))
    return grille


def lire():
    """{"mur": [(id, anneaux)], "couvert": [(id, anneaux, h)], "toit_osm": [...]} et compteurs."""
    objets = {}
    fichiers = sorted(MO.glob("SOSF_*.geojson"))
    if not fichiers:
        raise SystemExit(f"mensuration absente : {MO}")
    for f in fichiers:
        for x in json.loads(f.read_text())["features"]:
            objets[x["id"]] = x
    donnees, compte = {"mur": [], "couvert": [], "toit_osm": []}, Counter()
    osm, vignes = murs_osm_poses(), parcelles_vignes()
    for ident, x in objets.items():
        g = {"mur": "mur", "couvert_independant": "couvert"}.get(x["properties"].get("Genre"))
        if not g or not x["geometry"]:
            continue
        geo = x["geometry"]
        polys = [geo["coordinates"]] if geo["type"] == "Polygon" else \
            geo["coordinates"] if geo["type"] == "MultiPolygon" else []
        if not polys:
            compte[g + " : géométrie non surfacique"] += 1
        for poly in polys:
            anneaux = [nettoyer([(p[0] - 2594000, p[1] - 1120000) for p in r]) for r in poly]
            anneaux = [r for r in anneaux if len(r) >= 3]
            if not anneaux or math.hypot(*dv.centre(anneaux[0])) >= RAYON:
                continue
            if not all(dv.dans_terrain(*p) for p in anneaux[0]):
                compte[g + " : hors terrain"] += 1
                continue
            anneaux = orienter(anneaux)
            if g == "mur":
                part = part_proche(anneaux, osm)
                if part >= 0.5:
                    compte["mur : doublon d'un mur OSM, non posé"] += 1
                    continue
                if part > 0.2:
                    compte["mur : recoupe en partie un mur OSM (posé quand même)"] += 1
                if vignes and part_proche(anneaux, vignes) >= 0.5:
                    compte["mur : longe un bord de parcelle de vigne (muret supposé possible dans 47_VIGNES)"] += 1
                donnees[g].append((ident, anneaux))
            else:
                donnees[g].append((ident, anneaux, hauteur_couvert(dv.aire(anneaux[0]))))
    for e in json.loads((OSM / "batiments_tous.json").read_text())["elements"]:
        t = e.get("tags", {})
        if t.get("building") != "roof":
            continue
        r = nettoyer([dv.local(g["lat"], g["lon"]) for g in e.get("geometry") or ()])
        if e["type"] != "way" or len(r) < 3 or not all(dv.dans_terrain(*p) for p in r):
            compte["toit OSM : sans contour utilisable ou hors terrain"] += 1
            continue
        if e["id"] == GARE_ROUTIERE:
            compte["toit OSM : gare routière, déjà posée"] += 1
            continue
        if str(t.get("layer", "")).startswith("-") or t.get("location") == "underground":
            compte["toit OSM : souterrain, non posé"] += 1
            continue
        c = dv.centre(r)
        if any(math.dist(c, dv.centre(a[0])) < 60 and (dv.dedans(*c, a[0]) or dv.dedans(*dv.centre(a[0]), r))
               for _, a, _ in donnees["couvert"]):
            compte["toit OSM : doublon d'un couvert MO, non posé"] += 1
            continue
        donnees["toit_osm"].append((e["id"], orienter([r]), hauteur_couvert(dv.aire(r), t)))
    return donnees, compte


def bilan(donnees, compte):
    """Quantités et faces estimées (avant les tests de recouvrement par des bâtiments, faits dans Blender)."""
    faces = {"mur": 0, "couvert": 0, "toit_osm": 0}
    for _, anneaux in donnees["mur"]:
        n = sum(len(densifier(r, PAS)) for r in anneaux)
        faces["mur"] += n + n + 2 * (len(anneaux) - 1) - 2  # flancs + triangles du dessus
    for g in ("couvert", "toit_osm"):
        for _, anneaux, _ in donnees[g]:
            n = len(anneaux[0])
            faces[g] += n + 2 * (n - 2) + 16  # rives, dessus et dessous, 4 poteaux
    lg = sum(math.dist(a, b) for _, an in donnees["mur"] for r in an for a, b in zip(r, r[1:] + r[:1])) / 2
    print("RAPPORT lu", json.dumps({k: len(v) for k, v in donnees.items()}), "| longueur de murs ≈", round(lg / 1000, 1), "km")
    print("RAPPORT faces estimées", json.dumps(faces), "total", sum(faces.values()))
    print("RAPPORT écartés et signalés", json.dumps(dict(compte), ensure_ascii=False), flush=True)


def cibles_de(donnees):
    """{vue : (point visé, recul)} : l'endroit le plus dense de chaque famille."""
    cibles = {}
    for nom, g, recul in (("MURS_MO", "mur", 130), ("COUVERTS_MO", "couvert", 120), ("TOITS_OSM", "toit_osm", 140)):
        c = [dv.centre(v[1][0]) for v in donnees[g]]
        if c:
            cibles[nom] = (max(c, key=lambda a: sum(math.dist(a, b) < 80 for b in c)), recul)
    return cibles


def construire(donnees):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

    from commun import couleur, maillage

    murs = [[densifier(r, PAS) for r in an] for _, an in donnees["mur"]]
    cibles = cibles_de(donnees)
    utiles = {c for an in murs for c in dv.cases(an[0], 2.0)}
    utiles |= {c for g in ("couvert", "toit_osm") for v in donnees[g] for c in dv.cases(v[1][0], 2.0)}
    utiles |= {c for p, _ in cibles.values() for c in dv.cases([p])}
    # échoue ici, avant toute modification, si le terrain manque
    terrains = [dv.Terrain("01_TERRAIN_PHOTO_ACTUEL", utiles), dv.Terrain("13_TERRAIN_SECTEUR_1M", utiles)]

    def sol(x, y):
        return max((z for z in (t.z(x, y) for t in terrains) if z is not None), default=None)

    if NOM in bpy.data.collections:
        col = bpy.data.collections[NOM]
        bpy.data.batch_remove(list(col.objects))
    else:
        col = bpy.data.collections.new(NOM)
        bpy.context.scene.collection.children.link(col)
    col["source"] = SOURCE + " ; © OpenStreetMap contributors ; © swisstopo. Hauteurs supposées."
    compte = Counter()

    # ---------------------------------------------------------- murs : prisme sur l'emprise MO
    V, F = [], []
    for anneaux in murs:
        pts = [p for r in anneaux for p in r]
        aretes, debut = [], 0
        for r in anneaux:
            aretes += [(debut + i, debut + (i + 1) % len(r)) for i in range(len(r))]
            debut += len(r)
        zs = [sol(*p) for p in pts]
        if None in zs:
            compte["mur : sans terrain"] += 1
            continue
        b = len(V)
        for (x, y), z in zip(pts, zs):
            V += [(x, y, z - ENFOUI), (x, y, z + H_MUR)]
        F += [[b + 2 * i, b + 2 * j, b + 2 * j + 1, b + 2 * i + 1] for i, j in aretes]
        sommets, _, triangles, origine, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], aretes, [], 0, 1e-4)
        numeros = []
        for s, o in zip(sommets, origine):
            if o:
                numeros.append(b + 2 * o[0] + 1)
            else:  # sommet ajouté au croisement de deux arêtes
                z = sol(s.x, s.y)
                numeros.append(len(V))
                V.append((s.x, s.y, (z if z is not None else min(zs)) + H_MUR))
        for t in triangles:
            tri = [(sommets[i].x, sommets[i].y) for i in t]
            if dans_polygone(*dv.centre(tri), anneaux):
                f = [numeros[i] for i in t]
                F.append(f if dv.signe(tri) > 0 else f[::-1])
        compte["mur : posés"] += 1
    if F:
        maillage(col, "MO_murs", V, F, [couleur("MO mur", (0.46, 0.42, 0.36), 0.95)])

    # ---------------------------------------------------------- couverts : dalle sur poteaux, sauf si un volume est déjà là
    familles = {"couvert": "MO_couverts", "toit_osm": "OSM_toits_couverts"}
    points = [dv.centre(v[1][0]) for g in familles for v in donnees[g]]
    bv, bf = [], []
    for nom in (*dv.BATIMENTS, "50_STADE_TOURBILLON", "51_GARE_CFF", "52_GARE_ROUTIERE"):
        if nom not in bpy.data.collections:
            continue
        for o in bpy.data.collections[nom].all_objects:
            if o.type != "MESH":
                continue
            bb = [o.matrix_world @ Vector(q) for q in o.bound_box]
            x0, x1 = min(q.x for q in bb) - 15, max(q.x for q in bb) + 15
            y0, y1 = min(q.y for q in bb) - 15, max(q.y for q in bb) + 15
            if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in points):
                n0, mw = len(bv), o.matrix_world
                bv.extend(mw @ v.co for v in o.data.vertices)
                bf.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
    bati = BVHTree.FromPolygons(bv, bf) if bf else None
    del bv, bf

    toit = couleur("MO couvert toit", (0.24, 0.23, 0.22), 0.85)
    bois = couleur("MO couvert poteau", (0.16, 0.12, 0.08), 0.8)
    for g, nom_objet in familles.items():
        V, F, I = [], [], []
        for _, anneaux, h in donnees[g]:
            r = anneaux[0]
            n, c = len(r), dv.centre(r)
            zs = sorted(z for z in (sol(*p) for p in r) if z is not None)
            if len(zs) < n:
                compte[g + " : sans terrain"] += 1
                continue
            essais = [c] + [(c[0] + (x - c[0]) * 0.7, c[1] + (y - c[1]) * 0.7) for x, y in r]
            essais = [p for p in essais if dans_polygone(*p, anneaux)] or [c]
            if bati and sum(bati.ray_cast(Vector((*p, 3000)), Vector((0, 0, -1)))[0] is not None
                            for p in essais) >= len(essais) / 2:
                compte[g + " : déjà sous un volume, non posé"] += 1
                continue
            haut = max(zs[n // 2] + h, zs[-1] + 1.0)
            if haut - zs[0] > h + 2.0:
                compte[g + " : forte pente (poteaux longs, à regarder)"] += 1
            b = len(V)
            V += [(x, y, z) for z in (haut - DALLE, haut) for x, y in r]
            for i in range(n):
                j = (i + 1) % n
                F.append([b + i, b + j, b + n + j, b + n + i])
                I.append(0)
            for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in r]]):
                t = list(t) if dv.signe([r[i] for i in t]) > 0 else list(t)[::-1]
                F += [[b + n + i for i in t], [b + i for i in t[::-1]]]
                I += [0, 0]
            # poteaux SUPPOSÉS aux quatre coins extrêmes, dans le repère du plus long côté
            a, d = max(zip(r, r[1:] + r[:1]), key=lambda s: math.dist(*s))
            ux, uy = (d[0] - a[0]) / math.dist(a, d), (d[1] - a[1]) / math.dist(a, d)
            coins = {f(r, key=lambda p: (p[0] * ux + p[1] * uy) + s * (p[1] * ux - p[0] * uy))
                     for f in (min, max) for s in (1, -1)}
            for x, y in sorted(coins):
                loin = math.dist((x, y), c)
                k = min(0.5, 0.25 / loin) if loin else 0
                x, y = x + (c[0] - x) * k, y + (c[1] - y) * k
                z = sol(x, y)
                if z is None:
                    continue
                b, e = len(V), POTEAU / 2
                V += [(x + i * e, y + j * e, zz) for zz in (z - 0.3, haut - DALLE)
                      for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                F += [[b + m, b + (m + 1) % 4, b + 4 + (m + 1) % 4, b + 4 + m] for m in range(4)]
                I += [1] * 4
            compte[g + " : posés"] += 1
        if F:
            maillage(col, nom_objet, V, F, [toit, bois], I)
    compte["total faces"] = sum(len(o.data.polygons) for o in col.objects)
    print("RAPPORT construit", json.dumps(dict(compte), ensure_ascii=False), flush=True)
    return {nom: sol(*p) for nom, (p, _) in cibles.items()}


def vues(donnees, dossier, hauteurs):
    """Rendus légers de details_villages.py, redirigés vers la collection 60, avec le crédit de la mensuration."""
    import commun

    credit_base = commun.credit

    def credit(scene):
        credit_base(scene)
        scene.render.stamp_note_text = SOURCE + " · © swisstopo · © OpenStreetMap contributors · hauteurs supposées"

    commun.credit = credit
    dv.NOM, dv.cibles_de = NOM, cibles_de
    dv.BATIMENTS = (*dv.BATIMENTS, "31_MURS_OSM", "47_VIGNES")  # visibles pour juger les doublons
    dv.vues(donnees, dossier, hauteurs)


def principal():
    if bpy is None:
        bilan(*lire())
        return
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not (args[:1] == ["enregistrer"] or (args[:1] == ["essai"] and len(args) == 2 and Path(args[1]).is_absolute())):
        raise SystemExit("usage : murs_couverts_mo.py essai <dossier absolu> | enregistrer")
    donnees, compte = lire()
    bilan(donnees, compte)
    hauteurs = construire(donnees)
    if args[0] == "enregistrer":
        from commun import enregistrer
        enregistrer()
        print("RAPPORT enregistré", flush=True)
    else:
        Path(args[1]).mkdir(parents=True, exist_ok=True)
        vues(donnees, args[1], hauteurs)
        print("RAPPORT essai terminé, rien enregistré", flush=True)


if __name__ == "__main__":
    principal()
