#!/usr/bin/env python3
"""Photos de terrain -> façade visée. Sans Blender, sans réseau, ne modifie jamais les photos.

Lit l'EXIF (exiftool s'il est là, sinon Pillow, avec conversion temporaire `sips` pour le HEIC),
convertit en coordonnées de scène (LV95 - (2594000, 1120000)), lance des rayons sur les emprises
OSM (03_GEODATA/OSM_commune/batiments_tous.json) et écrit index_photos.csv + RAPPORT_PHOTOS.md.

    ~/.venvs/blender-skills/bin/python indexer_photos.py [--photos DOSSIER] [--sortie DOSSIER]

Calcul en plan (2D) : le relief et la hauteur des bâtiments ne sont pas pris en compte.
Corrections à la main facultatives : corrections.csv dans le dossier des photos,
colonnes `fichier,lat,lon,direction` (cellule vide = garder la valeur de la photo).
"""
import argparse
import csv
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
GEO = RACINE / "03_GEODATA"
EXTENSIONS = {".heic", ".heif", ".jpg", ".jpeg", ".png"}

DECLINAISON = 3.0      # degrés Est à Sion (approximation), appliquée si le cap est magnétique
PORTEE = 150.0         # m : au-delà, on considère qu'aucune façade n'est visée
FUSION_ANGLE = 12.0    # degrés : des murs presque alignés forment une seule façade
FACE, OBLIQUE = 20.0, 45.0
INCERTITUDE_GPS = 5.0  # m si la photo ne la donne pas
CARDINAUX = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]


def local(lat, lon):
    """WGS84 -> scène (même formule que 06_SCRIPTS/facades_rues.py, approximation swisstopo ~1 m)."""
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return e - 2594000, n - 1120000


# ---------------------------------------------------------------- EXIF

def nombre(v):
    try:
        v = float(v)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def exif_exiftool(chemin):
    r = subprocess.run(["exiftool", "-j", "-n", "-G0", "-Composite:GPSLatitude", "-Composite:GPSLongitude",
                        "-EXIF:GPSImgDirection", "-EXIF:GPSImgDirectionRef", "-EXIF:GPSHPositioningError",
                        "-EXIF:FocalLength", "-EXIF:FocalLengthIn35mmFormat", "-EXIF:DateTimeOriginal",
                        "-EXIF:Orientation", "-QuickTime:Rotation", "-File:ImageWidth", "-File:ImageHeight",
                        "-EXIF:ExifImageWidth", "-EXIF:ExifImageHeight", "--", str(chemin)],
                       capture_output=True, text=True)
    if not r.stdout.strip():
        raise ValueError(r.stderr.strip() or "exiftool : aucune sortie")
    brut = json.loads(r.stdout)[0]
    d = {k.split(":")[-1]: v for k, v in brut.items()}
    largeur = brut.get("File:ImageWidth") or d.get("ImageWidth") or d.get("ExifImageWidth")
    hauteur = brut.get("File:ImageHeight") or d.get("ImageHeight") or d.get("ExifImageHeight")
    return d, largeur, hauteur


def exif_pillow(chemin):
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        source = chemin
        if chemin.suffix.lower() in (".heic", ".heif"):
            source = Path(tmp) / "copie.jpg"
            subprocess.run(["sips", "-s", "format", "jpeg", str(chemin), "--out", str(source)],
                           check=True, capture_output=True)
        with Image.open(source) as im:
            x = im.getexif()
            sous, gps = x.get_ifd(0x8769), x.get_ifd(0x8825)
            largeur, hauteur = im.size

    def degres(valeur, ref):
        if not valeur:
            return None
        a, b, c = (float(v) for v in valeur)
        return (a + b / 60 + c / 3600) * (-1 if ref in ("S", "W") else 1)

    d = {"GPSLatitude": degres(gps.get(2), gps.get(1)), "GPSLongitude": degres(gps.get(4), gps.get(3)),
         "GPSImgDirection": gps.get(17), "GPSImgDirectionRef": gps.get(16), "GPSHPositioningError": gps.get(31),
         "FocalLength": sous.get(0x920A), "FocalLengthIn35mmFormat": sous.get(0xA405),
         "DateTimeOriginal": sous.get(0x9003), "Orientation": x.get(0x0112)}
    return d, largeur, hauteur


