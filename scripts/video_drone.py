"""Vol « drone » au-dessus de Sion : visite les lieux l'un après l'autre. N'enregistre JAMAIS le .blend.

Usage : creneau.sh video_drone.py essai|reperes|film <dossier_images> [largeur]
  essai   : chronomètre une image par moteur de rendu (EEVEE, Cycles).
  reperes : une image par lieu (milieu de l'arc) + contrôle des obstacles sur tout le trajet.
  film    : toutes les images (celles déjà faites sont gardées) ; s'arrête avant la fin du créneau et dit combien il reste."""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import sol_bvh  # noqa: E402

T0 = time.time()
args = sys.argv[sys.argv.index("--") + 1:]
mode, dossier = args[0], Path(args[1])
LARG = int(args[2]) if len(args) > 2 else 1920
dossier.mkdir(parents=True, exist_ok=True)
FPS, ARC, TRAJ = 24, 5.0, 2.3
BUDGET = 1350  # secondes de rendu par créneau

# nom, sous-titre, centre (x, y), hauteur visée, rayon, hauteur caméra (au-dessus du sol au centre), azimut début, fin (degrés, 0 = est, 90 = nord)
LIEUX = [
    ("Sion", "La ville en 3D", (0, 150), 0, 950, 430, -125, -100),
    ("La gare CFF", "Voies, quais et trains", (-90, -440), 6, 160, 48, -125, -65),
    ("La gare routière", "Le couvert et les cars postaux", (-193, -410), 4, 85, 34, 140, 195),
    ("La Planta", "La grande place", (-275, 195), 2, 160, 62, -125, -65),
    ("Le Grand-Pont", "La vieille ville", (-20, 290), 6, 150, 80, -115, -65),
    ("La cathédrale", "Notre-Dame du Glarier", (-119, 291), 14, 130, 62, -150, -95),
    ("Valère", "La basilique et son rocher", (290, 270), 2, 240, 62, -165, -105),
    ("Tourbillon", "Le château", (482, 562), 4, 170, 55, -140, -80),
    ("Le stade de Tourbillon", "Tribunes et terrain", (1164, 211), 3, 200, 85, 150, 215),
    ("Le Rhône", "Le fleuve au sud de la ville", (560, -420), 0, 380, 140, -150, -105),
    ("Sion", "La suite arrive", (0, 100), 0, 1150, 620, -100, -80),
]

sc = bpy.context.scene
sol = sol_bvh()


def zsol(x, y):
    z = sol(x, y)
    return 500.0 if z is None else z


def doux(u):
    return u * u * (3 - 2 * u)


def arc(i, u):
    """position caméra et point visé dans l'arc du lieu i, u de 0 à 1."""
    _, _, (cx, cy), hv, r, h, a0, a1 = LIEUX[i]
    a = math.radians(a0 + (a1 - a0) * u)
    z = zsol(cx, cy)
    return Vector((cx + r * math.cos(a), cy + r * math.sin(a), z + h)), Vector((cx, cy, z + hv))


def trajet():
    """liste d'images (position, visée, numéro du lieu ou -1 pendant un déplacement)."""
    images = []
    na, nt = int(ARC * FPS), int(TRAJ * FPS)
    for i in range(len(LIEUX)):
        for k in range(na):
            images.append((*arc(i, k / (na - 1)), i))
        if i + 1 < len(LIEUX):
            (p0, b0), (p1, b1) = arc(i, 1), arc(i + 1, 0)
            vit0 = (p0 - arc(i, 1 - 1 / (na - 1))[0]) * nt
            vit1 = (arc(i + 1, 1 / (na - 1))[0] - p1) * nt
            monte = min(140.0, 0.16 * (p1 - p0).length)
            for k in range(nt):
                u = (k + 1) / (nt + 1)
                u2, u3 = u * u, u * u * u
                p = (p0 * (2 * u3 - 3 * u2 + 1) + vit0 * (u3 - 2 * u2 + u) + p1 * (-2 * u3 + 3 * u2) + vit1 * (u3 - u2))
                p.z += monte * math.sin(math.pi * u) ** 2
                p.z = max(p.z, zsol(p.x, p.y) + 45.0 * math.sin(math.pi * u))
                images.append((p, b0.lerp(b1, doux(u)), -1))
    return images


IMAGES = trajet()
r = sc.render
for a in dir(r):
    if a.startswith("use_stamp_"):
        setattr(r, a, False)
r.use_stamp = False
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 92
r.resolution_x, r.resolution_y, r.resolution_percentage = LARG, LARG * 9 // 16, 100
sc.view_settings.exposure += 0.4
cam = bpy.data.cameras.new("Drone")
cam.lens, cam.clip_start, cam.clip_end = 28, 1.0, 1e5
oc = bpy.data.objects.new("Drone", cam)
sc.collection.objects.link(oc)
sc.camera = oc


