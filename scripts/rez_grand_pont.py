"""Rez-de-chaussée du Grand-Pont : arcades, portes cintrées, devantures, stores et terrasses de café, maison par maison.
Seules les maisons au rattachement « sûr » ou « probable » de 07_SUIVI/facades/grand_pont.json sont traitées.
Ordre des baies lu sur les photos ; TOUTES LES COTES SONT ESTIMÉES. Casino (53_CASINO), Grenette et Hôtel de Ville : non touchés.
Les anciennes devantures génériques placées derrière les nouvelles baies sont déplacées dans 90_REMPLACES, rien n'est supprimé.
Relançable (collection 55_REZ_GRAND_PONT refaite), enregistre. À lancer après rues_vieille_ville.py ; l'ordre avec
menuiseries.py est libre. © swisstopo · © OpenStreetMap contributors."""
import json
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from largeur_rue import local  # noqa: E402

NOM = "55_REZ_GRAND_PONT"
HAUT_REZ = 3.5  # m au-dessus du sol : limite des anciens éléments déplacés (ESTIMÉ)

# ---------------------------------------------------------------- relevé, maison par maison, de gauche à droite vu de la rue
def p(largeur):
    """Trumeau (mur plein)."""
    return ("plein", largeur, {})


def baie(largeur, fleche=0.0, haut=2.85, store=None, cadre="granit", allege=0.45):
    """Vitrine ; fleche = hauteur de l'arc (0 = linteau droit), haut = sommet de l'ouverture, store = (teinte, avancée en m)."""
    return ("baie", largeur, {"fleche": fleche, "haut": haut, "store": store, "cadre": cadre, "allege": allege})


def porte(largeur, fleche=0.0, haut=2.8, cadre="granit", bois="bois", store=None):
    return ("porte", largeur, {"fleche": fleche, "haut": haut, "cadre": cadre, "bois": bois, "store": store})


BLEU, BORDEAUX, ROUGE = ("s_bleu", 1.1), ("s_bordeaux", 0.9), ("s_rouge", 1.3)

