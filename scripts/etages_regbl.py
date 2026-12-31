"""Rangées de fenêtres (shader) calées sur les étages du RegBL, et teinte des murs selon l'époque. AUCUNE géométrie ajoutée.
Source : OFS, RegBL (03_GEODATA/2026-12-28_officiel/regbl/regbl_commune_sion.csv). Teintes d'époque SUPPOSÉES.
  creneau.sh etages_regbl.py essai <dossier absolu> | enregistrer
Sans Blender (appariement RegBL / emprises OSM et b3dm, rien écrit) : python3 -I etages_regbl.py
Rangées : seulement les façades « à shader » (hors secteur central, ±1000 m). Teinte : murs « Mur N » et « Batiments* »
(les murs « Mur rue », relevés sur photos, et les monuments ne changent pas). Étages ou époque inconnus : rien ne change.
Écrit deux attributs de face sur 03_BATIMENTS_OFFICIELS_3D : sion_etages (sol, hauteur d'étage, rangées), sion_epoque."""
import csv
import json
import math
import re
import struct
import sys
from collections import Counter
from pathlib import Path

try:
    import bpy
except ImportError:  # essai à blanc des lectures
    bpy = None

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))  # nécessaire avec python3 -I
from details_villages import CASE, Terrain, cases, centre, dedans, local  # noqa: E402

GEO = ICI.parent / "03_GEODATA"
REGBL = GEO / "2026-12-28_officiel" / "regbl" / "regbl_commune_sion.csv"
COL = "03_BATIMENTS_OFFICIELS_3D"
H_ETAGE = (2.2, 4.2)  # SUPPOSÉ : hauteur d'étage admise (m) ; au-delà, RegBL et volume ne concordent pas
# code d'époque : multiplicateur de la couleur du mur (SUPPOSÉ) ; 1 avant 1946, 2 1946-80, 3 1981-2000, 4 après 2000
TEINTES = {1: (1.03, 0.92, 0.78), 2: (0.90, 0.90, 0.89), 3: (1.02, 0.97, 0.90), 4: (1.10, 1.11, 1.13)}
PERIODES = {**dict.fromkeys(("8011", "8012"), 1), **dict.fromkeys(("8013", "8014", "8015"), 2),
            **dict.fromkeys(("8016", "8017", "8018", "8019"), 3), **dict.fromkeys(("8020", "8021", "8022", "8023"), 4)}


def epoque(r):
    if r["GBAUJ"]:
        a = int(r["GBAUJ"])
        return 1 if a < 1946 else 2 if a <= 1980 else 3 if a <= 2000 else 4
    return PERIODES.get(r["GBAUP"], 0)


def lire_regbl():
    """Bâtiments existants avec coordonnées ; etages = 0 ou epoque = 0 quand inconnus."""
    sortie, compte = [], Counter()
    for r in csv.DictReader(REGBL.open(encoding="utf-8")):
        if r["GSTAT"] != "1004":
            compte["non existants"] += 1
            continue
        if not r["GKODE"] or not r["GKODN"]:
            compte["sans coordonnées"] += 1
            continue
        sortie.append({"egid": r["EGID"], "x": float(r["GKODE"]) - 2594000, "y": float(r["GKODN"]) - 1120000,
                       "etages": int(r["GASTW"] or 0), "epoque": epoque(r), "aire": int(r["GAREA"] or 0)})
    compte["existants avec coordonnées"] = len(sortie)
    compte["dont étages connus"] = sum(r["etages"] > 0 for r in sortie)
    compte["dont époque connue"] = sum(r["epoque"] > 0 for r in sortie)
    return sortie, compte


