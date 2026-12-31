"""Balade à hauteur de rue dans le Grand-Pont : les bâtiments montent devant la caméra, puis envol sur la ville.
N'enregistre JAMAIS le .blend. Reprend video_drone.py (allègement de la végétation) et drone_construction.py
(nœud « construction »). Usage : creneau.sh video_rues.py essai|film <dossier> [largeur]
Montage : video_drone_montage.py <dossier> <sortie.mp4>"""
import json
import math
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
_a = sys.argv[sys.argv.index("--") + 1:]
_mode = _a[0]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + ["rues", _a[1]] + _a[2:]
exec((ICI / "video_drone.py").read_text().split("precedent = None")[0])  # réglages + végétation allégée
mode = _mode

# ---------------------------------------------------------------- nœud « construction » sur les matériaux
_c = (ICI / "drone_construction.py").read_text()
_c = _c.split("# ---------- matériaux")[1].split("# ---------- trajet")[0]
_c = "# " + _c.replace('"10_VEGETATION_ORTHOPHOTO_APPROX")', '"10_VEGETATION_ORTHOPHOTO_APPROX", "34_MARQUAGES", "35_PAVAGE",\n'
                      '           "36_ROUTES_FUSION", "39_BORDURES_LIGNES", "40_LIGNES_AXE", "42_SOCLE_TERRAIN")')
LISERE, PENTE = 7.0, 2.0
exec(_c)

# Le front est recalculé à partir de la caméra elle-même : seule la caméra est animée.
ng.nodes.clear()
N = ng.nodes


