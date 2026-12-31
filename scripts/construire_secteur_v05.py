"""Étape 2 : terrain à 1 m et photo à 10 cm sur le secteur Valère / Tourbillon / vieille ville.

Usage : Blender -b SION_V04_BATIMENTS.blend --python construire_secteur_v05.py
Lit les GeoTIFF avec OpenImageIO (fourni avec Blender, rien à installer).
"""
from pathlib import Path
import json

import bmesh
import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "03_GEODATA" / "Secteur_fin"
TEX = SRC / "textures"
SORTIE = ROOT / "05_BLENDER" / "moderne" / "SION_V05_TERRAIN.blend"
RAPPORT = ROOT / "07_SUIVI" / "moderne" / "terrain_v05.json"
if SORTIE.exists():
    raise FileExistsError(f"Refus d'écraser : {SORTIE}")
TEX.mkdir(exist_ok=True)

# Secteur en coordonnées locales (origine E 2594000, N 1120000).
X0, Y0, X1, Y1 = -1000.0, -1000.0, 1000.0, 1000.0
RACCORD = 30.0  # mètres de fondu vers l'ancien terrain
TUILES = [("2593-1119", -1000, -1000), ("2594-1119", 0, -1000),
          ("2593-1120", -1000, 0), ("2594-1120", 0, 0)]


def lire(chemin):
    img = oiio.ImageInput.open(str(chemin))
    if img is None:
        raise RuntimeError(oiio.geterror())
    spec = img.spec()
    return img, spec


# Relief : mosaïque 4000 x 4000 à 0,5 m, ligne 0 = sud.
mnt = np.empty((4000, 4000), np.float32)
for nom, x, y in TUILES:
    img, spec = lire(SRC / f"swissalti3d_2024_{nom}_0.5_2056_5728.tif")
    z = np.asarray(img.read_image(oiio.FLOAT)).reshape(spec.height, spec.width)
    img.close()
    assert z.shape == (2000, 2000) and z.min() > 0, (nom, z.shape, z.min())
    c, l = (x + 1000) * 2, (y + 1000) * 2
    mnt[l:l + 2000, c:c + 2000] = z[::-1]
# Sommets tous les mètres : moyenne des 4 pixels voisins.
i = np.arange(2001) * 2
a, b = np.clip(i - 1, 0, 3999), np.clip(i, 0, 3999)
fin = (mnt[np.ix_(a, a)] + mnt[np.ix_(a, b)] + mnt[np.ix_(b, a)] + mnt[np.ix_(b, b)]) / 4
axe = np.arange(2001) - 1000.0

ancien = bpy.data.objects["SION_TERRAIN_MODERNE_10m"]
assert ancien.matrix_world.is_identity if hasattr(ancien.matrix_world, "is_identity") else True
M = ancien.matrix_world.copy()
sol = BVHTree.FromPolygons([M @ v.co for v in ancien.data.vertices],
                           [list(f.vertices) for f in ancien.data.polygons])


def z_ancien(x, y):
    p = sol.ray_cast(Vector((x, y, 20000)), Vector((0, 0, -1)))[0]
    return None if p is None else p.z


# Fondu sur les bords pour qu'il n'y ait pas de marche.
bande = int(RACCORD)
lignes, colonnes = np.mgrid[0:2001, 0:2001]
dist = np.minimum.reduce([lignes, colonnes, 2000 - lignes, 2000 - colonnes])
for l, c in zip(*np.nonzero(dist < bande)):
    za = z_ancien(axe[c], axe[l])
    if za is not None:
        t = dist[l, c] / bande
        t = t * t * (3 - 2 * t)
        fin[l, c] = za + (fin[l, c] - za) * t


def z_fin(x, y):
    """Altitude du nouveau terrain (bilinéaire), None hors secteur."""
    if not (X0 <= x <= X1 and Y0 <= y <= Y1):
        return None
    cx, cy = min(x - X0, 1999.999), min(y - Y0, 1999.999)
    c, l = int(cx), int(cy)
    fx, fy = cx - c, cy - l
    return float((fin[l, c] * (1 - fx) + fin[l, c + 1] * fx) * (1 - fy)
                 + (fin[l + 1, c] * (1 - fx) + fin[l + 1, c + 1] * fx) * fy)