def apparier(regbl, emprises):
    """emprises : [(clé, anneau, altitude)]. Chaque point RegBL va à l'emprise la plus haute qui le contient.
    Renvoie {clé: enregistrement de plus grande surface} et le décompte."""
    grille = {}
    for e in emprises:
        for c in cases(e[1]):
            grille.setdefault(c, []).append(e)
    par_cle, compte = {}, Counter()
    for r in regbl:
        c = (math.floor(r["x"] / CASE), math.floor(r["y"] / CASE))
        touche = [(z, k) for k, p, z in grille.get(c, ()) if dedans(r["x"], r["y"], p)]
        if touche:
            par_cle.setdefault(max(touche, key=lambda t: t[0])[1], []).append(r)
            compte["points dans une emprise"] += 1
        else:
            compte["points hors de toute emprise"] += 1
    sortie = {}
    for k, v in par_cle.items():
        principal = max(v, key=lambda r: (r["etages"] > 0, r["aire"]))
        if len({r["etages"] for r in v if r["etages"]}) > 1:
            compte["emprises à étages contradictoires (plus grande surface retenue)"] += 1
        sortie[k] = {**principal, "epoque": principal["epoque"] or max(r["epoque"] for r in v)}
    compte["emprises appariées"] = len(sortie)
    return sortie, compte


def cale(sol, gouttiere, etages):
    """(rangées, hauteur d'étage, combles ?) ou None si le nombre d'étages ne tient pas dans le volume."""
    h = gouttiere - sol
    for n, combles in ((etages, False), (etages - 1, True)):
        if n >= (2 if combles else 1) and H_ETAGE[0] <= h / n <= H_ETAGE[1]:
            return n, h / n, combles
    return None


def hors_secteur(x, y):
    return max(abs(x), abs(y)) > 1000


# ------------------------------------------------------------------ sans Blender

def lots_b3dm():
    """(x, y, Height) de chaque lot des tuiles retenues dans la scène (table de lot, sans décoder la géométrie)."""
    bat = GEO / "Batiments_3D"
    for i in json.loads((bat / "origines_lv95.json").read_text()):
        if not (2588800 <= i["E"] <= 2599700 and 1113300 <= i["N"] <= 1123200):
            continue
        d = (bat / "tuiles" / i["glb"].replace(".glb", ".b3dm")).read_bytes()
        h = struct.unpack_from("<4sIIIIII", d)
        debut = 28 + h[3] + h[4]
        t = json.loads(d[debut:debut + h[5]])
        for la, lo, haut in zip(t["Latitude"], t["Longitude"], t["Height"]):
            yield (*local(la, lo), haut)


