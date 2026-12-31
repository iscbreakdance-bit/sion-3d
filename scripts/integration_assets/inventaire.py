"""Lit des .glb/.gltf (et liste les .fbx) SANS les modifier, et écrit catalogue_assets.csv avec les réglages Unreal conseillés.
Usage : python3 inventaire.py <fichier ou dossier>…          Les colonnes « importer » et « nanite » se corrigent à la main."""
import csv, hashlib, json, struct, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
EXCLUS = ("_archive", "archive_", "/backup/")
COL = ["importer", "id", "categorie", "fichier", "mo", "triangles", "largeur_m", "profondeur_m", "hauteur_m", "materiaux",
       "textures", "squelette", "animations", "nanite", "collision", "tex_max", "alerte"]


def lire_gltf(p):
    if p.suffix.lower() == ".glb":
        with p.open("rb") as f:
            magic, _, _ = struct.unpack("<4sII", f.read(12))
            n, typ = struct.unpack("<I4s", f.read(8))
            if magic != b"glTF" or typ != b"JSON":
                raise ValueError("GLB illisible")
            return json.loads(f.read(n))
    return json.loads(p.read_text(encoding="utf-8"))


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def locale(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + l] for c in range(4)] for l in range(4)]
    x, y, z, w = n.get("rotation", (0, 0, 0, 1)); s = n.get("scale", (1, 1, 1)); t = n.get("translation", (0, 0, 0))
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)] + [[0, 0, 0, 1]]


def mesurer(g):
    """triangles et boîte englobante (mètres, repère glTF Y vers le haut), nœuds compris."""
    acc, tris, lo, hi = g.get("accessors", []), 0, [1e30] * 3, [-1e30] * 3
    noeuds = g.get("nodes", [])
    def visiter(i, parent):
        nonlocal tris
        n = noeuds[i]; m = mat_mul(parent, locale(n))
        if "mesh" in n:
            for pr in g["meshes"][n["mesh"]]["primitives"]:
                a = acc[pr["attributes"]["POSITION"]]
                k = acc[pr["indices"]]["count"] if "indices" in pr else a["count"]
                mode = pr.get("mode", 4)
                tris += k // 3 if mode == 4 else max(k - 2, 0) if mode in (5, 6) else 0
                for c in range(8):
                    v = [a["max" if c >> d & 1 else "min"][d] for d in range(3)] + [1]
                    for d in range(3):
                        val = sum(m[d][j] * v[j] for j in range(4)); lo[d] = min(lo[d], val); hi[d] = max(hi[d], val)
        for e in n.get("children", []):
            visiter(e, m)
    identite = [[float(i == j) for j in range(4)] for i in range(4)]
    scenes = g.get("scenes") or [{"nodes": range(len(noeuds))}]
    for i in scenes[g.get("scene", 0)]["nodes"]:
        visiter(i, identite)
    return tris, [hi[d] - lo[d] if hi[d] >= lo[d] else 0 for d in range(3)]


def ligne(p):
    ident = "".join(c if c.isascii() and c.isalnum() else "_" for c in p.stem).strip("_")
    l = dict.fromkeys(COL, ""); l.update(importer="oui", id=ident, categorie=p.parent.name, fichier=str(p), mo=round(p.stat().st_size / 1e6, 1))
    if p.suffix.lower() == ".fbx":
        anime = p.stem.upper().startswith("SK_") or "anim" in p.stem.lower()
        l.update(squelette="oui" if anime else "", nanite="non" if anime else "oui", collision="aucune" if anime else "boite",
                 tex_max=2048, alerte="FBX : contenu non lu, à vérifier après import")
        return l
    g = lire_gltf(p)
    tris, (x, y, z) = mesurer(g)
    squelette = bool(g.get("skins"))
    transparent = any(m.get("alphaMode") == "BLEND" for m in g.get("materials", []))
    alertes = []
    if tris > 500_000: alertes.append("très lourd : vérifier la mémoire, prévoir une version allégée")
    if max(x, y, z) > 500 or 0 < max(x, y, z) < 0.05: alertes.append("échelle douteuse")
    if squelette: alertes.append("squelette : import en maillage animé, sans Nanite")
    if transparent: alertes.append("transparence : sans Nanite")
    l.update(triangles=tris, largeur_m=round(x, 2), profondeur_m=round(z, 2), hauteur_m=round(y, 2),
             materiaux=len(g.get("materials", [])), textures=len(g.get("images", [])), squelette="oui" if squelette else "non",
             animations=len(g.get("animations", [])), nanite="non" if squelette or transparent or tris < 2000 else "oui",
             collision="aucune" if squelette else "boite", tex_max=2048, alerte=" ; ".join(alertes))
    return l


if __name__ == "__main__":
    fichiers = []
    for a in map(Path, sys.argv[1:]):
        trouves = [a] if a.is_file() else sorted(a.rglob("*"))
        fichiers += [f.resolve() for f in trouves if f.suffix.lower() in (".glb", ".gltf", ".fbx")
                     and not any(e in str(f).lower() for e in EXCLUS)]
    if not fichiers:
        raise SystemExit("aucun .glb, .gltf ou .fbx trouvé")
    fichiers = list(dict.fromkeys(fichiers))
    # un .fbx qui a un jumeau .glb (même dossier, même nom) n'est pas repris : le .glb est lisible et garde ses matériaux
    jumeaux = {f.with_suffix("") for f in fichiers if f.suffix.lower() == ".glb"}
    fichiers = [f for f in fichiers if not (f.suffix.lower() == ".fbx" and f.with_suffix("") in jumeaux)]
    lignes, vus, empreintes = [], {}, {}
    for f in fichiers:
        try:
            l = ligne(f)
        except Exception as e:  # fichier abîmé : on le note, on continue
            l = dict.fromkeys(COL, ""); l.update(importer="non", id=f.stem, fichier=str(f), alerte=f"illisible : {e}")
        with f.open("rb") as s:
            h = hashlib.file_digest(s, "sha256").hexdigest()
        if f.parent.name.lower().startswith("essai"):
            l.update(importer="non", alerte="sortie d'essai : cocher à la main si voulue")
        if h in empreintes:
            l.update(importer="non", alerte="copie identique de " + empreintes[h])
        empreintes.setdefault(h, f.name)
        vus[l["id"]] = vus.get(l["id"], 0) + 1
        if vus[l["id"]] > 1: l["id"] += f"_{vus[l['id']]}"
        lignes.append(l)
    with (ICI / "catalogue_assets.csv").open("w", newline="", encoding="utf-8") as s:
        w = csv.DictWriter(s, COL); w.writeheader(); w.writerows(lignes)
    for l in lignes:
        print(l["id"], l["mo"], "Mo", l["triangles"], "tri", l["largeur_m"], l["profondeur_m"], l["hauteur_m"], "nanite", l["nanite"], l["alerte"])
