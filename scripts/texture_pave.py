"""Textures répétables des pavés de Sion pour Unreal (qui ne lit pas les motifs procéduraux de Blender).
Mêmes tailles et couleurs que materiau_pave_grand_pont.py (estimées d'après photos, rien n'est relevé). Image créée ici : aucun droit tiers.
Lancement : ~/.venvs/blender-skills/bin/python 06_SCRIPTS/texture_pave.py → 05_BLENDER/textures_generees/"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

COTE, PX = 9.6, 2048  # m couverts par l'image, pixels
SORTIE = Path(__file__).resolve().parents[1] / "05_BLENDER" / "textures_generees"
TEINTES = np.array([(0.16, 0.085, 0.070), (0.21, 0.125, 0.105), (0.17, 0.135, 0.130), (0.27, 0.185, 0.160)])
SEUILS = (0.3, 0.6, 0.85)
JOINT, DALLE = np.array((0.075, 0.062, 0.052)), np.array(((0.115, 0.12, 0.128), (0.14, 0.145, 0.153)))
rng = np.random.default_rng(1950)
g = (np.arange(PX) + 0.5) * COTE / PX
X, Y = np.meshgrid(g, g)
P = np.column_stack((X.ravel(), Y.ravel()))


def voronoi(maille, hasard):
    """Case de chaque pixel et distance au bord de la case (m), motif qui se répète sans couture."""
    n = round(COTE / maille)
    i, j = np.meshgrid(np.arange(n), np.arange(n))
    c = (np.column_stack((i.ravel(), j.ravel())) + 0.5 + (rng.random((n * n, 2)) - 0.5) * hasard) * COTE / n
    d, k = cKDTree(c % COTE, boxsize=COTE).query(P, k=4, workers=4)
    c = c % COTE
    bord = np.full(len(P), 9.0)
    for q in range(1, 4):  # distance à la médiatrice avec les voisins les plus proches
        e = c[k[:, q]] - c[k[:, 0]]
        e = np.linalg.norm(e - COTE * np.round(e / COTE), axis=1)
        bord = np.minimum(bord, (d[:, q] ** 2 - d[:, 0] ** 2) / (2 * e))
    return k[:, 0], bord, n * n


def bruit(periodes):
    """Variation douce répétable, moyenne 0, amplitude environ 1."""
    s = np.zeros(len(P))
    for a, b in periodes:
        s += np.sin(2 * np.pi * (a * P[:, 0] + b * P[:, 1]) / COTE + rng.random() * 6.28)
    return s / len(periodes)


pave, bord, n = voronoi(0.10, 0.45)
teinte = TEINTES[np.searchsorted(SEUILS, rng.random(n), side="right")] * rng.uniform(0.9, 1.1, (n, 1))
pierre = np.clip((bord - 0.004) / 0.004, 0, 1)[:, None]
sol = JOINT * (1 - pierre) + teinte[pave] * pierre
usure = (0.97 + 0.13 * bruit([(1, 0), (0, 1), (2, 1), (1, -2), (3, 2)]))[:, None]
zone, lim, m = voronoi(2.4, 0.9)
choix = np.zeros(m, bool); choix[rng.choice(m, 3, replace=False)] = True  # 3 cases sur 16, soit 18 %
onde = 0.5 + 0.5 * np.sin(2 * np.pi * 80 * P[:, 1] / COTE + 2.2 * bruit([(2, 0), (1, 3), (3, -2)]) * 2)
gris = DALLE[0] + (DALLE[1] - DALLE[0]) * onde[:, None]
avec = np.where((choix[zone] & (lim > 0.15))[:, None], gris, sol)
for nom, lin in (("pave_grand_pont", avec), ("pave_brun_rouge", sol)):
    c = np.clip(lin * usure, 0, 1)
    print(nom, "couleur linéaire moyenne", c.mean(0).round(3))
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    # origine des UV en bas à gauche : image retournée
    Image.fromarray((c.reshape(PX, PX, 3)[::-1] * 255 + 0.5).astype(np.uint8)).save(SORTIE / f"{nom}.png")