def ecart(x, y):
    nouveau, vieux = z_fin(x, y), z_ancien(x, y)
    return 0.0 if nouveau is None or vieux is None else nouveau - vieux


# Accrocher au nouveau relief ce qui était posé sur l'ancien (avant de le découper).
deplaces = {"routes_sommets": 0, "vegetation_ilots": 0, "monuments_collections": 0}
for obj in bpy.data.collections["05_ROUTES_SWISSTLM3D"].objects:
    if obj.type != "MESH":
        continue
    mw, inv = obj.matrix_world.copy(), obj.matrix_world.inverted()
    for v in obj.data.vertices:
        p = mw @ v.co
        d = ecart(p.x, p.y)
        if d:
            p.z += d
            v.co = inv @ p
            deplaces["routes_sommets"] += 1
for obj in bpy.data.collections["10_VEGETATION_ORTHOPHOTO_APPROX"].objects:
    if obj.type != "MESH":
        continue
    mw, inv = obj.matrix_world.copy(), obj.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    vus = set()
    for depart in bm.verts:
        if depart in vus:
            continue
        ilot, pile = [], [depart]
        vus.add(depart)
        while pile:
            v = pile.pop()
            ilot.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in vus:
                    vus.add(w)
                    pile.append(w)
        pts = [mw @ v.co for v in ilot]
        d = ecart(sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts))
        if d:
            for v, p in zip(ilot, pts):
                v.co = inv @ (p + Vector((0, 0, d)))
            deplaces["vegetation_ilots"] += 1
    bm.to_mesh(obj.data)
    bm.free()
bpy.context.view_layer.update()
for nom in ("06_VALERE_DETAILS", "07_TOURBILLON_DETAILS", "08_MAJORIE_DETAILS"):
    objets = [o for o in bpy.data.collections[nom].objects if o.type == "MESH"]
    centres = [o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8) for o in objets]
    d = float(np.median([ecart(p.x, p.y) for p in centres]))
    for o in objets:
        if o.parent is None:
            o.location.z += d
    deplaces["monuments_collections"] += 1
    deplaces[nom + "_dz_m"] = round(d, 2)

# Découper l'ancien terrain sous le secteur, sans laisser de trou.
me = ancien.data
bm = bmesh.new()
bm.from_mesh(me)


def dedans(v):
    return X0 < v.co.x < X1 and Y0 < v.co.y < Y1


bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(dedans(v) for v in f.verts)], context="FACES")
for v in bm.verts:
    if dedans(v):
        x, y = v.co.x, v.co.y
        bords = [(x - X0, (X0, y)), (X1 - x, (X1, y)), (y - Y0, (x, Y0)), (Y1 - y, (x, Y1))]
        nx, ny = min(bords)[1]
        z = z_ancien(nx, ny)
        v.co.x, v.co.y, v.co.z = nx, ny, z if z is not None else v.co.z
bm.to_mesh(me)
bm.free()


def materiau(nom, image):
    mat = bpy.data.materials.new(nom)
    mat.use_nodes = True
    n, lien = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.95
    photo = n.new("ShaderNodeTexImage")
    photo.image, photo.extension = image, "EXTEND"
    # Sur les falaises la photo vue d'en haut s'étire : on la remplace par de la roche.
    geo = n.new("ShaderNodeNewGeometry")
    sep = n.new("ShaderNodeSeparateXYZ")
    pente = n.new("ShaderNodeMapRange")
    pente.inputs["From Min"].default_value = 0.62
    pente.inputs["From Max"].default_value = 0.42
    bruit = n.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = 0.12
    bruit.inputs["Detail"].default_value = 8
    bruit.inputs["Roughness"].default_value = 0.7
    rampe = n.new("ShaderNodeValToRGB")
    rampe.color_ramp.elements[0].position = 0.35
    rampe.color_ramp.elements[0].color = (0.09, 0.08, 0.065, 1)
    rampe.color_ramp.elements[1].position = 0.7
    rampe.color_ramp.elements[1].color = (0.32, 0.28, 0.22, 1)
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    lien.new(geo.outputs["True Normal"], sep.inputs[0])
    lien.new(sep.outputs["Z"], pente.inputs["Value"])
    lien.new(geo.outputs["Position"], bruit.inputs["Vector"])
    lien.new(bruit.outputs["Fac"], rampe.inputs["Fac"])
    lien.new(pente.outputs["Result"], mix.inputs[0])
    lien.new(photo.outputs["Color"], mix.inputs[6])
    lien.new(rampe.outputs["Color"], mix.inputs[7])
    lien.new(mix.outputs[2], bsdf.inputs["Base Color"])
    return mat


