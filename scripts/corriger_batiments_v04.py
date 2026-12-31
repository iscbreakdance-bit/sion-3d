"""Étape 1 : replace les bâtiments officiels (axes et altitude) dans un nouveau .blend.

Cause corrigée : extraire_batiments_glb.py supprimait la rotation de chaque nœud,
ce qui couchait les volumes. Ici on garde la géométrie d'origine (ECEF) et on
convertit chaque sommet en LV95.

Usage : Blender -b SION_MODERNE_MASTER.blend --python corriger_batiments_v04.py
"""
from pathlib import Path
import json
import struct
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
BAT = ROOT / "03_GEODATA" / "Batiments_3D"
SORTIE = ROOT / "05_BLENDER" / "moderne" / "SION_V04_BATIMENTS.blend"
RAPPORT = ROOT / "07_SUIVI" / "moderne" / "batiments_v04.json"
if SORTIE.exists():
    raise FileExistsError(f"Refus d'écraser : {SORTIE}")


def ecef_vers_local(p):
    """ECEF -> LV95 (formules approchées swisstopo), relatif à l'origine de la scène."""
    a, e2 = 6378137.0, 6.69437999014e-3
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    lon = np.arctan2(y, x)
    r = np.hypot(x, y)
    lat = np.arctan2(z, r * (1 - e2))
    for _ in range(8):
        n = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
        lat = np.arctan2(z + n * e2 * np.sin(lat), r)
    h = r / np.cos(lat) - a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    la = (np.degrees(lat) * 3600 - 169028.66) / 10000
    lo = (np.degrees(lon) * 3600 - 26782.5) / 10000
    est = 2600072.37 + 211455.93*lo - 10938.51*lo*la - 0.36*lo*la**2 - 44.54*lo**3
    nord = 1200147.07 + 308807.95*la + 3745.25*lo**2 + 76.63*la**2 - 194.56*lo**2*la + 119.79*la**3
    # Les hauteurs de ces tuiles sont déjà des altitudes suisses : pas de correction géoïde
    # (avec elle, tous les bâtiments tombaient ~51 m sous le sol).
    alt = h
    return np.column_stack((est - 2594000, nord - 1120000, alt))


terrain = bpy.data.objects["SION_TERRAIN_MODERNE_10m"]
mw = terrain.matrix_world
sol = BVHTree.FromPolygons([mw @ v.co for v in terrain.data.vertices],
                           [list(f.vertices) for f in terrain.data.polygons])


def altitude_sol(x, y):
    touche = sol.ray_cast(Vector((x, y, 20000)), Vector((0, 0, -1)))[0]
    return None if touche is None else touche.z


col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
for obj in list(col.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
# Les fenêtres approximatives étaient posées sur les volumes couchés.
for obj in list(bpy.data.collections["09_FACADES_CENTRE_APPROX"].objects):
    bpy.data.objects.remove(obj, do_unlink=True)

mat = bpy.data.materials.get("Batiments — pierre claire")
infos = json.loads((BAT / "origines_lv95.json").read_text())
ecarts, tuiles, masques, retires = [], 0, 0, 0
with tempfile.TemporaryDirectory() as tmp:
    for info in infos:
        if not (2588800 <= info["E"] <= 2599700 and 1113300 <= info["N"] <= 1123200):
            continue
        d = (BAT / "tuiles" / info["glb"].replace(".glb", ".b3dm")).read_bytes()
        h = struct.unpack_from("<4sIIIIII", d)
        debut = 28 + sum(h[3:7])
        glb = d[debut:debut + struct.unpack_from("<I", d, debut + 8)[0]]
        fichier = Path(tmp) / info["glb"]
        fichier.write_bytes(glb)
        avant = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(fichier))
        nouveaux = [o for o in bpy.data.objects if o not in avant]
        bpy.context.view_layer.update()
        rtc = np.array(info["rtc"])
        for obj in [o for o in nouveaux if o.type == "MESH"]:
            me = obj.data
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            m = np.array(obj.matrix_world)
            # L'import glTF donne déjà des axes Z vers le haut = ECEF - RTC.
            pts = ecef_vers_local(co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3] + rtc)
            obj.parent = None
            obj.matrix_world.identity()
            me.vertices.foreach_set("co", pts.ravel())
            # Les normales importées ne suivent pas la transformation (toits rayés) :
            # on les supprime pour un ombrage à facettes nettes.
            if "custom_normal" in me.attributes:
                me.attributes.remove(me.attributes["custom_normal"])
            me.shade_flat()
            me.update()
            # Chaque triangle des tuiles existe en double au même endroit (rayures noires).
            bm = bmesh.new()
            bm.from_mesh(me)
            vus, doubles = set(), []
            for f in bm.faces:
                cle = tuple(sorted(tuple(round(c, 2) for c in v.co) for v in f.verts))
                if cle in vus:
                    doubles.append(f)
                else:
                    vus.add(cle)
            bmesh.ops.delete(bm, geom=doubles, context="FACES")
            bm.to_mesh(me)
            bm.free()
            retires += len(doubles)
            me.materials.clear()
            if mat:
                me.materials.append(mat)
                me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), dtype=np.int32))
            for c in list(obj.users_collection):
                c.objects.unlink(obj)
            col.objects.link(obj)
            hauteurs, hors = [], 0
            for p in pts[::25]:
                z = altitude_sol(p[0], p[1])
                if z is None:
                    hors += 1
                else:
                    hauteurs.append(p[2] - z)
            ecarts.extend(hauteurs)
            if hors > len(hauteurs):
                obj.hide_render = True
                obj.hide_set(True)
                obj["hors_emprise_terrain"] = True
                masques += 1
        for obj in [o for o in nouveaux if o.type != "MESH"]:
            bpy.data.objects.remove(obj, do_unlink=True)
        tuiles += 1
        if tuiles % 100 == 0:
            print("TUILES", tuiles, flush=True)

e = np.array(ecarts)
rapport = {
    "tuiles": tuiles,
    "objets": len(col.objects),
    "faces_en_double_retirees": retires,
    "objets_hors_terrain_masques": masques,
    "sommets_controles": len(e),
    "hauteur_sur_sol_m_percentiles_1_10_50_90_99": [round(float(v), 1) for v in np.percentile(e, [1, 10, 50, 90, 99])],
    "part_sous_sol_de_plus_de_5m": round(float((e < -5).mean()), 4),
    "part_au_dessus_de_60m": round(float((e > 60).mean()), 4),
}
RAPPORT.parent.mkdir(parents=True, exist_ok=True)
RAPPORT.write_text(json.dumps(rapport, indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(SORTIE), check_existing=False)
print("RAPPORT", json.dumps(rapport))