# mil : milieu de l'arête d'emprise OSM côté rue ; ancre : « facade » (réparti sur toute la façade), « centre », « gauche »
MAISONS = [
    {"id": 223035760, "nom": "Grand-Pont 6", "mil": (-16.1, 234.9), "ancre": "facade", "photo": "f001",
     "elements": [p(0.9), baie(3.4, 1.5, 3.2, allege=0.15, store=("s_rouge", 1.6)), p(0.7),
                  baie(3.4, 1.5, 3.2, allege=0.15, store=("s_rouge", 1.6)), p(0.8),
                  baie(2.6, 1.2, 3.15, store=("s_jaune", 0.9)), p(0.8), porte(2.2, 1.0, 3.05, bois="sombre"), p(0.8),
                  baie(2.2, 1.05, 3.0, store=("s_jaune", 0.8)), p(0.7), baie(1.9, 0.9, 2.9, store=("s_gris", 0.9)),
                  p(0.6), baie(1.9, 0.9, 2.9, store=("s_gris", 0.9)), p(0.9)]},
    {"id": 232620887, "nom": "Grand-Pont 14 (jaune)", "mil": (-25.5, 292.3), "ancre": "facade", "photo": "VS_01",
     "elements": [p(0.8), baie(4.0, 0.55, 2.9, ("s_bleu", 0.35), "grès"), p(1.5),
                  baie(2.6, 0.55, 2.9, ("s_bleu", 0.35), "grès"), p(0.8), porte(1.1, 0.25, 2.75, "grès"), p(0.9),
                  porte(1.9, 0.6, 3.0, "grès", "chene"), p(1.1), baie(2.7, 0.0, 2.75, BLEU, "grès"), p(0.9),
                  baie(2.7, 0.0, 2.75, BLEU, "grès"), p(1.0)]},
    {"id": 232620927, "nom": "Grand-Pont 44", "mil": (-19.1, 422.9), "ancre": "facade", "photo": "f003",
     "elements": [p(1.6), baie(3.6, 0.0, 2.75, ("s_gris", 0.25), "creme", 0.5), p(1.0),
                  porte(1.1, 0.0, 2.6, "creme", "s_rouge"), p(0.9), porte(1.8, 0.55, 2.95, "granit", "chene"), p(0.9),
                  porte(1.1, 0.0, 2.6, "creme"), p(1.2), baie(3.6, 0.0, 2.75, ROUGE, "creme", 0.3), p(1.6)]},
    {"id": 232620926, "nom": "Grand-Pont 42", "mil": (-21.0, 396.9), "ancre": "centre", "photo": "f004",
     "elements": [porte(1.3, 0.12, 2.8, "gris"), p(1.6), baie(4.4, 0.2, 2.85, None, "gris", 0.1)]},
    {"id": 232620888, "nom": "Grand-Pont 48", "mil": (-14.9, 459.6), "ancre": "centre", "photo": "f002",
     "elements": [porte(1.6, 0.0, 2.8, "tuf"), p(1.8), baie(3.2, 0.0, 2.75, None, "tuf", 0.6), p(0.15),
                  porte(1.0, 0.0, 2.75, "tuf", "sombre")]},
    {"id": 232620874, "nom": "Grand-Pont 3", "mil": (-28.5, 213.0), "ancre": "gauche", "photo": "f011",
     "elements": [p(0.6), baie(3.4, 0.25, 2.8, ("s_gris", 0.8)), p(1.2), porte(1.8, 0.7, 3.1, bois="chene"), p(1.4),
                  baie(2.2, 0.7, 3.0, ("s_noir", 1.2))]},
    {"id": 233167877, "nom": "Grand-Pont 13", "mil": (-38.1, 287.8), "ancre": "facade", "photo": "f016",
     "elements": [p(1.0), baie(2.2, 0.0, 2.6, BORDEAUX, "gris"), p(1.4), porte(1.2, 0.0, 2.6, "gris"), p(1.4),
                  baie(2.8, 0.0, 2.6, BORDEAUX, "gris"), p(1.6), baie(3.2, 0.25, 2.8, ("s_bordeaux", 1.0), "gris"),
                  p(1.2), porte(1.4, 0.35, 2.9, "gris", "sombre"), p(1.2),
                  baie(3.2, 0.25, 2.8, ("s_bordeaux", 1.0), "gris"), p(1.0)]},
    {"id": 233167876, "nom": "Grand-Pont 17", "mil": (-43.0, 315.2), "ancre": "centre", "photo": "f014",
     "elements": [baie(2.3, 1.1, 3.1, ("s_vert", 0.9), "gris", 0.6), p(1.6), porte(3.0, 1.0, 3.6, "sombre", "chene"),
                  p(1.6), baie(2.3, 1.1, 3.1, None, "gris", 0.6)]},
    {"id": 233167870, "nom": "rue de Conthey 2 (pignon)", "mil": (-35.0, 247.0), "ancre": "facade", "photo": "f017",
     "fond": "gris", "elements": [p(0.4), baie(3.0, 0.0, 2.6, ("s_noir", 0.9), "gris"), p(0.6),
                                  porte(1.5, 0.7, 3.0, "granit", "sombre"), p(0.5),
                                  baie(2.8, 0.45, 2.85, ("s_jaune", 0.3), "gris"), p(0.4)]},
    {"id": 233167870, "nom": "rue de Conthey 2 (retour)", "mil": (-31.3, 251.8), "ancre": "facade", "photo": "f017",
     "fond": "gris", "elements": [p(0.7), baie(3.0, 0.45, 2.85, None, "gris"), p(0.7)]},
]

