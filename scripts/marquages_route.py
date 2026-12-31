"""Collection 34_MARQUAGES : marquages jaunes de chaussée relevés sur la photo aérienne 10 cm (07_SUIVI/marquages/cellules_jaunes.npy,
fait par marquages_ortho_extraire.py). Carrés de 0,2 m, trous bouchés et points isolés retirés, posés à +3 cm sur le ruban de route/chemin quand le ruban cache la photo.
Relançable. © swisstopo.
Après un passage : relancer pavage_osm.py, sinon des lignes reviennent sur les rues piétonnes."""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage  # noqa: E402

cells = np.load(ICI.parent / "07_SUIVI/marquages/cellules_jaunes.npy")
NOM = "34_MARQUAGES"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]
    bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
rv, rf = [], []
for c in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR"):
    for o in bpy.data.collections[c].objects:
        b0, mw = len(rv), o.matrix_world
        rv.extend(mw @ v.co for v in o.data.vertices)
        rf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
bvh = BVHTree.FromPolygons(rv, rf)
def nettoyer(c):
    """grille de 0,2 m : bouche les trous (>= 5 voisins sur 8) et retire les cellules isolées (0 ou 1 voisin)."""
    k = {(int(round(float(x) / 0.2 - 0.5)), int(round(float(y) / 0.2 - 0.5))) for x, y in c}
    vois = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    n = {}
    for x, y in k:
        for i, j in vois: n[(x + i, y + j)] = n.get((x + i, y + j), 0) + 1
    res = {p for p in k if n.get(p, 0) >= 2} | {p for p, v in n.items() if v >= 5}
    print("RAPPORT nettoyage", len(k), "->", len(res))
    return [((x + 0.5) * 0.2, (y + 0.5) * 0.2) for x, y in sorted(res)]

def fenetre(g, n):
    """nombre de cellules vraies dans la fenêtre n x n (n impair) autour de chaque cellule."""
    h = n // 2
    s = np.zeros((g.shape[0] + n, g.shape[1] + n), np.int32)
    s[h + 1:h + 1 + g.shape[0], h + 1:h + 1 + g.shape[1]] = g
    np.cumsum(s, 0, out=s); np.cumsum(s, 1, out=s)
    return s[n:, n:] - s[:-n, n:] - s[n:, :-n] + s[:-n, :-n]

def sans_taches(ij):
    """masque des cellules à garder : retire les amas de 1,4 m de large et plus (un marquage fait 0,6 m au maximum) et 0,4 m autour."""
    p = ij - ij.min(0)
    g = np.zeros(p.max(0) + 1, bool); g[p[:, 0], p[:, 1]] = True
    coeur = fenetre(g, 7) == 49
    return ~(fenetre(coeur, 11) > 0)[p[:, 0], p[:, 1]]

def sans_pastilles(ij, allonge=2.0):
    """masque des cellules à garder : retire les amas ronds (longueur < 2 x largeur), un trait de marquage est allongé."""
    pos = {tuple(q): k for k, q in enumerate(ij.tolist())}
    vu = np.zeros(len(ij), bool)
    garde = np.ones(len(ij), bool)
    for q, k in pos.items():
        if vu[k]:
            continue
        vu[k] = True
        amas, pile = [k], [q]
        while pile:
            x, y = pile.pop()
            for v in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                m = pos.get(v)
                if m is not None and not vu[m]:
                    vu[m] = True; amas.append(m); pile.append(v)
        pts = ij[amas].astype(float)
        cov = np.cov(pts.T, bias=True) + np.eye(2) / 12 if len(amas) > 1 else np.eye(2) / 12
        petit, grand = np.linalg.eigvalsh(cov)
        if grand < allonge ** 2 * petit:
            garde[amas] = False
    return garde

def poser(c, dz, nom, mat, taches=False):
    """cellules de 0,2 m posées sur les rubans, sommets soudés, bord lissé (2 passes, en plan) pour effacer les crénelures."""
    V, F, cle, somme = [], [], {}, []
    gardees = nettoyer(c)
    touches = [bvh.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))[0] for x, y in gardees]
    if taches:                                           # amas jugés seulement parmi les cellules posées sur un ruban
        sur = [k for k, h in enumerate(touches) if h is not None]
        garde = sans_taches(np.array([(int(round(gardees[k][0] / 0.2 - 0.5)), int(round(gardees[k][1] / 0.2 - 0.5))) for k in sur]))
        for k, ok in zip(sur, garde):
            if not ok: touches[k] = None
        print("RAPPORT taches retirées", int((~garde).sum()), "sur", len(sur))
        sur = [k for k in sur if touches[k] is not None]
        garde = sans_pastilles(np.array([(int(round(gardees[k][0] / 0.2 - 0.5)), int(round(gardees[k][1] / 0.2 - 0.5))) for k in sur]))
        for k, ok in zip(sur, garde):
            if not ok: touches[k] = None
        print("RAPPORT pastilles retirées", int((~garde).sum()), "sur", len(sur))
    for (x, y), hit in zip(gardees, touches):
        if hit is None:
            continue
        i, j = int(round(x / 0.2 - 0.5)), int(round(y / 0.2 - 0.5))
        face = []
        for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
            n = cle.get(k)
            if n is None:
                n = cle[k] = len(V); V.append([k[0] * 0.2, k[1] * 0.2, hit.z + dz]); somme.append(1)
            else:
                V[n][2] = max(V[n][2], hit.z + dz)
            face.append(n)
        F.append(face)
    bords = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (a, b) if a < b else (b, a)
            bords[k] = bords.get(k, 0) + 1
    vois = {}
    for (a, b), n in bords.items():
        if n == 1:
            vois.setdefault(a, []).append(b); vois.setdefault(b, []).append(a)
    for _ in range(2):
        nouv = {a: (0.5 * V[a][0] + 0.5 * sum(V[b][0] for b in l) / len(l), 0.5 * V[a][1] + 0.5 * sum(V[b][1] for b in l) / len(l)) for a, l in vois.items()}
        for a, (x, y) in nouv.items():
            V[a][0], V[a][1] = x, y
    if V:
        maillage(col, nom, [tuple(v) for v in V], F, [mat], None, False)
    print("RAPPORT", nom, len(F), "faces", len(c), "cellules")

poser(cells, 0.03, "Marquages_photo", couleur("Marquage jaune", (0.8, 0.62, 0.08), 0.7, 0.05))
# lignes blanches (bords, axes, flèches) : seulement sur la chaussée, pas sur les trottoirs
poser(np.load(ICI.parent / "07_SUIVI/marquages/cellules_blanches.npy"), 0.025, "Marquages_blancs", couleur("Marquage blanc", (0.75, 0.75, 0.72), 0.7, 0.05), taches=True)
enregistrer()
print("RAPPORT enregistré")
