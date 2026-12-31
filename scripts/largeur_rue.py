"""Largeur libre d'une rue entre les façades (emprises OSM), sans Blender. Utilisé par pavage_osm.py.
Essai seul : python3 06_SCRIPTS/largeur_rue.py   (statistiques du Grand-Pont)
© OpenStreetMap contributors (ODbL)."""
import json
import math
import statistics
from pathlib import Path

R = Path(__file__).resolve().parent.parent


def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


def murs(x0, y0, x1, y1):
    """Segments des emprises de bâtiments dans le rectangle (repère scène)."""
    s = []
    for e in json.loads((R / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
        if e["type"] != "way" or "geometry" not in e or e.get("tags", {}).get("building") in (None, "no", "roof"):
            continue
        r = [local(g["lat"], g["lon"]) for g in e["geometry"]]
        s += [(a, b) for a, b in zip(r, r[1:]) if x0 < a[0] < x1 and y0 < a[1] < y1]
    return s


def libre(x, y, dx, dy, segs, maxi):
    """Distance jusqu'à la première façade dans la direction unitaire (dx, dy) ; None si rien avant maxi."""
    d = None
    for (ax, ay), (bx, by) in segs:
        ux, uy = bx - ax, by - ay
        det = ux * dy - uy * dx
        if abs(det) < 1e-9:
            continue
        t = (ux * (ay - y) - uy * (ax - x)) / det
        s = (dx * (ay - y) - dy * (ax - x)) / det
        if 0 <= s <= 1 and 0 < t < (d or maxi):
            d = t
    return d


def largeurs(dense, segs, maxi=14.0, defaut=5.0, marge=0.15):
    """Demi-largeur (gauche, droite) à chaque point de l'axe : jusqu'à la façade. Devant une rue latérale ou une place
    (rien avant maxi), reprend la médiane des voisins : pas de pavé inventé au-delà."""
    brut = []
    for i, (x, y) in enumerate(dense):
        a, b = dense[max(i - 1, 0)], dense[min(i + 1, len(dense) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1.0
        brut.append((libre(x, y, -dy / n, dx / n, segs, maxi), libre(x, y, dy / n, -dx / n, segs, maxi)))
    sortie = []
    for i in range(len(brut)):
        w = []
        for c in (0, 1):
            v = [b[c] for b in brut[max(0, i - 4):i + 5] if b[c]]
            m = statistics.median(v) if v else defaut
            w.append(max(1.5, min(brut[i][c] or m, m + 1.5) - marge))
        sortie.append(tuple(w))
    return sortie, brut


def densifier(pts, pas=3):
    d = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) // pas))
        d += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    return d + [pts[-1]]


if __name__ == "__main__":
    for e in json.loads((R / "03_GEODATA/OSM_commune/pavage.json").read_text())["elements"]:
        if e.get("tags", {}).get("name") == "Rue du Grand-Pont":
            d = densifier([local(p["lat"], p["lon"]) for p in e["geometry"]])
            xs, ys = [p[0] for p in d], [p[1] for p in d]
            w, brut = largeurs(d, murs(min(xs) - 60, min(ys) - 60, max(xs) + 60, max(ys) + 60))
            t = sorted(a + b for a, b in w)
            print(e["id"], "points", len(d), "largeur min/médiane/max", round(t[0], 1), round(t[len(t) // 2], 1), round(t[-1], 1),
                  "| ouvertures", sum(a is None or b is None for a, b in brut))
