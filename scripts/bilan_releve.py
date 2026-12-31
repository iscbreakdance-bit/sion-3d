"""Bilan : ce qu'on a et ce qui manque, par quartier et par objet. Écrit 07_SUIVI/carte/AI_IL_MANQUE.md."""
import csv, re, glob, math, collections, unicodedata
from pathlib import Path
P = Path(__file__).resolve().parents[1]
C = P / "07_SUIVI/catalogue_assets"
zones = re.findall(r'^    \("([^"]+)", ([\d.]+), ([\d.]+), (BON|PEU|RIEN),', (P / "06_SCRIPTS/carte_releve.py").read_text(), re.M)
def lv95(lat, lon):
    p = (lat * 3600 - 169028.66) / 10000; l = (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93*l - 10938.51*l*p - 0.36*l*p*p - 44.54*l**3
    n = 1200147.07 + 308807.95*p + 3745.25*l*l + 76.63*p*p - 194.56*l*l*p + 119.79*p**3
    return e, n
def cle(t): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode())
sol = {cle(r["quartier"]): int(r["dont_facades_rues"] or 0) for r in csv.DictReader((C / "IMAGES_PAR_QUARTIER.csv").open())}
lot = collections.Counter(cle(Path(f).parent.name) for f in glob.glob(str(P / "01_REFERENCES/photos_libres_lotA_2026-12-31/*/*")))
osm = [(r["id_catalogue"], float(r["E_lv95"]), float(r["N_lv95"])) for r in csv.DictReader((C / "POSITIONS_OSM.csv").open())]
tr = glob.glob(str(P / "01_REFERENCES/scanvan_sion_2020/contenu/*/geodesy/*.csv"))
boucle = [(float(r["X"]), float(r["Y"])) for r in csv.DictReader(open(tr[0]))] if tr else []
NIV = {"RIEN": "rouge", "PEU": "orange", "BON": "vert"}
out = ["# Ce qu'on a et ce qui manque (31.12)", "",
 "**On a, pour les 31 quartiers :** la vue aérienne 2023 (© swisstopo), les bâtiments (RegBL), une fiche.", "",
 "**Par quartier** (objets = positions OpenStreetMap à moins de 300 m : on sait où ils sont, pas à quoi ils ressemblent) :", "",
 "| Quartier | Niveau | Photos de façades | Photos lot A | Vues 360° 2020 | Objets situés | Il manque surtout |", "|---|---|---|---|---|---|---|"]
for n, lat, lon, niv in sorted(zones, key=lambda z: (["RIEN", "PEU", "BON"].index(z[3]), z[0])):
    e, no = lv95(float(lat), float(lon))
    o = sum(1 for _, x, y in osm if math.dist((x, y), (e, no)) < 300)
    s = "oui" if any(math.dist(p, (e, no)) < 300 for p in boucle) else "non"
    f = sol.get(cle(n), 0)
    manque = "tout au sol : façades, objets, sols" if niv == "RIEN" else "compléter rues et devantures" if niv == "PEU" else "détails de près, mesures"
    out.append(f"| {n} | {NIV[niv]} | {f} | {lot.get(cle(n), 0)} | {s} | {o} | {manque} |")
cat = list(csv.DictReader((C / "CATALOGUE_ASSETS_SION.csv").open()))
g = collections.defaultdict(lambda: [0, []])
for r in cat:
    if r["statut"] == "référencé": g[r["categorie"]][0] += 1
    else: g[r["categorie"]][1].append(r["variante"])
out += ["", "## Par objet (catalogue de " + str(len(cat)) + " fiches)", "", "| Catégorie | Avec référence | À photographier | Lesquels |", "|---|---|---|---|"]
for k, (a, m) in sorted(g.items(), key=lambda t: -len(t[1][1])):
    out.append(f"| {k} | {a} | {len(m)} | {' ; '.join(m).replace('|', '/')} |")
out += ["", "## Manque partout", "", "- Les dimensions réelles : la plupart des fiches n'en ont pas, à mesurer sur place.",
 "- Les couleurs fiables des façades et les matériaux de près.", "- Les arrière-cours et les rues piétonnes non photographiées.",
 "- Les villages hors commune (Aproz) : objets OpenStreetMap non recensés chez nous.", "",
 "Les vues 360° (EPFL et HES-SO Valais, CC BY 4.0) montrent aussi des objets, à rapprocher des fiches « à photographier » : `../catalogue_assets/SCANVAN_ASSETS_2026-12-31.csv`."]
(P / "07_SUIVI/carte/AI_IL_MANQUE.md").write_text("\n".join(out) + "\n")
print("\n".join(out[6:40])); print("\n".join(l[:90] for l in out[40:56]))
print(sum(a for a, m in g.values()), sum(len(m) for a, m in g.values()))
