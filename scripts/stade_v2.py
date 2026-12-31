"""Stade de Tourbillon, version 2 (31.12.2026) : refait la collection 50_STADE_TOURBILLON seule.

Emprises OpenStreetMap, hauteurs de toit swissSURFACE3D (comme stade_gare.py, dont les outils sont repris).
Relevé sur les photos de l'intérieur (Валерий Дед, CC BY 3.0, 2015 ; Björn S., CC BY-SA 2.0, 2014) et l'orthophoto 2023
(© swisstopo) : couleurs et blocs de sièges, lettres SION, bétons, couronnes des mâts, abris, tunnel, lampes de toit, panneaux solaires,
bandes de tonte. ESTIMÉ : rangs, mâts 38 m, rayon du cylindre, écran, tailles des abris. Panneaux de bord sans marque.
Pas encore faits : 3e niveau de sièges rouges de la tribune principale, portails jaunes, clôtures, « le NORD », façade arrière.
Usage : creneau.sh stade_v2.py -- <dossier des vues>   (rien enregistré)   |   creneau.sh stade_v2.py enregistrer
"""
import ast
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, credit, enregistrer, maillage, sol_bvh  # noqa: E402,F401

Z = Vector((0, 0, 1))
sol = sol_bvh()
REPRIS = {"COUL", "zsol", "Lot", "CENTRE", "TRIB", "repere"}
arbre = ast.parse((ICI / "stade_gare.py").read_text())
arbre.body = [n for n in arbre.body if getattr(n, "name", None) in REPRIS
              or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in REPRIS)]
exec(compile(arbre, "stade_gare.py", "exec"))
COUL.update({"siege_vert": ((0.045, 0.16, 0.13), 0.5), "siege_blanc": ((0.80, 0.80, 0.78), 0.5), "rouge_vif": ((0.70, 0.02, 0.025), 0.45),
             "jaune": ((0.85, 0.62, 0.02), 0.6), "bleu_nuit": ((0.02, 0.04, 0.14), 0.5), "bache": ((0.80, 0.80, 0.80), 0.4),
             "herbe_claire": ((0.075, 0.19, 0.030), 0.95), "herbe_sombre": ((0.040, 0.125, 0.020), 0.95)})
REP = {k: repere(q) for k, q in TRIB.items()}
S = Lot("50_STADE_TOURBILLON", "Stade")

LETTRES = {"S": ("01110", "10001", "10000", "01110", "00001", "10001", "01110"),
           "I": ("111", "010", "010", "010", "010", "010", "111"),
           "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
           "N": ("10001", "11001", "10101", "10101", "10011", "10001", "10001")}
# centre des lettres et des blocs, en fraction de la longueur vue depuis la pelouse, gauche -> droite (photo n° 2)
CENTRES = {"S": 0.385, "I": 0.465, "O": 0.54, "N": 0.625}
BLOCS_EST = ((0.0, 0.095), (0.11, 0.24), (0.255, 0.41), (0.425, 0.585), (0.60, 0.755), (0.77, 0.895), (0.91, 1.0))
BLOCS_SUD = ((0.385, 0.60), (0.62, 0.855), (0.875, 1.0))  # avant 0,36 : terrasse debout en béton
BLOCS_OUEST = tuple((k / 10 + 0.008, (k + 1) / 10 - 0.008) for k in range(10))