col = bpy.data.collections.new("13_TERRAIN_SECTEUR_1M")
bpy.context.scene.collection.children.link(col)
for nom, x, y in TUILES:
    jpg = TEX / f"ortho_{nom}.jpg"
    if not jpg.exists():
        img, spec = lire(SRC / f"swissimage-dop10_2023_{nom}_0.1_2056.tif")
        pixels = img.read_image(0, 0, 0, 3, oiio.UINT8)
        img.close()
        sortie = oiio.ImageOutput.create(str(jpg))
        s = oiio.ImageSpec(spec.width, spec.height, 3, oiio.UINT8)
        s.attribute("Compression", "jpeg:92")
        sortie.open(str(jpg), s)
        if not sortie.write_image(pixels):
            raise RuntimeError(sortie.geterror())
        sortie.close()
        del pixels
    c, l = x + 1000, y + 1000
    zz = fin[l:l + 1001, c:c + 1001]
    gx, gy = np.meshgrid(axe[c:c + 1001], axe[l:l + 1001])
    pts = np.column_stack((gx.ravel(), gy.ravel(), zz.ravel())).astype(np.float32)
    idx = np.arange(1001 * 1001).reshape(1001, 1001)
    faces = np.stack((idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]), axis=-1).reshape(-1, 4)
    mesh = bpy.data.meshes.new(f"SECTEUR_{nom}")
    mesh.vertices.add(len(pts))
    mesh.vertices.foreach_set("co", pts.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    mesh.update(calc_edges=True)
    uv = mesh.uv_layers.new(name="UVMap")
    coords = (pts[faces.ravel(), :2] - np.array([x, y], np.float32)) / 1000.0
    uv.data.foreach_set("uv", coords.astype(np.float32).ravel())
    mesh.shade_smooth()
    image = bpy.data.images.load(str(jpg))
    image.filepath = bpy.path.relpath(str(jpg), start=str(SORTIE.parent))
    mesh.materials.append(materiau(f"Terrain fin {nom}", image))
    col.objects.link(bpy.data.objects.new(f"SION_SECTEUR_{nom}_1m", mesh))
    print("TUILE", nom, flush=True)

# Contrôle : hauteur des bâtiments du secteur au-dessus du nouveau sol.
ecarts = []
for obj in bpy.data.collections["03_BATIMENTS_OFFICIELS_3D"].objects:
    for v in list(obj.data.vertices)[::10]:
        z = z_fin(v.co.x, v.co.y)
        if z is not None:
            ecarts.append(v.co.z - z)
e = np.array(ecarts)
rapport = {
    "secteur_lv95": [2593000, 1119000, 2595000, 1121000], "pas_terrain_m": 1, "photo_m": 0.1,
    "altitude_min_max": [round(float(fin.min()), 1), round(float(fin.max()), 1)],
    "batiments_hauteur_sur_sol_percentiles_1_50_99": [round(float(v), 1) for v in np.percentile(e, [1, 50, 99])],
    **deplaces,
}
# Le terrain de navigation à 50 m traversait le terrain fin (bandes floues) : masqué.
for o in bpy.data.collections["11_TERRAIN_NAVIGATION_LEGER"].objects:
    o.hide_render = True
    o.hide_set(True)
RAPPORT.write_text(json.dumps(rapport, indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(SORTIE), check_existing=False, relative_remap=False)
print("RAPPORT", json.dumps(rapport))
