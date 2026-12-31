"""Lieux restants de la veille : rue de Lausanne 21 et 23, place des Théâtres, rues Saint-Théodule,
de l'Église et des Châteaux, mobilier de la Planta, bassin près de la cathédrale.
Coordonnées de la veille, formes approximatives. Relançable.
"""
from pathlib import Path
import math
import random
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import collection, couleur, enregistrer, ilots, maillage, sol_bvh  # noqa: E402

NOM = "26_LIEUX_VIEILLE_VILLE"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection(NOM)

ici = Path(__file__).resolve().parent
source = (ici / "details_monuments.py").read_text()
exec(source[source.index('BAT = bpy.data.collections'):source.index('# ---------------------------------------------------------------- Cathédrale')])
source = (ici / "apports_veille.py").read_text()
exec(source[source.index('X, Y = Vector'):source.index('def fontaine(')])
for nom, rgb in (("orange", (0.62, 0.27, 0.07)), ("gris rose", (0.50, 0.33, 0.30)), ("jaune vif", (0.80, 0.56, 0.12)),
                 ("ocre", (0.52, 0.30, 0.10)), ("beige", (0.60, 0.44, 0.24)), ("creme", (0.74, 0.66, 0.50)),
                 ("v vert", (0.04, 0.14, 0.07)), ("v bordeaux", (0.16, 0.015, 0.025)), ("v rouge", (0.30, 0.05, 0.02)),
                 ("bossage", (0.26, 0.26, 0.25)), ("lierre", (0.03, 0.09, 0.02)), ("parasol", (0.75, 0.72, 0.65)),
                 ("nappe", (0.18, 0.02, 0.02)), ("eau", (0.03, 0.14, 0.15)), ("granit", (0.24, 0.235, 0.22)),
                 ("fresque rouge", (0.55, 0.05, 0.04)), ("fresque bleue", (0.02, 0.12, 0.45)),
                 ("fresque jaune", (0.85, 0.55, 0.03)), ("fresque verte", (0.05, 0.35, 0.12))):
    M[nom] = couleur("Lieu " + nom, rgb, variation=0.08)
rng = random.Random(2610)
sol = sol_bvh()
pris = []
pav = [v.co for v in bpy.data.objects["CHEMINS_paves"].data.vertices]


def retirer(milieu, u, n, large, d, haut):
    """Retire fenêtres génériques et vitrines sur ce seul mur."""
    cibles = [bpy.data.objects.get("Facades_fenetres_secteur"), bpy.data.objects.get("Rues_vitrines")]
    for o in filter(None, cibles):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        otes = []
        for f in bm.faces:
            c = f.calc_center_median()
            if abs(c.x - milieu.x) > 40 or abs(c.y - milieu.y) > 40:
                continue
            if -0.3 < n.dot(c) - d < 1.4 and abs(u.dot(c - milieu)) < large / 2 and c.z < haut + 0.5:
                otes.append(f)
        if otes:
            bmesh.ops.delete(bm, geom=otes, context="FACES")
            bm.to_mesh(o.data)
        bm.free()


def facade(point, vers=None, mini=4.5, rayon=18, hmin=6):
    # Ruelles étroites : on relâche l'orientation et le dégagement si rien ne convient.
    for seuil, air in ((0.6, 2.5), (0.2, 1.2), (-0.3, 0.7)):
        f = chercher(point, vers, mini, rayon, hmin, seuil, air)
        if f:
            return f
    return None


def chercher(point, vers, mini, rayon, hmin, seuil, air):
    """Mur dégagé le plus proche du point, tourné vers la rue (ou vers `vers`)."""
    x, y = point
    meilleur = None
    for m in murs(x, y, rayon, 505):
        aire, n, u, d, s0, s1, z0, z1 = m
        mil = n * d + u * ((s0 + s1) / 2)
        if not mini < s1 - s0 < 45 or z1 - z0 < hmin or any((mil.xy - q).length < 6 for q in pris):
            continue
        if vers is not None:
            cible = Vector((vers[0], vers[1], 0)) - Vector((mil.x, mil.y, 0))
        else:
            a = min(pav, key=lambda v: (v.x - mil.x) ** 2 + (v.y - mil.y) ** 2)
            cible = Vector((a.x - mil.x, a.y - mil.y, 0))
        if cible.length == 0 or n.dot(cible.normalized()) < seuil:
            continue
        if not degage(mil + HAUT * min(z1 - 1.5, z0 + 6), n, air):
            continue
        score = (mil.xy - Vector((x, y))).length - min(s1 - s0, 14) * 0.4
        if meilleur is None or score < meilleur[0]:
            meilleur = (score, m, mil)
    if meilleur is None:
        return None
    _, (aire, n, u, d, s0, s1, z0, z1), mil = meilleur
    pied = max(z0, sol(*(mil + n * 1.5).xy) or z0)
    pris.append(mil.xy.copy())
    return mil, u, n, s1 - s0, d, pied, min(z1 - pied, 15.0)


