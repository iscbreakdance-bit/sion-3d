"""Diagnostic (rien enregistré) : quels rubans de route ressortent au carrefour de la Porte-Neuve / rue Ritz, et de combien.
Rendu : vue de dessus et vue à hauteur d'homme, rubans colorés par collection.
Usage : creneau.sh diag_ritz.py <dossier>"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import details_villages as dv  # noqa: E402
from commun import credit, sol_bvh  # noqa: E402

CX, CY, R = -197.0, 413.0, 45.0
TEINTES = {"05_ROUTES_SWISSTLM3D": (1, 0, 0), "36_ROUTES_FUSION": (0, 0.2, 1), "14_CHEMINS_SECTEUR": (0, 0.8, 0),
           "39_BORDURES_LIGNES": (1, 0.8, 0), "60_RUES_SCANVAN": (1, 0, 1)}

sortie = Path([a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"][0])
sol = sol_bvh()

for nom in TEINTES:
    col = bpy.data.collections.get(nom)
    for o in (col.all_objects if col else []):
        if o.type != "MESH" or not o.data.polygons:
            continue
        mw = o.matrix_world
        h = []
        for v in o.data.vertices:
            p = mw @ v.co
            if abs(p.x - CX) < R and abs(p.y - CY) < R:
                z = sol(p.x, p.y)
                if z is not None:
                    h.append(p.z - z)
        if h:
            h.sort()
            print("RAPPORT ruban", nom[:2], o.name, "sommets", len(h), "hauteur sur le sol min/médiane/max",
                  [round(h[0], 2), round(h[len(h) // 2], 2), round(h[-1], 2)], "masqué" if o.hide_render else "", flush=True)

# rugosité du terrain : écart de chaque point à la moyenne de ses voisins à 3 m
ecarts = []
for i in range(-30, 31, 2):
    for j in range(-30, 31, 2):
        x, y = CX + i, CY + j
        z = [sol(x + a, y + b) for a, b in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3))]
        if all(v is not None for v in z):
            ecarts.append(abs(z[0] - sum(z[1:]) / 4))
ecarts.sort()
print("RAPPORT terrain : bosses à 3 m (m) médiane", round(ecarts[len(ecarts) // 2], 3), "90e", round(ecarts[int(len(ecarts) * .9)], 3),
      "max", round(ecarts[-1], 3), "altitude", round(sol(CX, CY), 2), flush=True)

z0 = sol(CX, CY)
oeil = (Vector((-182.5, 419.5, sol(-182.5, 419.5) + 2.0)), Vector((-200, 411, sol(-200, 411) + 2.0)))
sol = None

for nom, rgb in TEINTES.items():
    col = bpy.data.collections.get(nom)
    if not col:
        continue
    m = bpy.data.materials.new("DIAG_" + nom)
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    sortie_mat = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    nt.links.new(e.outputs["Emission"], sortie_mat.inputs["Surface"])
    for o in col.all_objects:
        if o.type == "MESH":
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m

dv.NOM = "60_RUES_SCANVAN"
dv.BATIMENTS = (*dv.BATIMENTS, *TEINTES, "33_MOBILIER_OSM", "38_DETAILS_RUE")
dv.alleger({"ritz": ((CX, CY), 30)})
dv.vider()
sc = bpy.context.scene
credit(sc)
cam = bpy.data.cameras.new("V_diag")
oc = bpy.data.objects.new("V_diag", cam)
sc.collection.objects.link(oc)
sc.camera = oc
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples = "CPU", 12
sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "1024"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 900, 900, 100
sc.render.image_settings.file_format = "JPEG"

cam.type, cam.ortho_scale = "ORTHO", 90
oc.location, oc.rotation_euler = (CX, CY, z0 + 200), (0, 0, 0)
sc.render.filepath = str(sortie / "D_dessus.jpg")
bpy.ops.render.render(write_still=True)
cam.type, cam.lens = "PERSP", 20
oc.location = oeil[0]
oc.rotation_euler = (oeil[1] - oeil[0]).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = str(sortie / "D_oeil.jpg")
bpy.ops.render.render(write_still=True)
print("RAPPORT diagnostic terminé, rien enregistré")
print("RESULTAT=OK", flush=True)
