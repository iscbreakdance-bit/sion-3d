"""Restaure les sommets des bâtiments déplacés à tort par corrections_audit2.py, depuis les tuiles d'origine.

Sans argument « appliquer » : essai à blanc, rien n'est enregistré.
"""
from pathlib import Path
import json
import struct
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer, sol_bvh  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BATD = ROOT / "03_GEODATA" / "Batiments_3D"
src = (ROOT / "06_SCRIPTS" / "corriger_batiments_v04.py").read_text()
exec(src[src.index("def ecef_vers_local"):src.index('terrain = bpy.data.objects')])
appliquer = "appliquer" in sys.argv
sol = sol_bvh()
objets = list(bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects)


def coords(o):
    a = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


zone = {}
for o in objets:
    if o.hide_render or o.type != "MESH":
        continue
    c = coords(o)
    if ((np.abs(c[:, 0]) < 450) & (c[:, 1] > -650) & (c[:, 1] < 550)).any():
        zone[o.name] = (o, c)
boites = {n: (c[:, :2].min(0), c[:, :2].max(0)) for n, (o, c) in zone.items()}

infos = json.loads((BATD / "origines_lv95.json").read_text())
sources = []
with tempfile.TemporaryDirectory() as tmp:
    for info in infos:
        if not (2593000 <= info["E"] <= 2595000 and 1119000 <= info["N"] <= 1121000):
            continue
        d = (BATD / "tuiles" / info["glb"].replace(".glb", ".b3dm")).read_bytes()
        h = struct.unpack_from("<4sIIIIII", d)
        debut = 28 + sum(h[3:7])
        f = Path(tmp) / info["glb"]
        f.write_bytes(d[debut:debut + struct.unpack_from("<I", d, debut + 8)[0]])
        avant = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(f))
        bpy.context.view_layer.update()
        rtc = np.array(info["rtc"])
        nouveaux = [o for o in bpy.data.objects if o not in avant]
        for o in nouveaux:
            if o.type != "MESH":
                continue
            me = o.data
            a = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", a)
            m = np.array(o.matrix_world)
            pts = ecef_vers_local(a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3] + rtc)
            me.vertices.foreach_set("co", pts.ravel())
            bm = bmesh.new()
            bm.from_mesh(me)
            vus, doubles = set(), []
            for face in bm.faces:
                cle = tuple(sorted(tuple(round(c, 2) for c in v.co) for v in face.verts))
                if cle in vus:
                    doubles.append(face)
                else:
                    vus.add(cle)
            bmesh.ops.delete(bm, geom=doubles, context="FACES")
            sources.append(np.array([v.co[:] for v in bm.verts]))
            bm.free()
        bpy.data.batch_remove(nouveaux)

total = restaures = inexpliques = 0
exact, approche = 0, 0
pris = set()
for nom, (o, c) in zone.items():
    bas, haut = boites[nom]
    choisi = None
    for i, s in enumerate(sources):
        if i in pris or len(s) != len(c):
            continue
        if np.abs(s[:, :2] - c[:, :2]).max() < 0.01:
            choisi = i
            break
    neuf = c.copy()
    if choisi is not None:
        pris.add(choisi)
        s = sources[choisi]
        diff = np.where(np.abs(s[:, 2] - c[:, 2]) > 0.003)[0]
        neuf[diff, 2] = s[diff, 2]
        for k in diff:
            g = sol(c[k, 0], c[k, 1])
            if g is None or abs(c[k, 2] - (g - 0.5)) > 0.01:
                inexpliques += 1
        exact += 1
        total += len(diff)
        restaures += len(diff)
    else:
        approche += 1
        proches = [s for s in sources if not (s[:, :2].max(0) < bas - 1).any() and not (s[:, :2].min(0) > haut + 1).any()]
        tous = np.vstack(proches)
        kd = KDTree(len(tous))
        for i, q in enumerate(tous):
            kd.insert((q[0], q[1], 0), i)
        kd.balance()
        for k, q in enumerate(c):
            zs = [tous[i][2] for _, i, _ in kd.find_range((q[0], q[1], 0), 0.01)]
            if not zs or min(abs(z - q[2]) for z in zs) < 0.003:
                continue
            total += 1
            g = sol(q[0], q[1])
            sup = [z for z in zs if g is not None and z > g + 1.2]
            if g is not None and abs(q[2] - (g - 0.5)) < 0.01 and sup:
                neuf[k, 2] = min(sup)
                restaures += 1
            else:
                inexpliques += 1
    if appliquer:
        o.data.vertices.foreach_set("co", neuf.ravel())
        o.data.update()
print("RAPPORT objets", len(zone), "exacts", exact, "approches", approche, "sources", len(sources),
      "sommets_differents", total, "restaures", restaures, "inexpliques", inexpliques, "appliquer", appliquer)
if appliquer:
    enregistrer()
