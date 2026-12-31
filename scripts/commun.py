"""Outils partagés des étapes 4 à 7 (matériaux, sol, îlots, enregistrement sans copie)."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def couleur(nom, rgb, rugosite=0.9, variation=0.12, echelle=0.6):
    """Matériau uni légèrement moucheté, réutilisé s'il existe."""
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, lien = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rugosite
    geo = n.new("ShaderNodeNewGeometry")
    bruit = n.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = echelle
    bruit.inputs["Detail"].default_value = 6
    rampe = n.new("ShaderNodeValToRGB")
    rampe.color_ramp.elements[0].position, rampe.color_ramp.elements[1].position = 0.35, 0.65
    rampe.color_ramp.elements[0].color = (*[c * (1 - variation) for c in rgb], 1)
    rampe.color_ramp.elements[1].color = (*[min(1, c * (1 + variation)) for c in rgb], 1)
    lien.new(geo.outputs["Position"], bruit.inputs["Vector"])
    lien.new(bruit.outputs["Fac"], rampe.inputs["Fac"])
    lien.new(rampe.outputs["Color"], b.inputs["Base Color"])
    return m


def collection(nom):
    if nom in bpy.data.collections:
        raise RuntimeError(f"{nom} existe déjà : étape déjà faite.")
    c = bpy.data.collections.new(nom)
    bpy.context.scene.collection.children.link(c)
    return c


def maillage(col, nom, sommets, faces, mats, indices=None, ombre=True):
    me = bpy.data.meshes.new(nom)
    me.from_pydata(sommets, [], faces)
    for m in mats:
        me.materials.append(m)
    if indices is not None:
        me.polygons.foreach_set("material_index", np.asarray(indices, dtype=np.int32))
    me.update()
    o = bpy.data.objects.new(nom, me)
    o.visible_shadow = ombre
    col.objects.link(o)
    return o


def sol_bvh():
    """Terrain fin du secteur + ancien terrain autour."""
    sommets, faces = [], []
    objets = list(bpy.data.collections["13_TERRAIN_SECTEUR_1M"].objects)
    objets += list(bpy.data.collections["01_TERRAIN_PHOTO_ACTUEL"].objects)
    for o in objets:
        base, mw = len(sommets), o.matrix_world
        sommets.extend(mw @ v.co for v in o.data.vertices)
        faces.extend([base + i for i in p.vertices] for p in o.data.polygons)
    bvh = BVHTree.FromPolygons(sommets, faces)

    def z(x, y):
        p = bvh.ray_cast(Vector((x, y, 20000)), Vector((0, 0, -1)))[0]
        return None if p is None else p.z
    return z


def ilots(me):
    """Numéro d'îlot (bâtiment) de chaque face : faces qui se touchent."""
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    _, cle = np.unique(np.round(co.reshape(-1, 3), 1), axis=0, return_inverse=True)
    parent = np.arange(cle.max() + 1)

    def racine(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    faces = [[racine(cle[v]) for v in p.vertices] for p in me.polygons]
    for f in faces:
        r = racine(f[0])
        for v in f[1:]:
            parent[racine(v)] = r
    return [racine(cle[p.vertices[0]]) for p in me.polygons]


def enregistrer():
    if any(s.get("ESSAI_VIDE") for s in bpy.data.scenes):
        raise RuntimeError("scène d'essai allégée : enregistrement interdit")
    bpy.context.preferences.filepaths.save_version = 0  # jamais de .blend1
    bpy.ops.wm.save_mainfile(relative_remap=False)


def credit(scene):
    """tampon d'attribution sur les rendus."""
    r = scene.render
    for a in dir(r):
        if a.startswith("use_stamp_"): setattr(r, a, False)
    r.use_stamp = r.use_stamp_note = True
    r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"

def sol_chaussee(sol):
    """z(x, y) du dessus des rubans de route et de chemin s'ils sont à moins de 1,5 m au-dessus du terrain, sinon du terrain."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    rv, rf = [], []
    for c in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION"):
        col = bpy.data.collections.get(c)
        for o in (col.objects if col else []):
            if o.type != "MESH": continue
            b0, mw = len(rv), o.matrix_world
            rv.extend(mw @ v.co for v in o.data.vertices)
            rf.extend([b0 + i for i in p.vertices] for p in o.data.polygons)
    bvh = BVHTree.FromPolygons(rv, rf)
    def z(x, y):
        h = sol(x, y)
        if h is None: return None
        t = bvh.ray_cast(Vector((x, y, h + 1.5)), Vector((0, 0, -1)), 1.5)[0]
        return h if t is None else max(h, t.z)
    return z