def rangs(P, lo, qf, n, h0, cm, siege, u, v, droite, pas=0.8):
    """Marches en béton et sièges un par un ; siege(f, i, n) rend un matériau ou None (escalier, terrasse debout)."""
    pas_s = 0.52
    ns = int(lo / pas_s)
    for i in range(n):
        q0, q1, h = qf - i * pas, qf - (i + 1) * pas, h0 + i * cm
        S.face("beton", [P(0, q0, h), P(lo, q0, h), P(lo, q1, h), P(0, q1, h)], Z)
        S.face("beton", [P(0, q1, h), P(lo, q1, h), P(lo, q1, h + cm), P(0, q1, h + cm)], v)
        for k in range(ns):
            s = (k + 0.5) * lo / ns
            f = s / lo if droite else 1 - s / lo
            m = siege(f, i, n)
            if m:
                a, b = s - 0.22, s + 0.22
                S.face(m, [P(a, q1 + 0.50, h + 0.42), P(b, q1 + 0.50, h + 0.42), P(b, q1 + 0.10, h + 0.40), P(a, q1 + 0.10, h + 0.40)], Z)
                S.face(m, [P(a, q1 + 0.10, h + 0.38), P(b, q1 + 0.10, h + 0.38), P(b, q1 + 0.03, h + 0.80), P(a, q1 + 0.03, h + 0.80)], v)
                S.face(m, [P(a, q1 + 0.50, h + 0.30), P(b, q1 + 0.50, h + 0.30), P(b, q1 + 0.50, h + 0.42), P(a, q1 + 0.50, h + 0.42)], v)
    return qf - n * pas, h0 + n * cm


def bloc(f, blocs):
    return any(a <= f <= b for a, b in blocs)


def siege_est(f, i, n):
    if not bloc(f, BLOCS_EST):
        return None
    larg, bas, haut = 0.052, 2, n - 3
    for l, c in CENTRES.items():
        dessin = LETTRES[l]
        lw = larg * len(dessin[0]) / 5
        t = (f - (c - lw / 2)) / lw
        if 0 <= t < 1 and bas <= i <= haut:
            ligne = min(6, int((haut - i) / (haut - bas + 1) * 7))  # rang du haut = première ligne
            if dessin[ligne][int(t * len(dessin[0]))] == "1":
                return "siege_blanc"
    return "siege_rouge"


def siege_haut_ouest(f, i, n):
    if i == n - 1:
        return "siege_blanc" if bloc(f, BLOCS_OUEST) else None
    if not bloc(f, BLOCS_OUEST):
        return None
    return "siege_rouge" if 0.24 < f < 0.82 else "siege_vert"


def lampe(base, vers):
    """Petit projecteur double au bord du toit."""
    S.barre("metal", base, base + Z * 2.4, 0.05, 5)
    cote = Z.cross(vers)
    for k in (-1, 1):
        c = base + Z * 2.4 + cote * 0.35 * k
        S.pave("metal", c - cote * 0.25 - vers * 0.05, cote * 0.5, vers * 0.25, Z * 0.4)
        S.face("blanc", [c + vers * 0.21 - cote * 0.2 + Z * 0.05, c + vers * 0.21 + cote * 0.2 + Z * 0.05,
                         c + vers * 0.21 + cote * 0.2 + Z * 0.35, c + vers * 0.21 - cote * 0.2 + Z * 0.35], vers)


def bord(P, lo, q, v):
    """Bande de panneaux au bord du terrain, couleurs vues sur les photos, sans marque ni texte."""
    teintes = ("blanc", "rouge_vif", "bache", "bleu_nuit", "blanc", "bache", "rouge_vif")
    n = max(1, int(lo / 5.0))
    for k in range(n):
        s0, s1 = lo * k / n + 0.03, lo * (k + 1) / n - 0.03
        S.pave(teintes[k % len(teintes)], P(s0, q, 0.05), (P(s1, q, 0) - P(s0, q, 0)), v * 0.08, Z * 0.95)


