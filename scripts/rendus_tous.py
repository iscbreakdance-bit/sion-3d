"""Refait toutes les images de 07_SUIVI/rendus avec le crédit © swisstopo, sans rien enregistrer."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector

sortie = Path(sys.argv[-1])
sc = bpy.context.scene
r = sc.render
for a in ("date", "time", "render_time", "frame", "camera", "scene", "filename",
          "lens", "marker", "sequencer_strip", "memory", "hostname", "frame_range"):
    if hasattr(r, f"use_stamp_{a}"):
        setattr(r, f"use_stamp_{a}", False)
r.use_stamp = r.use_stamp_note = True
r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"
r.use_persistent_data = True
r.image_settings.file_format = "JPEG"
cam = bpy.data.cameras.new("V")
o = bpy.data.objects.new("V", cam)
sc.collection.objects.link(o)
sc.camera, cam.clip_end = o, 1e5
pave = [v.co.copy() for v in bpy.data.objects["CHEMINS_paves"].data.vertices]


def rue(x, y):
    return min(pave, key=lambda v: (v.x - x) ** 2 + (v.y - y) ** 2).copy()


base = sc.view_settings.exposure
filtre = [a for a in sys.argv[sys.argv.index("--") + 1:-1]]


def vue(nom, pos, but, lens, taille=(1000, 700), echantillons=20):
    if filtre and not any(nom.startswith(f) for f in filtre):
        return
    o.location, cam.lens = pos, lens
    o.rotation_euler = (Vector(but) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    r.resolution_x, r.resolution_y = taille
    sc.cycles.samples = echantillons
    # Les vues de ruelles sont à l'ombre : exposition relevée pour les vues rapprochées.
    sc.view_settings.exposure = base + (1.0 if nom.startswith(("LIEU_", "VEILLE_")) else 0.0)
    r.filepath = str(sortie / f"{nom}.jpg")
    bpy.ops.render.render(write_still=True)


def degagee(but, essais):
    dg = bpy.context.evaluated_depsgraph_get()
    for pos in essais:
        v = pos - but
        if not sc.ray_cast(dg, but, v.normalized(), distance=v.length)[0]:
            return pos
    return but + Vector((0, -6, 28))


GRAND = (1600, 900)
for nom, p, t, lens in (
    ("SION_ensemble", (-700, -900, 1350), (250, 300, 550), 40),
    ("SION_vieille_ville", (-420, -30, 700), (-60, 290, 525), 42),
    ("SION_valere", (60, 40, 690), (268, 272, 618), 55),
    ("SION_tourbillon", (640, 370, 740), (470, 555, 655), 55),
    ("SION_commune", (-2600, -3400, 3400), (300, 600, 500), 35),
):
    vue(nom, p, t, lens, GRAND, 32)
for nom, c, z, d in (("cathedrale", (-122, 296), 530, (-75, -70, 55)), ("theodule", (-150, 232), 525, (-65, -60, 45)),
                     ("hdv", (-19, 262), 525, (-55, -12, 30)), ("sorciers", (-251, 388), 520, (-45, -80, 45))):
    t = Vector((c[0], c[1], z))
    vue("MONUMENT_" + nom, t + Vector(d), t, 55)
a, b = rue(-24, 215), rue(-22, 285)
vue("MONUMENT_grandpont", a + Vector((0, 0, 3.5)), b + Vector((0, 0, 6)), 24)
a = rue(-26, 188)
vue("MONUMENT_arcades", a + Vector((0, 0, 4)), (-12, 210, a.z + 6), 22)
vue("MONUMENT_majorie", (-70, 260, 575), (35, 325, 535), 50)
vue("MONUMENT_planta", (-290, 185, 545), (-178, 200, 520), 35)

vue("LIEU_sionne", (45.4, 107.3, 543.7), (69.4, 111.3, 509.7), 30)
n = Vector((-0.96, -0.28, 0))
c = Vector((-94.4, 268.0, 519.0))
vue("LIEU_chapitre", c + n * 24 + Vector((0, 0, 11)), c + Vector((0, 0, 7)), 32)
for nom, x, y, z, nx, ny in (
    ("lausanne21", -123.8, 132.4, 512.5, -0.42, 0.91), ("lausanne23", -143.3, 111.8, 511.5, 0.91, 0.41),
    ("theatre", 90.0, 280.4, 536.7, -0.89, -0.45), ("eglise_theatres", 73.5, 277.8, 536.2, 0.89, 0.47),
    ("fresque", 81.4, 298.1, 537.4, 0.65, -0.76), ("st_theodule_droite", -100.9, 163.3, 513.8, 0.9, 0.43),
    ("st_theodule_gauche", -82.1, 145.2, 517.6, 0.81, 0.59), ("eglise_rue_a", -81.0, 261.0, 518.6, 0.28, -0.96),
    ("eglise_rue_b", -81.8, 271.8, 519.1, 0.96, 0.28), ("chateaux_a", 121.0, 352.7, 538.2, -0.57, 0.82),
    ("chateaux_b", 135.3, 369.2, 541.0, 0.46, -0.89),
):
    p, n = Vector((x, y, z)), Vector((nx, ny, 0))
    u = Vector((-ny, nx, 0))
    but = p + Vector((0, 0, 5))
    pos = degagee(but + n * 0.8, [p + n * d + u * (cote * d) + Vector((0, 0, h)) for d, cote, h in
                                  ((16, .5, 3), (14, -.5, 3), (11, .3, 6), (9, -.3, 9), (14, .3, 16), (8, 0, 22))])
    if nom == "st_theodule_gauche":  # vue aérienne légère, évite l'arbre et le mur de face
        vue("LIEU_" + nom, p + n * 26 + u * 10 + Vector((0, 0, 17)), p + Vector((0, 0, 4)), 28)
    elif nom == "eglise_rue_b":  # vue de loin, au-dessus des toits (la cour était sombre)
        vue("LIEU_" + nom, p + n * 34 + u * -8 + Vector((0, 0, 24)), p + Vector((0, 0, 3)), 30)
    else:
        vue("LIEU_" + nom, pos, but, 24)

for nom, p in (("lion", (-25, 250, 517.0)), ("soldat", (-185.7, 302.0, 519.8)), ("tanneries", (31.7, 148.4, 512.1)),
               ("porche", (117.0, 337.5, 536.8))):
    but = Vector(p) + Vector((0, 0, 1.8))
    essais = [but + Vector((-1, -14, 3.2))] if nom == "lion" else [
        but + Vector((math.cos(a * math.pi / 8) * d, math.sin(a * math.pi / 8) * d, h))
        for d, h in ((13, 6), (10, 9), (16, 14), (8, 16), (5, 22)) for a in range(16)]
    vue("VEILLE_" + nom, degagee(but, essais), but, 30)
for nom, p, t, lens in (
    ("CORR_quartier", (-60, 120, 640), (-68, 228, 515), 45), ("CORR_statue", (77, 318, 544), (77, 343, 535), 35),
    ("CORR_lettres", (292, 401, 566), (296, 420.5, 561), 45), ("CORR_sionne", (40, 95, 570), (72, 112, 510), 45),
    ("CORR_toits", (-420, -30, 700), (-60, 290, 525), 42),
):
    vue(nom, p, t, lens)
vue("OUVRAGE_stade", (1151 - 150, 214 - 190, 640), (1151, 214, 495), 40)
vue("OUVRAGE_tour", (-1905 + 60, -1300 - 70, 525), (-1905, -1300, 495), 40)
vue("PIETON_grandpont", (-21, 215, 0) if False else tuple(rue(-21, 215) + Vector((0, 0, 1.8))), tuple(rue(-20, 290) + Vector((0, 0, 3.5))), 26)
vue("GRENETTE", (-40.5, 336.5, rue(-30, 337).z + 1.7), (-25.5, 337.0, rue(-30, 337).z + 5.5), 24)
vue("GP_bornes", tuple(rue(-27, 243) + Vector((0, 0, 1.7))), tuple(rue(-21, 263) + Vector((0, 0, 1.6))), 28)
vue("GP_ouest", tuple(rue(-23, 238) + Vector((0, 0, 1.8))), tuple(rue(-34, 266) + Vector((0, 0, 5.0))), 22)
vue("GP_arcades", tuple(rue(-31, 322) + Vector((0, 0, 1.7))), tuple(rue(-23, 340) + Vector((0, 0, 1.9))), 22)
_j = [o for o in bpy.data.objects if o.name.startswith("arbre_jardin")]
if _j:
    _p = _j[len(_j) // 2].matrix_world.translation
    vue("JARDIN_arbres", (_p.x - 60, _p.y - 60, _p.z + 45), (_p.x, _p.y, _p.z + 3), 35)
vue("AJOUT_bramois", (3237 - 180, 136 - 220, 800), (3237, 136, 500), 45)
if any(f.startswith("LAMPE") for f in filtre):  # contrôle des lampadaires à losanges de la rue de Lausanne
    for i, l in enumerate([o for o in bpy.data.collections["37_LAMPADAIRES"].objects if o.name.startswith("Lampadaire_cone")][-3:]):
        but = l.location + Vector((0, 0, 3.0))
        essais = [but + Vector((math.cos(a * math.pi / 8) * d, math.sin(a * math.pi / 8) * d, h))
                  for d, h in ((7, -1.4), (5.5, -1.4), (9, -1.0), (4.5, -1.2), (6, 0.5)) for a in range(16)]
        dg = bpy.context.evaluated_depsgraph_get()  # rayon parti à 0,6 m du mât, sinon il touche le lampadaire lui-même
        libre = [p for p in essais if not sc.ray_cast(dg, but + (p - but).normalized() * 0.6, (p - but).normalized(), distance=(p - but).length - 0.6)[0]]
        print("RAPPORT positions libres", len(libre))
        vue(f"LAMPE_{i}", libre[0] if libre else essais[0], but, 24)
print("RAPPORT rendus ok")
