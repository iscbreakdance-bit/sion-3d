"""Épaisseur du sol : parois + fond sous le terrain (bloc plein). Ne touche à aucune géométrie existante.
Collection 42_SOCLE_TERRAIN (recréée à chaque lancement). Puis enregistre et rend 2 vues de contrôle (non enregistrées)."""
import sys, math
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent))
from commun import couleur, maillage, enregistrer

BASE_Z = 400.0
NOM = "42_SOCLE_TERRAIN"
if NOM in bpy.data.collections:
    c = bpy.data.collections[NOM]
    for o in list(c.objects):
        me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
else:
    c = bpy.data.collections.new(NOM); bpy.context.scene.collection.children.link(c)

src = bpy.data.collections["01_TERRAIN_PHOTO_ACTUEL"].objects[0]
mw = src.matrix_world
bm = bmesh.new(); bm.from_mesh(src.data)
bm.verts.ensure_lookup_table()
def w(v): return mw @ v.co
arêtes = []
for e in bm.edges:
    if e.is_boundary:
        a, b = w(e.verts[0]), w(e.verts[1])
        # bord du trou (secteur 1 m, |x|,|y| <= 1001) : pas de paroi
        if max(abs(a.x), abs(a.y), abs(b.x), abs(b.y)) <= 1001:
            continue
        arêtes.append((e.verts[0].index, e.verts[1].index))
print("RAPPORT aretes bord exterieur", len(arêtes))
# chaînage en boucles
suiv = {}
for a, b in arêtes:
    suiv.setdefault(a, []).append(b); suiv.setdefault(b, []).append(a)
vus, boucles = set(), []
for dep in list(suiv):
    if dep in vus: continue
    boucle, prev, cur = [dep], None, dep
    vus.add(dep)
    while True:
        voisins = [n for n in suiv[cur] if n != prev and n not in vus]
        if not voisins: break
        prev, cur = cur, voisins[0]
        boucle.append(cur); vus.add(cur)
    boucles.append(boucle)
boucles.sort(key=len, reverse=True)
print("RAPPORT boucles", [len(b) for b in boucles[:5]])
mat = couleur("SOCLE_COUPE_TERRAIN", (0.30, 0.21, 0.14), rugosite=0.95, variation=0.25, echelle=0.02)
sommets, faces = [], []
for boucle in boucles:
    if len(boucle) < 50: continue            # miettes
    pts = [w(bm.verts[i]) for i in boucle]
    aire = 0.5 * sum(pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y for i in range(len(pts)))
    if aire < 0: pts = pts[::-1]             # sens anti-horaire vu de dessus
    n = len(pts); base = len(sommets)
    for p in pts: sommets.append((p.x, p.y, p.z))
    for p in pts: sommets.append((p.x, p.y, BASE_Z))
    for i in range(n):
        j = (i + 1) % n
        # paroi tournée vers l'extérieur (boucle anti-horaire)
        faces.append((base + i, base + n + i, base + n + j, base + j))
    faces.append(tuple(base + n + i for i in reversed(range(n))))  # fond, normale vers le bas
bm.free()
o = maillage(c, "SOCLE_TERRAIN", sommets, faces, [mat])
me = o.data
me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
me.update()
# contrôle normales : le fond doit regarder vers le bas
fond = me.polygons[-1]
print("RAPPORT fond normale z %.2f" % fond.normal.z, "sommets", len(sommets), "faces", len(faces))
mur = me.polygons[0]
cen = mur.center
print("RAPPORT paroi 0 normale", tuple(round(x, 2) for x in mur.normal), "centre", tuple(round(x) for x in cen))
enregistrer()
print("RAPPORT enregistre socle")

# ---- rendus de contrôle (non enregistrés)
sortie = Path(sys.argv[-1]); sortie.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = 1200, 700
r.image_settings.file_format = "JPEG"
sc.cycles.samples = 16
cam = bpy.data.cameras.new("S"); cam.lens, cam.clip_end = 28, 1e5
co = bpy.data.objects.new("S", cam); sc.collection.objects.link(co); sc.camera = co
vues = {  # nom: (position, cible)
    "dessous":  (Vector((0, -2500, 150)), Vector((0, 300, 480))),
    "coupe_sud": (Vector((0, -9500, 700)), Vector((0, -6490, 500))),
}
for nom, (p, t) in vues.items():
    co.location = p
    co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    r.filepath = str(sortie / f"SOCLE_{nom}.jpg")
    bpy.ops.render.render(write_still=True)
print("RAPPORT socle rendus ok")
