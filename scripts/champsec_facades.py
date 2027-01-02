"""123_FACADES_CHAMPSEC : habillages posés devant les murs officiels, d'après deux photos libres.
Parking couvert de l'hôpital (photo images_libres_2026-12-31, Grand-Champsec 002) : lames de bois verticales entre dalles blanches.
Hôtel ibis (photo Ibis_Sion, Wikimedia Commons) : crépi brun clair, fenêtres à cadres jaunes, baies orange au rez, enseigne rouge.
Cotes et répartition ESTIMÉES ; façade portant l'enseigne SUPPOSÉE. © swisstopo · © contributeurs OpenStreetMap.
Usage : -- enregistrer ; ou « champsec2 » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent


def poser():
    from commun import couleur, sol_bvh
    from quartier_balcons import local

    sol = sol_bvh()
    assert not bpy.data.collections.get("123_FACADES_CHAMPSEC")
    col = bpy.data.collections.new("123_FACADES_CHAMPSEC")
    bpy.context.scene.collection.children.link(col)
    S, F = [], []
    for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].all_objects:
        if o.type == "MESH" and not o.hide_render:
            b = len(S)
            S.extend(o.matrix_world @ v.co for v in o.data.vertices)
            F.extend([b + i for i in p.vertices] for p in o.data.polygons)
    murs = BVHTree.FromPolygons(S, F)
    emprises = {e["id"]: [local(g) for g in e["geometry"]] for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]
                if e["id"] in (236899353, 236899348)}
    mats = [couleur("FC bois", (0.23, 0.075, 0.025), 0.75), couleur("FC dalle", (0.7, 0.69, 0.65), 0.8), couleur("FC ombre", (0.02, 0.018, 0.015), 0.9),
            couleur("FC crepi ibis", (0.34, 0.23, 0.13), 0.9), couleur("FC jaune", (0.75, 0.5, 0.02), 0.55), couleur("FC vitre", (0.03, 0.06, 0.09), 0.2, 0.1),
            couleur("FC orange", (0.55, 0.16, 0.02), 0.6), couleur("FC rouge", (0.65, 0.01, 0.03), 0.5)]
    BOIS, DALLE, OMBRE, CREPI, JAUNE, VITRE, ORANGE, ROUGE = range(8)
    V, P, I = [], [], []
    up = Vector((0, 0, 1))

    def boite(o, u, n, x0, x1, d0, d1, z0, z1, m):
        """x le long du mur, d vers l'extérieur, z altitude"""
        k = len(V)
        V.extend(Vector((o.x, o.y, 0)) + Vector((u.x, u.y, 0)) * x + Vector((n.x, n.y, 0)) * d + up * z
                 for z in (z0, z1) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1)))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            P.append([k + i for i in f])
            I.append(m)

    def pans(ident):
        """tronçons de mur réels le long de l'emprise : (origine, direction, normale sortante, longueur, sol, haut)"""
        r = emprises[ident][:-1]
        if sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) < 0:
            r.reverse()
        for a, b in zip(r, r[1:] + r[:1]):
            L = (b - a).length
            if L < 2.0:
                continue
            u = (b - a) / L
            n = Vector((u.y, -u.x))
            nb = max(1, int(L / 5.0 + 0.5))
            for k in range(nb):
                o = a + u * (L * k / nb)
                m = o + u * (L / nb / 2)
                base = sol(m.x + n.x * 1.5, m.y + n.y * 1.5)
                if base is None:
                    continue
                h = murs.ray_cast(Vector((m.x + n.x * 4, m.y + n.y * 4, base + 3.0)), Vector((-n.x, -n.y, 0)), 7.0)
                if h[0] is None:
                    continue
                ecart = (Vector((h[0].x, h[0].y)) - m).dot(n)
                toit = murs.ray_cast(Vector((m.x + n.x * (ecart - 0.6), m.y + n.y * (ecart - 0.6), base + 80)), -up, 90)[0]
                if toit is None or toit.z - base < 4:
                    continue
                yield o + n * ecart, u, n, L / nb, base, toit.z

    nbp = nbi = 0
    for o, u, n, L, base, haut in pans(236899353):
        boite(o, u, n, 0, L, 0.02, 0.14, base, haut - 0.05, OMBRE)
        etages = max(1, round((haut - base) / 2.9))
        he = (haut - base) / etages
        for e in range(etages):
            z = base + e * he
            boite(o, u, n, 0, L, 0.14, 0.55, z + he - 0.22, z + he, DALLE)
            x = 0.1
            while x < L - 0.06:
                boite(o, u, n, x, x + 0.13, 0.28, 0.4, z + 0.05, z + he - 0.24, BOIS)
                x += 0.34
        nbp += 1
    grands = []
    for o, u, n, L, base, haut in pans(236899348):
        boite(o, u, n, 0, L, 0.02, 0.1, base, haut - 0.05, CREPI)
        boite(o, u, n, 0, L, 0.02, 0.16, haut - 0.1, haut + 0.05, OMBRE)
        z = base + 3.4
        while z + 2.0 < haut:
            if L > 2.4:
                x = L / 2
                boite(o, u, n, x - 0.75, x + 0.75, 0.1, 0.16, z, z + 1.6, JAUNE)
                boite(o, u, n, x - 0.66, x + 0.66, 0.16, 0.18, z + 0.09, z + 1.51, VITRE)
                boite(o, u, n, x - 0.66, x + 0.66, 0.16, 0.2, z + 0.55, z + 0.62, JAUNE)
            z += 2.75
        if L > 3.0:
            boite(o, u, n, 0.35, L - 0.35, 0.1, 0.16, base + 0.5, base + 2.6, ORANGE)
            boite(o, u, n, 0.5, L - 0.5, 0.16, 0.18, base + 0.65, base + 2.45, VITRE)
            for k in range(1, 4):
                x = 0.35 + (L - 0.7) * k / 4
                boite(o, u, n, x - 0.04, x + 0.04, 0.18, 0.2, base + 0.65, base + 2.45, ORANGE)
        grands.append((L, o, u, n, haut))
        nbi += 1
    me = bpy.data.meshes.new("facades_champsec")
    me.from_pydata(V, [], P)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", I)
    me.update()
    col.objects.link(bpy.data.objects.new(me.name, me))
    if grands:  # enseigne : sur le pan le plus tourné vers le nord-ouest (avenue), supposé
        L, o, u, n, haut = max(grands, key=lambda g: g[3].dot(Vector((-0.7, 0.7))) + g[0] / 100)
        cu = bpy.data.curves.new("ibis", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = "ibis HOTEL", 1.5, "CENTER", "CENTER", 0.05
        cu.materials.append(mats[ROUGE])
        t = bpy.data.objects.new("enseigne ibis", cu)
        m = o + u * (L / 2) + n * 0.6
        t.location = (m.x, m.y, haut - 2.3)
        t.rotation_euler = (math.pi / 2, 0, math.atan2(n.x, -n.y))
        col.objects.link(t)
    print("RAPPORT parking pans", nbp, "ibis pans", nbi, flush=True)
    return nbp + nbi


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