def essai_a_blanc():
    regbl, compte = lire_regbl()
    print("RAPPORT RegBL", json.dumps(dict(compte), ensure_ascii=False))
    emprises = []
    for e in json.loads((GEO / "OSM_commune" / "batiments_tous.json").read_text())["elements"]:
        if e["type"] == "way" and len(e.get("geometry") or ()) >= 4 and e.get("tags", {}).get("building") not in (None, "no", "roof"):
            emprises.append((e["id"], [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1], 0))
    app, c = apparier(regbl, emprises)
    print("RAPPORT appariement OSM", len(emprises), "emprises :", json.dumps(dict(c), ensure_ascii=False))
    for nom, sel in (("hors secteur", True), ("secteur", False)):
        v = [r for r in app.values() if hors_secteur(r["x"], r["y"]) == sel]
        print(f"RAPPORT {nom} : appariés {len(v)}, étages {sum(r['etages'] > 0 for r in v)}, époque {sum(r['epoque'] > 0 for r in v)},",
              "codes", sorted(Counter(r["epoque"] for r in v).items()))
    grille = {}
    for x, y, h in lots_b3dm():
        grille.setdefault((int(x // 10), int(y // 10)), []).append((x, y, h))
    c = Counter()
    for r in regbl:
        i, j = int(r["x"] // 10), int(r["y"] // 10)
        proches = [(math.hypot(x - r["x"], y - r["y"]), h) for a in (-1, 0, 1) for b in (-1, 0, 1) for x, y, h in grille.get((i + a, j + b), ())]
        d, h = min(proches, default=(99, 0))
        if d > 8:
            c["sans lot à moins de 8 m"] += 1
            continue
        c["avec lot à moins de 8 m"] += 1
        if r["etages"]:
            n = r["etages"]
            c["hauteur totale trop faible" if h / max(1, n - 1) < H_ETAGE[0] else "hauteur totale suffisante"] += 1
    print("RAPPORT lots b3dm (contrôle grossier)", json.dumps(dict(c), ensure_ascii=False))


# ------------------------------------------------------------------ Blender

def analyser(regbl):
    """Par objet : (maillage, sion_etages [faces, 3], sion_epoque [faces]). Un bâtiment = îlot (tous objets réunis,
    car murs et toits peuvent être dans des objets distincts) redécoupé par _BATCHID s'il existe."""
    import numpy as np

    objets = [o for o in bpy.data.collections[COL].objects if o.type == "MESH" and not o.hide_render and len(o.data.polygons)]
    cos, faces, lots, nv, sans_lot = [], [], [], 0, 0
    for o in objets:
        me = o.data
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        m = np.array(o.matrix_world, dtype=np.float32)
        cos.append(co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        a = me.attributes.get("_BATCHID")
        if a is None or a.domain != "POINT":
            sans_lot += 1
            lot = [0] * len(me.vertices)
        else:
            lot = [int(d.value) for d in a.data]
        for p in me.polygons:
            v = list(p.vertices)
            faces.append(([nv + i for i in v], p.normal.z, p.area))
            lots.append(lot[v[0]])
        nv += len(me.vertices)
    co = np.concatenate(cos)
    cle = np.unique(np.round(co, 1), axis=0, return_inverse=True)[1].ravel().tolist()
    parent = list(range(max(cle) + 1))

    def racine(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for v, _, _ in faces:
        r = racine(cle[v[0]])
        for i in v[1:]:
            parent[racine(cle[i])] = r
    xyz = co.tolist()
    bats = {}
    for f, ((v, nz, aire), lot) in enumerate(zip(faces, lots)):
        bats.setdefault((racine(cle[v[0]]), lot), []).append(f)

    emprises = []
    for k, fs in bats.items():
        for f in fs:
            v, nz, _ = faces[f]
            if nz > 0.3:
                p = [tuple(xyz[i][:2]) for i in v]
                emprises.append((k, p, max(xyz[i][2] for i in v)))
    app, compte = apparier(regbl, emprises)

    utiles = {c for k in app for f in bats[k] for i in faces[f][0] for c in cases([xyz[i][:2]])}
    terrains = [Terrain(n, utiles) for n in ("01_TERRAIN_PHOTO_ACTUEL", "13_TERRAIN_SECTEUR_1M")]
    etages, epoques = np.zeros((len(faces), 3), dtype=np.float32), np.zeros(len(faces), dtype=np.float32)
    compte["bâtiments (volumes)"] = len(bats)
    compte["objets sans _BATCHID"] = sans_lot
    centres = []
    for k, r in app.items():
        fs = bats[k]
        epoques[fs] = r["epoque"]
        compte["époque appliquée" if r["epoque"] else "époque inconnue"] += 1
        pts = sorted({i for f in fs for i in faces[f][0]})
        x, y = centre([xyz[i][:2] for i in pts])
        if not hors_secteur(x, y):
            compte["secteur central : teinte seule"] += 1
            continue
        if not r["etages"]:
            compte["hors secteur : étages inconnus"] += 1
            continue
        if not any(abs(faces[f][1]) < 0.35 for f in fs):
            compte["hors secteur : toit sans murs reliés (inchangé)"] += 1
            continue
        sols = [z for i in pts[:: max(1, len(pts) // 16)]
                if (z := max((t.z(*xyz[i][:2]) for t in terrains), key=lambda a: -1e9 if a is None else a)) is not None]
        toits = sorted((min(xyz[i][2] for i in faces[f][0]), faces[f][2]) for f in fs if faces[f][1] > 0.3)
        if not sols or not toits:
            compte["hors secteur : sans sol ou sans toit"] += 1
            continue
        sol = sorted(sols)[len(sols) // 2]
        moitie, cumul = sum(a for _, a in toits) / 2, 0
        for gouttiere, a in toits:  # médiane des bas de toit pondérée par la surface
            cumul += a
            if cumul >= moitie:
                break
        c = cale(sol, gouttiere, r["etages"])
        if c is None:
            compte["hors secteur : étages incompatibles avec le volume (inchangé)"] += 1
            continue
        etages[fs] = (sol, c[1], c[0])
        compte["hors secteur : rangées calées, dont combles" if c[2] else "hors secteur : rangées calées"] += 1
        centres.append((x, y, sol))
    print("RAPPORT étages", json.dumps(dict(compte), ensure_ascii=False), flush=True)
    paquets, debut = [], 0
    for o in objets:
        n = len(o.data.polygons)
        paquets.append((o.data, etages[debut:debut + n], epoques[debut:debut + n]))
        debut += n
    return paquets, centres


def ecrire(paquets):
    for me, etages, epoques in paquets:
        for nom, genre, champ, val in (("sion_etages", "FLOAT_VECTOR", "vector", etages),
                                       ("sion_epoque", "FLOAT", "value", epoques)):
            a = me.attributes.get(nom) or me.attributes.new(nom, genre, "FACE")
            a.data.foreach_set(champ, val.ravel())
        me.update()


def calc(n, op, *entrees):
    m = n.new("ShaderNodeMath")
    m.operation = op
    return brancher(n, m, entrees)


def vec(n, op, *entrees):
    m = n.new("ShaderNodeVectorMath")
    m.operation = op
    return brancher(n, m, entrees)


def brancher(n, noeud, entrees):
    for i, v in enumerate(entrees):
        if isinstance(v, bpy.types.NodeSocket):
            n.id_data.links.new(v, noeud.inputs[i])
        elif v is not None:
            noeud.inputs[i].default_value = v
    return noeud.outputs[0]


def attribut(n, nom, sortie):
    a = n.new("ShaderNodeAttribute")
    a.attribute_name = nom
    return a.outputs[sortie]


def rangees(mat, mix):
    """Remplace la partie verticale de la grille posée par fenetres_facades_shader.py ; sans valeur, grille d'origine."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    cur, facteurs = mix.inputs["Fac"].links[0].from_node, []
    for _ in range(5):  # produit u1*u2*v1*v2*vert*hors
        if cur.type != "MATH" or cur.operation != "MULTIPLY":
            return False
        facteurs.append(cur.inputs[1].links[0].from_socket)
        dernier, cur = cur, cur.inputs[0].links[0].from_node
    hors, vert, v2, v1, u2 = facteurs
    u1 = dernier.inputs[0].links[0].from_socket
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(attribut(n, "sion_etages", "Vector"), sep.inputs[0])
    z0, h, nb = sep.outputs
    z = n.new("ShaderNodeSeparateXYZ")
    l.new(n.new("ShaderNodeNewGeometry").outputs["Position"], z.inputs[0])
    t = calc(n, "DIVIDE", calc(n, "SUBTRACT", z.outputs["Z"], z0), h)  # DIVIDE par 0 donne 0
    f = calc(n, "FRACT", t)
    cale_v = calc(n, "MULTIPLY", calc(n, "GREATER_THAN", f, 0.30), calc(n, "LESS_THAN", f, 0.78))
    cale_v = calc(n, "MULTIPLY", cale_v, calc(n, "GREATER_THAN", t, 0.0))
    cale_v = calc(n, "MULTIPLY", cale_v, calc(n, "LESS_THAN", t, nb))
    ancien = calc(n, "MULTIPLY", v1, v2)
    connu = calc(n, "GREATER_THAN", h, 0.5)
    v = calc(n, "ADD", ancien, calc(n, "MULTIPLY", connu, calc(n, "SUBTRACT", cale_v, ancien)))
    cur = u1
    for s in (u2, v, vert, hors):
        cur = calc(n, "MULTIPLY", cur, s)
    l.new(cur, mix.inputs["Fac"])
    return True


def teinter(mat, entree):
    """Couleur du mur x (1 + écart de l'époque) ; code 0 ou attribut absent : couleur inchangée."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    code = attribut(n, "sion_epoque", "Fac")
    facteur = None
    for k, t in TEINTES.items():
        d = n.new("ShaderNodeVectorMath")
        d.operation = "SCALE"
        d.inputs[0].default_value = [c - 1 for c in t]
        l.new(calc(n, "COMPARE", code, float(k), 0.5), d.inputs["Scale"])
        facteur = vec(n, "ADD", d.outputs[0], (1.0, 1.0, 1.0) if facteur is None else facteur)
    source = entree.links[0].from_socket if entree.links else tuple(entree.default_value)[:3]
    l.new(vec(n, "MULTIPLY", source, facteur), entree)


def materiaux():
    compte = Counter()
    utilises = {m for o in bpy.data.collections[COL].objects if o.type == "MESH" for m in o.data.materials if m}
    for mat in utilises:
        if not mat.use_nodes or not re.match(r"^(Mur\b|Batiments)", mat.name) or mat.name.startswith("Mur rue"):
            continue
        if mat.get("etages_regbl"):
            compte["déjà faits"] += 1
            continue
        pr = next((x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if pr is None:
            continue
        entree = pr.inputs["Base Color"]
        mix = entree.links[0].from_node if entree.links else None
        if mat.get("fenetres_shader") and mix and mix.type == "MIX_RGB" and rangees(mat, mix):
            compte["rangées"] += 1
            teinter(mat, mix.inputs["Color1"])  # le mur seulement, pas les vitres
        elif mat.get("fenetres_shader"):
            compte["structure inattendue, non touché : " + mat.name] += 1
            continue
        else:
            compte["sans fenêtres shader : teinte seule"] += 1
            teinter(mat, entree)
        compte["teintés"] += 1
        mat["etages_regbl"] = True
    print("RAPPORT matériaux", json.dumps(dict(compte), ensure_ascii=False), flush=True)


def quartiers(centres):
    """2 points de vue : bâtiment calé le plus entouré, puis le meilleur à plus de 1,5 km du premier."""
    notes = sorted(((sum(math.dist(a[:2], b[:2]) < 100 for b in centres), a) for a in centres), reverse=True)
    choix = []
    for _, a in notes:
        if all(math.dist(a[:2], b[:2]) > 1500 for b in choix):
            choix.append(a)
        if len(choix) == 2:
            break
    return choix


def vues(paquets, centres, dossier):
    import details_villages
    from mathutils import Vector

    from commun import credit

    points = quartiers(centres)
    if not points:
        raise SystemExit("RAPPORT aucun bâtiment calé : pas de rendu")
    details_villages.NOM = COL  # alleger() garde tous les bâtiments et masque le reste hors champ
    details_villages.alleger({f"Q{i}": ((x, y), 170) for i, (x, y, _) in enumerate(points, 1)})
    sc = bpy.context.scene
    credit(sc)
    cam = bpy.data.cameras.new("V_etages")
    cam.lens, cam.clip_end = 45, 20000
    oc = bpy.data.objects.new("V_etages", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 6
    sc.cycles.use_denoising = False
    sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
    sc.render.use_simplify = True
    sc.cycles.texture_limit_render = "1024"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 800, 536, 100
    sc.render.image_settings.file_format = "JPEG"

    def rendre(suffixe):
        for i, (x, y, z) in enumerate(points, 1):
            oc.location = (x, y - 170, z + 90)
            oc.rotation_euler = (Vector((x, y, z + 5)) - oc.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = f"{dossier}/Q{i}_{suffixe}.jpg"
            bpy.ops.render.render(write_still=True)
            print("RAPPORT vue", sc.render.filepath, flush=True)

    rendre("avant")
    ecrire(paquets)
    materiaux()
    rendre("apres")


def principal():
    if bpy is None:
        essai_a_blanc()
        return
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not (args[:1] == ["enregistrer"] or (args[:1] == ["essai"] and len(args) == 2 and Path(args[1]).is_absolute())):
        raise SystemExit("usage : etages_regbl.py essai <dossier absolu> | enregistrer")
    regbl, compte = lire_regbl()
    print("RAPPORT RegBL", json.dumps(dict(compte), ensure_ascii=False), flush=True)
    paquets, centres = analyser(regbl)
    if args[0] == "enregistrer":
        ecrire(paquets)
        materiaux()
        from commun import enregistrer
        enregistrer()
        print("RAPPORT enregistré", flush=True)
    else:
        Path(args[1]).mkdir(parents=True, exist_ok=True)
        vues(paquets, centres, args[1])
        print("RAPPORT essai terminé, rien enregistré", flush=True)


if __name__ == "__main__":
    principal()
