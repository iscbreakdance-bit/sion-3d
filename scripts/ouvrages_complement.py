"""Ajouts « en gros » : bâtiments notés en chantier dans OpenStreetMap et sans volume (dont l'extension de l'hôpital), et la passerelle
sur l'autoroute près de l'hôpital (vue sur SWISSIMAGE). Hauteurs et dimensions ESTIMÉES. Nouvelle collection seulement.
© contributeurs OpenStreetMap (ODbL), © swisstopo. Usage : -- enregistrer ; ou importé par controle_enregistre.py (« complement »)."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

ICI = Path(__file__).resolve().parent
NOM = "71_COMPLEMENT"


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sol = sol_bvh()
    sommets, faces_v = [], []
    for nom in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[nom].all_objects:
            if o.type != "MESH" or o.hide_render:
                continue
            base = len(sommets)
            sommets += [o.matrix_world @ v.co for v in o.data.vertices]
            faces_v += [[base + i for i in p.vertices] for p in o.data.polygons]
    bat = BVHTree.FromPolygons(sommets, faces_v)
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("NEUF mur clair", (0.62, 0.6, 0.55), 0.85, 0.05), couleur("NEUF vitre", (0.03, 0.05, 0.08), 0.15),
         couleur("NEUF toit plat", (0.20, 0.20, 0.21), 0.95, 0.1), couleur("PASSERELLE rouge", (0.32, 0.06, 0.04), 0.5, 0.2)]
    V, F, I = [], [], []

    def face(pts, m):
        n = len(V)
        V.extend(pts)
        F.append(list(range(n, n + len(pts))))
        I.append(m)

    ajoutes = []
    for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
        t = e.get("tags", {})
        if t.get("building") != "construction" or "geometry" not in e:
            continue
        r = [local(g) for g in e["geometry"]][:-1]
        if len(r) < 3:
            continue
        aire = sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2
        if abs(aire) < 80:
            continue
        if aire < 0:
            r.reverse()
        xs, ys = [p.x for p in r], [p.y for p in r]
        essais = [Vector((min(xs) + (max(xs) - min(xs)) * (i + 0.5) / 6, min(ys) + (max(ys) - min(ys)) * (j + 0.5) / 6))
                  for i in range(6) for j in range(6)]
        couverts = sum(bat.ray_cast(Vector((p.x, p.y, 3000)), Vector((0, 0, -1)))[0] is not None for p in essais)
        z = [s for s in (sol(p.x, p.y) for p in r) if s is not None]
        if couverts / len(essais) > 0.3 or not z:
            continue
        hopital = "Hôpital" in t.get("name", "")
        try:
            niv = max(1, min(14, int(float(t["building:levels"]))))
        except (KeyError, ValueError):
            niv = 5 if hopital else 2
        z0, haut = min(z) - 0.3, max(z) + niv * (3.6 if hopital else 3.1) + 0.5
        for a, b in zip(r, r[1:] + r[:1]):
            L = (b - a).length
            if L < 0.1:
                continue
            u = (b - a) / L
            n = Vector((u.y, -u.x))

            def pt(s, zz, d=0.0, a=a, u=u, n=n):
                return (a.x + u.x * s + n.x * d, a.y + u.y * s + n.y * d, zz)

            face([pt(0, z0), pt(L, z0), pt(L, haut), pt(0, haut)], 0)
            nf = int((L - 0.8) // 2.8)
            for k in range(niv):
                zb = max(z) + k * (3.6 if hopital else 3.1)
                for i in range(nf):
                    s = (L - nf * 2.8) / 2 + i * 2.8 + 0.6
                    face([pt(s, zb + 0.9, 0.05), pt(s + 1.6, zb + 0.9, 0.05), pt(s + 1.6, zb + 2.5, 0.05), pt(s, zb + 2.5, 0.05)], 1)
        for tri in tessellate_polygon([[Vector((p.x, p.y, 0)) for p in r]]):
            a, b, d = (r[i] for i in tri)
            ordre = (a, b, d) if (b - a).cross(d - a) > 0 else (d, b, a)
            face([(p.x, p.y, haut) for p in ordre], 2)
        ajoutes.append((round(sum(xs) / len(r)), round(sum(ys) / len(r)), niv, t.get("name", "")))
    maillage(col, "CHANTIERS_volumes", V, F, M, I)
    print("RAPPORT complément : bâtiments ajoutés", len(ajoutes), ajoutes[:40], flush=True)

    V.clear(), F.clear(), I.clear()

    def pave(a, b, largeur, z0a, z1a, z0b, z1b, m):
        u = (b - a).normalized()
        n = Vector((-u.y, u.x)) * (largeur / 2)
        bas = [(a.x - n.x, a.y - n.y, z0a), (b.x - n.x, b.y - n.y, z0b), (b.x + n.x, b.y + n.y, z0b), (a.x + n.x, a.y + n.y, z0a)]
        top = [(a.x - n.x, a.y - n.y, z1a), (b.x - n.x, b.y - n.y, z1b), (b.x + n.x, b.y + n.y, z1b), (a.x + n.x, a.y + n.y, z1a)]
        face(bas[::-1], m)
        face(top, m)
        for i in range(4):
            j = (i + 1) % 4
            face([bas[i], bas[j], top[j], top[i]], m)

    a, b = Vector((1632, 530)), Vector((1768, 468))  # relevées sur la vue aérienne
    za, zb = sol(a.x, a.y), sol(b.x, b.y)
    zt = max(za, zb) + 6.5  # gabarit autoroutier estimé
    pave(a, b, 4.5, zt - 0.7, zt, zt - 0.7, zt, 3)
    u = (b - a).normalized()
    n = Vector((-u.y, u.x))
    for cote in (-2.15, 2.15):
        pave(a + n * cote, b + n * cote, 0.18, zt, zt + 1.2, zt, zt + 1.2, 3)
    for f, z in ((0.03, za), (0.5, (za + zb) / 2), (0.97, zb)):
        c = a.lerp(b, f)
        pave(c - u * 0.6, c + u * 0.6, 2.0, z - 0.3, zt - 0.7, z - 0.3, zt - 0.7, 2)
    maillage(col, "PASSERELLE_hopital", V, F, M, I)
    print("RAPPORT complément : passerelle posée, tablier à", round(zt - max(za, zb), 1), "m", flush=True)
    return len(col.objects)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