def tribune(nom, baies):
    a, u, v, lo, la = REP[nom]
    zg = float(np.median([zsol(a + u * lo * s + v * la * q) for s in (0.1, 0.5, 0.9) for q in (0.1, 0.9)]))
    droite = u.dot(Vector((-v.y, v.x, 0))) > 0

    def P(s, q, h):
        r = a + u * s + v * q
        return Vector((r.x, r.y, zg + h))

    lb = lo / baies
    if nom != "SO":
        mur = 0.9 if nom == "NE" else 2.0  # murs de front en béton plus hauts au nord et au sud (photos 4 et 7)
        qf, hb, hf = la - 1.2, 10.2, 11.8
        n = int((qf - 3.2) / 0.8)
        cm = 0.36 if nom == "NE" else 0.30
        choix = {"NE": siege_est, "NO": lambda f, i, k: None,
                 "SE": lambda f, i, k: "siege_rouge" if bloc(f, BLOCS_SUD) else None}[nom]
        S.pave("beton", P(0, qf, 0), u * lo, v * 0.2, Z * (mur + 0.25))
        bord(P, lo, qf + 1.0, v)
        qt, ht = rangs(P, lo, qf, n, mur, cm, choix, u, v, droite)
        S.face("beton", [P(0, qt, ht), P(lo, qt, ht), P(lo, 0, ht), P(0, 0, ht)], Z)
        S.pave("beton", P(0, 0, 0), u * lo, v * 0.3, Z * (ht + 1.1))
        for s, d in ((0, -u), (lo, u)):
            for dd in (d, -d):
                S.face("beton", [P(s, 0, 0), P(s, qf, 0), P(s, qf, mur), P(s, qt, ht), P(s, 0, ht)], dd)
        # escaliers : deux marches par rang entre les blocs
        blocs = {"NE": BLOCS_EST, "SE": BLOCS_SUD, "NO": ((0.0, 0.33), (0.35, 0.65), (0.67, 1.0))}[nom]
        for (_, b0), (b1, _) in zip(blocs, blocs[1:]):
            f0, f1 = (b0, b1) if droite else (1 - b1, 1 - b0)
            for i in range(n):
                S.pave("beton_clair", P(f0 * lo + 0.1, qf - (i + 1) * 0.8, mur + i * cm), u * ((f1 - f0) * lo - 0.2), v * 0.4, Z * (cm / 2))
        if nom == "NO":  # barres d'appui de la tribune debout
            for i in range(2, n, 3):
                for k in range(baies):
                    q, h = qf - i * 0.8 - 0.1, mur + i * cm
                    S.barre("metal", P(k * lb + 1.2, q, h + 1.05), P((k + 1) * lb - 1.2, q, h + 1.05), 0.035, 5)
                    for t in (1.2, lb / 2, lb - 1.2):
                        S.barre("metal", P(k * lb + t, q, h), P(k * lb + t, q, h + 1.05), 0.03, 5)
        if nom == "SE":  # grille qui sépare le secteur des visiteurs
            f = 0.365 if droite else 1 - 0.365
            for i in range(n + 1):
                q, h = qf - i * 0.8, mur + i * cm
                S.barre("metal", P(f * lo, q, h), P(f * lo, q, h + 3.0), 0.04, 5)
            for dh in (0.2, 1.6, 3.0):
                S.barre("metal", P(f * lo, qf, mur + dh), P(f * lo, qt, ht + dh), 0.03, 5)

        def poutre(q):
            return hb - 0.55 + (q + 0.6) / (la + 1.2) * (hf - hb)

        for k in range(baies):
            for j in range(8):
                s0, s1 = k * lb + lb * j / 8, k * lb + lb * (j + 1) / 8
                r0, r1 = 0.9 * math.sin(math.pi * j / 8), 0.9 * math.sin(math.pi * (j + 1) / 8)
                S.double("toit_clair", [P(s0, -0.6, hb + r0), P(s1, -0.6, hb + r1), P(s1, la + 0.6, hf + r1), P(s0, la + 0.6, hf + r0)])
        for k in range(baies + 1):
            s = k * lb
            S.pave("metal", P(s - 0.15, -0.6, hb - 0.55), v * (la + 1.2) + Z * (hf - hb), u * 0.3, Z * 0.5)
            S.pave("beton", P(s - 0.25, 0.3, 0), u * 0.5, v * 0.5, Z * poutre(0.5))
            S.pave("metal", P(s - 0.12, qt - 1.0, ht), u * 0.24, v * 0.24, Z * (poutre(qt - 0.9) - ht))
            if (nom == "NE" and 1 <= k <= 9) or (nom != "NE" and k in (1, 2, 5, 6, 7)):  # positions : orthophoto
                lampe(P(s, la + 0.5, hf), v)
        if nom in ("NO", "SE"):
            S.pave("beton", P(lo * 0.08, -4.6, 0), u * lo * 0.84, v * 4.6, Z * 3.3)
        print(f"RAPPORT tribune {nom} : {lo:.0f} x {la:.0f} m, {n} rangs, haut des gradins {ht:.1f} m, sol {zg:.1f}", flush=True)
        return
    qf = la + 5.0
    S.pave("beton", P(0, qf, 0), u * lo, v * 0.15, Z * 0.95)
    qb, hbas = rangs(P, lo, qf, 8, 0.7, 0.34, lambda f, i, n: "siege_vert" if bloc(f, BLOCS_OUEST) and not 0.49 < f < 0.515 else None, u, v, droite)
    qm = qb - 1.6
    S.face("beton", [P(0, qb, hbas), P(lo, qb, hbas), P(lo, qm, hbas), P(0, qm, hbas)], Z)
    S.face("beton", [P(0, qm, hbas), P(lo, qm, hbas), P(lo, qm, 4.6), P(0, qm, 4.6)], v)
    S.pave("rouge_vif", P(0, qm, 4.35), u * lo, v * 0.12, Z * 0.35)  # liseré rouge entre les deux gradins
    S.barre("rouge_vif", P(0, qm + 0.05, 5.5), P(lo, qm + 0.05, 5.5), 0.04, 5)
    for k in range(int(lo / 2) + 1):
        S.barre("rouge_vif", P(min(k * 2.0, lo), qm + 0.05, 4.7), P(min(k * 2.0, lo), qm + 0.05, 5.5), 0.03, 5)
    qt, ht = rangs(P, lo, qm, int((qm - 3.5) / 0.8), 4.6, 0.42, siege_haut_ouest, u, v, droite)
    S.face("beton", [P(0, qt, ht), P(lo, qt, ht), P(lo, 0, ht), P(0, 0, ht)], Z)
    htoit, qr = 13.9, la - 2.6
    S.pave("beton", P(0, -0.4, 0), u * lo, v * 0.4, Z * htoit)
    S.face("vitrage", [P(2, -0.43, 10.6), P(lo - 2, -0.43, 10.6), P(lo - 2, -0.43, 12.9), P(2, -0.43, 12.9)], -v)
    for s, d in ((0, -u), (lo, u)):
        for dd in (d, -d):
            S.face("beton", [P(s, 0, 0), P(s, qf, 0), P(s, qf, 0.7), P(s, qb, hbas), P(s, qm, hbas), P(s, qm, 4.6), P(s, qt, ht), P(s, 0, ht)], dd)
            S.face("beton", [P(s, 0, ht), P(s, 4.5, ht), P(s, 4.5, htoit), P(s, 0, htoit)], dd)
    # toit : deux bouts carrés débordant vers l'arrière, milieu plus étroit ; cinq champs solaires (orthophoto 2023)
    coupes = (0.0, 0.21, 0.79, 1.0)
    for j, (f0, f1) in enumerate(zip(coupes, coupes[1:])):
        q0 = 0.6 if j == 1 else -1.2
        S.pave("blanc", P(f0 * lo - (0.8 if j == 0 else 0), q0, htoit), u * ((f1 - f0) * lo + (0.8 if j != 1 else 0)), v * (qr - q0), Z * 0.5)
    for f0, f1, q0 in ((0.0, 0.20, -0.7), (0.22, 0.445, 1.2), (0.455, 0.545, 1.2), (0.555, 0.78, 1.2), (0.80, 1.0, -0.7)):
        S.face("solaire", [P(f0 * lo, q0, htoit + 0.53), P(f1 * lo, q0, htoit + 0.53), P(f1 * lo, qr - 0.8, htoit + 0.53), P(f0 * lo, qr - 0.8, htoit + 0.53)], Z)
    for k in range(baies + 1):
        s = min(max(k * lb, 0.3), lo - 0.3)
        S.pave("beton", P(s - 0.2, -0.4, htoit - 0.7), v * (qr + 0.4), u * 0.4, Z * 0.7)
        S.pave("beton", P(s - 0.2, qt - 0.6, ht), u * 0.4, v * 0.4, Z * (htoit - 0.7 - ht))
        S.pave("beton", P(s - 0.3, -1.7, 9.4), u * 0.6, v * 1.3, Z * 1.0)
        if k % 2:
            lampe(P(s, qr - 0.3, htoit + 0.5), v)
    # abris de joueurs et tunnel (centres lus sur l'orthophoto)
    for x, y in ((1134.5, 185.5), (1150.0, 175.2)):
        d = Vector((x, y, 0)) - a
        abri(P, d.dot(u), qf + 0.5, u, v)
    d = Vector((1142.2, 180.4, 0)) - a
    sc, r = d.dot(u), 1.25
    for k in range(6):
        for j in range(8):
            t0, t1 = math.pi * j / 8, math.pi * (j + 1) / 8
            q0, q1 = qf + 0.3 + k * 0.45, qf + 0.3 + (k + 1) * 0.45 - 0.05
            pts = [P(sc + r * math.cos(t), q, 1.3 + r * math.sin(t)) for t, q in ((t0, q0), (t1, q0), (t1, q1), (t0, q1))]
            S.double("jaune", pts)
        for c in (-1, 1):
            for dd in (u, -u):
                S.face("jaune", [P(sc + c * r, q0, 0), P(sc + c * r, q1, 0), P(sc + c * r, q1, 1.3), P(sc + c * r, q0, 1.3)], dd)
    print(f"RAPPORT tribune SO : {lo:.0f} x {la:.0f} m, sol {zg:.1f}", flush=True)


