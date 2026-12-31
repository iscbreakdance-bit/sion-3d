"""Couleurs et vie au centre de Sion : façades plus chaudes et harmonisées, volets plus francs, jardinières fleuries.

Palette et fleurs INVENTÉES (embellissement), pas un relevé. Les anciennes couleurs sont notées sur chaque matériau
(« couleur_origine ») ; les jardinières sont dans la collection 58_VIE (la masquer suffit pour revenir).
  creneau.sh couleurs_vie.py essai <dossier> | enregistrer"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import couleur, credit, enregistrer, sol_bvh, sol_chaussee  # noqa: E402

ZONE = (-260, 30, 90, 390)
NOM, PART, Z = "58_VIE", 0.35, Vector((0, 0, 1))
args = sys.argv[sys.argv.index("--") + 1:]
MURS = [(0.68, 0.52, 0.28), (0.76, 0.68, 0.48), (0.66, 0.36, 0.28), (0.74, 0.48, 0.40),
        (0.44, 0.48, 0.34), (0.72, 0.46, 0.18), (0.78, 0.72, 0.60), (0.42, 0.50, 0.56)]
VOLETS = [(0.035, 0.16, 0.09), (0.28, 0.035, 0.03), (0.05, 0.12, 0.24), (0.40, 0.22, 0.05)]
VARIATION = 0.08


def teinter(nom, rgb):
    m = bpy.data.materials.get(nom)
    if not m:
        return 0
    r = next((n for n in m.node_tree.nodes if n.type == "VALTORGB"), None)
    if not r:
        return 0
    if "couleur_origine" not in m:
        m["couleur_origine"] = [*r.color_ramp.elements[0].color[:3], *r.color_ramp.elements[1].color[:3]]
    r.color_ramp.elements[0].color = (*[c * (1 - VARIATION) for c in rgb], 1)
    r.color_ramp.elements[1].color = (*[min(1, c * (1 + VARIATION)) for c in rgb], 1)
    return 1


nb_teintes = sum(teinter(f"Mur {i}", c) for i, c in enumerate(MURS))
nb_teintes += sum(teinter(f"Volet {i}", c) for i, c in enumerate(VOLETS))


def jardiniere(nom, fleur):
    """1 m de large, adossée au mur (x le long de la façade, -y vers la rue)."""
    me = bpy.data.meshes.get(nom)
    if me:
        return me
    mats = [couleur("Vie bac terre cuite", (0.35, 0.12, 0.06), 0.85), couleur("Vie feuillage", (0.05, 0.16, 0.03), 0.9),
            fleur]
    bm = bmesh.new()
    for v in bmesh.ops.create_cube(bm, size=1)["verts"]:
        v.co = Vector((v.co.x * 1.05, v.co.y * 0.2 - 0.1, v.co.z * 0.16))
    rnd = random.Random(nom)
    for mat, nb, rayon, z in ((1, 9, 0.085, 0.12), (2, 16, 0.05, 0.19)):
        for k in range(nb):
            centre = Vector((-0.47 + 0.94 * (k + rnd.random()) / nb, -0.1 + rnd.uniform(-0.09, 0.05),
                             z + rnd.uniform(-0.03, 0.05)))
            verts = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rayon * rnd.uniform(0.8, 1.2))["verts"]
            bmesh.ops.translate(bm, verts=verts, vec=centre)
            for f in {f for v in verts for f in v.link_faces}:
                f.material_index = mat
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


col = bpy.data.collections.get(NOM)
if not col:
    col = bpy.data.collections.new(NOM)
    bpy.context.scene.collection.children.link(col)
bpy.data.batch_remove(list(col.objects))  # uniquement les jardinières d'un passage précédent
modeles = [jardiniere("VIE_jardiniere_" + nom, couleur("Vie fleur " + nom, rgb, 0.7, 0.2, 8))
           for nom, rgb in (("rouge", (0.60, 0.01, 0.01)), ("rose", (0.75, 0.10, 0.28)), ("orange", (0.85, 0.28, 0.02)))]
sol = sol_chaussee(sol_bvh())
o = bpy.data.objects["Facades_fenetres_secteur"]
M = o.matrix_world
nb = 0
for f in o.data.polygons:
    if f.material_index != 0:
        continue
    pts = [M @ o.data.vertices[v].co for v in f.vertices]
    c = sum(pts, Vector()) / len(pts)
    if not (ZONE[0] < c.x < ZONE[1] and ZONE[2] < c.y < ZONE[3]):
        continue
    n = (M.to_3x3() @ f.normal)
    n = Vector((n.x, n.y, 0)).normalized()
    z0 = min(p.z for p in pts)
    g = sol(c.x + n.x * 0.8, c.y + n.y * 0.8)
    if g is None or z0 - g < 2.6:
        continue
    plan = random.Random(f"{round(c.x / 6)} {round(c.y / 6)}")  # une couleur par maison (à peu près)
    ici = random.Random(f"{c.x:.1f} {c.y:.1f} {c.z:.1f}")
    if ici.random() > PART:
        continue
    j = bpy.data.objects.new("VIE_jardiniere", modeles[plan.randrange(len(modeles))])
    j.location = Vector((c.x, c.y, z0 - 0.12)) + n * 0.16
    j.rotation_euler.z = math.atan2(n.x, -n.y)  # -y local vers la rue
    col.objects.link(j)
    nb += 1
# vêtements des passants : le noir et le gris deviennent turquoise et corail
for nom, rgb in (("PASSANT haut 5", (0.03, 0.30, 0.30)), ("PASSANT haut 6", (0.70, 0.18, 0.10))):
    m = bpy.data.materials.get(nom)
    if not m or not m.use_nodes:
        continue
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if b.inputs["Base Color"].is_linked:
        nb_teintes += teinter(nom, rgb)
    else:
        if "couleur_origine" not in m:
            m["couleur_origine"] = list(b.inputs["Base Color"].default_value)[:3]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        nb_teintes += 1
print("RAPPORT teintes", nb_teintes, "jardinières", nb, "faces par modèle", len(modeles[0].polygons), flush=True)

if args[0] == "enregistrer":
    enregistrer()
    print("RAPPORT enregistré", flush=True)
else:
    sc = bpy.context.scene
    credit(sc)
    sc.view_settings.exposure += 1.0
    cam = bpy.data.cameras.new("V")
    cam.lens = 22
    oc = bpy.data.objects.new("V", cam)
    sc.collection.objects.link(oc)
    sc.camera = oc
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples = "CPU", 10
    sc.render.resolution_x, sc.render.resolution_y = 1120, 750
    sc.render.image_settings.file_format = "JPEG"
    for nom, (a, b) in {"GP_sud_vers_nord": ((-20, 172), (-20, 230)), "LAUSANNE": ((-177, 115), (-146, 129))}.items():
        z = sol(*a)
        oc.location = (*a, z + 1.7)
        oc.rotation_euler = (Vector((*b, z + 6)) - oc.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{args[1]}/{nom}.jpg"
        bpy.ops.render.render(write_still=True)
        print("RAPPORT vue", nom, flush=True)