# terrasses : maison, début et fin le long de la façade (part de 0 à 1), recul devant le mur, rangées, teinte des chaises
TERRASSES = [
    ("Grand-Pont 6", 0.05, 0.40, 2.4, 2, "chaise_noire"),      # devant le café-brasserie
    ("Grand-Pont 13", 0.55, 0.95, 1.9, 2, "chaise_rouge"),     # chaises rouges de la Croix Fédérale (f016)
    ("Grand-Pont 13", 0.25, 0.55, 4.6, 1, "chaise_noire"),     # tables au milieu de la rue (VS_01)
]


# ---------------------------------------------------------------- géométrie sans Blender
def arete(anneau, mil):
    """Arête de l'emprise la plus proche de « mil » : (origine à gauche vu de la rue, vecteur le long, normale vers la rue, longueur)."""
    a, b = min(zip(anneau, anneau[1:] + anneau[:1]),
               key=lambda s: math.dist(((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2), mil))
    long_ = math.dist(a, b)
    ex, ey = (b[0] - a[0]) / long_, (b[1] - a[1]) / long_
    nx, ny = ey, -ex
    mx, my = (a[0] + b[0]) / 2 + nx * 0.3, (a[1] + b[1]) / 2 + ny * 0.3
    if dans(mx, my, anneau):
        nx, ny = -nx, -ny
    ux, uy = -ny, nx  # droite d'un spectateur qui regarde le mur
    o = a if (b[0] - a[0]) * ux + (b[1] - a[1]) * uy > 0 else b
    return o, (ux, uy), (nx, ny), long_


def dans(x, y, anneau):
    d = False
    for (ax, ay), (bx, by) in zip(anneau, anneau[1:] + anneau[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            d = not d
    return d


def placer(elements, long_, ancre):
    """[(type, début, fin, réglages)] en mètres depuis la gauche ; réduit si la façade est plus courte que le relevé."""
    total = sum(e[1] for e in elements)
    k = long_ / total if ancre == "facade" or total > long_ else 1.0
    s = (long_ - total * k) / 2 if ancre == "centre" else 0.0
    r = []
    for genre, large, reglages in elements:
        r.append((genre, s, s + large * k, reglages))
        s += large * k
    return r


def arc(sa, sb, zn, fleche, n=14):
    if fleche <= 0:
        return [(sa, zn), (sb, zn)]
    cx, rx = (sa + sb) / 2, (sb - sa) / 2
    return [(cx - rx * math.cos(math.pi * i / n), zn + fleche * math.sin(math.pi * i / n)) for i in range(n + 1)]


def emprises():
    ids = {m["id"] for m in MAISONS}
    return {e["id"]: [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
            for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]
            if e.get("id") in ids and "geometry" in e}


# ---------------------------------------------------------------- Blender
def principal():
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from commun import couleur, enregistrer, maillage, sol_bvh, sol_chaussee

    Z = Vector((0, 0, 1))

    def coll(nom, masquee=False):
        c = bpy.data.collections.get(nom)
        if not c:
            c = bpy.data.collections.new(nom)
            bpy.context.scene.collection.children.link(c)
            c.hide_render = c.hide_viewport = masquee
        return c

    col = coll(NOM)
    bpy.data.batch_remove(list(col.objects))
    remp = coll("90_REMPLACES", masquee=True)
    sol = sol_chaussee(sol_bvh())

    mv, mf = [], []  # murs : volumes officiels + maisons ajoutées d'après OSM
    objets = [o for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects if o.type == "MESH" and not o.hide_render]
    neuf = bpy.data.objects.get("IMMEUBLES_MANQUANTS")
    for o in objets + ([neuf] if neuf else []):
        base, mw = len(mv), o.matrix_world
        mv.extend(mw @ v.co for v in o.data.vertices)
        mf.extend([base + i for i in q.vertices] for q in o.data.polygons)
    monde = BVHTree.FromPolygons(mv, mf)

    M = {
        "granit": couleur("Grenette granit", (0.33, 0.33, 0.32), 0.8),
        "grès": couleur("Rez GP grès ocre", (0.42, 0.26, 0.12), 0.85, 0.1),
        "tuf": couleur("Rez GP tuf", (0.30, 0.27, 0.21), 0.95, 0.35, 6.0),
        "creme": couleur("Rez GP encadrement crème", (0.52, 0.46, 0.33), 0.85, 0.07),
        "gris": couleur("Rez GP pierre grise", (0.17, 0.17, 0.17), 0.85, 0.1),
        "vitre": couleur("Rez GP vitre", (0.035, 0.05, 0.065), 0.08, 0.5),
        "blanc": couleur("Grenette menuiserie", (0.82, 0.82, 0.8), 0.5),
        "bois": couleur("Devanture bois", (0.10, 0.055, 0.035), 0.55, 0.1),
        "chene": couleur("Rez GP porte chêne", (0.38, 0.17, 0.045), 0.55, 0.12, 5.0),
        "sombre": couleur("Grenette corniche", (0.08, 0.085, 0.09), 0.7),
        "laiton": couleur("Devanture laiton", (0.55, 0.40, 0.12), 0.3, 0.1),
        "s_bleu": couleur("Rez GP store bleu", (0.010, 0.060, 0.42), 0.8, 0.05),
        "s_rouge": couleur("Rez GP store rouge", (0.48, 0.015, 0.012), 0.8, 0.05),
        "s_bordeaux": couleur("Rez GP store bordeaux", (0.15, 0.008, 0.025), 0.8, 0.05),
        "s_jaune": couleur("Rez GP store jaune", (0.62, 0.50, 0.16), 0.8, 0.12, 4.0),
        "s_gris": couleur("Rez GP store gris", (0.36, 0.36, 0.35), 0.8, 0.05),
        "s_vert": couleur("Rez GP store vert", (0.07, 0.19, 0.11), 0.8, 0.1),
        "s_noir": couleur("Rez GP store noir", (0.012, 0.012, 0.014), 0.8, 0.05),
        "chaise_noire": couleur("Rez GP chaise noire", (0.015, 0.016, 0.018), 0.45, 0.05),
        "chaise_rouge": couleur("Rez GP chaise rouge", (0.45, 0.02, 0.015), 0.4, 0.05),
        "table": couleur("Rez GP plateau", (0.55, 0.55, 0.54), 0.35, 0.05),
    }
    A = emprises()
    facades, traitees, sautes = {}, [], []

    for maison in MAISONS:
        if maison["id"] not in A:
            sautes.append(maison["nom"] + " : emprise absente")
            continue
        (ox, oy), (ux, uy), (nx, ny), long_ = arete(A[maison["id"]], maison["mil"])
        U, N = Vector((ux, uy, 0)), Vector((nx, ny, 0))
        O = Vector((ox, oy, 0))
        D0 = O.dot(N)
        sacs = {k: ([], []) for k in M}
        portee = []  # (s début, s fin, plan du mur, sol) des ouvertures posées

        def sol_a(s, a):
            q = O + U * s + N * a
            return sol(q.x, q.y)

        def mur(sa, sb, z):
            """Plan du mur (distance le long de la normale) devant l'ouverture ; None si introuvable."""
            plans = []
            for s in (sa + 0.1, (sa + sb) / 2, sb - 0.1):
                depart = O + U * s + N * 3.0 + Z * z
                touche, nt = monde.ray_cast(depart, -N, 5.5)[:2]
                if touche is not None and abs(nt.dot(N)) > 0.7:
                    plans.append(touche.dot(N))
            return max(plans) if plans else None

        def P(s, z, a):
            """s le long de la façade, z altitude, a devant le mur courant (D)."""
            return O + U * s + N * (D - D0 + a) + Z * z

        def poly(mat, pts):
            v, f = sacs[mat]
            b = len(v)
            v.extend(pts)
            f.append(list(range(b, len(v))))

        def bloc(mat, sa, sb, z0, z1, a0, a1):
            c = [P(s, z, a) for a in (a0, a1) for z in (z0, z1) for s in (sa, sb)]
            for f in ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4)):
                poly(mat, [c[i] for i in f])

        def encadrement(mat, sa, sb, z0, zn, fleche, ep=0.2):
            for x0, x1 in ((sa - ep, sa), (sb, sb + ep)):
                bloc(mat, x0, x1, z0, zn, 0.0, 0.17)
            dedans, dehors = arc(sa, sb, zn, fleche), arc(sa - ep, sb + ep, zn, fleche + ep if fleche else 0)
            if fleche <= 0:
                bloc(mat, sa - ep, sb + ep, zn, zn + ep, 0.0, 0.17)
                return
            for q0, q1, r1, r0 in zip(dedans, dedans[1:], dehors[1:], dehors):
                poly(mat, [P(q0[0], q0[1], 0.17), P(q1[0], q1[1], 0.17), P(r1[0], r1[1], 0.17), P(r0[0], r0[1], 0.17)])
                poly(mat, [P(q0[0], q0[1], 0.03), P(q1[0], q1[1], 0.03), P(q1[0], q1[1], 0.17), P(q0[0], q0[1], 0.17)])
                poly(mat, [P(r0[0], r0[1], 0.0), P(r1[0], r1[1], 0.0), P(r1[0], r1[1], 0.17), P(r0[0], r0[1], 0.17)])

        def store(teinte, avancee, sa, sb, z):
            """Banne : fixée au mur à l'altitude z, inclinée ; avancée courte = store replié."""
            zb = z - 0.42 * avancee
            poly(teinte, [P(sa, z, 0.18), P(sb, z, 0.18), P(sb, zb, 0.18 + avancee), P(sa, zb, 0.18 + avancee)])
            poly(teinte, [P(sa, zb, 0.18 + avancee), P(sb, zb, 0.18 + avancee),
                          P(sb, zb - 0.17, 0.18 + avancee), P(sa, zb - 0.17, 0.18 + avancee)])
            for s in (sa, sb):
                poly(teinte, [P(s, z, 0.18), P(s, zb, 0.18 + avancee), P(s, zb, 0.18)])
            bloc("blanc", sa, sb, z, z + 0.07, 0.12, 0.24)

        elements = placer(maison["elements"], long_, maison["ancre"])
        for genre, sa, sb, r in elements:
            if genre == "plein":
                continue
            bord = 0.2 if genre == "porte" else 0.14
            sa, sb = sa + bord, sb - bord  # l'encadrement tient dans la largeur relevée
            zs = [sol_a(s, 0.4) for s in (sa, (sa + sb) / 2, sb)]
            if None in zs:
                sautes.append(maison["nom"] + " : sol introuvable")
                continue
            z0, bas = max(zs), min(zs)
            D = mur(sa, sb, z0 + 1.5)
            if D is None or abs(D - D0) > 2.0:
                sautes.append("%s : mur introuvable à %.1f m" % (maison["nom"], sa))
                continue
            fleche = min(r["fleche"], (sb - sa) / 2)
            haut, zn = z0 + r["haut"], z0 + r["haut"] - fleche
            courbe = arc(sa, sb, zn, fleche)
            fond = [P(sa, z0, 0.04)] + [P(s, z, 0.04) for s, z in courbe] + [P(sb, z0, 0.04)]
            cx = (sa + sb) / 2
            if genre == "baie":
                al = r["allege"]
                poly("vitre", fond)
                bloc("granit" if r["cadre"] != "grès" else "gris", sa - 0.05, sb + 0.05, bas - 0.3, z0 + al, 0.0, 0.2)
                n = max(1, round((sb - sa) / 1.3))
                for i in range(1, n):
                    s = sa + (sb - sa) * i / n
                    bloc("bois", s - 0.035, s + 0.035, z0 + al, zn, 0.04, 0.1)
                bloc("bois", sa, sb, zn - 0.04, zn + 0.04, 0.04, 0.1)  # imposte
                for x0, x1 in ((sa, sa + 0.07), (sb - 0.07, sb)):
                    bloc("bois", x0, x1, z0 + al, zn, 0.04, 0.1)
            else:
                poly(r["bois"], fond)
                bloc(r["bois"], cx - 0.025, cx + 0.025, z0, zn, 0.04, 0.09)  # joint des vantaux
                nb_pan = 4
                for cote0, cote1 in ((sa + 0.1, cx - 0.08), (cx + 0.08, sb - 0.1)):
                    for k in range(nb_pan):
                        za = z0 + 0.15 + (zn - z0 - 0.2) * k / nb_pan
                        bloc(r["bois"], cote0, cote1, za, za + (zn - z0 - 0.2) / nb_pan - 0.12, 0.04, 0.075)
                bloc("laiton", cx + 0.07, cx + 0.12, z0 + 1.0, z0 + 1.15, 0.07, 0.13)
                bloc("granit", sa - 0.25, sb + 0.25, bas - 0.3, z0, 0.0, 0.4)  # seuil
            encadrement(r["cadre"], sa, sb, z0, zn, fleche)
            if r["store"]:
                teinte, avancee = r["store"]
                store(teinte, avancee, sa - 0.2, sb + 0.2, min(haut + 0.35, z0 + 3.4))
            portee.append((sa - 0.25, sb + 0.25, D, z0))

        if not portee:
            continue
        s_debut, s_fin = min(q[0] for q in portee), max(q[1] for q in portee)
        D = sorted(q[2] for q in portee)[len(portee) // 2]
        z_bas = min(q[3] for q in portee)
        if maison.get("fond"):  # soubassement peint derrière les baies
            poly(maison["fond"], [P(0.02, z_bas - 0.4, 0.015), P(long_ - 0.02, z_bas - 0.4, 0.015),
                                  P(long_ - 0.02, z_bas + 3.45, 0.015), P(0.02, z_bas + 3.45, 0.015)])
        court = maison["nom"].replace(" ", "_")
        for nom, (v, f) in sacs.items():
            if f:
                maillage(col, "REZ_%s_%s" % (court, nom), v, f, [M[nom]])
        facades[maison["nom"]] = (O, U, N, D, long_)
        traitees.append((O, U, N, D, s_debut, s_fin, [((q[0] + q[1]) / 2, q[3]) for q in portee]))

    # ------------------------------------------------------------ anciennes devantures → 90_REMPLACES
    deplacees = 0
    for nom_col, limite in (("22_RUES_VIEILLE_VILLE", HAUT_REZ), ("54_MENUISERIES", HAUT_REZ), ("18_FACADES", 3.0)):
        source = bpy.data.collections.get(nom_col)
        for o in list(source.objects if source else []):
            if o.type != "MESH":
                continue
            mw, dedans = o.matrix_world, []
            marge = 1.2 if nom_col == "22_RUES_VIEILLE_VILLE" else 0.2  # panneaux génériques larges : débordent des baies
            for q in o.data.polygons:
                c = mw @ q.center
                pris = False
                for O, U, N, D, sa, sb, sols in traitees:
                    t = (c - O).dot(U)
                    if sa - marge < t < sb + marge and -0.6 < c.dot(N) - D < 1.8:
                        z = min(sols, key=lambda v: abs(v[0] - t))[1]  # sol de l'ouverture la plus proche (rue en pente)
                        pris = pris or z - 0.8 < c.z < z + limite
                dedans.append(pris)
            if not any(dedans):
                continue
            copie = o.copy()
            copie.data = o.data.copy()
            copie.name = "REZ_ancien_" + o.name[:40]
            remp.objects.link(copie)
            for objet, garder in ((copie, True), (o, False)):
                bm = bmesh.new()
                bm.from_mesh(objet.data)
                bm.faces.ensure_lookup_table()
                otes = [f for f, d in zip(bm.faces, dedans) if d != garder]
                bmesh.ops.delete(bm, geom=otes, context="FACES")
                bm.to_mesh(objet.data)
                bm.free()
            deplacees += sum(dedans)

    # ------------------------------------------------------------ terrasses : un maillage par meuble, objets liés
    def meuble(nom, boites, mat):
        v, f = [], []
        for x0, x1, y0, y1, z0, z1 in boites:
            b = len(v)
            v += [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
            f += [[b + i for i in face] for face in
                  ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
        me = bpy.data.meshes.get(nom)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)  # ancien maillage de ce script, laissé sans objet par la relance
        me = bpy.data.meshes.new(nom)
        me.from_pydata(v, [], f)
        me.materials.append(mat)
        me.update()
        return me

    pieds = [(x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0.0, 0.45) for x in (-0.19, 0.19) for y in (-0.19, 0.19)]
    dossier = [(x - 0.015, x + 0.015, -0.21, -0.18, 0.45, 0.86) for x in (-0.19, 0.19)]
    chaise = pieds + dossier + [(-0.22, 0.22, -0.21, 0.22, 0.44, 0.47), (-0.2, 0.2, -0.215, -0.185, 0.66, 0.84)]
    table = [(-0.36, 0.36, -0.36, 0.36, 0.72, 0.75), (-0.03, 0.03, -0.03, 0.03, 0.03, 0.72),
             (-0.24, 0.24, -0.03, 0.03, 0.0, 0.035), (-0.03, 0.03, -0.24, 0.24, 0.0, 0.035)]
    me_table = meuble("REZ_table", table, M["table"])
    me_chaise = {t: meuble("REZ_" + t, chaise, M[t]) for t in ("chaise_noire", "chaise_rouge")}

    def poser(nom, me, x, y, z, angle):
        o = bpy.data.objects.new(nom, me)
        o.location, o.rotation_euler = (x, y, z), (0, 0, angle)
        col.objects.link(o)

    nt = nc = 0
    for maison, d0, d1, recul, rangees, teinte in TERRASSES:
        if maison not in facades:
            sautes.append("terrasse " + maison)
            continue
        O, U, N, D, long_ = facades[maison]
        base = O + N * (D - O.dot(N))  # pied de la façade
        nb = max(1, int((d1 - d0) * long_ / 2.3))
        for rang in range(rangees):
            for i in range(nb):
                t = base + U * (long_ * d0 + 1.1 + 2.3 * i) + N * (recul + 1.9 * rang)
                z = sol(t.x, t.y)
                if z is None:
                    continue
                z += 0.07  # dessus du pavage
                poser("REZ_table_%d" % nt, me_table, t.x, t.y, z, math.atan2(U.y, U.x))
                nt += 1
                for j, (du, dn) in enumerate(((-0.62, 0), (0.62, 0), (0, -0.62), (0, 0.62))):
                    if (i + rang + j) % 5 == 4:  # quelques places vides
                        continue
                    c = t + U * du + N * dn
                    vers = t - c
                    poser("REZ_chaise_%d" % nc, me_chaise[teinte], c.x, c.y, z,
                          math.atan2(-vers.x, vers.y) + 0.25 * math.sin(nc * 2.7))
                    nc += 1

    enregistrer()
    print("RAPPORT rez Grand-Pont maisons %d faces %d anciennes faces déplacées %d tables %d chaises %d" %
          (len(traitees), sum(len(o.data.polygons) for o in col.objects if not o.name.startswith(("REZ_table", "REZ_chaise"))),
           deplacees, nt, nc))
    print("RAPPORT non posé", sautes)


if __name__ == "__main__":
    principal()