def abri(P, sc, q, u, v, lon=9.6, r=2.1):
    """Abri de joueurs : montants rouges courbes, bâche claire, sièges verts tournés vers la pelouse."""
    def courbe(t):  # quart d'arc de l'arrière vers l'avant
        return q + r * (1 - math.cos(t)) * 0.85, 0.15 + r * math.sin(t)
    n, arc = 8, math.pi / 2
    S.pave("beton", P(sc - lon / 2, q, 0), u * lon, v * 2.0, Z * 0.15)
    for k in range(n + 1):
        s = sc - lon / 2 + lon * k / n
        for j in range(5):
            (q0, h0), (q1, h1) = courbe(arc * j / 5), courbe(arc * (j + 1) / 5)
            S.barre("rouge_vif", P(s, q0, h0), P(s, q1, h1), 0.05, 5)
    for j in range(5):
        (q0, h0), (q1, h1) = courbe(arc * j / 5), courbe(arc * (j + 1) / 5)
        S.double("bache", [P(sc - lon / 2, q0, h0), P(sc + lon / 2, q0, h0), P(sc + lon / 2, q1, h1), P(sc - lon / 2, q1, h1)])
    for k in range(16):
        s = sc - lon / 2 + lon * (k + 0.5) / 16
        S.pave("siege_vert", P(s - 0.22, q + 0.35, 0.5), u * 0.44, v * 0.42, Z * 0.06)
        S.pave("siege_vert", P(s - 0.22, q + 0.31, 0.5), u * 0.44, v * 0.05, Z * 0.48)


