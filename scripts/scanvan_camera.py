"""Sans Blender : caméras ScanVan en coordonnées de scène, et recadrage d'un point réel dans la photo à 360° (EPFL / HES-SO Valais, CC BY 4.0)."""
import csv, glob, json
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent / "01_REFERENCES/scanvan_sion_2020"

def cameras(tete_json):
    """[(fichier, centre scène, matrice monde->caméra)] ; tete_json = début de omvg/sfm_data_bin.json (vues + extrinsics)."""
    t = Path(tete_json).read_text(errors="ignore")
    i, j = t.index('"extrinsics": ['), t.index('"structure": [')
    ex = json.loads(t[i + len('"extrinsics": '):j].rstrip().rstrip(","))
    pose = {e["key"]: (np.array(e["value"]["rotation"]), np.array(e["value"]["center"])) for e in ex}
    vues = json.loads((R / "dense_extrait/sfm_data.json").read_text())["views"]
    nom = {v["value"]["ptr_wrapper"]["data"]["id_pose"]: v["value"]["ptr_wrapper"]["data"]["filename"] for v in vues}
    geo = {r["filename"]: np.array([float(r["X"]) - 2594000, float(r["Y"]) - 1120000, float(r["Z"])])
           for r in csv.DictReader(open(glob.glob(str(R / "contenu/*/geodesy/*.csv"))[0]))}
    ks = [k for k in pose if nom.get(k) in geo]
    A, B = np.array([pose[k][1] for k in ks]), np.array([geo[nom[k]] for k in ks])
    a, b = A - A.mean(0), B - B.mean(0)
    U, s, Vt = np.linalg.svd(b.T @ a)
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    Q = U @ D @ Vt
    e = (s * np.diag(D)).sum() / (a ** 2).sum()
    err = np.linalg.norm(b - e * a @ Q.T, axis=1)
    print("caméras", len(ks), "échelle", round(e, 4), "écart max m", round(err.max(), 3))
    return [(nom[k], geo[nom[k]], pose[k][0] @ Q.T) for k in ks]

def pano(nom, _c={}):
    if nom not in _c:
        _c.clear()
        im = Image.open(glob.glob(str(R / "contenu/*/images" / nom))[0])
        im.draft("RGB", (3008, 1504))  # demi-taille : lecture rapide
        _c[nom] = np.asarray(im.convert("RGB"))
    return _c[nom]

def recadre(cam, cible, champ, w, h):
    """Vue perspective centrée sur cible (scène), champ horizontal en degrés."""
    nom, C, M = cam
    im = pano(nom); H, W = im.shape[:2]
    f = np.array(cible) - C; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    k = np.tan(np.radians(champ / 2))
    x, y = np.meshgrid(np.linspace(-k, k, w), np.linspace(k * h / w, -k * h / w, h))
    d = (f + x[..., None] * r + y[..., None] * u) @ M.T
    lon, lat = np.arctan2(d[..., 0], d[..., 2]), np.arctan2(-d[..., 1], np.hypot(d[..., 0], d[..., 2]))
    px = ((lon / (2 * np.pi) + .5) * W).astype(int) % W
    py = np.clip(((-lat / np.pi + .5) * H).astype(int), 0, H - 1)
    return Image.fromarray(im[py, px])