def habiller(f, teinte, volet=None, cintre=False, balcons=False, rez=None, travee=2.6):
    mil, u, n, large, d, pied, haut = f
    retirer(mil, u, n, large, d, pied + haut)
    repeindre([(o, p) for o, p in faces_pres(mil.x, mil.y, large / 2 + 1, 505)
               if p.normal.dot(n) > 0.95 and abs(n.dot(p.center) - d) < 0.8], M[teinte])
    nb = max(1, int(large / travee))
    pas = large / nb
    etages = max(1, int((haut - 3.6) / 3.0))
    for e in range(etages):
        z = pied + 3.6 + 3.0 * e + 1.3
        for i in range(nb):
            c = mil + u * (-large / 2 + pas * (i + 0.5)) + HAUT * z
            if cintre:
                baie(c, u, n, 1.05, 2.0, "noir", False, "pierre")
            else:
                boite(M["pierre"], c, u, n, 1.15, 1.75, 0.09)
                boite(M["noir"], c + n * 0.1, u, n, 0.82, 1.42, 0.02)
            if volet:
                for k in (-1, 1):
                    boite(M[volet], c + u * (k * 0.82) + n * 0.08, u, n, 0.38, 1.45, 0.05)
            if balcons and e < 2 and i % 2 == 0:
                b = c - HAUT * 1.1 + n * 0.45
                boite(M["pierre"], b, u, n, 1.7, 0.14, 0.85)
                boite(M["noir"], b + n * 0.4 + HAUT * 0.95, u, n, 1.7, 0.06, 0.06)
                for j in range(9):
                    boite(M["noir"], b + u * (-0.82 + 1.64 * j / 8) + n * 0.4 + HAUT * 0.5, u, n, 0.04, 0.9, 0.04)
    nbr = max(1, int(large / 2.9))
    pr = large / nbr
    for i in range(nbr):
        c = mil + u * (-large / 2 + pr * (i + 0.5))
        if rez == "arcades":
            poly(M["noir"], arc(c + HAUT * (pied + 1.65), u, n, pr - 0.7, 3.3, False, 0.12))
            for k in (-1, 1):
                boite(M["pierre"], c + u * (k * (pr / 2 - 0.18)) + HAUT * (pied + 1.3) + n * 0.18,
                      u, n, 0.36, 2.6, 0.32)
        else:
            boite(M["pierre"], c + HAUT * (pied + 1.35) + n * 0.06, u, n, pr * 0.72, 2.7, 0.1)
            boite(M["noir"], c + HAUT * (pied + 1.25) + n * 0.13, u, n, pr * 0.54, 2.3, 0.02)
    if rez == "bossage":
        for k in range(6):
            boite(M["bossage"], mil + HAUT * (pied + 0.22 + 0.46 * k) + n * 0.05, u, n, large, 0.38, 0.06)
    boite(M["pierre"], mil + HAUT * (pied + 3.35) + n * 0.1, u, n, large, 0.2, 0.2)


def borne(p):
    revolution("granit", p, [(0.14, 0), (0.12, 0.7), (0.17, 0.8), (0.02, 0.95)], 8)


def lanterne(f, s, h=3.4):
    mil, u, n, large, d, pied, haut = f
    c = mil + u * s + HAUT * (pied + h)
    boite(M["noir"], c + n * 0.35, u, n, 0.06, 0.06, 0.7)
    boite(M["noir"], c + n * 0.7 - HAUT * 0.28, u, n, 0.28, 0.45, 0.28)
    boite(M["or"], c + n * 0.7 - HAUT * 0.28, u, n, 0.2, 0.28, 0.3)