for nom, baies in (("NO", 8), ("NE", 12), ("SE", 8), ("SO", 12)):
    tribune(nom, baies)
zstade = float(np.median([zsol(a) for a, *_ in REP.values()]))

# cylindre clair, derrière la tribune principale : 15,9 m MESURÉS (swissSURFACE3D 2022)
c = Vector((1156.0, 136.0, zsol((1156.0, 136.0), zstade)))
S.barre("blanc", c, c + Z * 15.9, 2.2, 20)
# mâts : fût conique et couronne octogonale en treillis portant les projecteurs
for x, y, h in ((1135.4, 289.0, 39.0), (1245.3, 216.2, 38.0), (1087.5, 207.1, 38.0), (1190.0, 140.6, 38.0)):
    pied = Vector((x, y, zsol((x, y), zstade)))
    haut = pied + Z * h
    S.barre("mat_gris", pied, haut, 0.48, 10, 0.24)
    angles = [math.pi / 8 + k * math.pi / 4 for k in range(8)]
    pt = lambda t, r, dz=0.0: haut + Vector((math.cos(t) * r, math.sin(t) * r, dz))
    for k, t in enumerate(angles):
        t2 = angles[(k + 1) % 8] + (2 * math.pi if k == 7 else 0)
        for r in (1.6, 3.0):
            S.barre("mat_gris", pt(t, r), pt(t2, r), 0.05, 5)
        S.barre("mat_gris", pt(t, 0.2), pt(t, 3.0), 0.05, 5)
        S.barre("mat_gris", pt(t, 3.0, 1.0), pt(t2, 3.0, 1.0), 0.03, 4)
        S.barre("mat_gris", pt(t, 3.0), pt(t, 3.0, 1.0), 0.03, 4)
        for d in (0.12, 0.45):
            p = pt(t + d, 3.0, -0.35)
            vers = (Vector((CENTRE.x, CENTRE.y, 0)) - Vector((p.x, p.y, 0))).normalized()
            incl = (vers - Z * 0.7).normalized()
            S.barre("metal", p - incl * 0.22, p + incl * 0.12, 0.30, 8)
            S.barre("blanc", p + incl * 0.12, p + incl * 0.14, 0.27, 8)
