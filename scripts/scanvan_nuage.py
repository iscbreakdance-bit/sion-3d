"""Sans Blender : allège le nuage dense ScanVan (EPFL / HES-SO Valais, CC BY 4.0) et y cherche mâts et bornes.
Écrit <sortie>/nuage_10cm.npz (coordonnées de scène, couleurs, un point par cube de 10 cm) et mats.csv (candidats)."""
import csv, sys, time
from pathlib import Path
import numpy as np
from scipy import ndimage

ply, sortie = Path(sys.argv[1]), Path(sys.argv[2])
t0 = time.time()
with ply.open("rb") as f:
    tete = b""
    while not tete.endswith(b"end_header\n"):
        tete += f.readline()
    n = int([l for l in tete.decode().splitlines() if l.startswith("element vertex")][0].split()[-1])
m = np.memmap(ply, dtype=[("p", "<f8", 3), ("c", "u1", 3)], mode="r", offset=len(tete), shape=(n,))
cles, pts, cols = [], [], []
O = np.array([2593500.0, 1120200.0, 480.0])
for i in range(0, n, 8_000_000):
    b = np.array(m[i:i + 8_000_000])
    q = np.floor((b["p"] - O) * 10).astype(np.int64)
    ok = ((q >= 0) & (q < 8192)).all(1)
    q, b = q[ok], b[ok]
    k = (q[:, 0] << 26) | (q[:, 1] << 13) | q[:, 2]
    k, j = np.unique(k, return_index=True)
    cles.append(k); pts.append((b["p"][j] - [2594000, 1120000, 0]).astype(np.float32)); cols.append(b["c"][j])
k, j = np.unique(np.concatenate(cles), return_index=True)
P, C = np.concatenate(pts)[j], np.concatenate(cols)[j]
np.savez(sortie / "nuage_10cm.npz", P=P, C=C)
print("points", n, "->", len(P), "bornes", P.min(0), P.max(0), round(time.time() - t0), "s", flush=True)

# sol : 5e centile par maille de 1 m, lissé
x0, y0 = P[:, 0].min(), P[:, 1].min()
ix, iy = ((P[:, 0] - x0)).astype(int), ((P[:, 1] - y0)).astype(int)
nx, ny = ix.max() + 1, iy.max() + 1
sol = np.full(nx * ny, np.inf); np.minimum.at(sol, ix * ny + iy, P[:, 2])
sol = sol.reshape(nx, ny)
plein = np.isfinite(sol)
v = np.where(plein, sol, np.median(sol[plein]))
v = ndimage.median_filter(v, 7)
h = P[:, 2] - v[ix, iy]
# colonnes de 20 cm : occupation par tranche de 20 cm entre 0,4 et 3,4 m
g = 0.2
jx, jy = ((P[:, 0] - x0) / g).astype(int), ((P[:, 1] - y0) / g).astype(int)
NX, NY = jx.max() + 1, jy.max() + 1
s = (h > 0.4) & (h < 3.4)
occ = np.zeros((NX, NY, 15), bool); occ[jx[s], jy[s], np.minimum(((h[s] - 0.4) / 0.2).astype(int), 14)] = True
haut = np.zeros((NX, NY), np.float32); np.maximum.at(haut, (jx, jy), h)
rempli = occ.sum(2)
mat = rempli >= 11
lab, nb = ndimage.label(mat, np.ones((3, 3)))
lignes = []
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    w = [(a.stop - a.start) * g for a in sl]
    if max(w) > 0.85:
        continue
    a, b = [int((q.start + q.stop) / 2) for q in sl]
    # isolé : peu de colonnes pleines dans un rayon de 1 m
    vois = mat[max(0, a - 5):a + 6, max(0, b - 5):b + 6].sum() - (lab[sl] == i).sum()
    if vois > 3:
        continue
    ou = np.argwhere(lab[sl] == i).mean(0) + [q.start for q in sl]
    x, y = x0 + (ou[0] + .5) * g, y0 + (ou[1] + .5) * g
    pr = (np.hypot(P[:, 0] - x, P[:, 1] - y) < 0.35) & (h > 0.4)
    coul = np.median(C[pr], 0).astype(int)
    couronne = (np.hypot(P[:, 0] - x, P[:, 1] - y) < 2.5) & (h > 3.4) & (h < 14)
    lignes.append([round(x, 2), round(y, 2), round(float(v[int(x - x0), int(y - y0)]), 2), round(float(h[pr].max()), 1), round(max(w), 1), *coul, int(couronne.sum())])
csv.writer(open(sortie / "mats.csv", "w")).writerows([["x", "y", "z_sol", "hauteur_m", "largeur_m", "r", "v", "b", "points_au_dessus"], *lignes])
print("candidats", len(lignes), round(time.time() - t0), "s")
