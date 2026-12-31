"""Murs dont l'épaisseur (modificateur EPAISSEUR_Solid, 0,40 m) part vers la rue et recouvre fenêtres et devantures.
Constat du 31.12 au 42, Grand-Pont : mur dessiné à x = -19,9, rendu à -20,3. Une première version comparait les boîtes englobantes :
elle ne voyait pas ce mur, car il n'est pas au bord de la boîte. Ici, chaque mur est mesuré par un rayon venu de l'extérieur.
Retourner les faces fautives n'a réparé qu'une partie des bâtiments (essai du 31.12, 18 h). Correction retenue : épaisseur ramenée à 1 cm
sur les seuls bâtiments touchés ; le maillage n'est pas modifié, la valeur d'origine (0,40 m) peut être remise.
Usage : creneau.sh epaisseur_sens.py            (mesure et essai, rien n'est enregistré)
        creneau.sh epaisseur_sens.py enregistrer"""
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
SEUIL, LOIN = 0.15, 60.0  # m
TEMOIN = "7C53E56F"  # bâtiment du n° 42
MINCE = 0.01  # m : même du mauvais côté, l'épaisseur reste derrière vitres (5 cm), vitrines (4 cm) et soubassements (1,5 cm)


def _fautifs(o, dg, seuil=SEUIL):
    """Faces de mur vues de l'extérieur dont la surface rendue est plus de SEUIL devant la surface dessinée. -> ({index}, murs mesurés)"""
    me = o.data
    pts = [v.co.copy() for v in me.vertices]
    brut = BVHTree.FromPolygons(pts, [tuple(p.vertices) for p in me.polygons])
    oe = o.evaluated_get(dg)
    em = oe.to_mesh()
    rendu = BVHTree.FromPolygons([v.co.copy() for v in em.vertices], [tuple(p.vertices) for p in em.polygons])
    oe.to_mesh_clear()
    faux, mesures = set(), 0
    for p in me.polygons:
        if abs(p.normal.z) > 0.3 or p.area < 2.0:
            continue
        n = Vector((p.normal.x, p.normal.y, 0)).normalized()
        c = p.center
        lieux = [c] + [c.lerp(pts[v], k) for v in p.vertices for k in (0.45, 0.85)]
        # le dehors est le côté le plus dégagé, jugé sur toute la face : un seul rayon se trompe quand le bâtiment est ouvert derrière (n° 42)
        libre, avance = {1: 0, -1: 0}, {1: [], -1: []}
        for q in lieux:
            for s in (1, -1):
                dep = q + n * (s * LOIN)
                d = brut.ray_cast(dep, -n * s, LOIN + 0.5)[3]
                if d is None or abs(d - LOIN) > 0.02:
                    continue
                libre[s] += 1
                e = rendu.ray_cast(dep, -n * s, LOIN + 0.5)[3]
                if e is not None and e > LOIN - 1.0:
                    avance[s].append(d - e)
        if libre[1] == libre[-1]:
            continue  # mur isolé ou caché des deux côtés : on ne tranche pas
        a = sorted(avance[1 if libre[1] > libre[-1] else -1])
        mesures += 1
        if a and a[len(a) // 2] > seuil:
            faux.add(p.index)
    return faux, mesures


def _mur_temoin(o, faux):
    """Vrai si un mur du n° 42 (matière propre à cette maison) est dans la liste des fautifs."""
    noms = [m.name if m else "" for m in o.data.materials]
    return any(noms[o.data.polygons[i].material_index] == "Mur Grand-Pont 232620926" for i in faux)


def _remesurer(objets):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    return {o: f for o in objets if (f := _fautifs(o, dg, 0.045)[0])}  # vitres et volets sont à 5 cm devant le mur dessiné


def _controler_gare(objets):
    """L'habillage 51_GARE_CFF a été calé sur le mur rendu : si son bâtiment est aminci, il flotterait."""
    P = [o.matrix_world @ Vector(c) for o in bpy.data.collections["51_GARE_CFF"].all_objects if o.type == "MESH" for c in o.bound_box]
    if not P:
        return
    x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P)
    noms = []
    for o in objets:
        Q = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if min(q.x for q in Q) < x1 and max(q.x for q in Q) > x0 and min(q.y for q in Q) < y1 and max(q.y for q in Q) > y0:
            noms.append(o.name)
    print("RAPPORT bâtiments amincis dans l'emprise de la gare", noms, flush=True)


def corriger():
    tous = [o for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects
            if o.type == "MESH" and o.data.polygons and "EPAISSEUR_Solid" in o.modifiers]
    dg = bpy.context.evaluated_depsgraph_get()
    avant, murs = {}, 0
    for o in tous:
        f, m = _fautifs(o, dg)
        murs += m
        if f:
            avant[o] = f
    temoin = any(TEMOIN in o.name and _mur_temoin(o, f) for o, f in avant.items())
    print("RAPPORT bâtiments mesurés", len(tous), "| murs extérieurs", murs, "| murs qui débordent", sum(map(len, avant.values())),
          "dans", len(avant), "bâtiments | n° 42 repéré", temoin, flush=True)
    for o in avant:
        s = o.modifiers["EPAISSEUR_Solid"]
        if "epaisseur_origine" not in o:  # pour pouvoir revenir en arrière
            o["epaisseur_origine"] = f"{s.thickness:.3f};{s.solidify_mode};{s.use_even_offset}"
        s.thickness = MINCE
    reste = _remesurer(avant)
    print("RAPPORT après amincissement : murs encore fautifs", sum(map(len, reste.values())), "dans", len(reste), "bâtiments", flush=True)
    print("RAPPORT réglages de ces bâtiments", Counter(o["epaisseur_origine"] for o in reste).most_common(), flush=True)
    # le décalage régulier multiplie l'épaisseur aux angles : sans lui, elle est bornée à MINCE
    for o in reste:
        s = o.modifiers["EPAISSEUR_Solid"]
        s.solidify_mode, s.use_even_offset = "EXTRUDE", False
    reste = _remesurer(reste)
    print("RAPPORT après réglage des angles : murs encore fautifs", sum(map(len, reste.values())), "dans", len(reste), "bâtiments", flush=True)
    for o in reste:  # dernier recours : épaisseur coupée, modificateur gardé
        s = o.modifiers["EPAISSEUR_Solid"]
        s.show_viewport = s.show_render = False
    if reste:
        reste = _remesurer(reste)
    apres = any(TEMOIN in o.name and _mur_temoin(o, f) for o, f in reste.items())
    print("RAPPORT murs encore fautifs à la fin", sum(map(len, reste.values())), [o.name for o in reste][:20], flush=True)
    print("RAPPORT TEMOIN42=" + ("CORRIGE" if temoin and not apres else "ECHEC"), flush=True)
    _controler_gare(avant)
    return temoin and not apres and not reste


if __name__ == "__main__":
    bon = corriger()
    if "enregistrer" in sys.argv:
        if not bon:
            raise RuntimeError("correction incomplète : rien enregistré")
        from commun import enregistrer
        enregistrer()
        print("RAPPORT enregistré", flush=True)
    else:
        print("RAPPORT terminé, rien enregistré", flush=True)