def moteur(nom):
    if nom == "eevee":
        r.engine = "BLENDER_EEVEE"
        sc.eevee.taa_render_samples = 16
    else:
        r.engine = "CYCLES"
        sc.cycles.samples = 10
        sc.cycles.use_denoising = True
        r.use_persistent_data = True
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "METAL"
        pr.get_devices()
        for d in pr.devices:
            d.use = True
        sc.cycles.device = "GPU"


def simple(co, mats_faces, mats):
    """forme simple de même encombrement : cime (cône si élancé, sinon boule à 20 faces) et tronc ; couleurs du modèle."""
    mn, mx = co.min(0), co.max(0)
    w, h = max(mx[0] - mn[0], mx[1] - mn[1]) / 2 * 0.85, mx[2] - mn[2]
    cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    ordre = np.argsort(-np.bincount(mats_faces, minlength=max(len(mats), 1)))
    feuille = mats[ordre[0]] if mats else None
    tronc = mats[ordre[1]] if len(mats) > 1 else feuille
    V, F, I = [], [], []
    t = w * 0.12
    V += [(cx - t, cy - t, mn[2]), (cx + t, cy - t, mn[2]), (cx + t, cy + t, mn[2]), (cx - t, cy + t, mn[2])]
    V += [(x, y, mn[2] + h * 0.45) for x, y, _ in V[:4]]
    for k in range(4):
        F.append((k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4))
        I.append(1)
    b0 = len(V)
    if h > 2.6 * w:  # élancé : deux cônes
        for bas, haut, ray in ((0.22, 0.72, w), (0.5, 1.0, w * 0.72)):
            b0 = len(V)
            V += [(cx + ray * math.cos(k * math.pi / 3.5), cy + ray * math.sin(k * math.pi / 3.5), mn[2] + h * bas) for k in range(7)]
            V.append((cx, cy, mn[2] + h * haut))
            for k in range(7):
                F.append((b0 + k, b0 + (k + 1) % 7, b0 + 7))
                I.append(0)
    else:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        rng = np.random.default_rng(int(h * 1000))
        for v in bm.verts:
            k = 0.82 + 0.36 * rng.random()
            V.append((cx + v.co.x * w * k, cy + v.co.y * w * k, mn[2] + h * 0.64 + v.co.z * h * 0.36 * k))
        bm.verts.index_update()
        for f in bm.faces:
            F.append(tuple(b0 + v.index for v in f.verts))
            I.append(0)
        bm.free()
    return V, F, I, [feuille, tronc]


