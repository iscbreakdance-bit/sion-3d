"""Façades du campus, rue de l'Industrie 21 et 23 : peau bronze à montants verticaux serrés et fenêtres hautes, posée 0,2 m devant
le volume existant (rien n'est modifié ; retrait = supprimer la collection 69_CAMPUS_FACADES).
D'après les photos de RdA-CH (CC BY 2.0) ; emprises © contributeurs OpenStreetMap. Trame, teinte et hauteurs d'étage ESTIMÉES.
Usage : dans SION_3D.blend, -- enregistrer ; ou importé par controle_enregistre.py (« campus »)."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "69_CAMPUS_FACADES"
BATIMENTS = {714438062: "Industrie 21", 245089410: "Industrie 23"}
PAS, REZ, ETAGE = 1.35, 4.5, 3.8


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sommets, faces_v = [], []
    objets = [*bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].all_objects, *bpy.data.collections["44_BATIMENTS_OSM_MANQUANTS"].all_objects]
    for o in (o for o in objets if o.type == "MESH" and not o.hide_render):
        base = len(sommets)
        sommets += [o.matrix_world @ v.co for v in o.data.vertices]
        faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    volume = BVHTree.FromPolygons(sommets, faces_v)
    sol = sol_bvh()
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("CAMPUS bronze", (0.105, 0.070, 0.042), 0.45, 0.35), couleur("CAMPUS montant", (0.17, 0.115, 0.065), 0.4, 0.45),
         couleur("CAMPUS vitre", (0.018, 0.025, 0.032), 0.12)]
    empreintes = {e["id"]: e for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]}
    for ident, adresse in BATIMENTS.items():
        r = [local(g) for g in empreintes[ident]["geometry"]][:-1]
        if sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) < 0:
            r.reverse()
        c = sum(r, Vector((0, 0))) / len(r)
        toit = volume.ray_cast(Vector((c.x, c.y, 3000)), Vector((0, 0, -1)))[0]
        assert toit is not None, adresse + " : pas de volume sous l'emprise"
        haut = toit.z + 0.35
        pieds = [sol(p.x, p.y) for p in r]
        V, F, I = [], [], []

        def face(pts, m):
            n = len(V)
            V.extend(pts)
            F.append(list(range(n, n + len(pts))))
            I.append(m)

        etages = max(1, round((haut - max(pieds) - REZ) / ETAGE))
        pas_z = (haut - max(pieds) - REZ) / etages
        for a, b in zip(r, r[1:] + r[:1]):
            L = (b - a).length
            if L < 0.5:
                continue
            u = (b - a) / L
            n = Vector((u.y, -u.x))
            # le volume officiel ne suit pas exactement l'emprise OSM : position réelle du mur, par rayons horizontaux
            murs = []
            for f in (0.2, 0.35, 0.5, 0.65, 0.8):
                q = a + u * (L * f) + n * 6
                d = volume.ray_cast(Vector((q.x, q.y, max(pieds) + 8)), Vector((-n.x, -n.y, 0)), 12)[3]
                if d is not None:
                    murs.append(6 - d)
            ecart = sorted(murs)[-1] if murs else 0.0
            print("RAPPORT mur", adresse, "longueur", round(L, 1), "écart à l'emprise", [round(m, 1) for m in murs], flush=True)

            def pt(s, z, d):
                d += ecart
                return (a.x + u.x * s + n.x * d, a.y + u.y * s + n.y * d, z)

            def bloc(s0, s1, z0, z1, d0, d1, m):  # face avant, deux joues, dessus
                face([pt(s0, z0, d1), pt(s1, z0, d1), pt(s1, z1, d1), pt(s0, z1, d1)], m)
                face([pt(s0, z0, d0), pt(s0, z0, d1), pt(s0, z1, d1), pt(s0, z1, d0)], m)
                face([pt(s1, z0, d1), pt(s1, z0, d0), pt(s1, z1, d0), pt(s1, z1, d1)], m)
                face([pt(s0, z1, d1), pt(s1, z1, d1), pt(s1, z1, d0), pt(s0, z1, d0)], m)

            z0, zr = min(pieds) - 0.3, max(pieds) + REZ
            face([pt(-0.2, z0, 0.2), pt(L + 0.2, z0, 0.2), pt(L + 0.2, haut, 0.2), pt(-0.2, haut, 0.2)], 0)
            face([pt(0.3, z0, 0.22), pt(L - 0.3, z0, 0.22), pt(L - 0.3, zr - 0.5, 0.22), pt(0.3, zr - 0.5, 0.22)], 2)  # rez vitré
            for i in range(int(L // 2.7) + 1):  # poteaux du rez vitré
                s = (L - int(L // 2.7) * 2.7) / 2 + i * 2.7
                bloc(s - 0.05, s + 0.05, z0, zr - 0.5, 0.2, 0.3, 1)
            bloc(-0.25, L + 0.25, zr - 0.5, zr - 0.16, 0.2, 0.3, 0)  # bandeau au-dessus du rez
            nb = max(1, int((L - 0.3) // PAS))
            marge = (L - nb * PAS) / 2
            for k in range(etages):
                zb = zr + k * pas_z
                bloc(-0.25, L + 0.25, zb - 0.16, zb, 0.2, 0.30, 1)  # nez de dalle
                for i in range(nb):
                    s = marge + i * PAS + 0.22
                    face([pt(s, zb + 0.3, 0.22), pt(s + PAS - 0.4, zb + 0.3, 0.22), pt(s + PAS - 0.4, zb + pas_z - 0.45, 0.22), pt(s, zb + pas_z - 0.45, 0.22)], 2)
            for i in range(nb + 1):
                s = marge + i * PAS
                bloc(s - 0.09, s + 0.09, zr, haut, 0.2, 0.48, 1)  # montant
            bloc(-0.3, L + 0.3, haut - 0.35, haut + 0.1, 0.2, 0.5, 0)  # acrotère
        ob = maillage(col, "CAMPUS " + adresse, V, F, M, I)
        print("RAPPORT façade", adresse, "hauteur", round(haut - max(pieds), 1), "étages", etages, "faces", len(F), flush=True)
    return len(col.objects)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