def lire_photo(chemin, avec_exiftool=True):
    d, largeur, hauteur = (exif_exiftool if avec_exiftool and shutil.which("exiftool") else exif_pillow)(chemin)
    largeur, hauteur = nombre(largeur), nombre(hauteur)
    if not largeur or not hauteur:
        raise ValueError("image illisible (dimensions introuvables)")
    orientation, rotation = nombre(d.get("Orientation")), nombre(d.get("Rotation"))
    pivot = orientation in (5, 6, 7, 8) if orientation else rotation in (90, 270)
    if pivot and largeur and hauteur:
        largeur, hauteur = hauteur, largeur
    lat, lon = nombre(d.get("GPSLatitude")), nombre(d.get("GPSLongitude"))
    if lat is None or lon is None or (abs(lat) < 1e-6 and abs(lon) < 1e-6):
        lat = lon = None
    cap = nombre(d.get("GPSImgDirection"))
    ref = str(d.get("GPSImgDirectionRef") or "").upper()[:1]
    if cap is not None:
        cap = (cap + (DECLINAISON if ref == "M" else 0)) % 360
    return {"lat": lat, "lon": lon, "cap": cap, "cap_ref": ref, "precision_gps": nombre(d.get("GPSHPositioningError")),
            "focale": nombre(d.get("FocalLength")), "f35": nombre(d.get("FocalLengthIn35mmFormat")) or None,
            "date": str(d.get("DateTimeOriginal") or ""), "largeur": largeur, "hauteur": hauteur}


def champ_horizontal(p):
    """Angle de vue horizontal en degrés d'après la focale équivalente 35 mm (diagonale 43,27 mm)."""
    f35 = p["f35"] or 26.0  # objectif principal iPhone, supposé si absent
    l, h = p["largeur"] or 3.0, p["hauteur"] or 4.0
    return 2 * math.degrees(math.atan(43.2666 * l / math.hypot(l, h) / 2 / f35))


# ---------------------------------------------------------------- bâtiments

def aire(anneau):
    x, y = anneau[:, 0], anneau[:, 1]
    return float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)) / 2


def recoller(morceaux):
    """Raboute les chemins d'une relation multipolygone en anneaux fermés."""
    reste, anneaux = [list(m) for m in morceaux if len(m) > 1], []
    while reste:
        a = reste.pop(0)
        while a[0] != a[-1]:
            for i, m in enumerate(reste):
                if m[0] == a[-1] or m[-1] == a[-1]:
                    a += (m if m[0] == a[-1] else m[::-1])[1:]
                    reste.pop(i)
                    break
            else:
                break
        anneaux.append(a)
    return anneaux


def cap_de(v):
    return math.degrees(math.atan2(v[0], v[1])) % 360


def ecart(a, b):
    return abs((a - b + 180) % 360 - 180)


def facades_anneau(a):
    """Découpe un anneau orienté en suites d'arêtes presque alignées."""
    n = len(a)
    caps = [cap_de(a[(i + 1) % n] - a[i]) for i in range(n)]
    depart = next((i for i in range(n) if ecart(caps[i], caps[i - 1]) > FUSION_ANGLE), 0)
    groupes = []
    for k in range(n):
        i = (depart + k) % n
        if groupes and ecart(caps[i], caps[groupes[-1][0]]) <= FUSION_ANGLE:
            groupes[-1].append(i)
        else:
            groupes.append([i])
    return groupes


