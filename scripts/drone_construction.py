"""Vol de drone dans Sion : la rue « se construit » devant la caméra. Rien n'est enregistré dans le .blend.

Principe : chaque matériau (sauf terrain / routes / chemins) reçoit un nœud « construction » : un point de la ville
n'est visible que s'il est assez près de la caméra, devant elle (le bas des façades apparaît avant les toits).
Au-delà, on voit le terrain nu avec la photo aérienne. Un liseré lumineux marque le front de construction.

Usage (toujours par blender.sh, un seul Blender à la fois) :
  blender.sh drone_construction.py test  <dossier>                       -> 4 images JPG de contrôle, petite taille
  blender.sh drone_construction.py video <dossier> <debut> <fin> [pas]   -> PNG v0001.png… (reprend là où il s'est arrêté)
Assemblage : sh 06_SCRIPTS/drone_construction.sh (ffmpeg + légendes).
"""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
mode, sortie = args[0], Path(args[1])
sortie.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
NB_IMAGES = 600           # 24 s à 25 i/s
AHEAD = 110.0             # le front de construction est ~110 m devant la caméra
LISERE = 14.0             # largeur du liseré (m)
PENTE = 2.0               # m de recul du front par m de hauteur : les murs montent avant les toits

# ---------- crédit sur chaque image ----------
r = sc.render
for a in ("date", "time", "render_time", "frame", "camera", "scene", "filename",
          "lens", "marker", "sequencer_strip", "memory", "hostname", "frame_range"):
    if hasattr(r, f"use_stamp_{a}"):
        setattr(r, f"use_stamp_{a}", False)
r.use_stamp = r.use_stamp_note = True
r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"