def terrasse(f, teinte_table="bois", parasols=True):
    mil, u, n, large, d, pied, haut = f
    for k in (-1, 0, 1):
        p = au_sol(*(mil + u * (k * min(large / 3, 2.6)) + n * 2.0).xy)
        if p is None or MONDE.ray_cast(Vector((p.x, p.y, 900)), BAS)[0] is not None:
            continue
        revolution(teinte_table, p + HAUT * 0.72, [(0.02, 0), (0.42, 0.01), (0.42, 0.06), (0.02, 0.07)], 10)
        boite(M["gris"], p + HAUT * 0.36, X, Y, 0.07, 0.72, 0.07)
        for sens in (-1, 1):
            boite(M["noir"], p + u * (sens * 0.75) + HAUT * 0.45, X, Y, 0.42, 0.05, 0.42)
            boite(M["noir"], p + u * (sens * 0.95) + HAUT * 0.68, X, Y, 0.1, 0.45, 0.1)
        if parasols and k:
            boite(M["gris"], p + HAUT * 1.2, X, Y, 0.06, 2.4, 0.06)
            cone("parasol", p + HAUT * 2.1, 1.2, 0.55, 8)


faits = {}


def note(nom, f):
    if f is None:
        print("MANQUE", nom)
        return False
    faits[nom] = f
    return True


# Rue de Lausanne 21 et 23.
f = facade(local(46.23257, 7.35917))
if note("lausanne21", f):
    habiller(f, "orange", "v vert", balcons=True, rez="arcades")
f = facade(local(46.23246, 7.35882))
if note("lausanne23", f):
    habiller(f, "gris rose", "v bordeaux", rez="arcades")
    mil, u, n, large, d, pied, haut = f
    for k in range(-2, 3):
        p = au_sol(*(mil + u * (k * 2.0) + n * 2.6).xy)
        if p is not None:
            borne(p)

# Place des Théâtres : théâtre jaune à fenêtres cintrées, église à porche, fresque, terrasse.
fontaine_t = local(46.23392, 7.36195)
f = facade(fontaine_t, vers=fontaine_t, mini=8, rayon=30)
if note("theatre", f):
    habiller(f, "jaune vif", cintre=True, rez="arcades")
    terrasse(f)
