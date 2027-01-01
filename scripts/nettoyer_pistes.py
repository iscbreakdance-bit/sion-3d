"""Retire les arbres plantés sur les pistes, voies de circulation et aires de l'aéroport (les semis de forêt ne connaissaient pas
ces surfaces). Emprises © contributeurs OpenStreetMap. Demi-largeurs : piste et sa bande dégagée 75 m, voie 10 m (estimées) ; aires : leur contour.
Usage : dans SION_3D.blend, -- enregistrer ; ou importé par controle_enregistre.py (« pistes »)."""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ICI = Path(__file__).resolve().parent


def local(g):
    p, q = (g["lat"] * 3600 - 169028.66) / 10000, (g["lon"] * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))


def zones():
    lignes, aires = [], []
    for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/sol.json").read_text())["elements"]:
        sorte = e.get("tags", {}).get("aeroway")
        if sorte not in ("runway", "taxiway", "apron", "stopway") or "geometry" not in e:
            continue
        pts = [local(g) for g in e["geometry"]]
        if sorte == "apron":
            aires.append(pts)
        else:
            demi = 75.0 if sorte in ("runway", "stopway") else 10.0  # bande dégagée autour de la piste
            lignes += [(a, b, demi) for a, b in zip(pts, pts[1:])]
    return lignes, aires


def interdit(p, lignes, aires):
    for a, b, demi in lignes:
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
        if (a + ab * t - p).length < demi:
            return True
    for r in aires:
        d = False
        for a, b in zip(r, r[1:] + r[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
                d = not d
        if d:
            return True
    return False


def poser(surfaces=None, masque=None):
    lignes, aires = ([], []) if masque else surfaces or zones()
    xs = [p.x for a, b, _ in lignes for p in (a, b)] + [p.x for r in aires for p in r] or [0]
    ys = [p.y for a, b, _ in lignes for p in (a, b)] + [p.y for r in aires for p in r] or [0]
    x0, x1, y0, y1 = (-9000, 9000, -9000, 9000) if masque else (min(xs) - 300, max(xs) + 300, min(ys) - 300, max(ys) + 300)
    total, isoles = 0, []
    # superviseur : rien n'est détruit, ce qui est retiré va dans une collection masquée
    gardes = bpy.data.collections.get("ARBRES_RETIRES")
    if not gardes:
        gardes = bpy.data.collections.new("ARBRES_RETIRES")
        bpy.context.scene.collection.children.link(gardes)
    gardes.hide_render = gardes.hide_viewport = True
    # users_collection parcourt toute la scène à chaque appel : on part des collections
    objets = [o for nom in ("19_NATURE_MOBILIER", "29_OSM_COMMUNE", "46_PLANTES") if nom in bpy.data.collections
              for o in bpy.data.collections[nom].objects]
    print("RAPPORT pistes : objets à regarder", len(objets), "segments", len(lignes), "aires", len(aires), flush=True)
    for o in objets:
        if o.type != "MESH":
            continue
        nom = o.name.lower()
        if nom.startswith(("arbre", "plante_buisson")):
            pied = o.matrix_world.translation
            if masque(np.array([[pied.x, pied.y]]))[0] if masque else interdit(pied.xy, lignes, aires):
                isoles.append(o)
            continue
        if not nom.startswith(("osm_foret", "osm_vergers", "osm_arbres")):
            continue
        me, mw = o.data, o.matrix_world
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        xy = (co @ np.array(mw.to_3x3()).T + np.array(mw.translation))[:, :2]
        marques = np.zeros(n, bool)
        proches = np.nonzero((xy[:, 0] > x0) & (xy[:, 0] < x1) & (xy[:, 1] > y0) & (xy[:, 1] < y1))[0]
        if len(proches):
            p = xy[proches]
            dans_zone = np.zeros(len(p), bool)
            for a, b, demi in lignes:
                a, ab = np.array(a), np.array(b) - np.array(a)
                s = np.clip((p - a) @ ab / max(ab @ ab, 1e-9), 0, 1)
                dans_zone |= ((a + np.outer(s, ab) - p) ** 2).sum(1) < demi * demi
            for r in aires:
                dedans = np.zeros(len(p), bool)
                boite = (p[:, 0] >= min(q.x for q in r)) & (p[:, 0] <= max(q.x for q in r)) & (p[:, 1] >= min(q.y for q in r)) & (p[:, 1] <= max(q.y for q in r))
                if not boite.any():
                    continue
                for a, b in zip(r, r[1:] + r[:1]):
                    if a.y != b.y:
                        dedans ^= ((a.y > p[:, 1]) != (b.y > p[:, 1])) & (p[:, 0] < (b.x - a.x) * (p[:, 1] - a.y) / (b.y - a.y) + a.x)
                dans_zone |= dedans
            if masque:
                dans_zone = masque(p)
            marques[proches] = dans_zone
        retires = 0
        if marques.any():
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.verts.ensure_lookup_table()
            vus = set()
            for i in np.nonzero(marques)[0]:
                v = bm.verts[int(i)]
                if v in vus:
                    continue
                retires += 1  # un morceau d'arbre (tronc ou houppier) : tout ce qui se touche
                pile = [v]
                vus.add(v)
                while pile:
                    for e in pile.pop().link_edges:
                        for w in e.verts:
                            if w not in vus:
                                vus.add(w)
                                pile.append(w)
            garde = bm.copy()
            garde.verts.ensure_lookup_table()
            indices = {v.index for v in vus}
            bmesh.ops.delete(garde, geom=[v for v in garde.verts if v.index not in indices], context="VERTS")
            copie = bpy.data.meshes.new("retire_" + o.name)
            garde.to_mesh(copie)
            garde.free()
            for m in me.materials:
                copie.materials.append(m)
            ob = bpy.data.objects.new("retire_" + o.name, copie)
            ob.matrix_world = mw
            ob["origine"] = o.name
            gardes.objects.link(ob)
            bmesh.ops.delete(bm, geom=list(vus), context="VERTS")
            bm.to_mesh(me)
            bm.free()
            me.update()
            total += retires
        print("RAPPORT pistes", o.name, "éléments retirés", retires, flush=True)
    print("RAPPORT pistes : morceaux d'arbres retirés", total, "arbres isolés retirés", len(isoles), flush=True)
    for o in isoles:
        o["origine"] = o.users_collection[0].name
        for c in list(o.users_collection):
            c.objects.unlink(o)
        gardes.objects.link(o)
    return total + len(isoles)


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser(), "aucun arbre trouvé sur les pistes"
    enregistrer()
    print("RESULTAT=OK", flush=True)
