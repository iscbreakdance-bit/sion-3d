"""Aménagements OpenStreetMap fournis par l'auteur (01.01.2027) : parkings et places marqués au sol, haies, clôtures, portails et
barrières. © contributeurs OpenStreetMap (ODbL), limite communale © swisstopo. Hauteurs, largeurs et modèles ESTIMÉS.
Parkings souterrains, couverts et en ouvrage : aucune pose au sol. La photo aérienne reste visible (traits seuls).
Usage : -- enregistrer ; ou « amenagements » dans le contrôle."""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
DONNEES = ICI.parent / "03_GEODATA/OSM_amenagements_2027-01-01/sion_mn95.jsonl"
NOMS = ("101_PARKINGS_MARQUAGE", "102_HAIES", "103_CLOTURES", "104_PORTAILS_BARRIERES")


def poser():
    from commun import couleur, maillage, sol_bvh
    from quartier_balcons import local

    for n in NOMS:
        assert not bpy.data.collections.get(n), n + " existe déjà"
    objets, vus = [], set()
    for ligne in DONNEES.read_text().splitlines():
        o = json.loads(ligne)
        if o["id"] not in vus:
            vus.add(o["id"])
            objets.append(o)
    sol = sol_bvh()
    hasard = random.Random(101)

    def xy(c):
        return Vector((c[0] - 2594000, c[1] - 1120000))

    def chaines(g):
        t, c = g["type"], g["coordinates"]
        if t == "LineString":
            return [[xy(p) for p in c]]
        if t in ("Polygon", "MultiLineString"):
            return [[xy(p) for p in l] for l in c]
        if t == "MultiPolygon":
            return [[xy(p) for p in l] for poly in c for l in poly]
        return []

    def pas(l, d):
        """La ligne recoupée tous les d mètres au plus, posée sur le sol ; coupée là où le sol manque."""
        suite = []
        for a, b in zip(l, l[1:]):
            n = max(1, int((b - a).length / d + 0.999))
            for i in range(n + (b == l[-1])):
                p = a.lerp(b, i / n)
                z = sol(p.x, p.y)
                if z is None:
                    if len(suite) > 1:
                        yield suite
                    suite = []
                else:
                    suite.append(Vector((p.x, p.y, z)))
        if len(suite) > 1:
            yield suite

    class Lot:
        def __init__(self):
            self.V, self.F, self.I = [], [], []

        def face(self, pts, m):
            k = len(self.V)
            self.V.extend(pts)
            self.F.append(list(range(k, k + len(pts))))
            self.I.append(m)

        def barre(self, a, b, large, bas, haut, m):
            """Parallélépipède de a à b (points au sol), de « bas » à « haut » au-dessus d'eux."""
            d = Vector((b.x - a.x, b.y - a.y, 0))
            if d.length < 0.02:
                return
            n = Vector((-d.y, d.x, 0)).normalized() * (large / 2)
            c = [a - n, b - n, b + n, a + n]
            coins = [p + Vector((0, 0, bas)) for p in c] + [p + Vector((0, 0, haut)) for p in c]
            for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                self.face([coins[i] for i in f], m)

        def poteau(self, p, cote, bas, haut, m):
            self.barre(p - Vector((cote / 2, 0, 0)), p + Vector((cote / 2, 0, 0)), cote, bas, haut, m)

    park, haies, clot, port = Lot(), Lot(), Lot(), Lot()
    M_park = [couleur("AM trait blanc", (0.75, 0.75, 0.72), 0.6), couleur("AM trait bord", (0.42, 0.42, 0.40), 0.8),
              couleur("AM mât", (0.35, 0.36, 0.37), 0.45, 0.8), couleur("AM panneau bleu", (0.008, 0.05, 0.30), 0.4)]
    M_haie = [couleur("AM haie", (0.028, 0.075, 0.018), 0.95), couleur("AM haie claire", (0.05, 0.11, 0.025), 0.95)]
    M_clot = [couleur("AM clôture", (0.12, 0.13, 0.13), 0.6, 0.6)]
    M_port = [couleur("AM portail", (0.07, 0.075, 0.08), 0.5, 0.7), couleur("AM barrière blanche", (0.75, 0.75, 0.73), 0.5),
              couleur("AM barrière rouge", (0.45, 0.012, 0.012), 0.5)]
    n = {"parkings": 0, "places": 0, "entrees": 0, "haies": 0, "clotures": 0, "portails": 0, "ecartes": 0}

    # orientation des portails et barrières : la voie OSM qui passe par le point
    voies = {}
    for w in json.loads((ICI.parent / "03_GEODATA/Routes_fusion/osm_highway.json").read_text())["elements"]:
        g = w.get("geometry") or []
        for i, p in enumerate(g):
            voies.setdefault((round(p["lat"], 6), round(p["lon"], 6)), (local(g[max(i - 1, 0)]), local(g[min(i + 1, len(g) - 1)])))
    noeuds = {}
    for (la, lo), sens in voies.items():
        p = local({"lat": la, "lon": lo})
        noeuds.setdefault((int(p.x), int(p.y)), (p, sens))

    def travers(p):
        """Vecteur unitaire en travers de la voie au point p, ou est-ouest si aucune voie à moins de 2 m."""
        proche = None
        for i in range(int(p.x) - 2, int(p.x) + 3):
            for j in range(int(p.y) - 2, int(p.y) + 3):
                v = noeuds.get((i, j))
                if v and (proche is None or (v[0] - p).length < (proche[0] - p).length):
                    proche = v
        if proche is None or (proche[1][1] - proche[1][0]).length < 0.1:
            return Vector((1, 0))
        d = (proche[1][1] - proche[1][0]).normalized()
        return Vector((-d.y, d.x))

    for o in objets:
        t, g = o["tags"], o["geometry"]
        a, b = t.get("amenity"), t.get("barrier") or ("hedge" if t.get("natural") == "hedge" else None)
        if a in ("parking", "parking_space"):
            couvert = t.get("parking") in ("underground", "multi-storey", "garage_boxes", "carports", "rooftop") or "building" in t \
                or t.get("location") == "underground" or str(t.get("layer", "0")).startswith("-")
            lignes = chaines(g)
            if couvert or not lignes:
                n["ecartes"] += 1
                continue
            large, m, h = (0.14, 1, 0.10) if a == "parking" else (0.11, 0, 0.11)
            for l in lignes:
                for s in pas(l, 2.0):
                    for p, q in zip(s, s[1:]):
                        park.barre(p, q, large, 0.02, h, m)
            n["parkings" if a == "parking" else "places"] += 1
        elif a == "parking_entrance" and g["type"] == "Point":
            p = xy(g["coordinates"])
            p = p + travers(p) * 2.6
            z = sol(p.x, p.y)
            if z is None:
                continue
            c = Vector((p.x, p.y, z))
            park.poteau(c, 0.08, -0.1, 2.2, 2)
            park.barre(c - Vector((0.3, 0, 0)), c + Vector((0.3, 0, 0)), 0.06, 2.2, 2.8, 3)
            park.barre(c - Vector((0.07, 0.035, 0)), c + Vector((-0.07, -0.035, 0)) + Vector((0.14, 0, 0)), 0.01, 2.3, 2.7, 0)
            n["entrees"] += 1
        elif b == "hedge":
            for l in chaines(g):
                for s in pas(l, 1.2):
                    for p, q in zip(s, s[1:]):
                        haies.barre(p, q, 0.7 * hasard.uniform(0.85, 1.15), -0.1, 1.25 * hasard.uniform(0.9, 1.15), hasard.random() < 0.3)
            n["haies"] += 1
        elif b == "fence":
            for l in chaines(g):
                for s in pas(l, 2.5):
                    for p, q in zip(s, s[1:]):
                        clot.poteau(p, 0.07, -0.1, 1.25, 0)
                        clot.barre(p, q, 0.035, 1.05, 1.11, 0)
                        clot.barre(p, q, 0.035, 0.45, 0.50, 0)
                    clot.poteau(s[-1], 0.07, -0.1, 1.25, 0)
            n["clotures"] += 1
        elif b in ("gate", "lift_gate", "swing_gate", "sliding_gate", "kissing_gate", "wicket_gate"):
            if g["type"] == "Point":
                p = xy(g["coordinates"])
                u = travers(p)
                largeur = 3.6 if b in ("lift_gate", "swing_gate", "sliding_gate") else 1.2 if b in ("kissing_gate", "wicket_gate") else 2.6
                bouts = [(p - u * largeur / 2, p + u * largeur / 2)]
            else:
                bouts = [(l[0], l[-1]) for l in chaines(g)]
            for p, q in bouts:
                zp, zq = sol(p.x, p.y), sol(q.x, q.y)
                if zp is None or zq is None:
                    continue
                p, q = Vector((p.x, p.y, zp)), Vector((q.x, q.y, zq))
                if b == "lift_gate":
                    port.poteau(p, 0.3, -0.1, 1.1, 1)
                    for i in range(6):
                        port.barre(p.lerp(q, i / 6), p.lerp(q, (i + 1) / 6), 0.08, 0.92, 1.04, 2 if i % 2 else 1)
                else:
                    port.poteau(p, 0.12, -0.1, 1.35, 0)
                    port.poteau(q, 0.12, -0.1, 1.35, 0)
                    port.barre(p, q, 0.05, 1.05, 1.12, 0)
                    port.barre(p, q, 0.05, 0.2, 0.27, 0)
                    barreaux = max(2, int((q - p).length / 0.22))
                    for i in range(1, barreaux):
                        port.poteau(p.lerp(q, i / barreaux), 0.025, 0.2, 1.1, 0)
            n["portails"] += 1

    for nom, lot, mats, ombre in ((NOMS[0], park, M_park, False), (NOMS[1], haies, M_haie, True), (NOMS[2], clot, M_clot, True),
                                  (NOMS[3], port, M_port, True)):
        col = bpy.data.collections.new(nom)
        bpy.context.scene.collection.children.link(col)
        if lot.F:
            maillage(col, nom.lower(), lot.V, lot.F, mats, indices=[int(i) for i in lot.I], ombre=ombre)
        print("RAPPORT", nom, "faces", len(lot.F), flush=True)
    print("RAPPORT aménagements", n, flush=True)
    return sum(n.values()) - n["ecartes"]


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
