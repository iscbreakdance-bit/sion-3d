"""Façades de Cour de Gare (Tourbillon 1-2, Rail 1-2, Centre 1-2, Mayennets 1-2), en peau posée devant les volumes existants :
logements à balcons filants (dalles claires, garde-corps à barreaux champagne), bureaux à trame brune, tour à grille blanche,
rez vitré, panneaux solaires en toiture. Nouvelle collection seulement (retrait = la supprimer).
D'après les descriptions de la veille et les rendus publiés (aucune image reprise) ; emprises © contributeurs OpenStreetMap.
Style de chaque immeuble, trame, teintes et hauteurs d'étage ESTIMÉS. Usage : -- enregistrer ; ou « courgare » dans le contrôle."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

ICI = Path(__file__).resolve().parent
NOM = "73_COUR_DE_GARE"
BATIMENTS = {936900522: ("Tourbillon 1", "balcons"), 936900524: ("Tourbillon 2", "balcons"), 936900528: ("Rail 2", "balcons"),
             936900529: ("Centre 2", "balcons"), 936900537: ("Centre 1", "blanc"), 936900538: ("Rail 1", "brun"),
             936900525: ("Mayennets 1", "brun"), 936900526: ("Mayennets 2", "brun")}
REZ = 4.2


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
            d = not d
    return d


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sommets, faces_v = [], []
    for nom in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[nom].all_objects:
            if o.type != "MESH" or o.hide_render:
                continue
            base = len(sommets)
            sommets += [o.matrix_world @ v.co for v in o.data.vertices]
            faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    volume = BVHTree.FromPolygons(sommets, faces_v)
    sol = sol_bvh()
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("CG enduit clair", (0.52, 0.47, 0.38), 0.8, 0.05), couleur("CG dalle claire", (0.72, 0.70, 0.64), 0.85, 0.04),
         couleur("CG champagne", (0.45, 0.33, 0.17), 0.35, 0.7), couleur("CG vitre", (0.018, 0.025, 0.032), 0.12),
         couleur("CG bronze", (0.13, 0.085, 0.05), 0.45, 0.35), couleur("CG blanc", (0.78, 0.77, 0.73), 0.7, 0.04),
         couleur("CG solaire", (0.012, 0.016, 0.035), 0.25, 0.4),
         couleur("CG gravier toit", (0.27, 0.26, 0.24), 0.95, 0.12)]
    empreintes = {e["id"]: e for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]}
    for ident, (nom_b, style) in BATIMENTS.items():
        r = [local(g) for g in empreintes[ident]["geometry"]][:-1]
        if sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) < 0:
            r.reverse()
        c = sum(r, Vector((0, 0))) / len(r)
        touche = volume.ray_cast(Vector((c.x, c.y, 3000)), Vector((0, 0, -1)))[0]
        if touche is None:
            print("RAPPORT cour de gare : pas de volume", nom_b, flush=True)
            continue
        toit = touche.z
        pieds = [sol(p.x, p.y) for p in r]
        zr = max(pieds) + REZ
        V, F, I = [], [], []

        def face(pts, m):
            n = len(V)
            V.extend(pts)
            F.append(list(range(n, n + len(pts))))
            I.append(m)

        niv = int(empreintes[ident]["tags"].get("building:levels", 5))
        etages = max(1, niv - 1)
        pas_z = (toit - zr) / etages
        mur = {"balcons": 0, "brun": 4, "blanc": 5}[style]
        for a, b in zip(r, r[1:] + r[:1]):
            L = (b - a).length
            if L < 0.5:
                continue
            u = (b - a) / L
            n = Vector((u.y, -u.x))

            def pt(s, z, d):
                return (a.x + u.x * s + n.x * d, a.y + u.y * s + n.y * d, z)

            def bloc(s0, s1, z0, z1, d0, d1, m):
                face([pt(s0, z0, d1), pt(s1, z0, d1), pt(s1, z1, d1), pt(s0, z1, d1)], m)
                face([pt(s0, z0, d0), pt(s0, z0, d1), pt(s0, z1, d1), pt(s0, z1, d0)], m)
                face([pt(s1, z0, d1), pt(s1, z0, d0), pt(s1, z1, d0), pt(s1, z1, d1)], m)
                face([pt(s0, z1, d1), pt(s1, z1, d1), pt(s1, z1, d0), pt(s0, z1, d0)], m)
                face([pt(s0, z0, d0), pt(s1, z0, d0), pt(s1, z0, d1), pt(s0, z0, d1)], m)

            z0 = min(pieds) - 0.3
            face([pt(-0.2, z0, 0.2), pt(L + 0.2, z0, 0.2), pt(L + 0.2, toit + 0.1, 0.2), pt(-0.2, toit + 0.1, 0.2)], mur)
            face([pt(0.3, z0, 0.22), pt(L - 0.3, z0, 0.22), pt(L - 0.3, zr - 0.5, 0.22), pt(0.3, zr - 0.5, 0.22)], 3)
            for i in range(int(L // 3.0) + 1):
                s = (L - int(L // 3.0) * 3.0) / 2 + i * 3.0
                bloc(s - 0.08, s + 0.08, z0, zr - 0.5, 0.2, 0.34, mur)
            pas = {"balcons": 2.6, "brun": 1.5, "blanc": 2.2}[style]
            nb = max(1, int((L - 0.4) // pas))
            marge = (L - nb * pas) / 2
            for k in range(etages):
                zb = zr + k * pas_z
                haut_vitre = zb + pas_z - (0.35 if style != "brun" else 0.45)
                for i in range(nb):
                    s = marge + i * pas + (0.35 if style != "balcons" else 0.45)
                    large = pas - (0.7 if style != "balcons" else 0.9)
                    face([pt(s, zb + (0.15 if style == "balcons" else 0.35), 0.22), pt(s + large, zb + (0.15 if style == "balcons" else 0.35), 0.22),
                          pt(s + large, haut_vitre, 0.22), pt(s, haut_vitre, 0.22)], 3)
                if style == "balcons":
                    bloc(-1.1, L + 1.1, zb - 0.22, zb, 0.2, 1.35, 1)  # dalle filante
                    bloc(-1.1, L + 1.1, zb + 1.0, zb + 1.07, 1.27, 1.33, 2)  # main courante
                    for i in range(int((L + 2.2) / 0.32) + 1):
                        s = -1.1 + i * 0.32
                        face([pt(s, zb, 1.30), pt(s + 0.05, zb, 1.30), pt(s + 0.05, zb + 1.0, 1.30), pt(s, zb + 1.0, 1.30)], 2)
                else:
                    bloc(-0.3, L + 0.3, zb - 0.2, zb + 0.05, 0.2, 0.42, 1 if style == "brun" else 5)
            if style != "balcons":
                for i in range(nb + 1):
                    s = marge + i * pas
                    bloc(s - 0.11, s + 0.11, zr, toit, 0.2, 0.46, 2 if style == "brun" else 5)
            bloc(-0.4, L + 0.4, toit - 0.1, toit + 0.45, 0.0, 0.45, 1)  # acrotère
        # toiture propre : la vue aérienne montre encore le chantier
        for tri in tessellate_polygon([[Vector((p.x, p.y, 0)) for p in r]]):
            q = [r[i] for i in tri]
            if (q[1] - q[0]).cross(q[2] - q[0]) < 0:
                q.reverse()
            face([(p.x, p.y, toit + 0.12) for p in q], 7)
        # panneaux solaires : rangées inclinées, seulement là où le toit est plat et à 1,5 m du bord
        a, b = max(zip(r, r[1:] + r[:1]), key=lambda s: (s[1] - s[0]).length)
        u = (b - a).normalized()
        v = Vector((-u.y, u.x))
        us, vs = [p.dot(u) for p in r], [p.dot(v) for p in r]
        panneaux, y = 0, min(vs) + 1.8
        while y < max(vs) - 2.5:
            x = min(us) + 1.8
            while x < max(us) - 2.8:
                p = u * x + v * y
                coins = [p, p + u * 1.7, p + u * 1.7 + v * 1.0, p + v * 1.0]
                if all(dedans(q + d, r) for q in coins for d in (u * 1.2, -u * 1.2, v * 1.2, -v * 1.2)):
                    hits = [volume.ray_cast(Vector((q.x, q.y, 3000)), Vector((0, 0, -1)))[0] for q in coins]
                    if all(h is not None and abs(h.z - toit) < 0.6 for h in hits):
                        face([(coins[0].x, coins[0].y, toit + 0.2), (coins[1].x, coins[1].y, toit + 0.2),
                              (coins[2].x, coins[2].y, toit + 0.65), (coins[3].x, coins[3].y, toit + 0.65)], 6)
                        panneaux += 1
                x += 1.85
            y += 2.2
        maillage(col, "CG " + nom_b, V, F, M, I)
        print("RAPPORT cour de gare", nom_b, style, "hauteur", round(toit - max(pieds), 1), "étages", etages, "faces", len(F), "panneaux", panneaux, flush=True)
    return len(col.objects)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