def m(op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        elif x is not None:
            ng.links.new(x, n.inputs[i])
    return n.outputs[0]


geo, cd = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeCameraData")
ech = N.new("ShaderNodeVectorMath"); ech.operation = "SCALE"
ng.links.new(geo.outputs["Incoming"], ech.inputs[0]); ng.links.new(cd.outputs["View Distance"], ech.inputs["Scale"])
cpos = N.new("ShaderNodeVectorMath"); cpos.operation = "ADD"
ng.links.new(geo.outputs["Position"], cpos.inputs[0]); ng.links.new(ech.outputs[0], cpos.inputs[1])
sc_xyz, sp_xyz = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeSeparateXYZ")
ng.links.new(cpos.outputs[0], sc_xyz.inputs[0]); ng.links.new(geo.outputs["Position"], sp_xyz.inputs[0])
cy, cz, pz = sc_xyz.outputs["Y"], sc_xyz.outputs["Z"], sp_xyz.outputs["Z"]
Y0, Y1 = 191.0, 376.0
SOL0, SOL1 = zsol(-21.0, Y0), zsol(-28.5, Y1)  # la rue monte à peu près régulièrement
y_b = m("MINIMUM", m("MAXIMUM", cy, Y0), Y1)
sol_n = m("ADD", m("MULTIPLY", m("SUBTRACT", y_b, Y0), (SOL1 - SOL0) / (Y1 - Y0)), SOL0)
monte = m("MAXIMUM", m("SUBTRACT", m("SUBTRACT", cz, sol_n), 9.0), 0.0)  # envol : la portée grandit avec la hauteur
portee_n = m("ADD", m("ADD", m("MULTIPLY", m("DIVIDE", m("SUBTRACT", cy, Y0), 28.0, True), 46.0), 6.0),
             m("MULTIPLY", m("MULTIPLY", monte, monte), 0.13))
s_n = m("ADD", cd.outputs["View Z Depth"], m("MULTIPLY", m("SUBTRACT", pz, sol_n), PENTE))
fac = m("DIVIDE", m("SUBTRACT", portee_n, s_n), LISERE, True)
bord_n = m("MULTIPLY", m("MULTIPLY", fac, m("SUBTRACT", 1.0, fac)), 4.0)
sortie_n = N.new("NodeGroupOutput")
ng.links.new(fac, sortie_n.inputs["Fac"]); ng.links.new(bord_n, sortie_n.inputs["Bord"])

# ---------------------------------------------------------------- trajet (x, y, hauteur au-dessus de la rue)
dg = bpy.context.evaluated_depsgraph_get()
# axe de la rue du Grand-Pont (OSM, way 156291709)
MARCHE = [(x, y, 2.4) for x, y in ((-21.0, 191), (-24.4, 220), (-26.8, 242), (-28.5, 267), (-29.7, 276), (-34.2, 300),
                                   (-34.9, 311), (-33.6, 322), (-33.0, 332), (-30.0, 356))] + [(-28.5, 376, 6.0)]
ENVOL = [(-28.5, 376, 6.0), (-30, 405, 30.0), (-45, 445, 80.0), (-70, 485, 140.0)]
P = lambda l: [Vector((x, y, zsol(x, y) + h)) for x, y, h in l]
N_MARCHE, N_ENVOL = 24 * 24, 24 * 8
NB = N_MARCHE + N_ENVOL


def longueur(pts, f):
    """point à la fraction f de la longueur de la ligne brisée lissée (Catmull-Rom)."""
    tab = []
    n = len(pts) - 1
    for k in range(n * 40 + 1):
        x = k / 40
        i = min(int(x), n - 1)
        t = x - i
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
        tab.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    cum = [0.0]
    for a, b in zip(tab, tab[1:]):
        cum.append(cum[-1] + (b - a).length)
    cible = min(max(f, 0.0), 1.0) * cum[-1]
    j = next((i for i, v in enumerate(cum) if v >= cible), len(cum) - 1)
    return tab[j]


PM, PE = P(MARCHE), P(ENVOL)
VILLE = Vector((-90, 170, 525))


def etat(k):
    """(position, visée, portée du front en m) à l'image k."""
    if k < N_MARCHE:
        f = k / N_MARCHE
        p = longueur(PM, f)
        q = longueur(PM, min(1.0, f + 0.07))
        cap = Vector((q.x - p.x, q.y - p.y, 0))
        cap = cap.normalized() if cap.length > 0.5 else Vector((0, 1, 0))
        lacet = math.radians(24) * math.sin(f * math.pi * 5)  # regard d'un côté puis de l'autre
        cap = Vector((cap.x * math.cos(lacet) - cap.y * math.sin(lacet), cap.x * math.sin(lacet) + cap.y * math.cos(lacet), 0))
        but = p + cap * 18 + Vector((0, 0, 3.2))
        portee = 6 + 46 * doux(min(1.0, f / 0.12))
        return p, but, cap, portee
    f = (k - N_MARCHE) / (N_ENVOL - 1)
    p = longueur(PE, doux(f))
    d0, b0, cap, _ = etat(N_MARCHE - 1)
    but = b0.lerp(VILLE, doux(min(1.0, f / 0.6)))
    d = Vector((but.x - p.x, but.y - p.y, 0))
    d = d.normalized() if d.length > 1 else cap
    return p, but, d, 52 + 2200 * f ** 2


cam.lens, cam.clip_start = 21, 0.3
precedent = None
for k in range(NB):
    p, but, cap, portee = etat(k)
    e = (but - p).to_track_quat("-Z", "Y")
    precedent = e.to_euler("XYZ", precedent) if precedent else e.to_euler("XYZ")
    oc.location, oc.rotation_euler = p, precedent
    oc.keyframe_insert("location", frame=k)
    oc.keyframe_insert("rotation_euler", frame=k)

r.resolution_x, r.resolution_y = LARG, LARG * 9 // 16
r.use_persistent_data = True
moteur("eevee")
sc.eevee.taa_render_samples = 8
r.image_settings.file_format, r.image_settings.quality = "JPEG", 93


# Pendant la marche, ce qui est loin de la rue est de toute façon invisible : on le masque pour rendre plus vite.
_sol = {"01_TERRAIN_PHOTO_ACTUEL", "11_TERRAIN_NAVIGATION_LEGER", "13_TERRAIN_SECTEUR_1M", "42_SOCLE_TERRAIN"}
_axe = [longueur(PM, k / 60) for k in range(61)]


def _loin(o):
    noms = {c.name for c in _cols.get(o.name, ())}
    if noms & _sol:
        return False
    if any(n.startswith(("FUSION_", "41_", "43_")) for n in noms):
        return True
    q = [o.matrix_world @ Vector(c) for c in o.bound_box]
    x0, x1 = min(v.x for v in q), max(v.x for v in q)
    y0, y1 = min(v.y for v in q), max(v.y for v in q)
    return all(math.hypot(max(x0 - a.x, a.x - x1, 0), max(y0 - a.y, a.y - y1, 0)) > 90 for a in _axe)


_cols = {}
for _c_ in bpy.data.collections:
    for _o in _c_.objects:
        _cols.setdefault(_o.name, []).append(_c_)
_visibles = [o for o in sc.objects if o.type == "MESH" and not o.hide_render
             and not (_cols.get(o.name) and all(c.hide_render for c in _cols[o.name]))]  # collections déjà masquées : rien à faire
_masques = [o for o in _visibles if _loin(o)]
print("RAPPORT objets visibles", len(_visibles), "masqués pendant la marche", len(_masques), flush=True)


def serie(debut, fin):
    for o in _masques:
        if o.hide_render != (debut < N_MARCHE):
            o.hide_render = debut < N_MARCHE
    sc.frame_start, sc.frame_end = debut, fin
    r.filepath = str(dossier / "f_#####")
    r.use_overwrite, r.use_file_extension = False, True
    bpy.ops.render.render(animation=True)


BORNES = [0, 24 * 9, 24 * 17, N_MARCHE, NB]
(dossier / "plan.json").write_text(json.dumps({
    "fps": 24, "images": NB,
    "lieux": [["Le Grand-Pont", "La rue se construit"], ["Hôtel de Ville et Grenette", "Au cœur de la vieille ville"],
              ["Le haut du Grand-Pont", "Façade après façade"], ["Sion", "La ville entière"]],
    "debuts": BORNES[:-1], "fins": [b - 1 for b in BORNES[1:]]}, ensure_ascii=False))

if mode == "essai":
    for k in range(0, N_MARCHE, 8):  # la caméra ne doit ni traverser ni frôler un mur
        p, but = etat(k)[0], etat(min(NB - 1, k + 8))[0]
        d = but - p
        hit, loc, _, _, ob, _ = sc.ray_cast(dg, p, d.normalized(), distance=d.length + 1.0)
        if hit:
            print("RAPPORT obstacle image", k, ob.name[:40], round((loc - p).length, 1), "m", tuple(round(v) for v in p))
    for k, k2 in ((30, 30), (260, 267)):
        t = time.time()
        serie(k, k2)
        print("RAPPORT essai image", k, round(time.time() - t, 1), "s")
else:
    manque = [k for k in range(NB) if not (dossier / f"f_{k:05d}.jpg").exists()]
    while manque and time.time() - T0 < BUDGET:
        debut = fin = manque[0]
        while fin + 1 < NB and fin + 1 != N_MARCHE and fin - debut < 23 and not (dossier / f"f_{fin + 1:05d}.jpg").exists():
            fin += 1
        serie(debut, fin)
        manque = [k for k in range(NB) if not (dossier / f"f_{k:05d}.jpg").exists()]
    print("RAPPORT film : reste", len(manque), "sur", NB, "en", round(time.time() - T0), "s")
