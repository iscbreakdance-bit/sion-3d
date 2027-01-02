"""117_TERRASSES : tables, chaises et parasols devant les établissements notés outdoor_seating dans OpenStreetMap.
118_CROIX_PHARMACIES : croix verte en drapeau devant chaque pharmacie. Nombre, forme et couleur ESTIMÉS. © contributeurs OpenStreetMap.
Se place d'après les enseignes de 115. Usage : -- enregistrer ; ou « terrasses » dans le contrôle."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
GEO = ICI.parent / "03_GEODATA"


def poser():
    from commun import couleur, sol_bvh
    from quartier_balcons import local

    sol = sol_bvh()
    assert not bpy.data.collections.get("117_TERRASSES") and not bpy.data.collections.get("118_CROIX_PHARMACIES")
    cols = []
    for n in ("117_TERRASSES", "118_CROIX_PHARMACIES"):
        cols.append(bpy.data.collections.new(n))
        bpy.context.scene.collection.children.link(cols[-1])
    S, F = [], []
    for n in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"):
        for o in bpy.data.collections[n].all_objects:
            if o.type == "MESH" and not o.hide_render:
                b = len(S)
                S.extend(o.matrix_world @ v.co for v in o.data.vertices)
                F.extend([b + i for i in p.vertices] for p in o.data.polygons)
    murs = BVHTree.FromPolygons(S, F)
    chaussee = {}
    for e in json.loads((GEO / "Routes_fusion/osm_highway.json").read_text())["elements"]:
        if e.get("tags", {}).get("highway") in ("primary", "secondary", "tertiary", "residential", "unclassified"):
            r = [local(x) for x in (e.get("geometry") or [])]
            for a, b in zip(r, r[1:]):
                for i in range(int((b - a).length) + 1):
                    q = a.lerp(b, min(1.0, i / max((b - a).length, 0.01)))
                    chaussee.setdefault((int(q.x // 10), int(q.y // 10)), []).append(q)

    def sur_route(p):
        return any((q - p).length < 2.8 for i in (-1, 0, 1) for j in (-1, 0, 1) for q in chaussee.get((int(p.x // 10) + i, int(p.y // 10) + j), ()))

    metal = couleur("TE metal", (0.1, 0.11, 0.12), 0.45, 0.5)
    plateau = couleur("TE plateau", (0.35, 0.28, 0.2), 0.6)
    toiles = [couleur("TE toile creme", (0.65, 0.58, 0.44), 0.85), couleur("TE toile rouge", (0.35, 0.05, 0.04), 0.85),
              couleur("TE toile verte", (0.04, 0.16, 0.09), 0.85)]
    vert = couleur("TE croix", (0.02, 0.6, 0.15), 0.4)

    def boite(V, P, I, x0, x1, y0, y1, z0, z1, m):
        k = len(V)
        V.extend((x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            P.append([k + i for i in f])
            I.append(m)

    def maille(nom, V, P, I, mats):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(V, [], P)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", I)
        me.update()
        return me

    def table(toile):
        V, P, I = [], [], []
        boite(V, P, I, -0.03, 0.03, -0.03, 0.03, 0.0, 2.25, 0)
        boite(V, P, I, -0.35, 0.35, -0.35, 0.35, 0.72, 0.76, 1)
        for x in (-0.65, 0.65):  # deux chaises face à face
            s = 1 if x > 0 else -1
            boite(V, P, I, x - 0.22, x + 0.22, -0.22, 0.22, 0.43, 0.47, 0)
            boite(V, P, I, x + s * 0.2 - 0.02, x + s * 0.2 + 0.02, -0.22, 0.22, 0.47, 0.88, 0)
            for a in (-0.19, 0.19):
                for b in (-0.19, 0.19):
                    boite(V, P, I, x + a - 0.015, x + a + 0.015, b - 0.015, b + 0.015, 0.0, 0.43, 0)
        # parasol : pyramide à quatre pans
        k = len(V)
        V.extend([(-0.95, -0.95, 2.15), (0.95, -0.95, 2.15), (0.95, 0.95, 2.15), (-0.95, 0.95, 2.15), (0, 0, 2.55)])
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            P.append([k + a, k + b, k + 4])
            I.append(2)
        return maille("terrasse", V, P, I, (metal, plateau, toiles[toile]))

    modeles = [table(i) for i in range(3)]
    V, P, I = [], [], []
    for x0, x1, z0, z1 in ((-0.12, 0.12, -0.36, 0.36), (-0.36, 0.36, -0.12, 0.12)):
        boite(V, P, I, -0.04, 0.04, -0.55 + x0, -0.55 + x1, z0, z1, 0)
    boite(V, P, I, -0.015, 0.015, -0.2, 0.0, -0.02, 0.02, 1)
    croix = maille("croix_pharmacie", V, P, I, (vert, metal))

    def poser_obj(col, me, pos, rz):
        o = bpy.data.objects.new(me.name, me)
        o.location, o.rotation_euler.z = pos, rz
        col.objects.link(o)

    enseignes = {}
    for o in bpy.data.collections["115_ENSEIGNES_COMMUNE"].objects:
        enseignes.setdefault(o.name[4:].split(".0")[0], []).append(o)
    nt = nt_sans = ncx = 0
    for e in json.loads((GEO / "OSM_poi_2027-01-02/poi.json").read_text())["elements"]:
        t = e.get("tags", {})
        g = e if "lat" in e else e.get("center")
        terrasse = t.get("outdoor_seating") in ("yes", "terrace", "sidewalk", "pedestrian_zone")
        pharma = t.get("amenity") == "pharmacy"
        if not g or not (terrasse or pharma):
            continue
        p = local(g)
        cand = [o for o in enseignes.get(t.get("name", "")[:28], []) if (o.location.xy - p).length < 40]
        if not cand:
            nt_sans += 1
            continue
        o = min(cand, key=lambda o: (o.location.xy - p).length)
        rz = o.rotation_euler.z
        n = Vector((math.sin(rz), -math.cos(rz)))
        u = Vector((-n.y, n.x))
        if pharma:
            q = o.location.xy + u * 1.55
            poser_obj(cols[1], croix, (q.x, q.y, o.location.z + 3.2), rz)
            ncx += 1
        if terrasse:
            toile = sum(map(ord, t.get("name", ""))) % 3
            for dist, dec in ((1.6, -1.1), (1.6, 1.1), (3.6, 0.0)):
                q = o.location.xy + n * dist + u * dec
                z = sol(q.x, q.y)
                if z is None or abs(z - o.location.z) > 1.2 or sur_route(q):
                    continue
                # ni dans un mur ni derrière : la ligne depuis la devanture doit être libre
                d = Vector((q.x - o.location.x - n.x * 0.5, q.y - o.location.y - n.y * 0.5, 0))
                if murs.ray_cast(Vector((o.location.x + n.x * 0.5, o.location.y + n.y * 0.5, z + 1.2)), d.normalized(), d.length + 0.9)[0] is not None:
                    continue
                poser_obj(cols[0], modeles[toile], (q.x, q.y, z), math.atan2(u.y, u.x))
                nt += 1
    print("RAPPORT tables de terrasse", nt, "croix de pharmacie", ncx, "sans enseigne", nt_sans, flush=True)
    return nt + ncx


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
