"""Essai Grand-Pont (30.12) : fontaine du Lion détaillée et dalles grises unies. N'enregistre rien.

Modèle fait par nous d'après la photo 01_REFERENCES/reperage_libre_2026-12-28/grand_pont/Löwenbrunnen_….jpg.
Cotes du 31.12 (07_SUIVI/veille/FONTAINES_2026-12-31.md § 1.4) : lues sur SWISSIMAGE et une photo libre, ±10 % ;
orientation des motifs et dessin des étoiles SUPPOSÉS. Appel : appliquer()
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import commun
import materiau_pave_grand_pont as pave

CENTRE = Vector((-25.0, 250.0))  # position déjà utilisée par apports_veille.py


def _objet(col, nom, bm, mat):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    return o


def _tour(bm, base, profil, n=8, tourne=math.pi / 8):
    """Solide de révolution à n côtés ; profil = [(rayon, hauteur), …]."""
    anneaux = [[bm.verts.new(base + Vector((r * math.cos(tourne + 2 * math.pi * k / n),
                                            r * math.sin(tourne + 2 * math.pi * k / n), h))) for k in range(n)]
               for r, h in profil]
    for a, b in zip(anneaux, anneaux[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))


def _boite(bm, centre, u, v, lu, lv, h):
    z = Vector((0, 0, 1))
    p = [bm.verts.new(centre + u * (lu / 2 * i) + v * (lv / 2 * j) + z * (h / 2 * k))
         for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        bm.faces.new([p[i] for i in f])


def _capsule(bm, a, b, ra, rb, n=10):
    """Membre arrondi entre deux points (deux boules et un tronc de cône)."""
    for c, r in ((a, ra), (b, rb)):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(c))
    d = b - a
    m = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=ra, radius2=rb, depth=d.length, matrix=m)


HAUT = Vector((0, 0, 1))
ECHELLE_LION = 0.79  # lion d'environ 1,1 m


def _barre(bm, pts, r, n=8):
    for a, b in zip(pts, pts[1:]):
        _capsule(bm, a, b, r, r, n)


def _lion(col, pied, peau, fer, rouge, blanc):
    """Lion debout sur ses pattes arrière, tourné vers -y (le sud), avec hampe et fanion à deux pointes."""
    bm = bmesh.new()

    def p(x, y, z):
        return pied + Vector((x, y, z)) * ECHELLE_LION

    def m(a, b, ra, rb, n=10):
        _capsule(bm, p(*a), p(*b), ra * ECHELLE_LION, rb * ECHELLE_LION, n)

    for x in (-0.13, 0.13):
        m((x, 0.06, 0.05), (x, 0.16, 0.34), 0.05, 0.065)
        m((x, 0.16, 0.34), (x * 0.8, 0.08, 0.60), 0.065, 0.11)
        m((x, 0.06, 0.05), (x, -0.08, 0.04), 0.055, 0.05)
    m((0, 0.08, 0.60), (0, -0.04, 0.98), 0.13, 0.17)
    m((0, -0.06, 1.02), (0, -0.10, 1.20), 0.16, 0.13)
    for k in range(14):  # mèches de la crinière
        a = 2 * math.pi * k / 14
        d = (math.cos(a), math.sin(a))
        m((d[0] * 0.10, -0.05 + d[1] * 0.10, 1.20), (d[0] * 0.17, -0.02 + d[1] * 0.15, 0.96), 0.055, 0.015, 6)
    m((0, -0.14, 1.26), (0, -0.27, 1.23), 0.11, 0.065)
    m((0, -0.25, 1.17), (0, -0.36, 1.12), 0.028, 0.012, 6)  # langue
    for x in (-0.085, 0.085):
        m((x, -0.10, 1.35), (x, -0.11, 1.39), 0.033, 0.018, 8)
    m((-0.13, -0.08, 0.98), (-0.20, -0.30, 0.86), 0.065, 0.045)
    m((0.13, -0.08, 1.02), (0.27, -0.24, 1.10), 0.065, 0.045)
    queue = [(0, 0.20, 0.55), (0, 0.36, 0.62), (0, 0.33, 0.86), (0, 0.21, 1.02), (0, 0.24, 1.20), (0, 0.30, 1.34)]
    for a, b in zip(queue, queue[1:]):
        m(a, b, 0.03, 0.03, 8)
    m(queue[-1], (0, 0.33, 1.44), 0.06, 0.015, 8)
    o = _objet(col, "fontaine_lion", bm, peau)
    r = o.modifiers.new("fondre", "REMESH")  # une seule forme, comme une fonte
    r.mode, r.voxel_size = "VOXEL", 0.014

    x, y = 0.29 * ECHELLE_LION, -0.25 * ECHELLE_LION
    q = lambda z, dx=0.0, dy=0.0: pied + Vector((x + dx, y + dy, z))
    bandes = [bmesh.new(), bmesh.new()]  # hampe torsadée rouge et blanche
    pas = 40
    for brin in (0, 1):
        pts = []
        for i in range(pas + 1):
            a = i / pas * 2 * math.pi * 6 + math.pi * brin
            pts.append(q(0.03 + 1.87 * i / pas, 0.010 * math.cos(a), 0.010 * math.sin(a)))
        _barre(bandes[brin], pts, 0.015, 6)
    _objet(col, "fontaine_hampe_rouge", bandes[0], rouge)
    _objet(col, "fontaine_hampe_blanc", bandes[1], blanc)

    bm = bmesh.new()  # boule, volutes, pointe de lance
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.05, matrix=Matrix.Translation(q(1.05)))
    for s in (-1, 1):
        _barre(bm, [q(1.90), q(1.95, 0, 0.07 * s), q(1.92, 0, 0.11 * s), q(1.87, 0, 0.08 * s)], 0.008, 6)
    _capsule(bm, q(1.90), q(1.99), 0.015, 0.035, 8)
    _capsule(bm, q(1.99), q(2.10), 0.035, 0.003, 8)
    _objet(col, "fontaine_hampe_fer", bm, fer)

    # fanion à deux pointes, vu d'ouest et d'est : moitié blanche contre la hampe, moitié rouge aux pointes
    def voile(nom, contour, mat):
        bm = bmesh.new()
        for dx in (-0.004, 0.004):
            bm.faces.new([bm.verts.new(q(z, dx, v)) for v, z in contour])
        _objet(col, nom, bm, mat)

    voile("fontaine_fanion_blanc", [(0.02, 1.52), (0.26, 1.55), (0.26, 1.83), (0.02, 1.86)], blanc)
    voile("fontaine_fanion_rouge", [(0.26, 1.55), (0.56, 1.56), (0.40, 1.69), (0.56, 1.82), (0.26, 1.83)], rouge)

    def etoile(nom, v0, z0, mat):
        bm = bmesh.new()
        for dx in (-0.008, 0.008):
            pts = []
            for i in range(10):
                a = math.pi / 2 + math.pi * i / 5
                r = 0.06 if i % 2 == 0 else 0.025
                pts.append(bm.verts.new(q(z0 + r * math.sin(a), dx, v0 + r * math.cos(a))))
            bm.faces.new(pts)
        _objet(col, nom, bm, mat)

    etoile("fontaine_etoile_rouge", 0.14, 1.69, rouge)
    etoile("fontaine_etoile_blanche", 0.33, 1.69, blanc)


def _panneaux(col, base, rayon, pierre, encre):
    """Huit panneaux à double cadre ; motifs relevés sur photos, répartition autour du bassin supposée."""
    d = rayon * math.cos(math.pi / 8) + 0.015
    large = 2 * rayon * math.sin(math.pi / 8) - 0.55  # entre les consoles
    bm = bmesh.new()
    for k in range(8):
        am = 2 * math.pi * k / 8 + math.pi / 4
        n = Vector((math.cos(am), math.sin(am), 0))
        t = Vector((-n.y, n.x, 0))
        o = base + n * d
        for marge, ep in ((0.0, 0.05), (0.08, 0.025)):
            lu, z0, z1 = large - 2 * marge, 0.36 + marge, 0.96 - marge
            for z in (z0, z1):
                _boite(bm, o + HAUT * z, t, n, lu, 0.05, ep)
            for s in (-lu / 2, lu / 2):
                _boite(bm, o + t * s + HAUT * ((z0 + z1) / 2), t, n, ep, 0.05, z1 - z0)
        c = o + HAUT * 0.66
        sens = lambda a: t * math.cos(a) + HAUT * math.sin(a)
        motif = ("inscription", "feuilles", "losange", "feuilles", "fleur", "feuilles", "ecusson", "feuilles")[(k + 4) % 8]
        if motif == "feuilles":
            for i in range(4):
                a = math.pi / 4 + math.pi / 2 * i
                _capsule(bm, c + sens(a) * 0.03, c + sens(a) * 0.14, 0.02, 0.055, 8)
                _capsule(bm, c + sens(a) * 0.14, c + sens(a) * 0.25, 0.055, 0.006, 8)
        elif motif == "fleur":
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.05, matrix=Matrix.Translation(c))
            for i in range(8):
                a = math.pi * i / 4
                _capsule(bm, c + sens(a) * 0.07, c + sens(a) * 0.19, 0.02, 0.04, 8)
        elif motif == "losange":
            pts = [c + t * 0.32, c + HAUT * 0.20, c - t * 0.32, c - HAUT * 0.20]
            _barre(bm, pts + pts[:1], 0.018, 6)
            for i in range(6):
                a = math.pi * i / 3
                _capsule(bm, c, c + sens(a) * 0.11, 0.025, 0.008, 6)
        elif motif == "ecusson":
            pts = [c + t * -0.14 + HAUT * 0.17, c + t * 0.14 + HAUT * 0.17, c + t * 0.14 - HAUT * 0.03,
                   c - HAUT * 0.20, c + t * -0.14 - HAUT * 0.03]
            _barre(bm, pts + pts[:1], 0.022, 8)
            _capsule(bm, c - HAUT * 0.1, c + HAUT * 0.1, 0.03, 0.03, 8)
        else:
            _boite(bm, c - n * 0.005, t, n, large - 0.3, 0.02, 0.34)
            cu = bpy.data.curves.new("fontaine_inscription", "FONT")
            cu.body = "RESTAURAT\nA° MDCCCXXVI\nCONS. EDR."
            cu.align_x, cu.align_y, cu.size, cu.extrude = "CENTER", "CENTER", 0.075, 0.003
            cu.materials.append(encre)
            txt = bpy.data.objects.new("fontaine_inscription", cu)
            txt.location = c + n * 0.02
            txt.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
            col.objects.link(txt)
    _objet(col, "fontaine_panneaux", bm, pierre)


def fontaine_lion(col, base):
    pierre = commun.couleur("Essai marbre fontaine", (0.46, 0.44, 0.40), variation=0.3, echelle=2.5)
    granit = commun.couleur("Essai granit fontaine", (0.22, 0.215, 0.20), variation=0.3, echelle=9)
    vert = commun.couleur("Essai gris vert fontaine", (0.17, 0.23, 0.19), variation=0.25, echelle=3)
    fer = commun.couleur("Essai fer noir fontaine", (0.012, 0.012, 0.012), 0.5, variation=0.05)
    encre = commun.couleur("Essai lettres fontaine", (0.06, 0.05, 0.04), variation=0.05)
    rouge = commun.couleur("Essai rouge fanion", (0.40, 0.012, 0.012), 0.6, variation=0.05)
    blanc = commun.couleur("Essai blanc fanion", (0.72, 0.70, 0.66), 0.6, variation=0.05)
    crapaud = commun.couleur("Essai bronze brun crapaud", (0.07, 0.04, 0.018), 0.45, variation=0.1)
    eau = commun.couleur("Essai eau fontaine", (0.09, 0.22, 0.19), 0.15, variation=0.05)
    R = 2.49  # rayon aux sommets : 4,6 m entre faces, côté 1,9 m
    Rc = R - 0.16  # paroi sous la margelle

    bm = bmesh.new()
    _tour(bm, base, [(R + 0.42, 0), (R + 0.40, 0.14), (Rc - 0.05, 0.15)])
    _objet(col, "fontaine_socle", bm, granit)

    bm = bmesh.new()
    _tour(bm, base, [(Rc + 0.10, 0.14), (Rc + 0.10, 0.22), (Rc, 0.28), (Rc, 1.02), (R, 1.07), (R, 1.16),
                     (R - 0.32, 1.16), (R - 0.36, 0.55), (0.05, 0.54)])
    _objet(col, "fontaine_vasque", bm, pierre)

    bm = bmesh.new()  # 8 consoles d'angle en S : rouleau en haut, pied qui s'élargit
    for k in range(8):
        a = math.pi / 8 + 2 * math.pi * k / 8
        u = Vector((math.cos(a), math.sin(a), 0))
        v = Vector((-u.y, u.x, 0))
        dos = [(0.02, 1.02), (0.11, 0.99), (0.09, 0.86), (0.04, 0.68), (0.10, 0.45), (0.19, 0.30), (0.17, 0.17)]
        for (r0, z0), (r1, z1) in zip(dos, dos[1:]):
            q = [base + u * (Rc + x) + v * (s * 0.11) + HAUT * z for x, z, s in
                 ((-0.03, z0, -1), (r0, z0, -1), (r1, z1, -1), (-0.03, z1, -1),
                  (-0.03, z0, 1), (r0, z0, 1), (r1, z1, 1), (-0.03, z1, 1))]
            vs = [bm.verts.new(c) for c in q]
            for f in ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4), (0, 4, 5, 1), (3, 2, 6, 7)):
                bm.faces.new([vs[i] for i in f])
        for x, z, r in ((0.07, 0.93, 0.085), (0.12, 0.29, 0.12)):
            m = Matrix.Translation(base + u * (Rc + x) + HAUT * z) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
            for rayon, ep in ((r, 0.24), (r * 0.45, 0.28)):
                bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=rayon, radius2=rayon, depth=ep, matrix=m)
    _objet(col, "fontaine_consoles", bm, pierre)
    _panneaux(col, base, Rc, pierre, encre)

    bm = bmesh.new()
    _tour(bm, base, [(R - 0.34, 1.02), (0.05, 1.03)])
    _objet(col, "fontaine_eau", bm, eau)

    bm = bmesh.new()  # fût rond, corniche à 2,7 m
    _tour(bm, base, [(0.44, 0.55), (0.44, 1.14), (0.33, 1.28), (0.27, 1.36), (0.245, 2.52), (0.28, 2.55),
                     (0.36, 2.62), (0.37, 2.70), (0.02, 2.71)], 28, 0)
    _objet(col, "fontaine_colonne", bm, pierre)
    bm = bmesh.new()
    for k in range(24):  # oves sous la corniche
        a = 2 * math.pi * k / 24
        c = base + Vector((0.31 * math.cos(a), 0.31 * math.sin(a), 2.585))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.033, matrix=Matrix.Translation(c))
    _boite(bm, base + HAUT * 2.85, Vector((1, 0, 0)), Vector((0, 1, 0)), 0.44, 0.44, 0.28)
    _objet(col, "fontaine_bloc", bm, pierre)

    bm = bmesh.new()  # vase cannelé puis chapiteau corinthien, sommet à 3,8 m
    _tour(bm, base, [(0.16, 2.99), (0.14, 3.04), (0.25, 3.14), (0.27, 3.22), (0.19, 3.32), (0.14, 3.38)], 28, 0)
    _tour(bm, base, [(0.17, 3.38), (0.18, 3.56), (0.27, 3.72), (0.02, 3.73)], 24, 0)
    for k in range(16):
        a = 2 * math.pi * k / 16
        d = Vector((math.cos(a), math.sin(a), 0))
        _capsule(bm, base + d * 0.255 + HAUT * 3.14, base + d * 0.22 + HAUT * 3.31, 0.028, 0.012, 6)
    for rang, (n, z0, z1, r1) in enumerate(((8, 3.39, 3.54, 0.25), (8, 3.45, 3.66, 0.29))):
        for k in range(n):  # feuilles d'acanthe
            a = 2 * math.pi * (k + 0.5 * rang) / n
            d = Vector((math.cos(a), math.sin(a), 0))
            _capsule(bm, base + d * 0.18 + HAUT * z0, base + d * r1 + HAUT * z1, 0.045, 0.025, 8)
    for k in range(4):  # 4 volutes d'angle
        a = math.pi / 4 + math.pi / 2 * k
        d = Vector((math.cos(a), math.sin(a), 0))
        v = Vector((-d.y, d.x, 0))
        _capsule(bm, base + d * 0.20 + HAUT * 3.55, base + d * 0.36 + HAUT * 3.72, 0.03, 0.03, 8)
        m = Matrix.Translation(base + d * 0.36 + HAUT * 3.69) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.05, radius2=0.05, depth=0.07, matrix=m)
    _boite(bm, base + HAUT * 3.765, Vector((1, 0, 0)), Vector((0, 1, 0)), 0.52, 0.52, 0.07)
    _objet(col, "fontaine_chapiteau", bm, vert)

    bm_fer, bm_eau, bm_pierre = bmesh.new(), bmesh.new(), bmesh.new()
    for s in (-1, 1):  # deux longs goulots opposés, est et ouest
        d = Vector((s, 0, 0))
        face = base + d * 0.25 + HAUT * 2.2
        bmesh.ops.create_icosphere(bm_pierre, subdivisions=3, radius=0.13, matrix=Matrix.Translation(face))
        bout = face + d * 0.90 - HAUT * 0.04
        _capsule(bm_fer, face + d * 0.08, bout, 0.028, 0.024, 8)
        for f in (0.35, 0.7):
            c = face + d * (0.90 * f)
            _capsule(bm_fer, c - d * 0.02, c + d * 0.02, 0.042, 0.042, 8)
        appui = face + d * 0.62 - HAUT * 0.05
        _barre(bm_fer, [face - HAUT * 0.55, face + d * 0.22 - HAUT * 0.50, face + d * 0.42 - HAUT * 0.28, appui], 0.014, 6)
        spire = [face + d * 0.22 - HAUT * 0.28 + (d * math.cos(t) + HAUT * math.sin(t)) * (0.15 - 0.012 * t)
                 for t in (i * 0.45 for i in range(20))]
        _barre(bm_fer, spire, 0.009, 6)
        jet = [bout + d * (0.30 * f) - HAUT * (1.13 * f * f) for f in (0, 0.25, 0.5, 0.75, 1.0)]
        _barre(bm_eau, jet, 0.014, 6)
    nord = base + Vector((0, 0.27, 2.05))  # masque barbu à feuillage, côté nord
    bmesh.ops.create_icosphere(bm_pierre, subdivisions=3, radius=0.12, matrix=Matrix.Translation(nord))
    _capsule(bm_pierre, nord + Vector((0, 0.10, 0.02)), nord + Vector((0, 0.13, -0.04)), 0.028, 0.03, 8)
    for x in (-0.07, -0.035, 0, 0.035, 0.07):
        _capsule(bm_pierre, nord + Vector((x, 0.08, -0.06)), nord + Vector((x * 1.3, 0.05, -0.26)), 0.028, 0.008, 6)
    for x in (-0.14, 0.14):
        _capsule(bm_pierre, nord + Vector((x * 0.6, 0.02, 0.06)), nord + Vector((x, 0.0, 0.17)), 0.05, 0.012, 6)
    _capsule(bm_fer, base + Vector((0, 0.27, 1.62)), base + Vector((0, 0.42, 1.60)), 0.018, 0.018, 8)
    for s in (-1, 1):  # barres de fer au-dessus de l'eau, pour poser les seaux
        _capsule(bm_fer, base + Vector((s * 0.35, -(R - 0.2), 1.17)), base + Vector((s * 0.35, -0.3, 1.17)), 0.018, 0.018, 8)
    _objet(col, "fontaine_masques", bm_pierre, pierre)
    _objet(col, "fontaine_goulots_fer", bm_fer, fer)
    _objet(col, "fontaine_jets", bm_eau, eau)

    bm = bmesh.new()  # crapaud de bronze (environ 25 cm) sur la margelle, côté sud-ouest
    a = math.radians(225)
    c = base + Vector((math.cos(a), math.sin(a), 0)) * (R * math.cos(math.pi / 8) - 0.14) + HAUT * 1.17
    _capsule(bm, c + Vector((0, 0.05, 0.05)), c + Vector((0, -0.05, 0.08)), 0.07, 0.055, 10)
    for s in (-1, 1):
        _capsule(bm, c + Vector((s * 0.035, -0.06, 0.13)), c + Vector((s * 0.035, -0.07, 0.14)), 0.022, 0.018, 8)
        _capsule(bm, c + Vector((s * 0.07, 0.07, 0.03)), c + Vector((s * 0.11, -0.02, 0.01)), 0.035, 0.015, 8)
    _objet(col, "fontaine_crapaud", bm, crapaud)

    _lion(col, base + HAUT * 3.80, vert, fer, rouge, blanc)


def _retirer_ancienne():
    """Retire l'ancienne vasque polygonale (faces à moins de 2,9 m du centre dans 24_APPORTS_VEILLE)."""
    total = 0
    for o in bpy.data.collections["24_APPORTS_VEILLE"].objects:
        if o.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        m = o.matrix_world
        vieux = [f for f in bm.faces if ((m @ f.calc_center_median()).xy - CENTRE).length < 2.9]
        if vieux:
            total += len(vieux)
            bmesh.ops.delete(bm, geom=vieux, context="FACES")
            bm.to_mesh(o.data)
        bm.free()
    print("RAPPORT ancienne fontaine : faces retirées", total, flush=True)
    assert total, "ancienne fontaine introuvable"


def appliquer(dalles=True):
    # niveau du pavage (pas commun.sol_bvh : il copie tout le terrain en mémoire)
    pts = [v.co for v in bpy.data.objects["CHEMINS_paves"].data.vertices]
    z = min(pts, key=lambda v: (v.x - CENTRE.x) ** 2 + (v.y - CENTRE.y) ** 2).z
    _retirer_ancienne()
    col = bpy.data.collections.new("58_ESSAI_GRAND_PONT")
    bpy.context.scene.collection.children.link(col)
    fontaine_lion(col, Vector((CENTRE.x, CENTRE.y, z)))
    if not dalles:
        print("RAPPORT essai appliqué : fontaine du Lion seule", flush=True)
        return col
    # Dalles gravées : vagues à peine visibles (elles ressemblaient à des zébrures).
    pave.COUL_DALLE = ((0.142, 0.130, 0.118), (0.150, 0.138, 0.125))
    noms = [m.name for m in bpy.data.materials if m.name.startswith(pave.NOM)]
    for nom in noms:
        pave.pave_grand_pont(nom)
    print("RAPPORT essai appliqué : fontaine du Lion, dalles", noms, flush=True)
    return col