def fusionner(nom_col):
    """EN MÉMOIRE SEULEMENT : une collection d'instances devient un maillage par modèle (modèles lourds remplacés par une forme simple)."""
    col = bpy.data.collections.get(nom_col)
    if col is None:
        return
    groupes = {}
    for o in col.all_objects:
        if o.type == "MESH" and not o.hide_render:
            groupes.setdefault((o.data, tuple(sl.material for sl in o.material_slots)), []).append(o)
    neuve = bpy.data.collections.new("FUSION_" + nom_col)
    sc.collection.children.link(neuve)
    bilan = {"reels": 0, "simples": 0, "ignores": 0, "faces": 0}
    for n_, ((me, mats), objs) in enumerate(groupes.items()):
        nv, nl, nf, ni = len(me.vertices), len(me.loops), len(me.polygons), len(objs)
        if not nf:
            continue
        co = np.empty(nv * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        mi = np.empty(nf, np.int32)
        me.polygons.foreach_get("material_index", mi)
        mats = list(mats)
        M = np.array([o.matrix_world for o in objs], np.float32)
        petit = np.median(np.linalg.norm(M[:, :3, 2], axis=1)) * np.ptp(co[:, 2]) < 1.2
        if nom_col == "46_PLANTES" and petit:
            bilan["ignores"] += ni  # petites plantes, invisibles d'en haut (et trop de mémoire)
            continue
        if nf * ni > 1_200_000:  # trop lourd tel quel
            if petit:
                bilan["ignores"] += ni  # petites plantes, invisibles d'en haut
                continue
            Vs, Fs, Is, mats = simple(co, mi, mats)
            co = np.array(Vs, np.float32)
            lv = np.array([i for f in Fs for i in f], np.int32)
            lt = np.array([len(f) for f in Fs], np.int32)
            mi = np.array(Is, np.int32)
            nv, nl, nf = len(Vs), len(lv), len(Fs)
            bilan["simples"] += ni
        else:
            lv, lt = np.empty(nl, np.int32), np.empty(nf, np.int32)
            me.loops.foreach_get("vertex_index", lv)
            me.polygons.foreach_get("loop_total", lt)
            bilan["reels"] += ni
        V = np.einsum("nij,vj->nvi", M[:, :3, :3], co) + M[:, None, :3, 3]
        m2 = bpy.data.meshes.new(f"F_{nom_col}_{n_}")
        m2.vertices.add(nv * ni)
        m2.loops.add(nl * ni)
        m2.polygons.add(nf * ni)
        m2.vertices.foreach_set("co", V.astype(np.float32).ravel())
        m2.loops.foreach_set("vertex_index", (lv[None, :] + (np.arange(ni, dtype=np.int32) * nv)[:, None]).ravel())
        lts = np.tile(lt, ni)
        m2.polygons.foreach_set("loop_start", (np.cumsum(lts) - lts).astype(np.int32))
        for mat in mats:
            m2.materials.append(mat)
        m2.polygons.foreach_set("material_index", np.tile(mi, ni))
        m2.update(calc_edges=True)
        neuve.objects.link(bpy.data.objects.new(m2.name, m2))
        bilan["faces"] += nf * ni
    col.hide_render = col.hide_viewport = True
    print("RAPPORT", nom_col, bilan)


for c_ in ("19_NATURE_MOBILIER", "46_PLANTES"):
    fusionner(c_)
print("RAPPORT fusion faite en", round(time.time() - T0), "s")
precedent = None
for k, (p, b, _) in enumerate(IMAGES):  # une clé par image : le rendu en animation garde la ville chargée
    oc.location = p
    e = (b - p).to_track_quat("-Z", "Y")
    precedent = e.to_euler("XYZ", precedent) if precedent else e.to_euler("XYZ")
    oc.rotation_euler = precedent
    oc.keyframe_insert("location", frame=k)
    oc.keyframe_insert("rotation_euler", frame=k)
r.use_persistent_data = True


def rendre(k, fichier):
    sc.frame_set(k)
    r.filepath = str(fichier)
    bpy.ops.render.render(write_still=True)


def serie(debut, fin):
    sc.frame_start, sc.frame_end = debut, fin
    r.filepath = str(dossier / "f_#####")
    r.use_overwrite, r.use_file_extension = False, True
    bpy.ops.render.render(animation=True)


temps = []
bpy.app.handlers.render_write.append(lambda *_: temps.append(time.time()))


def milieu(i):
    k = [j for j, im in enumerate(IMAGES) if im[2] == i]
    return k[len(k) // 2]


(dossier / "plan.json").write_text(json.dumps({"fps": FPS, "images": len(IMAGES), "lieux": [[l[0], l[1]] for l in LIEUX],
                                               "debuts": [min(j for j, im in enumerate(IMAGES) if im[2] == i) for i in range(len(LIEUX))],
                                               "fins": [max(j for j, im in enumerate(IMAGES) if im[2] == i) for i in range(len(LIEUX))]}, ensure_ascii=False))
print("RAPPORT images", len(IMAGES), "durée", round(len(IMAGES) / FPS, 1), "s")

if mode == "essai":
    moteur("eevee")
    sc.eevee.taa_render_samples = 8
    for f in dossier.glob("f_*.jpg"):
        f.unlink()
    k0 = milieu(4)
    temps.clear()
    t = time.time()
    serie(k0, k0 + 4)
    print("RAPPORT essai fusion 1080p première", round(temps[0] - t, 1), "s, suivantes", [round(b - a, 1) for a, b in zip(temps, temps[1:])])
    (dossier / f"f_{k0 + 4:05d}.jpg").rename(dossier / "var_fusion.jpg")
else:
    moteur((dossier / "moteur.txt").read_text().strip() if (dossier / "moteur.txt").exists() else "eevee")
    sc.eevee.taa_render_samples = 8
    if mode == "reperes":
        dg = bpy.context.evaluated_depsgraph_get()
        mauvais = {}
        for k in range(0, len(IMAGES), 6):
            p, b, i = IMAGES[k]
            d = b - p
            ok, loc, *_ = sc.ray_cast(dg, p, d.normalized(), distance=d.length)
            dessous = sc.ray_cast(dg, p, Vector((0, 0, -1)), distance=12)[0]
            if dessous or (ok and (loc - p).length < min(45.0, 0.3 * d.length)):
                mauvais.setdefault(i, []).append(k)
        for i, v in sorted(mauvais.items()):
            print("RAPPORT obstacle lieu", i, LIEUX[i][0] if i >= 0 else "(déplacement)", len(v), "images, ex.", v[:4])
        for i in range(len(LIEUX)):
            rendre(milieu(i), dossier / f"repere_{i:02d}.jpg")
        print("RAPPORT repères faits")
    else:
        manque = [k for k in range(len(IMAGES)) if not (dossier / f"f_{k:05d}.jpg").exists()]
        faites = 0
        sc.eevee.taa_render_samples = 8
        while manque and time.time() - T0 < BUDGET:
            debut = manque[0]
            fin = debut
            while fin + 1 < len(IMAGES) and fin - debut < 47 and not (dossier / f"f_{fin + 1:05d}.jpg").exists():
                fin += 1
            serie(debut, fin)
            faites += fin - debut + 1
            manque = [k for k in range(len(IMAGES)) if not (dossier / f"f_{k:05d}.jpg").exists()]
        print("RAPPORT film : faites", faites, "reste", len(manque), "en", round(time.time() - T0), "s")
