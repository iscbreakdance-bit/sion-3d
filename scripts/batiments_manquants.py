"""Collection 44_BATIMENTS_OSM_MANQUANTS : immeubles présents dans OpenStreetMap mais sans volume swissBUILDINGS3D
(constructions récentes : Cour de Gare, Mayennets…). Volume droit à toit plat, hauteur = niveaux OSM x 3,1 m ; sans niveaux OSM, hauteur mesurée sur swissSURFACE3D (hauteurs_toits.py) ;
si rien n'est visible (moins de 2 m), ESTIMÉE selon l'emprise : 1 niveau sous 60 m², 2 sous 200 m², sinon 3, et listée dans immeubles_a_verifier.json.

fenêtres inventées. Cour de Gare : teintes d'après un reportage (tôle bronze, dalles béton blanc).
© contributeurs OpenStreetMap (ODbL), © swisstopo. Relançable, enregistre. Retire aussi les arbres et buissons situés dans ces volumes : à relancer après nature_mobilier.py."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, enregistrer, maillage, sol_bvh

NOM = "44_BATIMENTS_OSM_MANQUANTS"
if NOM in bpy.data.collections:
    col = bpy.data.collections[NOM]; bpy.data.batch_remove(list(col.objects))
else:
    col = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(col)
sol = sol_bvh()
bv, bf = [], []
for o in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].all_objects:
    n0 = len(bv); m = o.matrix_world
    bv.extend(m @ v.co for v in o.data.vertices); bf.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
bat = BVHTree.FromPolygons(bv, bf)

def local(lat, lon):
    p, q = (lat * 3600 - 169028.66) / 10000, (lon * 3600 - 26782.5) / 10000
    e = 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q ** 3
    n = 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p ** 3
    return Vector((e - 2594000, n - 1120000))

def aire(r): return sum(a.x * b.y - b.x * a.y for a, b in zip(r, r[1:] + r[:1])) / 2
def dedans(p, r):
    d = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: d = not d
    return d

M = [couleur("NEUF mur clair", (0.62, 0.6, 0.55), 0.85, 0.05), couleur("NEUF tôle bronze", (0.22, 0.16, 0.10), 0.55, 0.08),
     couleur("NEUF dalle béton blanc", (0.75, 0.74, 0.70), 0.9, 0.04), couleur("NEUF vitre", (0.03, 0.05, 0.08), 0.15),
     couleur("NEUF toit plat", (0.20, 0.20, 0.21), 0.95, 0.1)]
V, F, I = [], [], []
def face(pts, m):
    n = len(V); V.extend(pts); F.append(list(range(n, n + len(pts)))); I.append(m)

gare = local(46.2285, 7.3615)
fichier_h = ICI.parent / "07_SUIVI/hauteurs_toits.json"  # hauteurs_toits.py mesurer
mesures = json.loads(fichier_h.read_text()) if fichier_h.exists() else {}
fichier_v = ICI.parent / "07_SUIVI/controle_aerien.json"  # 422 emprises sans hauteur visible, regardées sur SWISSIMAGE
verdicts = json.loads(fichier_v.read_text())["batiments"] if fichier_v.exists() else {}
fichier_r = ICI.parent / "07_SUIVI/registre_batiments.json"  # étages officiels des bâtiments récents
registre = json.loads(fichier_r.read_text())["batiments"] if fichier_r.exists() else {}
liste, sans_niveau, mesures_utilisees, invisibles, emprises = [], 0, 0, [], {}
for e in json.loads((ICI.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
    if e["type"] != "way" or "geometry" not in e: continue
    t = e.get("tags", {})
    if t.get("building") in (None, "no", "roof", "ruins", "construction", "proposed", "bunker") or t.get("location") == "underground" or str(t.get("layer", "")).startswith("-"):
        continue
    verdict = verdicts.get(str(e["id"]), {}).get("verdict")
    if verdict == "absent": continue  # rien de construit sur la vue aérienne
    r = [local(g["lat"], g["lon"]) for g in e["geometry"]][:-1]
    if len(r) < 3 or abs(aire(r)) < 4: continue
    if aire(r) < 0: r.reverse()
    # points d'essai dans l'empreinte : aucun volume officiel au-dessus ni à côté
    xs, ys = [p.x for p in r], [p.y for p in r]
    essais = [Vector((min(xs) + (max(xs) - min(xs)) * (i + 0.5) / 8, min(ys) + (max(ys) - min(ys)) * (j + 0.5) / 8)) for i in range(8) for j in range(8)]
    essais = [p for p in essais if dedans(p, r)]
    essais = essais or [sum(r, Vector((0, 0))) / len(r)]
    couverts = sum(bat.ray_cast(Vector((p.x, p.y, 3000)), Vector((0, 0, -1)))[0] is not None for p in essais)
    if couverts / len(essais) > 0.15: continue
    z = [s for s in (sol(p.x, p.y) for p in r) if s is not None]
    if not z: continue
    try: niv = max(1, min(14, int(float(t["building:levels"]))))
    except (KeyError, ValueError): niv, sans_niveau = (1 if abs(aire(r)) < 60 else 2 if abs(aire(r)) < 200 else 3), sans_niveau + 1
    officiel = registre.get(str(e["id"]))
    if officiel: niv = officiel["etages"]  # prioritaire sur OSM
    z0, haut = min(z) - 0.3, max(z) + niv * 3.1 + 0.5
    c = sum(r, Vector((0, 0))) / len(r)
    # sans niveaux OSM : hauteur mesurée (swissSURFACE3D) ; rien de visible -> construit après la prise de vue, souterrain ou disparu
    mes = mesures.get(str(e["id"]))
    if mes and not officiel and "building:levels" not in t:
        if 2 <= mes["h"] <= 45:
            haut = max(sorted(z)[len(z) // 2] + mes["h"], max(z) + 2.2)
            niv, mesures_utilisees = max(1, min(14, int((haut - max(z)) / 3.1 + 0.2))), mesures_utilisees + 1
        else:
            invisibles.append({"id_osm": e["id"], "x": round(c.x), "y": round(c.y), "m2": round(abs(aire(r))), "h": mes["h"]})
    bas = verdict == "bas" or (t.get("building") == "greenhouse" and not (mes and mes["h"] >= 2))
    if bas:  # serres, garages, abris : hauteur supposée (petits abris : médiane des petits bâtiments mesurés)
        niv, haut = 1, max(sorted(z)[len(z) // 2] + verdicts.get(str(e["id"]), {}).get("h", 2.8), max(z) + 2.0)
    neuf = (c - gare).length < 200
    mur = 1 if neuf else 0
    for a, b in zip(r, r[1:] + r[:1]):
        L = (b - a).length
        if L < 0.1: continue
        u = (b - a) / L; n = Vector((u.y, -u.x))
        pt = lambda s, zz, d=0.0: (a.x + u.x * s + n.x * d, a.y + u.y * s + n.y * d, zz)
        face([pt(0, z0), pt(L, z0), pt(L, haut), pt(0, haut)], mur)
        for k in range(niv):
            zb = max(z) + k * 3.1
            if zb + 2.5 > haut: break
            if neuf: face([pt(0, zb + 2.85, 0.12), pt(L, zb + 2.85, 0.12), pt(L, zb + 3.2, 0.12), pt(0, zb + 3.2, 0.12)], 2)
            nf = int((L - 0.8) // 2.8) if abs(aire(r)) >= 60 and not bas else 0  # abris et annexes : sans fenêtres
            for i in range(nf):
                s = (L - nf * 2.8) / 2 + i * 2.8 + 0.6
                face([pt(s, zb + 0.9, 0.05), pt(s + 1.6, zb + 0.9, 0.05), pt(s + 1.6, zb + 2.5, 0.05), pt(s, zb + 2.5, 0.05)], 3)
    for tri in tessellate_polygon([[Vector((p.x, p.y, 0)) for p in r]]):
        a, b, d = (r[i] for i in tri)
        ordre = (a, b, d) if (b - a).cross(d - a) > 0 else (d, b, a)
        face([(p.x, p.y, haut) for p in ordre], 4)
    liste.append((round(c.x), round(c.y), niv, round(abs(aire(r)))))
    for i in range(int(min(xs) // 25), int(max(xs) // 25) + 1):
        for j in range(int(min(ys) // 25), int(max(ys) // 25) + 1): emprises.setdefault((i, j), []).append(r)
if F: maillage(col, "IMMEUBLES_MANQUANTS", V, F, M, I)
# arbres et buissons plantés avant ces volumes : retirés s'ils sont dans une emprise construite
sup = []
for nom, prefixes in (("19_NATURE_MOBILIER", ("arbre",)), ("46_PLANTES", ("plante_buisson",))):
    if nom not in bpy.data.collections: continue
    for o in bpy.data.collections[nom].objects:
        if o.name.split(".")[0].startswith(prefixes):
            q = o.matrix_world.translation.xy
            if any(dedans(q, r) for r in emprises.get((int(q.x // 25), int(q.y // 25)), ())): sup.append(o)
print("RAPPORT arbres et buissons retirés des volumes ajoutés", len(sup))
bpy.data.batch_remove(sup)
print("RAPPORT immeubles ajoutés", len(liste), "sans nombre de niveaux", sans_niveau, "près de la gare", sum((Vector((x, y)) - gare).length < 200 for x, y, _, _ in liste))
print("RAPPORT hauteurs mesurées appliquées", mesures_utilisees, "volumes sans hauteur visible (à vérifier)", len(invisibles))
(ICI.parent / "07_SUIVI/immeubles_a_verifier.json").write_text(json.dumps(invisibles))
(ICI.parent / "07_SUIVI/immeubles_manquants.json").write_text(json.dumps(liste))
enregistrer()
print("RAPPORT enregistré")
