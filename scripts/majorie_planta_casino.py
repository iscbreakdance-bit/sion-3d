"""Majorie, Palais du Gouvernement et place de la Planta, maison à arcades (Grand-Pont 4).
D'après photos Wikimedia Commons consultées, non copiées. Relançable.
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

NOM = "23_MAJORIE_PLANTA_CASINO"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = collection(NOM)

# Outils de façade (boite, baie, murs, repeindre…) repris de details_monuments.py.
source = (Path(__file__).resolve().parent / "details_monuments.py").read_text()
exec(source[source.index('BAT = bpy.data.collections'):source.index('# ---------------------------------------------------------------- Cathédrale')])
M.update({
    "moellon": couleur("Detail moellon", (0.27, 0.245, 0.205), variation=0.45, echelle=1.6),
    "ocre": couleur("Detail ocre", (0.66, 0.40, 0.14), variation=0.06),
    "volet_rouge": couleur("Detail volet rouge", (0.28, 0.025, 0.015), variation=0.05),
    "drapeau_rouge": couleur("Drapeau rouge", (0.55, 0.005, 0.005), variation=0.0),
})
rng = random.Random(1373)
sol = sol_bvh()
X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))

# ---------------------------------------------------------------- Majorie : pierre brute, petites fenêtres
majorie = [(o, p) for o, p in faces_pres(32, 327, 45)
           if p.material_index < len(o.data.materials)
           and o.data.materials[p.material_index].name.startswith("Monument")]
repeindre(majorie, M["moellon"], None)
retirer_fenetres((32, 327), 40)
nb = 0
for aire, n, u, d, s0, s1, z0, z1 in murs(32, 327, 40, 505):
    large = s1 - s0
    if large < 3 or z1 - z0 < 5:
        continue
    milieu = n * d + u * ((s0 + s1) / 2)
    pied = max(z0, sol(milieu.x + n.x, milieu.y + n.y) or z0)
    z = pied + 2.5
    while z < z1 - 1.2:
        s = s0 + 1.2
        while s < s1 - 1.2:
            c = n * d + u * (s + rng.uniform(-0.5, 0.5)) + HAUT * (z + rng.uniform(-0.3, 0.3))
            touche = MONDE.ray_cast(c + n * 0.3, -n, 0.6)[0]
            if touche is not None and degage(c, n, 2) and rng.random() < 0.6:
                boite(M["pierre"], c, u, n, 0.95, 1.2, 0.07)
                boite(M["noir"], c + n * 0.08, u, n, 0.62, 0.9, 0.02)
                nb += 1
            s += 3.0
        z += 3.2


def facade_de(cx, cy, rayon, direction, mini=8):
    """Plus large mur tourné vers `direction`, près du point."""
    c = [m for m in murs(cx, cy, rayon, 505)
         if m[1].dot(direction) > 0.8 and m[5] - m[4] > mini and m[7] - m[6] > 8
         and degage(m[1] * m[3] + m[2] * ((m[4] + m[5]) / 2) + HAUT * (m[7] - 3), m[1], 4)]
    assert c, f"façade introuvable près de {cx},{cy}"
    aire, n, u, d, s0, s1, z0, z1 = max(c, key=lambda m: m[0])
    milieu = n * d + u * ((s0 + s1) / 2)
    pied = max(z0, sol((milieu + n * 2).x, (milieu + n * 2).y) or z0)
    repeindre_plan = [(o, p) for o, p in faces_pres(milieu.x, milieu.y, (s1 - s0) / 2 + 1, 505)
                      if p.normal.dot(n) > 0.95 and abs(n.dot(p.center) - d) < 0.8]
    retirer_fenetres(milieu.xy, (s1 - s0) / 2 + 0.5)
    return milieu, u, n, s1 - s0, pied, z1, repeindre_plan


# ---------------------------------------------------------------- Palais du Gouvernement
milieu, u, n, large, pied, haut, plan = facade_de(-178, 199, 30, -X, 14)
repeindre(plan, M["ocre"])
colonnes = max(5, int(large / 2.7))
for etage in range(4):
    z = pied + 2.3 + etage * 3.2
    if z + 1.3 > min(haut, pied + 15.5):
        break
    for i in range(colonnes):
        s = -large / 2 + large * (i + 0.5) / colonnes
        c = milieu + u * s + HAUT * z
        boite(M["pierre"], c, u, n, 1.35, 2.05, 0.09)
        boite(M["noir"], c + n * 0.1, u, n, 0.95, 1.65, 0.02)
        boite(M["pierre"], c + HAUT * 1.15, u, n, 1.6, 0.2, 0.22)
        if etage:
            for cote in (-1, 1):
                boite(M["volet_rouge"], c + u * (cote * 0.95) + n * 0.08, u, n, 0.45, 1.65, 0.05)
    boite(M["pierre"], milieu + HAUT * (z + 1.6), u, n, large, 0.18, 0.15)
boite(M["bois"], milieu + HAUT * (pied + 1.8) + n * 0.15, u, n, 2.2, 3.6, 0.05)
toit = pied + min(haut - pied, 14.0)
fronton = [milieu + u * a + HAUT * (toit + b) + n * 0.3 for a, b in ((-5.0, 0), (5.0, 0), (0, 2.8))]
poly(M["ocre"], fronton)
for a, b in zip(fronton, fronton[1:] + fronton[:1]):
    poly(M["pierre"], [a + n * 0.1, b + n * 0.1, b + n * 0.1 + HAUT * 0.3, a + n * 0.1 + HAUT * 0.3])
disque("or", milieu + HAUT * (toit + 1.05), u, n, 0.75, 0.42)
palais = milieu.copy()

# Place : mâts avec drapeaux devant le palais et candélabres.
for k, s in enumerate((-9, -3, 3, 9)):
    p = palais + n * 14 + u * s
    z = sol(p.x, p.y)
    if z is None:
        continue
    base = Vector((p.x, p.y, z))
    boite(M["gris"], base + HAUT * 5.0, X, Y, 0.14, 10.0, 0.14)
    boite(M["drapeau_rouge"] if k % 2 else M["blanc"], base + HAUT * 8.9 + u * 1.0, u, n, 1.9, 1.9, 0.02)
for ligne in (22, 40):
    for s in range(-24, 25, 12):
        p = palais + n * ligne + u * s
        z = sol(p.x, p.y)
        if z is None or MONDE.ray_cast(Vector((p.x, p.y, z + 40)), Vector((0, 0, -1)), 39)[0] is not None:
            continue
        base = Vector((p.x, p.y, z))
        boite(M["gris"], base + HAUT * 2.2, X, Y, 0.16, 4.4, 0.16)
        for dx in (-0.45, 0.0, 0.45):
            revolution("blanc", base + Vector((dx, 0, 4.4 + (0.3 if dx == 0 else 0))),
                       [(0.02, 0), (0.24, 0.24), (0.02, 0.48)], 8)

# ---------------------------------------------------------------- Maison à arcades, Grand-Pont 4
milieu, u, n, large, pied, haut, plan = facade_de(-12, 213, 18, -X, 8)
repeindre(plan, M["blanc"])
travees = max(3, int(large / 2.8))
pas = large / travees
for i in range(travees):
    c = milieu + u * (-large / 2 + pas * (i + 0.5))
    poly(M["noir"], arc(c + HAUT * (pied + 2.3), u, n, pas - 0.55, 4.6, False, 0.1))
for i in range(travees + 1):
    c = milieu + u * (-large / 2 + pas * i) + n * 0.25
    boite(M["pierre"], c + HAUT * (pied + 1.75), u, n, 0.42, 3.5, 0.42)
    boite(M["pierre"], c + HAUT * (pied + 3.6), u, n, 0.65, 0.25, 0.52)
boite(M["pierre"], milieu + HAUT * (pied + 5.0), u, n, large + 0.2, 0.4, 0.95)
for i in range(travees * 4 + 1):
    boite(M["gris"], milieu + u * (-large / 2 + large * i / (travees * 4)) + n * 0.85 + HAUT * (pied + 5.65),
          u, n, 0.07, 0.9, 0.07)
boite(M["gris"], milieu + n * 0.85 + HAUT * (pied + 6.15), u, n, large, 0.1, 0.1)
for etage, h in enumerate((2.7, 1.9)):
    z = pied + 7.0 + etage * 3.5
    if z + h / 2 > haut:
        break
    for i in range(travees):
        baie(milieu + u * (-large / 2 + pas * (i + 0.5)) + HAUT * z, u, n, 1.1, h, "noir", False, "pierre")
cime = pied + min(haut - pied, 13.5)
poly(M["pierre"], [milieu + u * a + HAUT * (cime + b) + n * 0.3 for a, b in ((-3.2, 0), (3.2, 0), (0, 1.9))])
disque("noir", milieu + HAUT * (cime + 0.65), u, n, 0.45, 0.34)

for mat, (v, f) in sacs.items():
    maillage(col, mat.name.replace("Detail ", "MPC_"), v, f, [mat])
enregistrer()
print("RAPPORT fenetres_majorie", nb, "palais", [round(x) for x in palais.xy], "arcades", travees,
      [round(x) for x in milieu.xy])