class Ville:
    """Toutes les arêtes de murs : A, B, indice de façade ; plus la description des façades."""

    def __init__(self, chemin):
        A, B, F = [], [], []
        self.facades, self.batiments, centres = [], [], []
        for el in json.loads(Path(chemin).read_text())["elements"]:
            tags = el.get("tags", {})
            if "building" not in tags or tags["building"] == "roof":  # les abris n'ont pas de façade
                continue
            if el["type"] == "way":
                groupes = {"outer": recoller([[(g["lat"], g["lon"]) for g in el.get("geometry", [])]])}
            else:
                groupes = {role: recoller([[(g["lat"], g["lon"]) for g in m.get("geometry", []) if g]
                                           for m in el.get("members", []) if (m.get("role") or "outer") == role])
                           for role in ("outer", "inner")}
            anneaux = []
            for role, liste in groupes.items():
                for brut in liste:
                    if len(brut) < 4 or brut[0] != brut[-1]:
                        continue
                    a = np.array([local(*c) for c in brut[:-1]])
                    a = a[np.linalg.norm(a - np.roll(a, 1, axis=0), axis=1) > 0.05]
                    if len(a) < 3:
                        continue
                    # extérieur anti-horaire, cour intérieure horaire : la normale sortante est toujours (dy, -dx)
                    if (aire(a) > 0) != (role == "outer"):
                        a = a[::-1]
                    anneaux.append(a)
            if not anneaux:
                continue
            adresse = f"{tags.get('addr:street', '')} {tags.get('addr:housenumber', '')}".strip()
            bat = len(self.batiments)
            self.batiments.append({"id": f"{el['type']}/{el['id']}", "nom": tags.get("name", ""), "adresse": adresse,
                                   "anneaux": anneaux})
            centres.append(anneaux[0].mean(axis=0))
            no = 0
            for a in anneaux:
                for g in facades_anneau(a):
                    p1, p2 = a[g[0]], a[(g[-1] + 1) % len(a)]
                    d = p2 - p1
                    no += 1
                    self.facades.append({"bat": bat, "no": no, "p1": p1, "p2": p2, "milieu": (p1 + p2) / 2,
                                         "longueur": float(np.linalg.norm(d)),
                                         "cote": CARDINAUX[int((cap_de((d[1], -d[0])) + 22.5) // 45) % 8]})
                    for i in g:
                        A.append(a[i])
                        B.append(a[(i + 1) % len(a)])
                        F.append(len(self.facades) - 1)
        self.A, self.B, self.F = np.array(A), np.array(B), np.array(F)
        self.centres = np.array(centres)
        boites = [np.concatenate(b["anneaux"]) for b in self.batiments]
        self.mini = np.array([a.min(axis=0) for a in boites])
        self.maxi = np.array([a.max(axis=0) for a in boites])

    def autour(self, p, rayon):
        garde = np.linalg.norm((self.A + self.B) / 2 - p, axis=1) < rayon + 60
        return self.A[garde], self.B[garde], self.F[garde]

    def dans(self, p):
        """Indice du bâtiment contenant le point, sinon None."""
        for i in np.where(np.all((self.mini <= p) & (self.maxi >= p), axis=1))[0]:
            dedans = False
            for a in self.batiments[i]["anneaux"]:
                b = np.roll(a, -1, axis=0)
                chev = (a[:, 1] > p[1]) != (b[:, 1] > p[1])
                x = a[chev, 0] + (p[1] - a[chev, 1]) * (b[chev, 0] - a[chev, 0]) / (b[chev, 1] - a[chev, 1])
                dedans ^= bool(np.sum(x > p[0]) % 2)
            if dedans:
                return int(i)
        return None

    def sortir(self, p, u):
        """GPS tombé dans un bâtiment : sort par le côté le plus proche sur la ligne de visée (+1,5 m)."""
        i = self.dans(p)
        if i is None:
            return p, 0.0
        for dist in np.arange(0.5, 40, 0.5):
            for sens in (-1, 1):
                q = p + sens * u * (dist + 1.5)
                if self.dans(p + sens * u * dist) != i and self.dans(q) is None:
                    return q, float(dist + 1.5)
        return p, 0.0


def unite(cap):
    return np.array([math.sin(math.radians(cap)), math.cos(math.radians(cap))])


def rayon(p, cap, A, B, F):
    """Premier mur vu de face extérieure : (façade, distance, incidence en degrés) ou None."""
    if not len(A):
        return None
    u, s = unite(cap), B - A
    den = u[0] * s[:, 1] - u[1] * s[:, 0]  # < 0 : on arrive du côté extérieur
    w = A - p
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (w[:, 0] * s[:, 1] - w[:, 1] * s[:, 0]) / den
        v = (w[:, 0] * u[1] - w[:, 1] * u[0]) / den
    ok = np.where((den < -1e-9) & (t > 0.2) & (t < PORTEE) & (v >= -1e-9) & (v <= 1 + 1e-9))[0]
    if not len(ok):
        return None
    i = ok[np.argmin(t[ok])]
    incidence = math.degrees(math.acos(min(1.0, -den[i] / np.linalg.norm(s[i]))))
    return int(F[i]), float(t[i]), incidence


def vue(angle):
    return "de face" if angle <= FACE else "oblique" if angle <= OBLIQUE else "rasante"


def analyser(ville, p):
    """p : dictionnaire de lire_photo. Renvoie les champs d'analyse."""
    if p["lat"] is None:
        return {"statut": "sans GPS"}
    pos = np.array(local(p["lat"], p["lon"]))
    r = {"x": pos[0], "y": pos[1]}
    marge = min(max(p["precision_gps"] or INCERTITUDE_GPS, 2.0), 20.0)
    if np.min(np.linalg.norm(ville.centres - pos, axis=1)) > PORTEE + 100:
        return {**r, "statut": "hors zone des bâtiments"}

    if p["cap"] is None:  # on propose les façades visibles les plus proches, sans choisir
        dedans = ville.dans(pos)
        A, B, F = ville.autour(pos, 60)
        vus = {}
        for cap in range(0, 360, 2):
            h = rayon(pos, cap, A, B, F)
            if h and h[1] < 40 and (h[0] not in vus or h[1] < vus[h[0]][1]):
                vus[h[0]] = h
        cand = sorted((h for h in vus.values() if ville.facades[h[0]]["longueur"] >= 2), key=lambda h: h[1])[:5]
        note = "GPS dans un bâtiment" if dedans is not None else ""
        return {**r, "statut": "sans direction", "candidats": [(h[0], h[1]) for h in cand], "remarque": note}

    pos, deplace = ville.sortir(pos, unite(p["cap"]))
    A, B, F = ville.autour(pos, PORTEE)
    champ = champ_horizontal(p)
    demi = math.tan(math.radians(champ / 2))

    # éventail de rayons sur tout le champ de la photo
    parts, proches = {}, {}
    xs = np.linspace(-1, 1, 81)
    for x in xs:
        h = rayon(pos, p["cap"] + math.degrees(math.atan(x * demi)), A, B, F)
        if h:
            parts[h[0]] = parts.get(h[0], 0) + 1 / len(xs)
            proches[h[0]] = min(h[1], proches.get(h[0], PORTEE))
    if not parts:
        return {**r, "statut": "aucune façade dans le champ", "champ": champ}

    centre = rayon(pos, p["cap"], A, B, F)
    if centre:
        cible, dist, angle = centre
    else:  # l'axe tombe dans un vide : façade qui occupe le plus de l'image
        cible = max(parts, key=parts.get)
        f = ville.facades[cible]
        d = f["milieu"] - pos
        dist = float(np.linalg.norm(d))
        u, s = d / dist, f["p2"] - f["p1"]
        angle = math.degrees(math.acos(min(1.0, abs(u[0] * s[1] - u[1] * s[0]) / np.linalg.norm(s))))

    # stabilité : même résultat si la boussole (±15°) et le GPS (±précision) se trompent ?
    essais = []
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        q = pos + marge * np.array([dx, dy])
        if (dx or dy) and ville.dans(q) is not None:
            continue
        for dc in (-15, -7, 0, 7, 15):
            h = rayon(q, p["cap"] + dc, A, B, F)
            essais.append(h[0] if h else None)
    conf_f = sum(e == cible for e in essais) / len(essais)
    bat = ville.facades[cible]["bat"]
    conf_b = sum(e is not None and ville.facades[e]["bat"] == bat for e in essais) / len(essais)

    # part de la largeur de la façade comprise dans le champ (masquages non comptés)
    f, u = ville.facades[cible], unite(p["cap"])
    droite = np.array([u[1], -u[0]])
    pts = f["p1"] + np.linspace(0, 1, 101)[:, None] * (f["p2"] - f["p1"]) - pos
    devant, cote = pts @ u, pts @ droite
    cadre = float(np.mean((devant > 0) & (np.abs(cote) <= devant * demi)))

    px_m = (p["largeur"] or 0) / (2 * dist * demi) * math.cos(math.radians(angle))
    if deplace or conf_b < 0.5 or not centre:
        qualite = "à vérifier"
    elif angle <= FACE and conf_f >= 0.6 and cadre >= 0.8 and px_m >= 60:
        qualite = "bonne"
    elif angle <= OBLIQUE and px_m >= 30:
        qualite = "moyenne"
    else:
        qualite = "faible"
    autres = sorted(((i, s, proches[i]) for i, s in parts.items() if i != cible and s >= 0.1), key=lambda t: -t[1])
    notes = []
    if deplace:
        notes.append(f"GPS dans un bâtiment, position déplacée de {deplace:.1f} m")
    if not centre:
        notes.append("centre de l'image sans mur")
    if not p["f35"]:
        notes.append("focale inconnue (26 mm supposés)")
    if p["cap_ref"] == "M":
        notes.append(f"cap magnétique corrigé de +{DECLINAISON:g}°")
    return {**r, "x": pos[0], "y": pos[1], "statut": "façade trouvée", "facade": cible, "distance": dist,
            "angle": angle, "vue": vue(angle), "qualite": qualite, "conf_facade": conf_f, "conf_batiment": conf_b,
            "cadre": cadre, "px_m": px_m, "champ": champ, "autres": autres, "remarque": " ; ".join(notes)}


# ---------------------------------------------------------------- sorties

def rues(chemin):
    A, B, noms = [], [], []
    if Path(chemin).exists():
        for e in json.loads(Path(chemin).read_text())["elements"]:
            nom, g = e.get("tags", {}).get("name"), e.get("geometry")
            if nom and g:
                pts = [local(c["lat"], c["lon"]) for c in g]
                A += pts[:-1]
                B += pts[1:]
                noms += [nom] * (len(pts) - 1)
    return np.array(A), np.array(B), noms


def rue_proche(voies, p):
    A, B, noms = voies
    if not noms:
        return ""
    u = B - A
    t = np.clip(np.sum((p - A) * u, axis=1) / np.maximum(np.sum(u * u, axis=1), 1e-9), 0, 1)
    d = np.linalg.norm(p - A - u * t[:, None], axis=1)
    i = int(np.argmin(d))
    return noms[i] if d[i] < 30 else ""


def libelle(ville, voies, i):
    f = ville.facades[i]
    b = ville.batiments[f["bat"]]
    qui = " / ".join(x for x in (b["nom"], b["adresse"]) if x) or rue_proche(voies, f["milieu"]) or "sans adresse"
    return f"{qui} [{b['id']}] façade {f['no']} côté {f['cote']} ({f['longueur']:.1f} m)"


COLONNES = ["fichier", "date", "lat", "lon", "x_scene", "y_scene", "cap", "precision_gps_m", "focale_mm",
            "focale_35mm", "champ_h_deg", "statut", "batiment_osm", "nom", "adresse", "rue", "facade_no",
            "facade_cote", "facade_longueur_m", "facade_x1", "facade_y1", "facade_x2", "facade_y2",
            "distance_m", "angle_deg", "vue", "qualite", "confiance_facade", "confiance_batiment",
            "part_dans_cadre", "pixels_par_m", "autres_facades", "candidats", "remarque"]


def ligne(ville, voies, nom, p, a):
    def nb(v, n=1):
        return "" if v is None else f"{v:.{n}f}"

    ref = lambda i: f"{ville.batiments[ville.facades[i]['bat']]['id']}#{ville.facades[i]['no']}"
    l = dict.fromkeys(COLONNES, "")
    l.update(fichier=nom, date=p.get("date", ""), lat=nb(p.get("lat"), 7), lon=nb(p.get("lon"), 7),
             x_scene=nb(a.get("x"), 2), y_scene=nb(a.get("y"), 2), cap=nb(p.get("cap")),
             precision_gps_m=nb(p.get("precision_gps")), focale_mm=nb(p.get("focale"), 2),
             focale_35mm=nb(p.get("f35"), 0), champ_h_deg=nb(a.get("champ")), statut=a["statut"],
             remarque=a.get("remarque", ""))
    if "facade" in a:
        f = ville.facades[a["facade"]]
        b = ville.batiments[f["bat"]]
        l.update(batiment_osm=b["id"], nom=b["nom"], adresse=b["adresse"], rue=rue_proche(voies, f["milieu"]),
                 facade_no=f["no"], facade_cote=f["cote"], facade_longueur_m=nb(f["longueur"]),
                 facade_x1=nb(f["p1"][0], 2), facade_y1=nb(f["p1"][1], 2), facade_x2=nb(f["p2"][0], 2),
                 facade_y2=nb(f["p2"][1], 2), distance_m=nb(a["distance"]), angle_deg=nb(a["angle"]), vue=a["vue"],
                 qualite=a["qualite"], confiance_facade=nb(a["conf_facade"], 2),
                 confiance_batiment=nb(a["conf_batiment"], 2), part_dans_cadre=nb(a["cadre"], 2),
                 pixels_par_m=nb(a["px_m"], 0),
                 autres_facades=" | ".join(f"{ref(i)} {s:.0%} {d:.0f} m" for i, s, d in a["autres"]))
    l["candidats"] = " | ".join(f"{ref(i)} {d:.0f} m" for i, d in a.get("candidats", []))
    return l


def rapport(ville, voies, resultats):
    t = ["# Photos de terrain : quelle façade ?", "",
         "Calcul en plan d'après le GPS, la boussole et les emprises © OpenStreetMap contributors (ODbL).",
         "Le GPS et la boussole d'un téléphone se trompent : vérifier à l'œil avant de modéliser.", ""]
    compte = {}
    for _n, _p, a in resultats:
        cle = a.get("qualite", a["statut"])
        compte[cle] = compte.get(cle, 0) + 1
    t += [f"**{len(resultats)} photo(s)** : " + (", ".join(f"{k} : {v}" for k, v in compte.items()) or "aucune"), ""]
    for nom, p, a in resultats:
        t.append(f"## {nom}")
        if "facade" in a:
            t += [f"- Façade : {libelle(ville, voies, a['facade'])}",
                  f"- Distance {a['distance']:.1f} m, angle {a['angle']:.0f}° ({a['vue']}), qualité **{a['qualite']}**",
                  f"- Stabilité du choix : façade {a['conf_facade']:.0%}, bâtiment {a['conf_batiment']:.0%}."
                  f" Dans le cadre : {a['cadre']:.0%} de la largeur, environ {a['px_m']:.0f} pixels par mètre"]
            t += [f"- Aussi visible ({s:.0%} de l'image, {d:.0f} m) : {libelle(ville, voies, i)}" for i, s, d in a["autres"]]
        else:
            t.append(f"- **{a['statut']}**" + (" (voir LISEZMOI.md)" if a["statut"] in ("sans GPS", "sans direction") else ""))
            t += [f"- Candidate à {d:.0f} m : {libelle(ville, voies, i)}" for i, d in a.get("candidats", [])]
        if a.get("remarque"):
            t.append(f"- Remarque : {a['remarque']}")
        t.append("")
    meilleures = {}
    rang = {"bonne": 0, "moyenne": 1, "faible": 2, "à vérifier": 3}
    for nom, _p, a in resultats:
        if "facade" in a:
            cle = (rang[a["qualite"]], -a["px_m"])
            if a["facade"] not in meilleures or cle < meilleures[a["facade"]][0]:
                meilleures[a["facade"]] = (cle, nom, a["qualite"])
    if meilleures:
        t += ["## Meilleure photo par façade", ""]
        t += [f"- {libelle(ville, voies, i)} : {nom} ({q})" for i, (_c, nom, q) in meilleures.items()]
    return "\n".join(t) + "\n"


def corrections(dossier):
    f = dossier / "corrections.csv"
    if not f.exists():
        return {}
    with f.open(encoding="utf-8-sig", newline="") as h:
        texte = h.read()
    sep = ";" if texte.split("\n")[0].count(";") > texte.split("\n")[0].count(",") else ","
    return {l["fichier"].strip(): l for l in csv.DictReader(texte.splitlines(), delimiter=sep) if l.get("fichier")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--photos", type=Path, default=RACINE / "01_REFERENCES" / "PHOTOS_TERRAIN")
    ap.add_argument("--sortie", type=Path, default=Path(__file__).resolve().parent / "sortie")
    ap.add_argument("--batiments", type=Path, default=GEO / "OSM_commune" / "batiments_tous.json")
    ap.add_argument("--voies", type=Path, default=GEO / "Routes_fusion" / "osm_highway.json")
    ap.add_argument("--sans-exiftool", action="store_true", help="lire avec Pillow (+ sips pour le HEIC)")
    o = ap.parse_args(argv)
    fichiers = sorted(f for f in o.photos.rglob("*")
                      if f.is_file() and f.suffix.lower() in EXTENSIONS and not f.name.startswith("."))
    if not fichiers:
        print(f"Aucune photo dans {o.photos} : rien à faire.")
        return
    ville, voies, fixes = Ville(o.batiments), rues(o.voies), corrections(o.photos)
    resultats = []
    for f in fichiers:
        nom = f.relative_to(o.photos).as_posix()
        try:
            p = lire_photo(f, not o.sans_exiftool)
            c = fixes.get(nom, {})
            for cle, col in (("lat", "lat"), ("lon", "lon"), ("cap", "direction")):
                v = nombre(str(c.get(col) or "").strip().replace(",", "."))
                if v is not None:
                    p[cle] = v % 360 if cle == "cap" else v
                    if cle == "cap":
                        p["cap_ref"] = "T"
            a = analyser(ville, p)
            if nom in fixes:
                a["remarque"] = " ; ".join(x for x in (a.get("remarque"), "corrigé à la main") if x)
        except Exception as e:  # une photo illisible ne doit pas arrêter les autres
            p, a = {}, {"statut": "illisible", "remarque": str(e)[:200]}
        resultats.append((nom, p, a))
    o.sortie.mkdir(parents=True, exist_ok=True)
    with (o.sortie / "index_photos.csv").open("w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, COLONNES)
        w.writeheader()
        w.writerows(ligne(ville, voies, *r) for r in resultats)
    (o.sortie / "RAPPORT_PHOTOS.md").write_text(rapport(ville, voies, resultats), encoding="utf-8")
    print(f"{len(resultats)} photo(s) -> {o.sortie / 'index_photos.csv'} et RAPPORT_PHOTOS.md")


if __name__ == "__main__":
    main()
