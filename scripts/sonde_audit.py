"""Lecture seule : quels objets produisent les défauts vus par audit_pietons.py, et comment sont faites les fenêtres."""
import collections
from pathlib import Path

import bpy
from mathutils import Vector

src = (Path(__file__).resolve().parent / "audit_pietons.py").read_text()
src = src.replace("args = sys.argv[sys.argv.index(\"--\") + 1:]", "args = ['/tmp']")
exec(src[:src.index("credit(scene)")])
F = 22 / 36 * 1120


def vise(vue, liste):
    pos, cible = VUES[vue]
    x, y, z = libre(*pos, *cible)
    oeil = Vector((x, y, z + 1.7))
    q = (Vector((cible[0], cible[1], z + 6)) - oeil).to_track_quat("-Z", "Y")
    print("SONDE camera", vue, round(x, 1), round(y, 1), round(z, 1))
    for px, py in liste:  # pixels de la planche (840 de large)
        d = q @ Vector(((px / 0.75 - 560) / F, -(py / 0.75 - 375) / F, -1))
        d.normalize()
        r = scene.ray_cast(dg, oeil, d)
        if r[0]:
            o, me = r[4], r[4].data
            try:
                p = me.polygons[r[3]]
                m, nv = me.materials[p.material_index].name, len(p.vertices)
            except Exception:
                m, nv = "?", 0
            print("SONDE", vue, (px, py), o.name[:45], "|", o.users_collection[0].name, "|", m, nv,
                  "p", tuple(round(v, 1) for v in r[1]))


vise("GP_casino_vers_nord", [(600, 330), (690, 290), (770, 300), (320, 435), (590, 425), (450, 505), (520, 265), (600, 180)])
vise("PLANTA_palais", [(585, 110), (720, 150), (405, 220), (330, 220)])
for o in bpy.data.objects:
    if o.name.startswith(("Facades_fenetres", "Rues_vitrines", "Details_rue")):
        me = o.data
        c = collections.Counter()
        for p in me.polygons:
            if -60 < p.center.x < 20 and 150 < p.center.y < 380:
                c[(me.materials[p.material_index].name, len(p.vertices))] += 1
        print("ZONE", o.name, c.most_common(20))