f = facade(fontaine_t, vers=fontaine_t, mini=6, rayon=34)
if note("eglise_theatres", f):
    # Église de la Trinité (des Jésuites, 1807-1816) : façade d'après la photo Wikimedia Commons
    # « Kollegiumskirche (Sainte-Trinité) 2013-09-19 » (vaquins, CC BY-SA 3.0). Proportions estimées à l'œil.
    mil, u, n, large, d, pied, haut = f
    retirer(mil, u, n, large, d, pied + haut)
    repeindre([(o, p) for o, p in faces_pres(mil.x, mil.y, large / 2 + 1, 505)
               if p.normal.dot(n) > 0.95 and abs(n.dot(p.center) - d) < 0.8], M["beige"])

    def pt(a, h, s):
        return mil + u * a + HAUT * (pied + h) + n * s

    boite(M["granit"], pt(0, 0.55, 0.02), u, n, large, 1.1, 0.12)
    boite(M["pierre"], pt(0, 3.9, 0.02), u, n, large, 0.22, 0.18)
    # Trois arcatures aveugles, celle du milieu plus haute, avec l'oculus.
    r = min(large * 0.13, 2.2)
    for centre, naissance in ((-large * 0.3, haut * 0.58), (0.0, haut * 0.66), (large * 0.3, haut * 0.58)):
        for i in range(12):
            t0, t1 = math.pi * i / 12, math.pi * (i + 1) / 12
            poly(M["creme"], [pt(centre + k * math.cos(t), naissance + k * math.sin(t), 0.14)
                              for k, t in ((r, t0), (r, t1), (r - 0.28, t1), (r - 0.28, t0))])
        for k in (-1, 1):
            boite(M["creme"], pt(centre + k * (r - 0.14), (4.0 + naissance) / 2, 0.02), u, n,
                  0.28, naissance - 4.0, 0.14)
            boite(M["pierre"], pt(centre + k * (r - 0.14), naissance, 0.02), u, n, 0.55, 0.18, 0.2)
    zo = haut * 0.66
    disque("pierre", pt(0, zo, 0), u, n, 0.85, 0.16)
    disque("eau", pt(0, zo, 0), u, n, 0.66, 0.19)
    boite(M["pierre"], pt(0, zo, 0.2), u, n, 0.06, 1.3, 0.03)
    boite(M["pierre"], pt(0, zo, 0.2), u, n, 1.3, 0.06, 0.03)
    # Porche : deux colonnes, grand arc, petit toit d'ardoise, médaillon ; porte en bois.
    for i in range(3):
        boite(M["pierre"], pt(0, 0.1 + 0.16 * i, 2.6 - 0.35 * i), u, n, 5.4 - i * 0.4, 0.16, 0.4)
    baie(pt(0, 2.0, 0), u, n, 1.8, 3.1, "bois", False, "pierre")
    for s in (-1.75, 1.75):
        revolution("granit", pt(s, 0.45, 1.65),
                   [(0.28, 0), (0.17, 0.3), (0.15, 2.45), (0.27, 2.65)], 10)
        boite(M["beige"], pt(s + (0.2 if s > 0 else -0.2), 4.4, 0.0), u, n, 0.14, 2.6, 1.85)
    for i in range(12):
        x0, x1 = (1.6 * math.cos(math.pi * j / 12) for j in (i, i + 1))
        y0, y1 = (3.1 + 1.4 * math.sin(math.pi * j / 12) for j in (i, i + 1))
        poly(M["beige"], [pt(x0, y0, 1.85), pt(x1, y1, 1.85), pt(x1, 5.7, 1.85), pt(x0, 5.7, 1.85)])
    for s in (-1.9, 1.9):
        boite(M["beige"], pt(s, 4.4, 1.6), u, n, 0.6, 2.6, 0.25)
    faite = [pt(-1.1, 6.7, 0), pt(1.1, 6.7, 0)]
    bord = [pt(-2.6, 5.65, 0), pt(-2.6, 5.65, 2.3), pt(2.6, 5.65, 2.3), pt(2.6, 5.65, 0)]
    for face in ([bord[1], bord[2], faite[1], faite[0]], [bord[0], bord[1], faite[0]],
                 [bord[2], bord[3], faite[1]]):
        poly(M["noir"], face)
    disque("pierre", pt(0, 5.1, 0), u, n, 0.45, 1.88)
    disque("fresque rouge", pt(0, 5.1, 0), u, n, 0.32, 1.9)

f = facade(fontaine_t, vers=fontaine_t, mini=5, rayon=36, hmin=4)
if note("fresque", f):
    mil, u, n, large, d, pied, haut = f
    retirer(mil, u, n, large, d, pied + 3.2)
    teintes = ("fresque rouge", "fresque bleue", "fresque jaune", "fresque verte")
    nb = max(6, int(large / 0.7))
    for i in range(nb):
        h = rng.uniform(1.0, 2.6)
        boite(M[teintes[rng.randrange(4)]], mil + u * (-large / 2 + large * (i + 0.5) / nb) + HAUT * (pied + 0.2 + h / 2)
              + n * (0.06 + 0.01 * (i % 2)), u, n, large / nb * 1.05, h, 0.03)

# Rue Saint-Théodule : soubassement en bossage, oriel, balcons, terrasse rouge foncé.
pt = local(46.23284, 7.35966)
f = facade(pt)
if note("st_theodule_droite", f):
    habiller(f, "creme", "v vert", rez="bossage")
    terrasse(f, "nappe", parasols=False)
f = facade(pt)
if note("st_theodule_gauche", f):
    habiller(f, "beige", balcons=True)
    mil, u, n, large, d, pied, haut = f
    o = mil + n * 0.5 + HAUT * (pied + 5.2)
    boite(M["creme"], o, u, n, 2.0, 2.8, 1.0)
    baie(o + n * 0.52, u, n, 1.1, 1.8, "noir", False, "pierre")
    cone("bardeau", o + HAUT * 1.4, 1.35, 0.9, 4)

