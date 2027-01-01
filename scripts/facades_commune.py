"""Passe « en gros » : fenêtres génériques pour tous les volumes officiels hors du secteur central (facades.py s'arrête à ±1 km).
Même règle de pose que facades.py (mur plein seulement), vitres sans volets pour rester léger, une maille par kilomètre.
Rien d'existant n'est modifié : retrait = supprimer la collection 70_FENETRES_COMMUNE. Fenêtres INVENTÉES, pas maison par maison.
Usage : dans SION_3D.blend, -- enregistrer ; ou importé par controle_enregistre.py (« commune »)."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
NOM = "70_FENETRES_COMMUNE"
DEJA = ("Valere", "Tourbillon", "Monument")


def poser():
    from commun import couleur, ilots, maillage

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    vitre = couleur("Fenetre vitre", (0.012, 0.018, 0.028), 0.25, 0.3, 0.2)
    tuiles, nb_bat = {}, 0
    for o in list(bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects):
        if o.type != "MESH" or o.hide_render:
            continue
        me, mw = o.data, o.matrix_world
        rot = mw.to_3x3().normalized()
        mats = me.materials
        groupes = {}
        for p, g in zip(me.polygons, ilots(me)):
            groupes.setdefault(g, []).append(p)
        for faces in groupes.values():
            libres = [p for p in faces if not (mats and p.material_index < len(mats) and mats[p.material_index]
                                               and mats[p.material_index].name.startswith(DEJA))]
            if len(libres) < 6:
                continue
            verts = [[mw @ me.vertices[v].co for v in p.vertices] for p in libres]
            sommets, poly, plans = [], [], {}
            for p, pts in zip(libres, verts):
                poly.append(list(range(len(sommets), len(sommets) + len(pts))))
                sommets.extend(pts)
                normale = rot @ p.normal
                if abs(normale.z) > 0.15:
                    continue
                n = Vector((normale.x, normale.y, 0)).normalized()
                cle = (round(math.degrees(math.atan2(n.y, n.x)) / 5), round(n.dot(pts[0]) / 0.5))
                plans.setdefault(cle, (n, []))[1].extend(pts)
            c = sum(sommets, Vector()) / len(sommets)
            if -1000 < c.x < 1000 and -1000 < c.y < 1000:  # déjà fait par facades.py
                continue
            nb_bat += 1
            bvh = BVHTree.FromPolygons(sommets, poly)
            fv, ff = tuiles.setdefault((int(c.x // 1000), int(c.y // 1000)), ([], []))
            pied = min(v.z for v in sommets)
            for n, pts in plans.values():
                u = Vector((-n.y, n.x, 0))
                us, zs = [q.dot(u) for q in pts], [q.z for q in pts]
                large, z0, z1 = max(us) - min(us), min(zs), max(zs)
                if large < 3 or z1 - z0 < 3:
                    continue
                d = sum(q.dot(n) for q in pts) / len(pts)
                colonnes = max(1, int((large - 0.8) / 2.8))
                z, etage = max(z0, pied + 2.0) + 1.6, 0
                while z + 0.9 < z1 and etage < 9:
                    for i in range(colonnes):
                        centre = n * d + u * (min(us) + large * (i + 0.5) / colonnes)
                        coins = [Vector((centre.x, centre.y, z + dz * 0.75)) + u * du for du in (-0.6, 0.6) for dz in (-0.8, 0.8)]
                        touches = [bvh.ray_cast(q + n * 0.3, -n, 0.6)[0] for q in coins]
                        if any(h is None or abs((h - q).dot(n)) > 0.12 for h, q in zip(touches, coins)):
                            continue
                        base = len(fv)
                        for du, dz in ((-0.55, -0.7), (0.55, -0.7), (0.55, 0.75), (-0.55, 0.75)):
                            q = centre + u * du + n * 0.05
                            fv.append(Vector((q.x, q.y, z + dz)))
                        ff.append((base, base + 1, base + 2, base + 3))
                    z += 2.9
                    etage += 1
    total = 0
    for (i, j), (fv, ff) in tuiles.items():
        if ff:
            maillage(col, f"Fenetres_{i}_{j}", fv, ff, [vitre], [0] * len(ff), ombre=False)
            total += len(ff)
    print("RAPPORT commune : bâtiments traités", nb_bat, "fenêtres", total, "mailles", len(col.objects), flush=True)
    return total


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