# écran d'angle entre les tribunes Est et Sud (taille et hauteur estimées)
p = Vector((1240.5, 210.0, zsol((1240.5, 210.0), zstade)))
vers = (Vector((CENTRE.x, CENTRE.y, 0)) - Vector((p.x, p.y, 0))).normalized()
cote = Z.cross(vers)
S.pave("noir", p - cote * 3.2 + Z * 2.6, cote * 6.4, vers * 0.5, Z * 3.8)
for k in (-1, 1):
    S.barre("metal", p + cote * 2.4 * k + vers * 0.2, p + cote * 2.4 * k + vers * 0.2 + Z * 2.6, 0.14, 6)

# pelouse : plan horizontal. Le terrain à 10 m de la maquette a pris des points du talus Sud et perçait l'herbe jusqu'à 1 m ;
# le MNT à 2 m y est plat (489,5 à 489,9). Terrain, surface OSM, lignes et buts sont ramenés au même niveau.
p4 = [Vector((x, y, 0)) for x, y in ((1138.0, 272.6), (1097.6, 211.1), (1190.8, 150.2), (1231.3, 211.7))]
ct = sum(p4, Vector()) / 4
ea, eb = p4[2] - p4[1], p4[0] - p4[1]
uu, vv, LL, ll = ea.normalized(), eb.normalized(), ea.length - 1.5, eb.length - 1.5
z0 = float(np.median([zsol(ct + uu * (LL * (i / 20 - 0.5)) + vv * (ll * (j / 14 - 0.5)), zstade) for i in range(21) for j in range(15)]))
zp = z0 + 0.28  # dessus de l'herbe


