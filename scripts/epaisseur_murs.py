"""Épaisseur des murs/toits des bâtiments officiels (03_BATIMENTS_OFFICIELS_3D).
Non destructif : 2 modificateurs par bâtiment (EPAISSEUR_Weld puis EPAISSEUR_Solid, épaisseur vers l'intérieur,
surface extérieure inchangée). Seule modification de maillage : retournement des faces dont la normale pointe
vers l'intérieur (orientation corrigée sur une copie soudée, la forme ne change pas).
Usage : epaisseur_murs.py [enregistrer] <dossier rendus>   (sans 'enregistrer' : rien n'est sauvegardé)"""
import sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent))
from commun import enregistrer

EPAISSEUR = 0.40
sauver = "enregistrer" in sys.argv
sortie = Path(sys.argv[-1]); sortie.mkdir(parents=True, exist_ok=True)
col = bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"]
n_obj = n_flip_obj = n_flip = n_deja = n_ignore = 0
for o in col.objects:
    if o.type != "MESH" or len(o.data.polygons) == 0: n_ignore += 1; continue
    if "EPAISSEUR_Solid" in o.modifiers: n_deja += 1; continue
    me = o.data
    # orientation : copie soudée, recalcul cohérent, comparaison avec l'orientation d'origine
    bm = bmesh.new(); bm.from_mesh(me)
    idx = bm.faces.layers.int.new("orig")
    for i, f in enumerate(bm.faces): f[idx] = i
    avant = {f[idx]: f.normal.copy() for f in bm.faces}
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    a_retourner = [f[idx] for f in bm.faces if f.normal.dot(avant[f[idx]]) < 0]
    bm.free()
    if a_retourner:
        bm2 = bmesh.new(); bm2.from_mesh(me); bm2.faces.ensure_lookup_table()
        bmesh.ops.reverse_faces(bm2, faces=[bm2.faces[i] for i in a_retourner])
        bm2.to_mesh(me); bm2.free(); me.update()
        n_flip_obj += 1; n_flip += len(a_retourner)
    w = o.modifiers.new("EPAISSEUR_Weld", "WELD"); w.merge_threshold = 0.01
    s = o.modifiers.new("EPAISSEUR_Solid", "SOLIDIFY")
    s.solidify_mode = "NON_MANIFOLD"; s.nonmanifold_thickness_mode = "CONSTRAINTS"
    s.thickness = EPAISSEUR; s.offset = -1.0; s.use_even_offset = True; s.use_rim = True
    n_obj += 1
print("RAPPORT murs objets", n_obj, "deja", n_deja, "ignores", n_ignore, "objets_retournes", n_flip_obj, "faces_retournees", n_flip)
# garde-fou : si le résultat dépasse la boîte d'origine de plus de 1,5 m, on retire les modificateurs de cet objet
dg0 = bpy.context.evaluated_depsgraph_get()
def boite(me_or_obj_vertices):
    xs = [v.x for v in me_or_obj_vertices]; return xs
retires, repares = [], []
def depasse(o):
    """Vrai si le bâtiment évalué dépasse de plus de 1,5 m la boîte de son maillage BRUT (sommets d'origine)."""
    me = o.data
    mn0 = Vector((min(v.co.x for v in me.vertices), min(v.co.y for v in me.vertices), min(v.co.z for v in me.vertices)))
    mx0 = Vector((max(v.co.x for v in me.vertices), max(v.co.y for v in me.vertices), max(v.co.z for v in me.vertices)))
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mn1 = Vector((min(c[0] for c in oe.bound_box), min(c[1] for c in oe.bound_box), min(c[2] for c in oe.bound_box)))
    mx1 = Vector((max(c[0] for c in oe.bound_box), max(c[1] for c in oe.bound_box), max(c[2] for c in oe.bound_box)))
    return max(*(mn0 - mn1), *(mx1 - mx0)) > 1.5
for o in col.objects:
    if o.type != "MESH" or "EPAISSEUR_Solid" not in o.modifiers: continue
    if not depasse(o): continue
    s_ = o.modifiers["EPAISSEUR_Solid"]; s_.solidify_mode = "EXTRUDE"      # repli : mode simple
    if not depasse(o):
        repares.append(o.name); continue
    o.modifiers.remove(s_); o.modifiers.remove(o.modifiers["EPAISSEUR_Weld"]); retires.append(o.name)
print("RAPPORT murs repli simple", len(repares), repares[:10])
print("RAPPORT murs retires (debordement)", len(retires), retires[:10])
dg = bpy.context.evaluated_depsgraph_get()
if sauver:
    enregistrer(); print("RAPPORT enregistre murs")

# contrôle : volume (modificateurs évalués) sur un échantillon
dg = bpy.context.evaluated_depsgraph_get()
import random
for o in random.Random(5).sample([x for x in col.objects if x.type == "MESH"], 5):
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); v = bm.calc_volume(signed=True); nf = len(bm.faces); bm.free(); oe.to_mesh_clear()
    print("RAPPORT ctrl", o.name[:30], "faces", len(o.data.polygons), "->", nf, "volume %.0f" % v)

# rendus (non enregistrés)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = 1200, 700; r.image_settings.file_format = "JPEG"; sc.cycles.samples = 16
cam = bpy.data.cameras.new("E"); cam.lens, cam.clip_end = 28, 1e5
co = bpy.data.objects.new("E", cam); sc.collection.objects.link(co); sc.camera = co
def vue(nom, p, t):
    co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    r.filepath = str(sortie / f"MURS_{nom}.jpg"); bpy.ops.render.render(write_still=True)
cx, cy = -29.0, 370.0
h = sc.ray_cast(dg, Vector((cx, cy, 3000)), Vector((0, 0, -1))); z = h[1].z if h[0] else 500
vue("dessus", Vector((cx, cy - 90, z + 70)), Vector((cx, cy, z + 8)))
# vue par en dessous : on masque terrain et socle (rendu seulement)
for nom in ("01_TERRAIN_PHOTO_ACTUEL", "13_TERRAIN_SECTEUR_1M", "42_SOCLE_TERRAIN"):
    if nom in bpy.data.collections:
        for ob in bpy.data.collections[nom].objects: ob.hide_render = True
vue("dessous", Vector((cx, cy - 90, z - 60)), Vector((cx, cy, z + 5)))
print("RAPPORT murs rendus ok")
