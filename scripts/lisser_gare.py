"""Accès sud de la gare : sol au droit du mur sud mis au niveau de la bande (bord net au lieu de dents de scie), plantes retirées de l'accès.
Usage : creneau.sh lisser_gare.py enregistrer   |   essai : creneau.sh controle_enregistre.py <dossier> sud vues=C9_gare_sud
Niveaux : profil swissALTI3D déjà relevé dans GARE_V2_MESURES ; enveloppe haute ESTIMÉE comme dans gare_v2."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gare_v2 as g  # noqa: E402
from commun import enregistrer  # noqa: E402


def enveloppe():
    h = []
    for q in g.SUD["terrain_sud"]:
        while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) >= 0:
            h.pop()
        h.append(q)
    return h


def corriger():
    r, ep, fin = g.SUD["rampe"], g.SUD["murs"]["epaisseur"], g.SUD["palier"]["s0"]
    bord, haut, n = r["n1"] + ep, enveloppe(), 0
    for o in bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects:
        mw, inv = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            s, t = g.local(p.x, p.y)
            if not (r["s_haut"] <= s <= fin and bord + 0.7 < t < bord + 4.5):  # plus près du mur, remonter ferait rentrer le talus dans la fosse
                continue
            poids = min(1.0, (bord + 4.5 - t) / 2.0)
            p.z += (g.interp(s, haut) - 0.08 - p.z) * poids
            v.co = inv @ p
            n += 1
        o.data.update()
    plantes = []
    col = bpy.data.collections.get("19_NATURE_MOBILIER")
    for o in (col.all_objects if col else []):
        c = sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8
        s, t = g.local(c.x, c.y)
        if r["s_haut"] - 1 <= s <= g.SUD["palier"]["s1"] and r["n0"] - 1 <= t <= bord + 2.0 and max(o.dimensions[:2]) < 8:
            o.hide_render = o.hide_viewport = True
            plantes.append(o.name)
    assert n, "aucun sommet de terrain au droit du mur sud"
    print("RAPPORT accès sud : sommets remis à niveau", n, "plantes masquées", len(plantes), plantes[:6], flush=True)


if __name__ == "__main__" and "enregistrer" in sys.argv:
    corriger()
    enregistrer()
    print("RAPPORT enregistré")
    print("RESULTAT=OK", flush=True)