def aplanir(o, genre):
    """Ramène au niveau de la pelouse les sommets de o situés sur le terrain de jeu et 11 m autour (maille du terrain : 10 m)."""
    n = len(o.data.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    o.data.vertices.foreach_get("co", co)
    M = np.array(o.matrix_world)
    w = co.reshape(-1, 3).astype(np.float64) @ M[:3, :3].T + M[:3, 3]
    d = w[:, :2] - np.array(ct.xy)
    ici = np.flatnonzero((abs(d @ np.array(uu.xy)) < LL / 2 + 11) & (abs(d @ np.array(vv.xy)) < ll / 2 + 11))
    bouge = 0
    for k in ici:
        z = w[k, 2]
        if genre == "terrain":
            neuf = min(z, z0)
        elif genre == "surface":
            neuf = min(z, z0 + 0.25)
        else:  # lignes au ras de l'herbe ; poteaux et barres des buts : même hauteur au-dessus du sol
            t = zsol(w[k], z0)
            neuf = zp + 0.03 if z - t < 0.8 else z - max(0.0, t - z0)
        if abs(neuf - z) > 0.001:
            w[k, 2] = neuf
            bouge += 1
    if bouge:
        inv = np.linalg.inv(M)
        o.data.vertices.foreach_set("co", (w @ inv[:3, :3].T + inv[:3, 3]).astype(np.float32).ravel())
        o.data.update()
    return bouge


bpy.context.view_layer.update()
osm_sport = bpy.data.objects["OSM_terrains_sport"]
print("RAPPORT sommets remis au niveau de la pelouse : terrain", [aplanir(o, "terrain") for o in bpy.data.collections["01_TERRAIN_PHOTO_ACTUEL"].objects if o.type == "MESH"],
      "surface", aplanir(osm_sport, "surface"),
      "lignes et buts", sum(aplanir(o, "lignes") for o in bpy.data.collections["49_OUVRAGES"].objects if o.type == "MESH" and o.data.users == 1), flush=True)
print("RAPPORT pelouse : altitude", round(zp, 2), flush=True)
NB = 19
for i in range(NB):
    s0, s1 = -LL / 2 + LL * i / NB, -LL / 2 + LL * (i + 1) / NB
    q = [ct + uu * s + vv * c for s, c in ((s0, -ll / 2), (s1, -ll / 2), (s1, ll / 2), (s0, ll / 2))]
    S.face("herbe_claire" if i % 2 else "herbe_sombre", [Vector((r.x, r.y, zp)) for r in q], Z)

print("RAPPORT 50_STADE_TOURBILLON :", S.finir(), "faces", flush=True)
if "enregistrer" in sys.argv:
    enregistrer()
    print("RAPPORT enregistré", flush=True)
    sys.exit(0)

sortie = Path(sys.argv[sys.argv.index("--") + 1])
sortie.mkdir(parents=True, exist_ok=True)
import details_villages as dv  # noqa: E402

dv.NOM = "50_STADE_TOURBILLON"
dv.BATIMENTS = (*dv.BATIMENTS, "49_OUVRAGES", "19_NATURE_MOBILIER")
bpy.data.collections[dv.NOM].objects.link(osm_sport)  # essai seulement : surface verte visible sans toute la collection 29
dv.alleger({"stade": ((1164.0, 211.0), 90)})
sol = None  # arbre de recherche du terrain, inutile au rendu
dv.vider()
sc = bpy.context.scene
credit(sc)
cam = bpy.data.cameras.new("V_stade")
cam.clip_end = 20000
oc = bpy.data.objects.new("V_stade", cam)
sc.collection.objects.link(oc)
sc.camera = oc
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples = "CPU", 16
sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "512"
sc.view_settings.exposure += 0.6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 640, 100
sc.render.image_settings.file_format = "JPEG"
centre = Vector((1164, 211, zp))
aO, uO, vO, loO, laO = REP["SO"]
mil = aO + uO * loO * 0.5
mil = Vector((mil.x, mil.y, zp))
VUES = (("ST_est", mil + vO * (laO + 9) + Z * 3.5, centre + (centre - mil) * 0.8 + Z * 6, 20),
        ("ST_ouest", Vector((1205, 228, zp + 3.0)), Vector((1135, 170, zp + 7)), 22),
        ("ST_haut", Vector((1040, 380, zp + 110)), centre, 38))
for nom, pos, but, lens in VUES:
    but.z = max(but.z, zp) if but.z > zp - 5 else zp + 5
    oc.location, cam.lens = pos, lens
    oc.rotation_euler = (but - pos).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(sortie / f"{nom}.jpg")
    bpy.ops.render.render(write_still=True)
    print("RAPPORT vue", sc.render.filepath, flush=True)
print("RAPPORT contrôle terminé, rien enregistré", flush=True)
print("RESULTAT=OK", flush=True)
