"""Trémies et escaliers près de la gare : le relief mesuré montre de petits creux (descentes vers des passages ou parkings) dont la
vue aérienne étirée fait des bosses. On y pose des marches en béton et des garde-corps. Détection dans le relief (© swisstopo) ;
forme des marches et garde-corps ESTIMÉS. Nouvelle collection seulement. Usage : -- enregistrer ; ou « tremies » dans le contrôle."""
import sys
from pathlib import Path

import bpy
import numpy as np

ICI = Path(__file__).resolve().parent
NOM = "76_TREMIES_GARE"
X0, X1, Y0, Y1 = -260, 60, -450, -290


def poser():
    from commun import couleur, maillage, sol_bvh

    assert not bpy.data.collections.get(NOM), NOM + " existe déjà"
    sol = sol_bvh()
    g = np.array([[(lambda z: np.nan if z is None else z)(sol(x + 0.5, y + 0.5)) for x in range(X0, X1)] for y in range(Y0, Y1)])
    g = np.where(np.isnan(g), np.nanmedian(g), g)

    def filtre(a, f, r=7):
        for axe in (0, 1):
            pad = np.pad(a, [(r, r) if k == axe else (0, 0) for k in (0, 1)], mode="edge")
            a = f(np.lib.stride_tricks.sliding_window_view(pad, 2 * r + 1, axis=axe), axis=-1)
        return a

    bord = filtre(filtre(g, np.max), np.min)
    creux = bord - g > 0.8
    vu = np.zeros_like(creux)
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
    M = [couleur("TREMIE marche", (0.25, 0.24, 0.22), 0.9, 0.06), couleur("TREMIE nez", (0.42, 0.40, 0.36), 0.8, 0.05),
         couleur("TREMIE metal", (0.06, 0.065, 0.07), 0.4, 0.7)]
    V, F, I, nombre = [], [], [], 0

    def boite(coins, m, dessus=None):
        n = len(V)
        V.extend(coins)
        for k, f in enumerate(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))):
            F.append([n + i for i in f])
            I.append(dessus if k == 1 and dessus is not None else m)

    h, l = creux.shape
    for j in range(h):
        for i in range(l):
            if not creux[j, i] or vu[j, i]:
                continue
            pile, zone = [(j, i)], []
            vu[j, i] = True
            while pile:
                a, b = pile.pop()
                zone.append((a, b))
                for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= c < h and 0 <= d < l and creux[c, d] and not vu[c, d]:
                        vu[c, d] = True
                        pile.append((c, d))
            if not 8 <= len(zone) <= 260:
                continue
            nombre += 1
            xy = np.array([(X0 + b + 0.5, Y0 + a + 0.5) for a, b in zone], float)
            centre = xy.mean(0)
            axe = np.linalg.eigh(np.cov((xy - centre).T))[1][:, 1]
            cote = np.array((-axe[1], axe[0]))
            s, w = (xy - centre) @ axe, (xy - centre) @ cote
            if g[zone[int(s.argmin())]] < g[zone[int(s.argmax())]]:
                axe, cote, s, w = -axe, -cote, -s, -w  # la descente part du côté le plus haut
            haut = float(np.median([bord[a, b] for a, b in zone]))
            bas = float(min(g[a, b] for a, b in zone))
            s0, s1, w0, w1 = s.min() - 1.0, s.max() + 1.0, w.min() - 1.1, w.max() + 1.1

            def pave(sa, sb, wa, wb, z0, z1, m, dessus=None):
                q = [centre + axe * u + cote * v for u, v in ((sa, wa), (sb, wa), (sb, wb), (sa, wb))]
                boite([(p[0], p[1], z0) for p in q] + [(p[0], p[1], z1) for p in q], m, dessus)

            marches = max(3, int((haut - bas) / 0.17) + 1)
            giron = (s1 - s0) / marches
            for k in range(marches):
                pave(s0 + k * giron, s0 + (k + 1) * giron, w0, w1, bas - 0.5, haut + 0.05 - (haut - bas) * (k + 1) / marches, 0, 1)
            for sa, sb, wa, wb in ((s0, s1, w0 - 0.25, w0), (s0, s1, w1, w1 + 0.25), (s1, s1 + 0.25, w0 - 0.25, w1 + 0.25)):
                pave(sa, sb, wa, wb, bas - 0.5, haut + 0.15, 0, 1)  # murs de la trémie, entrée ouverte
                ws, wm, ss, sm = (wa + wb) / 2, (wa + wb) / 2, (sa + sb) / 2, (sa + sb) / 2
                long_s = sb - sa > wb - wa
                pave(*((sa, sb, wm - 0.03, wm + 0.03) if long_s else (sm - 0.03, sm + 0.03, wa, wb)), haut + 1.08, haut + 1.14, 2)
                debut, fin = (sa, sb) if long_s else (wa, wb)
                for x in np.linspace(debut + 0.05, fin - 0.05, max(2, int((fin - debut) / 1.4) + 1)):
                    pave(*((x - 0.025, x + 0.025, wm - 0.025, wm + 0.025) if long_s else (sm - 0.025, sm + 0.025, x - 0.025, x + 0.025)),
                         haut + 0.15, haut + 1.1, 2)
    maillage(col, "TREMIES", V, F, M, I)
    print("RAPPORT trémies :", nombre, "faces", len(F), flush=True)
    return nombre


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
