"""Essai des devantures de la rue du Grand-Pont (31.12). N'enregistre rien. Appel : appliquer()

Couleurs, noms et mobilier relevés sur les photos du 26.07.2024 (rouilleralain CC BY-SA 2.0, RdA-CH CC BY 2.0,
01_REFERENCES/photos_libres_quartiers_2026-12-31/flickr). Position : adresse RegBL projetée sur la façade.
Largeurs, hauteurs, nombre de tables : ESTIMÉS. Numéro du café aux stores bleus (14) : déduit (estimé).
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import commun

Z = Vector((0, 0, 1))
NOM = "59_DEVANTURES_GP"
AXE = [(-17.5, 186.9), (-19.9, 200.4), (-22.1, 220.4), (-24.8, 244.5), (-25.2, 248.3), (-28.4, 273.3), (-28.6, 275.6),
       (-33.4, 304.6), (-33.9, 312.5), (-34.5, 324.7), (-34.3, 333.2), (-32.1, 356.6), (-30.9, 377.5), (-29.9, 389.8),
       (-26.3, 422.8), (-23.7, 444.1)]

C = {"rouge": (0.42, 0.008, 0.012), "bleu": (0.006, 0.05, 0.36), "vert": (0.015, 0.17, 0.10), "blanc": (0.72, 0.70, 0.66),
     "creme": (0.62, 0.55, 0.40), "gris": (0.045, 0.048, 0.052), "grege": (0.30, 0.27, 0.22), "rose": (0.72, 0.36, 0.42),
     "jaune": (0.75, 0.48, 0.03), "orange": (0.72, 0.20, 0.01), "bois": (0.36, 0.14, 0.025), "bois_vert": (0.04, 0.13, 0.04),
     "rotin": (0.22, 0.12, 0.045), "metal": (0.13, 0.14, 0.15), "noir": (0.01, 0.01, 0.01), "bambou": (0.07, 0.22, 0.02),
     "pot": (0.022, 0.022, 0.024), "pierre": (0.30, 0.29, 0.26), "bleu_panneau": (0.004, 0.08, 0.40)}

# numéro : (x, y) RegBL, côté (+1 est, -1 ouest)
NUMEROS = {"2": (-2.6, 200.6, 1), "4": (7.4, 216.1, 1), "6": (-5.3, 236.5, 1), "14": (-16.0, 294.9, 1),
           "13": (-48.4, 293.6, -1), "20": (-18.4, 313.0, 1), "22": (-15.0, 324.5, 1), "42": (-15.7, 402.9, 1)}

# store, terrasse : relevés photo par photo (les stores des n° 6 et 14 sont déjà dans 55_REZ_GRAND_PONT)
BOUTIQUES = {
    "2": {"store": ("vert", "blanc"), "larg": 6.0, "texte": "PHARMACIE DE QUAY  HOMÉOPATHIE"},
    "4": {"parasols": ["creme", "blanc"], "chaises": ["bois_vert", "metal"], "tables": 4, "larg": 11.0},
    "6": {"larg": 8.0, "parasols": ["blanc", "blanc", "blanc"],
          "chaises": ["rouge", "bois_vert", "bois", "jaune"], "tables": 9, "ardoise": True},
    "13": {"parasols": ["grege", "grege", "grege"], "larg": 9.0,  # tables déjà posées par une autre étape
           "texte": "Brasserie  Croix Fédérale"},
    "14": {"larg": 12.0, "parasols": ["creme", "creme", "creme"], "chaises": ["bois"], "tables": 5},
    "20": {"store": ("gris",), "larg": 4.5, "texte": "JOHN TAYLOR"},
    "22": {"parasols": ["creme", "rose", "rose", "jaune"], "chaises": ["rouge", "bois_vert", "metal", "orange"],
           "tables": 9, "larg": 14.0, "plantes": True},
    "42": {"store": ("gris",), "larg": 9.0, "texte": "Boulangerie - Pâtisserie - Tea-room   Le Délice du Grand-Pont",
           "chaises": ["rotin"], "tables": 7},
}


def mat(cle):
    return commun.couleur(f"Devanture GP {cle}", C[cle], 0.75, 0.05)


class Sacs:
    def __init__(self):
        self.d = {}

    def bm(self, cle):
        return self.d.setdefault(cle, bmesh.new())

    def face(self, cle, pts):
        bm = self.bm(cle)
        bm.faces.new([bm.verts.new(p) for p in pts])

    def boite(self, cle, c, u, v, lu, lv, h):
        """c = centre du dessous."""
        p = [c + u * (lu / 2 * i) + v * (lv / 2 * j) + Z * k for k in (0, h) for j in (-1, 1) for i in (-1, 1)]
        for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            self.face(cle, [p[i] for i in f])

    def cone(self, cle, bas, r1, r2, h, n=10):
        bmesh.ops.create_cone(self.bm(cle), cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h,
                              matrix=Matrix.Translation(bas + Z * (h / 2)))

    def boule(self, cle, c, r):
        bmesh.ops.create_icosphere(self.bm(cle), subdivisions=1, radius=r, matrix=Matrix.Translation(c))

    def poser(self, col):
        for cle, bm in self.d.items():
            me = bpy.data.meshes.new(f"DEVGP_{cle}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(mat(cle))
            col.objects.link(bpy.data.objects.new(me.name, me))


def texte(col, corps, pos, n, taille, cle):
    cu = bpy.data.curves.new("DEVGP_texte", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size = corps, "CENTER", "CENTER", taille
    cu.materials.append(mat(cle))
    o = bpy.data.objects.new("DEVGP_texte", cu)
    o.location = pos
    o.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
    col.objects.link(o)


def _bvh(objets):
    sommets, faces = [], []
    for o in objets:
        if o.type != "MESH":
            continue
        base, mw = len(sommets), o.matrix_world
        sommets.extend(mw @ v.co for v in o.data.vertices)
        faces.extend([base + i for i in p.vertices] for p in o.data.polygons)
    return BVHTree.FromPolygons(sommets, faces)


def _axe(y):
    for (x0, y0), (x1, y1) in zip(AXE, AXE[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            d = Vector((x1 - x0, y1 - y0, 0)).normalized()
            return Vector((x0 + t * (x1 - x0), y, 0)), d
    raise ValueError(y)


def _retirer_generiques(centres):
    """Retire les stores et enseignes au hasard (collections 22 et 38) devant les maisons relevées."""
    total = 0
    for nom_col in ("22_RUES_VIEILLE_VILLE", "38_DETAILS_RUE"):
        for o in bpy.data.collections[nom_col].objects:
            if o.type != "MESH":
                continue
            faux = {i for i, m in enumerate(o.data.materials) if m and (m.name.startswith(("Rue store", "Store ", "Enseigne ")))}
            if not faux:
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            mw = o.matrix_world
            vieux = [f for f in bm.faces if f.material_index in faux and any(
                ((mw @ f.calc_center_median()).xy - c).length < r for c, r in centres)]
            if vieux:
                total += len(vieux)
                bmesh.ops.delete(bm, geom=vieux, context="FACES")
                bm.to_mesh(o.data)
            bm.free()
    print("RAPPORT stores/enseignes génériques retirés (faces)", total, flush=True)


def _retirer_volets_42():
    """N° 42 : volets et fenêtre générés au hasard qui restent coupés derrière la vitrine et le store (rez, z < 525,5)."""
    o = bpy.data.objects["Facades_fenetres_secteur"]
    mw, bm = o.matrix_world, bmesh.new()
    bm.from_mesh(o.data)
    vieux = [f for f in bm.faces if (c := mw @ f.calc_center_median()).x < -17 and -24 < c.x and 392.9 < c.y < 408.5 and c.z < 525.5]
    print("RAPPORT n° 42, restes de volets et fenêtre au rez retirés (faces)", len(vieux), flush=True)
    bmesh.ops.delete(bm, geom=vieux, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def appliquer():
    _retirer_volets_42()
    bat = _bvh([o for nom in ("03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS")
                for o in bpy.data.collections[nom].objects])
    halle = _bvh(bpy.data.collections["50_GRENETTE"].all_objects)  # colonnes et sol surélevé
    sols = (halle, _bvh([bpy.data.objects["CHEMINS_paves"]]))
    pav = [v.co for v in bpy.data.objects["CHEMINS_paves"].data.vertices]
    pav = [p.copy() for p in pav if -60 < p.x < 15 and 180 < p.y < 450]

    def sol(q):
        return min(pav, key=lambda v: (v.x - q.x) ** 2 + (v.y - q.y) ** 2).z

    def poser_sol(c):
        """Pose le point sur le sol réel (pavé ou dalle de la Grenette)."""
        touches = [t.ray_cast(c + Z * 1.4, -Z, 3.0)[0] for t in sols]
        haut = [t.z for t in touches if t is not None]
        return Vector((c.x, c.y, max(haut) if haut else sol(c)))

    def libre(c, r):
        """Vrai si aucune colonne de la Grenette à moins de r (mesuré au-dessus du sol)."""
        return halle.find_nearest(c, r)[0] is None

    deja = [o.matrix_world.translation.xy.copy() for o in bpy.data.collections["55_REZ_GRAND_PONT"].all_objects
            if o.name.startswith("REZ_table")]
    print("RAPPORT tables déjà posées", len(deja), flush=True)
    ecartes = 0
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    s, rng, centres = Sacs(), random.Random(1844), []
    for num, b in BOUTIQUES.items():
        x, y, cote = NUMEROS[num]
        a, d = _axe(y)
        vers = Vector((d.y, -d.x, 0)) * cote  # perpendiculaire à l'axe, vers la maison
        z = sol(a)
        touche, nor = bat.ray_cast(a + Z * (z + 1.6), vers, 30)[:2]
        if touche is None:
            print("RAPPORT façade introuvable n°", num, flush=True)
            continue
        n = Vector((nor.x, nor.y, 0)).normalized()
        if n.dot(vers) > 0:
            n = -n
        u = Z.cross(n)
        f = Vector((touche.x, touche.y, sol(touche + n)))
        larg = b["larg"]
        centres.append((f.xy.copy(), larg / 2 + 1))
        print("RAPPORT n°", num, "façade", round(f.x, 1), round(f.y, 1), "recul", round((touche - (a + Z * (z + 1.6))).length, 1), flush=True)
        p = lambda du, dn, h=0.0: f + u * du + n * dn + Z * h
        if "store" in b:
            teintes = b["store"]
            nb = int(larg / 0.5) if len(teintes) > 1 else max(1, int(larg / 3.0))
            pas = larg / nb
            ecart = 0.0 if len(teintes) > 1 else 0.12
            for i in range(nb):
                x0, x1 = -larg / 2 + i * pas + ecart, -larg / 2 + (i + 1) * pas - ecart
                t = teintes[i % len(teintes)]
                s.face(t, [p(x0, 0.2, 3.15), p(x1, 0.2, 3.15), p(x1, 1.5, 2.65), p(x0, 1.5, 2.65)])
                s.face(t, [p(x0, 1.5, 2.65), p(x1, 1.5, 2.65), p(x1, 1.5, 2.40), p(x0, 1.5, 2.40)])
        if "texte" in b:
            clair = "store" not in b or b["store"][0] in ("gris", "bleu", "rouge")
            h, dn = (2.52, 1.53) if "store" in b else (3.05, 0.35)
            if len(b.get("store", ())) > 1 or "store" not in b:
                s.boite("blanc" if "store" in b else "noir", p(0, dn - 0.02, h - 0.15), u, n, larg * 0.96, 0.02, 0.3)
                clair = "store" not in b
            taille = min(0.2, larg * 1.6 / len(b["texte"]))
            texte(col, b["texte"], p(0, dn + 0.01, h), n, taille, "blanc" if clair else "vert")
        libres = []  # places de terrasse : deux rangs devant la façade
        nt = b.get("tables", 0)
        par_rang = (nt + 1) // 2
        for i in range(nt):
            rang, k = divmod(i, par_rang)
            libres.append(p(-larg / 2 + (k + 0.5) * larg / par_rang + rng.uniform(-0.15, 0.15), 1.3 + 1.5 * rang))
        for c in libres:
            c = poser_sol(c)
            if not libre(c + Z * 1.2, 1.0) or any((c.xy - t).length < 1.5 for t in deja):  # 1,5 m : estimé
                ecartes += 1
                continue
            s.cone("metal", c, 0.22, 0.04, 0.04)
            s.cone("metal", c, 0.03, 0.03, 0.72, 6)
            plateau = rng.choice(b["chaises"])
            s.boite(plateau, c + Z * 0.72, u, n, 0.68, 0.68, 0.04)
            for cote_t in (-1, 1):
                t = plateau if rng.random() < 0.6 else rng.choice(b["chaises"])
                m = c + u * (cote_t * 0.62)
                s.boite(t, m + Z * 0.42, u, n, 0.40, 0.42, 0.05)
                s.boite(t, m + u * (cote_t * 0.18) + Z * 0.47, u, n, 0.04, 0.40, 0.45)
                for i in (-1, 1):
                    for j in (-1, 1):
                        s.boite("metal", m + u * (0.16 * i) + n * (0.17 * j), u, n, 0.035, 0.035, 0.42)
        for i, t in enumerate(b.get("parasols", ())):
            nbp = len(b["parasols"])
            c = poser_sol(p(-larg / 2 + (i + 0.5) * larg / nbp, 2.2))
            if not libre(c + Z * 2.35, min(1.55, larg / nbp / 2 + 0.2)):
                ecartes += 1
                continue
            s.cone("metal", c, 0.035, 0.035, 2.55, 6)
            s.cone(t, c + Z * 2.3, min(1.55, larg / nbp / 2 + 0.2), 0.05, 0.5, 8)
        if b.get("ardoise"):
            c = poser_sol(p(larg / 2 + 0.5, 1.6))
            s.boite("bois", c, u, n, 0.62, 0.05, 1.05)
            s.boite("noir", c + n * 0.03 + Z * 0.12, u, n, 0.52, 0.02, 0.85)
        if b.get("plantes"):
            for i in range(9):
                c = poser_sol(p(-larg / 2 + i * larg / 8, 0.45 + 2.9 * (i % 2)))
                if not libre(c + Z * 1.0, 0.45):
                    ecartes += 1
                    continue
                s.cone("pot", c, 0.2, 0.27, 0.45)
                for _ in range(30):
                    s.boule("bambou", c + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0.5, 1.25))),
                            rng.uniform(0.13, 0.22))

    # colonne d'affichage (sud de la rue) et bornes « ZONE » : vues sur les photos, position ESTIMÉE
    a, d = _axe(206)
    c = a - Vector((d.y, -d.x, 0)) * 2.6
    c.z = sol(c)
    s.cone("pot", c, 0.62, 0.58, 0.45, 20)
    s.cone("metal", c + Z * 0.45, 0.52, 0.52, 2.35, 20)
    for k, t in enumerate(("creme", "blanc", "bleu", "rose", "blanc", "jaune")):
        ang = k * math.pi / 3
        dk = Vector((math.cos(ang), math.sin(ang), 0))
        s.boite(t, c + dk * 0.515 + Z * 1.0, Z.cross(dk), dk, 0.44, 0.03, 1.2)
    s.cone("pot", c + Z * 2.8, 0.68, 0.68, 0.18, 20)
    s.cone("pot", c + Z * 2.98, 0.55, 0.1, 0.35, 20)
    for y in (232.0, 300.0):
        a, d = _axe(y)
        lat = Vector((d.y, -d.x, 0))
        c = a + lat * 1.9
        c.z = sol(c)
        s.boite("metal", c, lat, d, 0.55, 0.14, 2.1)
        for h, t, r in ((1.45, "bleu_panneau", 0.21), (0.85, "rouge", 0.21)):
            m = Matrix.Translation(c - d * 0.075 + Z * h) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()
            bmesh.ops.create_circle(s.bm(t), cap_ends=True, segments=20, radius=r, matrix=m)
        s.boite("blanc", c - d * 0.078 + Z * 0.82, lat, d, 0.27, 0.004, 0.06)
        texte(col, "ZONE", c - d * 0.08 + Z * 1.85, -d, 0.13, "noir")

    if len(centres) != len(BOUTIQUES):
        raise RuntimeError("façade manquante")
    print("RAPPORT éléments écartés (colonnes, tables existantes)", ecartes, flush=True)
    _retirer_generiques(centres)
    s.poser(col)
    print("RAPPORT devantures posées : objets", len(col.objects), flush=True)
    return col