# Rue de l'Église : façades beige-ocre, volets verts, balcons, passage voûté, bornes, un arbre.
pt = local(46.23374, 7.35977)
for nom, teinte in (("eglise_rue_a", "beige"), ("eglise_rue_b", "ocre")):
    f = facade(pt)
    if note(nom, f):
        habiller(f, teinte, "v vert", balcons=True)
        lanterne(f, f[3] / 2 - 0.6)
if "eglise_rue_a" in faits:
    mil, u, n, large, d, pied, haut = faits["eglise_rue_a"]
    baie(mil + HAUT * (pied + 1.7) + n * 0.2, u, n, min(3.0, large - 1), 3.3, "noir", False, "gris")
    for k in (-1, 1):
        p = au_sol(*(mil + u * (k * 2.2) + n * 1.2).xy)
        if p is not None:
            borne(p)

# Rue des Châteaux : maisons blanches à volets brique, lanternes, lierre.
pt = local(46.23465, 7.36251)
for nom, volet in (("chateaux_a", "v rouge"), ("chateaux_b", "v rouge")):
    f = facade(pt, rayon=26)
    if note(nom, f):
        habiller(f, "creme", volet)
        lanterne(f, -f[3] / 2 + 0.6)
if "chateaux_b" in faits:
    mil, u, n, large, d, pied, haut = faits["chateaux_b"]
    for _ in range(1400):
        s = rng.uniform(-large / 2, large / 2)
        h = rng.uniform(0, haut * 0.75) * (0.55 + 0.45 * abs(math.sin(s * 1.3)))
        boite(M["lierre"], mil + u * s + HAUT * (pied + h) + n * rng.uniform(0.14, 0.28), u, n,
              rng.uniform(0.2, 0.45), rng.uniform(0.2, 0.45), 0.05)

# Planta : bancs et bacs plantés en bordure de place.
centre = local(46.23272, 7.35860)
nb_bancs = 0
for k in range(12):
    a = 2 * math.pi * k / 12
    p = au_sol(centre[0] + 24 * math.cos(a), centre[1] + 24 * math.sin(a))
    if p is None or MONDE.ray_cast(Vector((p.x, p.y, 900)), BAS)[0] is not None:
        continue
    t, r = Vector((-math.sin(a), math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0))
    boite(M["bois"], p + HAUT * 0.45, t, r, 1.9, 0.08, 0.45)
    boite(M["bois"], p + r * 0.26 + HAUT * 0.75, t, r, 1.9, 0.4, 0.06)
    for s in (-0.8, 0.8):
        boite(M["noir"], p + t * s + HAUT * 0.22, t, r, 0.08, 0.44, 0.4)
    q = p + t * 1.8
    boite(M["granit"], q + HAUT * 0.3, t, r, 0.8, 0.6, 0.8)
    revolution("lierre", q + HAUT * 0.6, [(0.35, 0), (0.45, 0.3), (0.05, 0.75)], 8)
    nb_bancs += 1

# Long bassin près de la cathédrale (emplacement au jugé, dans la pelouse).
p = libre(-168, 252, 3.0)
boite(M["granit"], p + HAUT * 0.25, X, Y, 6.4, 0.5, 2.4)
boite(M["eau"], p + HAUT * 0.52, X, Y, 6.0, 0.05, 2.0)
revolution("granit", p + HAUT * 0.5, [(0.2, 0), (0.12, 1.1), (0.3, 1.2), (0.03, 1.4)], 8)
for k in range(7):
    q = au_sol(p.x - 6 + 2 * k, p.y + 3.2)
    if q is not None and MONDE.ray_cast(Vector((q.x, q.y, 900)), BAS)[0] is None:
        revolution("lierre", q, [(0.12, 0), (0.6, 0.8), (0.5, 3.2), (0.05, 4.6)], 8)

for mat, (v, fc) in sacs.items():
    maillage(col, "LIEU_" + mat.name, v, fc, [mat])
enregistrer()
for nom, (mil, u, n, large, d, pied, haut) in faits.items():
    print("SITE", nom, round(mil.x, 1), round(mil.y, 1), round(pied, 1), round(n.x, 2), round(n.y, 2), round(large, 1))
print("RAPPORT lieux", len(faits), "bancs", nb_bancs)