# ---------- matériaux à ne PAS toucher (terrain, routes, chemins) ----------
EXCLUES = ("01_TERRAIN_PHOTO_ACTUEL", "11_TERRAIN_NAVIGATION_LEGER", "13_TERRAIN_SECTEUR_1M",
           "05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "10_VEGETATION_ORTHOPHOTO_APPROX")
gardes = set()
for nom in EXCLUES:
    col = bpy.data.collections.get(nom)
    if col:
        for ob in col.all_objects:
            for fente in ob.material_slots:
                if fente.material:
                    gardes.add(fente.material.name)
for nom in ("CHEMINS_paves",):
    ob = bpy.data.objects.get(nom)
    if ob:
        gardes.update(f.material.name for f in ob.material_slots if f.material)

# ---------- groupe de nœuds partagé ----------
ng = bpy.data.node_groups.new("SION_CONSTRUCTION", "ShaderNodeTree")
ng.interface.new_socket("Fac", in_out="OUTPUT", socket_type="NodeSocketFloat")
ng.interface.new_socket("Bord", in_out="OUTPUT", socket_type="NodeSocketFloat")
N = ng.nodes
sortie_n = N.new("NodeGroupOutput")
pos = N.new("ShaderNodeNewGeometry")
cam_n = N.new("ShaderNodeCombineXYZ"); cam_n.name = "C"        # (cx, cy, z du sol)
dir_n = N.new("ShaderNodeCombineXYZ"); dir_n.name = "D"        # (dx, dy, PENTE)
sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"
dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
reste = N.new("ShaderNodeMath"); reste.operation = "SUBTRACT"; reste.name = "L"   # L - s
div = N.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.use_clamp = True
div.inputs[1].default_value = LISERE
inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
bord = N.new("ShaderNodeMath"); bord.operation = "MULTIPLY"
bord4 = N.new("ShaderNodeMath"); bord4.operation = "MULTIPLY"; bord4.inputs[1].default_value = 4.0
L = ng.links.new
L(pos.outputs["Position"], sub.inputs[0]); L(cam_n.outputs[0], sub.inputs[1])
L(sub.outputs[0], dot.inputs[0]); L(dir_n.outputs[0], dot.inputs[1])
L(dot.outputs["Value"], reste.inputs[1])
L(reste.outputs[0], div.inputs[0])
L(div.outputs[0], inv.inputs[1])
L(div.outputs[0], bord.inputs[0]); L(inv.outputs[0], bord.inputs[1])
L(bord.outputs[0], bord4.inputs[0])
L(div.outputs[0], sortie_n.inputs["Fac"]); L(bord4.outputs[0], sortie_n.inputs["Bord"])


def reglage(c, d, sol, devant):
    cam_n.inputs[0].default_value, cam_n.inputs[1].default_value, cam_n.inputs[2].default_value = c.x, c.y, sol
    dir_n.inputs[0].default_value, dir_n.inputs[1].default_value, dir_n.inputs[2].default_value = d.x, d.y, PENTE
    reste.inputs[0].default_value = devant


nb = 0
for mat in bpy.data.materials:
    if not mat.use_nodes or mat.name in gardes or mat.node_tree is None:
        continue
    sortie_mat = next((n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if sortie_mat is None or not sortie_mat.inputs["Surface"].links:
        continue
    src = sortie_mat.inputs["Surface"].links[0].from_socket
    t = mat.node_tree
    g = t.nodes.new("ShaderNodeGroup"); g.node_tree = ng
    tr = t.nodes.new("ShaderNodeBsdfTransparent")
    mix = t.nodes.new("ShaderNodeMixShader")
    em = t.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.55, 0.85, 1.0, 1.0)
    add = t.nodes.new("ShaderNodeAddShader")
    t.links.new(g.outputs["Fac"], mix.inputs[0])
    t.links.new(tr.outputs[0], mix.inputs[1]); t.links.new(src, mix.inputs[2])
    t.links.new(g.outputs["Bord"], em.inputs["Strength"])
    t.links.new(mix.outputs[0], add.inputs[0]); t.links.new(em.outputs[0], add.inputs[1])
    t.links.new(add.outputs[0], sortie_mat.inputs["Surface"])
    for attr, val in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED")):
        try:
            setattr(mat, attr, val)
        except (TypeError, AttributeError):
            pass
    nb += 1
print(f"RAPPORT materiaux avec construction : {nb} ; gardes : {len(gardes)}")

# ---------- trajet : le long du Grand-Pont, du sud au nord, puis cap sur Valère ----------
pave = [v.co.copy() for v in bpy.data.objects["CHEMINS_paves"].data.vertices]


def sol(x, y):
    return min(pave, key=lambda v: (v.x - x) ** 2 + (v.y - y) ** 2).z


PTS = [(-33, 95, 24), (-30, 140, 21), (-27, 188, 19), (-25, 220, 18), (-24, 255, 19), (-22, 290, 26),
       (-5, 325, 48), (45, 345, 80), (120, 350, 110)]
PTS = [Vector((x, y, sol(x, y) + h)) for x, y, h in PTS]
SOLS = [sol(p.x, p.y) for p in PTS]
VALERE = Vector((268, 272, 618))


def cr(p0, p1, p2, p3, t):
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def courbe(u):
    """u in [0,1] -> (position, altitude du sol). Spline de Catmull-Rom."""
    n = len(PTS) - 1
    x = min(max(u, 0.0), 1.0) * n
    i = min(int(x), n - 1)
    t = x - i
    P = [PTS[max(i - 1, 0)], PTS[i], PTS[i + 1], PTS[min(i + 2, n)]]
    S = [SOLS[max(i - 1, 0)], SOLS[i], SOLS[i + 1], SOLS[min(i + 2, n)]]
    return cr(*P, t), cr(*S, t)


# vitesse constante : on tabule la longueur d'arc
TAB = [courbe(k / 2000)[0] for k in range(2001)]
LONG = [0.0]
for a, b in zip(TAB, TAB[1:]):
    LONG.append(LONG[-1] + (b - a).length)


def u_de(frac):
    """fraction de la distance parcourue (adoucie au début et à la fin) -> paramètre u."""
    f = frac * frac * (3 - 2 * frac) * 0.35 + frac * 0.65
    cible = f * LONG[-1]
    lo, hi = 0, len(LONG) - 1
    while lo < hi:
        m = (lo + hi) // 2
        if LONG[m] < cible:
            lo = m + 1
        else:
            hi = m
    return lo / 2000


cam = bpy.data.cameras.new("DRONE")
o = bpy.data.objects.new("DRONE", cam)
sc.collection.objects.link(o)
sc.camera = o
cam.clip_start, cam.clip_end, cam.lens = 0.5, 1e5, 22


def image(n):
    frac = n / (NB_IMAGES - 1)
    u = u_de(frac)
    p, s = courbe(u)
    q, _ = courbe(min(u + 0.04, 1.0))
    cap = q - p
    cap.z = 0
    if cap.length < 1e-3:
        cap = Vector((1, 0, 0))
    cap.normalize()
    ahead = Vector((cap.x, cap.y, 0)) * 28 + p
    ahead.z = s + 4
    fin = max(0.0, (frac - 0.78) / 0.22)             # la fin se tourne vers Valère
    fin = fin * fin * (3 - 2 * fin)
    but = ahead.lerp(VALERE, fin)
    o.location = p
    o.rotation_euler = (but - p).to_track_quat("-Z", "Y").to_euler()
    d = Vector((but.x - p.x, but.y - p.y, 0))
    d = d.normalized() if d.length > 1e-3 else cap
    # le front part du terrain nu (avant 10 %) et reste ~AHEAD m devant la caméra
    montee = min(1.0, frac / 0.10)
    reglage(p, d, s, AHEAD * (0.15 + 0.85 * montee))
    sc.frame_set(n + 1)


sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 24
sc.render.use_persistent_data = True
sc.view_settings.exposure += 0.5
if mode == "test":
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.image_settings.file_format = "JPEG"
    for n in (0, 140, 300, 520):
        image(n)
        sc.render.filepath = str(sortie / f"test_{n:04d}.jpg")
        bpy.ops.render.render(write_still=True)
else:
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.image_settings.file_format = "PNG"
    pas = int(args[4]) if len(args) > 4 else 1
    for n in range(int(args[2]) - 1, min(int(args[3]), NB_IMAGES), pas):
        f = sortie / f"v{n + 1:04d}.png"
        if f.exists():
            continue
        image(n)
        sc.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
print("RAPPORT drone termine", mode)
