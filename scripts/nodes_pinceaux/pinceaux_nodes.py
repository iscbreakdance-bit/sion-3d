"""Système « peindre -> herbe / jardin / cailloux / eau » en Geometry Nodes (Blender 5.2), scène d'essai séparée.

Usage (via lancer.sh) : pinceaux_nodes.py <dossier_sortie>
N'ouvre et ne modifie aucun .blend existant : part d'une scène vide et écrit <sortie>/TEST_PINCEAUX.blend.
Peinture : sélectionner SOL ou MUR, mode Weight Paint, choisir le groupe (herbe, jardin, cailloux, eau, pierre).
"""
import bpy, bmesh, csv, json, math, os, random, sys
import numpy as np
from mathutils import Vector, noise

SORTIE = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(os.path.join(SORTIE, "unreal"), exist_ok=True)
random.seed(1950)
TAILLE, PAS = 12.0, 0.2            # zone d'essai 12 x 12 m, un sommet tous les 20 cm
N = int(TAILLE / PAS) + 1
COUCHES = ["herbe", "jardin", "cailloux", "eau"]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------- textures découpées (cartes 2D avec transparence), dessinées ici : aucun téléchargement ----------
def image(nom, px):
    h, w = px.shape[:2]
    img = bpy.data.images.new(nom, w, h, alpha=True)
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw = os.path.join(SORTIE, "unreal", nom + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def texture_brins(nom, couleur, fleurs=None, taille=256):
    px = np.zeros((taille, taille, 4))
    px[..., :3] = couleur
    yy, xx = np.mgrid[0:taille, 0:taille]
    for i in range(34):
        x0 = random.uniform(.12, .88) * taille
        haut = random.uniform(.45, .98) * taille
        penche = random.uniform(-.18, .18) * taille
        t = yy / haut
        centre = x0 + penche * t * t
        demi = np.clip(1 - t, 0, 1) * random.uniform(3, 6) + .6
        m = (t <= 1) & (np.abs(xx - centre) < demi)
        teinte = np.array(couleur) * random.uniform(.7, 1.35)
        px[m, :3] = np.clip(teinte * (0.55 + 0.6 * t[m])[:, None], 0, 1)
        px[m, 3] = 1
        if fleurs and i % 3 == 0:
            r = random.uniform(5, 9)
            d = (xx - (x0 + penche)) ** 2 + (yy - haut + r) ** 2 < r * r
            px[d, :3] = random.choice(fleurs)
            px[d, 3] = 1
    return image(nom, px)


def mat_carte(nom, img):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = .85
    return m


def mat_uni(nom, couleur, rugo=.8):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = rugo
    return m


# ---------- les petits modèles semés (futurs Static Meshes dans Unreal) ----------
def collection(nom):
    c = bpy.data.collections.new(nom)
    scene.collection.children.link(c)
    return c


def objet(nom, verts, faces, uvs, mat, coll):
    me = bpy.data.meshes.new(nom)
    me.from_pydata(verts, [], faces)
    if uvs:
        couche = me.uv_layers.new(name="UVMap")
        for i, uv in enumerate(uvs):
            couche.data[i].uv = uv
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    coll.objects.link(o)
    return o


def touffe(nom, mat, n_cartes, larg, haut, coll):
    verts, faces, uvs = [], [], []
    for k in range(n_cartes):
        a = math.pi * k / n_cartes
        dx, dy = math.cos(a) * larg / 2, math.sin(a) * larg / 2
        i = len(verts)
        verts += [(-dx, -dy, 0), (dx, dy, 0), (dx, dy, haut), (-dx, -dy, haut)]
        faces.append((i, i + 1, i + 2, i + 3))
        uvs += [(0, 0), (1, 0), (1, 1), (0, 1)]
    return objet(nom, verts, faces, uvs, mat, coll)


def caillou(nom, mat, coll):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.07)
    for v in bm.verts:
        v.co *= 1 + random.uniform(-.3, .3)
        v.co.z = v.co.z * .55 + .02
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    coll.objects.link(o)
    return o


m_herbe = mat_carte("P_herbe", texture_brins("herbe", (.16, .36, .07)))
m_fleur = mat_carte("P_fleurs", texture_brins("fleurs", (.13, .30, .08), [(.9, .15, .12), (.95, .8, .1), (.95, .95, .92), (.55, .25, .7)]))
m_caillou = [mat_uni("P_caillou_%d" % i, c) for i, c in enumerate([(.32, .29, .25), (.45, .43, .39), (.2, .19, .18)])]

C_herbe, C_loin, C_jardin, C_cailloux = (collection("SEMIS_" + n) for n in ("herbe", "herbe_loin", "jardin", "cailloux"))
for i in range(3):
    touffe("herbe_%d" % i, m_herbe, 3, .28 + .05 * i, .20 + .05 * i, C_herbe)
    touffe("fleurs_%d" % i, m_fleur, 3, .30, .28 + .04 * i, C_jardin)
    caillou("caillou_%d" % i, m_caillou[i], C_cailloux)
touffe("herbe_loin", m_herbe, 1, .34, .24, C_loin)     # LOD : 1 carte = 2 triangles
for c in (C_herbe, C_loin, C_jardin, C_cailloux):
    bpy.context.view_layer.layer_collection.children[c.name].exclude = True


# ---------- sol et mur à peindre ----------
def grille(nom, nx, ny, place):
    verts = [place(i, j) for j in range(ny) for i in range(nx)]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i)
             for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.loops[li].vertex_index
            uv.data[li].uv = ((v % nx) / (nx - 1), (v // nx) / (ny - 1))
    o = bpy.data.objects.new(nom, me)
    scene.collection.objects.link(o)
    return o


sol = grille("SOL", N, N, lambda i, j: (i * PAS - TAILLE / 2, j * PAS - TAILLE / 2, 0.0))
mur = grille("MUR", 49, 21, lambda i, j: (i * .1 - 2.4, TAILLE / 2 + .02, j * .1))


# ---------- coups de pinceau simulés (l'auteur peint ensuite à la main, au même endroit) ----------
def coup(o, groupe, points, rayon, force=1.0):
    g = o.vertex_groups.get(groupe) or o.vertex_groups.new(name=groupe)
    for v in o.data.vertices:
        p = v.co
        best = 0.0
        for a, b in zip(points, points[1:] or points):
            a, b = Vector(a), Vector(b)
            ab = b - a
            t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)) if ab.length_squared else 0
            d = (p - (a + ab * t)).length
            d += noise.noise(p * 2.3) * rayon * .25
            best = max(best, min(1, max(0, (rayon - d) / (rayon * .35))))
        if best > 0:
            g.add([v.index], best * force, "REPLACE")


for nom in COUCHES:
    sol.vertex_groups.new(name=nom)
coup(sol, "herbe", [(-4, -2.5, 0), (-2, 1.5, 0), (-4, 4, 0)], 2.4)
coup(sol, "jardin", [(1.2, 3.6, 0), (4.6, 3.8, 0)], 1.3)
coup(sol, "cailloux", [(-.6, -5.5, 0), (.4, -2, 0), (-.2, 1, 0), (1.5, 5.5, 0)], .8)
coup(sol, "eau", [(3.6, -4.5, 0), (3.2, -2, 0), (4.2, .5, 0)], 1.5)
coup(mur, "pierre", [(-1.8, TAILLE / 2, .2), (1.8, TAILLE / 2, .45)], .75)


# ---------- matériaux procéduraux pilotés par la peinture ----------
def mat_peint(nom, fond, couches):
    """fond = (couleur sombre, couleur claire, échelle) ; couches = [(attribut, sombre, claire, échelle)]."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    N_ = nt.nodes.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    co = N_("ShaderNodeNewGeometry").outputs["Position"]

    def bruit(sombre, clair, echelle):
        n = N_("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = echelle
        n.inputs["Detail"].default_value = 6
        nt.links.new(co, n.inputs["Vector"])
        r = N_("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .65
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*sombre, 1), (*clair, 1)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        return r.outputs["Color"]

    courant = bruit(*fond)
    for attr, sombre, clair, echelle in couches:
        a = N_("ShaderNodeAttribute")
        a.attribute_name = "p_" + attr
        mix = N_("ShaderNodeMix")
        mix.data_type = "RGBA"
        fac, ea, eb = [s for s in mix.inputs if s.enabled][:3]
        nt.links.new(a.outputs["Fac"], fac)
        nt.links.new(courant, ea)
        nt.links.new(bruit(sombre, clair, echelle), eb)
        courant = next(s for s in mix.outputs if s.enabled)
    nt.links.new(courant, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .9
    return m


m_sol = mat_peint("P_sol", ((.16, .11, .07), (.27, .19, .12), 1.2), [
    ("herbe", (.04, .09, .015), (.11, .19, .04), 3),
    ("jardin", (.06, .035, .02), (.12, .07, .04), 9),
    ("cailloux", (.22, .2, .17), (.5, .46, .4), 22),
    ("eau", (.05, .045, .035), (.1, .09, .07), 5)])
m_mur = mat_peint("P_mur", ((.55, .46, .33), (.66, .57, .43), 2.5), [("pierre", (.12, .11, .09), (.4, .37, .31), 7)])
m_eau = mat_uni("P_eau", (.03, .13, .16), .04)
next(n for n in m_eau.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .72
m_eau.surface_render_method = "BLENDED"
sol.data.materials.append(m_sol)
mur.data.materials.append(m_mur)


# ---------- les groupes de nodes ----------
def groupe(nom, entrees=()):
    g = bpy.data.node_groups.new(nom, "GeometryNodeTree")
    g.is_modifier = True
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for n, typ, val in entrees:
        s = g.interface.new_socket(n, in_out="INPUT", socket_type=typ)
        s.default_value = val
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    return g


class G:
    def __init__(self, g):
        self.g = g
        self.entree = g.nodes.new("NodeGroupInput")
        self.sortie = g.nodes.new("NodeGroupOutput")

    def n(self, typ, **props):
        nd = self.g.nodes.new(typ)
        for k, v in props.items():
            setattr(nd, k, v)
        return nd

    def l(self, a, b):
        self.g.links.new(a, b)

    def val(self, nd, nom, v):
        """v = valeur ou socket ; vise la prise active portant ce nom."""
        s = next(s for s in nd.inputs if s.name == nom and s.enabled)
        if isinstance(v, bpy.types.NodeSocket):
            self.l(v, s)
        else:
            s.default_value = v
        return nd

    def math(self, op, a, b=None):
        nd = self.n("ShaderNodeMath", operation=op)
        for s, v in zip(nd.inputs, (a, b)):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.l(v, s)
            else:
                s.default_value = v
        return nd.outputs[0]

    def attr(self, nom):
        nd = self.n("GeometryNodeInputNamedAttribute", data_type="FLOAT")
        self.val(nd, "Name", nom)
        return next(s for s in nd.outputs if s.name == "Attribute" and s.enabled)


def semis(nom, attribut, coll, densite, taille_min, taille_max, coll_loin=None, distance=0.0, graine=1):
    g = groupe(nom, [("Densité (par m²)", "NodeSocketFloat", densite), ("Graine", "NodeSocketInt", graine)]
               + ([("Distance LOD (m)", "NodeSocketFloat", distance)] if coll_loin else []))
    t = G(g)
    pts = t.n("GeometryNodeDistributePointsOnFaces")
    t.l(t.entree.outputs["Geometry"], pts.inputs["Mesh"])
    sec = t.math("SUBTRACT", 1.0, t.attr("eau"))      # rien ne pousse dans l'eau
    t.val(pts, "Density", t.math("MULTIPLY", t.math("MULTIPLY", t.attr(attribut), sec), t.entree.outputs["Densité (par m²)"]))
    t.val(pts, "Seed", t.entree.outputs["Graine"])

    def instances(points, collection_):
        info = t.n("GeometryNodeCollectionInfo", transform_space="ORIGINAL")
        t.val(info, "Collection", collection_)
        t.val(info, "Separate Children", True)
        t.val(info, "Reset Children", True)
        inst = t.n("GeometryNodeInstanceOnPoints")
        t.l(points, inst.inputs["Points"])
        t.l(info.outputs[0], inst.inputs["Instance"])
        t.val(inst, "Pick Instance", True)
        rot = t.n("FunctionNodeRandomValue", data_type="FLOAT_VECTOR")
        t.val(rot, "Max", (0.0, 0.0, 6.2832))
        t.val(inst, "Rotation", next(s for s in rot.outputs if s.enabled))
        ech = t.n("FunctionNodeRandomValue", data_type="FLOAT")
        t.val(ech, "Min", taille_min)
        t.val(ech, "Max", taille_max)
        t.val(inst, "Scale", next(s for s in ech.outputs if s.enabled))
        return inst.outputs["Instances"]

    joint = t.n("GeometryNodeJoinGeometry")      # sortie = les instances seules, le sol reste à part
    if coll_loin:
        cam = t.n("GeometryNodeInputActiveCamera")
        info = t.n("GeometryNodeObjectInfo", transform_space="RELATIVE")
        t.l(cam.outputs[0], info.inputs["Object"])
        d = t.n("ShaderNodeVectorMath", operation="DISTANCE")
        t.l(t.n("GeometryNodeInputPosition").outputs[0], d.inputs[0])
        t.l(info.outputs["Location"], d.inputs[1])
        sep = t.n("GeometryNodeSeparateGeometry", domain="POINT")
        t.l(pts.outputs["Points"], sep.inputs["Geometry"])
        t.l(t.math("GREATER_THAN", d.outputs["Value"], t.entree.outputs["Distance LOD (m)"]), sep.inputs["Selection"])
        t.l(instances(sep.outputs["Selection"], coll_loin), joint.inputs[0])
        t.l(instances(sep.outputs["Inverted"], coll), joint.inputs[0])
    else:
        t.l(instances(pts.outputs["Points"], coll), joint.inputs[0])
    t.l(joint.outputs[0], t.sortie.inputs["Geometry"])
    return g


def ranger(t, geo, couches):
    """Copie chaque groupe de poids peint en attribut p_<nom>, lisible par les matériaux."""
    for nom in couches:
        s = t.n("GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT")
        t.val(s, "Name", "p_" + nom)
        t.val(s, "Value", t.attr(nom))
        t.l(geo, s.inputs["Geometry"])
        geo = s.outputs["Geometry"]
    return geo


def rangement(nom, couches):
    g = groupe(nom)
    t = G(g)
    t.l(ranger(t, t.entree.outputs["Geometry"], couches), t.sortie.inputs["Geometry"])
    return g


def sol_et_eau():
    """Range la peinture en attributs p_*, creuse le lit sous « eau » et pose une surface d'eau plate."""
    g = groupe("PINCEAU_Sol_Eau", [("Profondeur (m)", "NodeSocketFloat", .30), ("Niveau eau (m)", "NodeSocketFloat", -.08)])
    t = G(g)
    geo = ranger(t, t.entree.outputs["Geometry"], COUCHES)
    creuse = t.n("GeometryNodeSetPosition")
    t.l(geo, creuse.inputs["Geometry"])
    xyz = t.n("ShaderNodeCombineXYZ")
    t.l(t.math("MULTIPLY", t.math("MULTIPLY", t.attr("eau"), t.entree.outputs["Profondeur (m)"]), -1), xyz.inputs["Z"])
    t.l(xyz.outputs[0], creuse.inputs["Offset"])
    sep = t.n("GeometryNodeSeparateGeometry", domain="FACE")
    t.l(geo, sep.inputs["Geometry"])
    t.l(t.math("GREATER_THAN", t.attr("eau"), .02), sep.inputs["Selection"])
    plat = t.n("GeometryNodeSetPosition")
    t.l(sep.outputs["Selection"], plat.inputs["Geometry"])
    p = t.n("ShaderNodeSeparateXYZ")
    t.l(t.n("GeometryNodeInputPosition").outputs[0], p.inputs[0])
    xyz2 = t.n("ShaderNodeCombineXYZ")
    t.l(p.outputs["X"], xyz2.inputs["X"])
    t.l(p.outputs["Y"], xyz2.inputs["Y"])
    t.l(t.entree.outputs["Niveau eau (m)"], xyz2.inputs["Z"])
    t.l(xyz2.outputs[0], plat.inputs["Position"])
    mat = t.n("GeometryNodeSetMaterial")
    t.val(mat, "Material", m_eau)
    t.l(plat.outputs[0], mat.inputs["Geometry"])
    joint = t.n("GeometryNodeJoinGeometry")
    t.l(creuse.outputs[0], joint.inputs[0])
    t.l(mat.outputs[0], joint.inputs[0])
    t.l(joint.outputs[0], t.sortie.inputs["Geometry"])
    return g


def porteur(nom, g):
    """Chaque semis a son objet (copie du sol sans géométrie propre en sortie) : on peut le masquer seul."""
    o = bpy.data.objects.new(nom, sol.data)
    scene.collection.objects.link(o)
    o.modifiers.new("nodes", "NODES").node_group = g
    return o


sol.modifiers.new("nodes", "NODES").node_group = sol_et_eau()
mur.modifiers.new("nodes", "NODES").node_group = rangement("PINCEAU_Mur", ["pierre"])
# les groupes de poids sont sur le maillage partagé : chaque porteur lit la même peinture que SOL
semis_defs = [("SEMIS_herbe", "herbe", C_herbe, 45.0, .7, 1.25, C_loin, 11.0),
              ("SEMIS_jardin", "jardin", C_jardin, 26.0, .7, 1.2, None, 0.0),
              ("SEMIS_cailloux", "cailloux", C_cailloux, 55.0, .35, 1.3, None, 0.0)]
for k, (nom, attr, coll, dens, mi, ma, loin, dist) in enumerate(semis_defs):
    porteur(nom, semis("PINCEAU_" + nom, attr, coll, dens, mi, ma, loin, dist, graine=k + 1))

# ---------- caméra, lumière ----------
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (-1.0, -11.5, 6.8)
cam.rotation_euler = (Vector((.2, .6, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 36
soleil = bpy.data.objects.new("SOLEIL", bpy.data.lights.new("SOLEIL", "SUN"))
soleil.data.energy = 4
soleil.rotation_euler = (math.radians(45), math.radians(15), math.radians(25))
scene.collection.objects.link(soleil)
scene.world = bpy.data.worlds.new("ciel")
scene.world.use_nodes = True
fond = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
fond.inputs["Color"].default_value = (.45, .6, .85, 1)
fond.inputs["Strength"].default_value = .8


# ---------- mesures ----------
def mesurer():
    dg = bpy.context.evaluated_depsgraph_get()
    tri_uniques, placements, total_tri, propres = {}, [], 0, 0
    for inst in dg.object_instances:
        o = inst.object
        if o.type != "MESH":
            continue
        cle = o.data.as_pointer()
        if cle not in tri_uniques:
            tri_uniques[cle] = sum(len(p.vertices) - 2 for p in o.data.polygons)
        total_tri += tri_uniques[cle]
        if inst.is_instance:
            loc, rot, ech = inst.matrix_world.decompose()
            placements.append((o.original.name, loc.x, loc.y, loc.z, math.degrees(rot.to_euler().z), ech.x))
        else:
            propres += tri_uniques[cle]
    return total_tri, propres, placements


total, propres, placements = mesurer()
par_type = {}
for p in placements:
    fam = p[0].rsplit("_", 1)[0] if p[0] != "herbe_loin" else "herbe_loin"
    par_type[fam] = par_type.get(fam, 0) + 1
tri_modele = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons)
              for c in (C_herbe, C_loin, C_jardin, C_cailloux) for o in c.objects}
tri_stocke = sum(tri_modele.values()) + sum(len(p.vertices) - 2 for p in sol.data.polygons) + sum(len(p.vertices) - 2 for p in mur.data.polygons)

# ---------- images ----------
moteurs = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
for m in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = m
        break
    except TypeError:
        pass
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1280, 800
scene.render.filepath = os.path.join(SORTIE, "vue_resultat.png")
bpy.ops.render.render(write_still=True)

# carte de la peinture (à séparer pour le Landscape Unreal : R=herbe G=jardin B=cailloux A=eau)
poids = np.zeros((N, N, 4))
noms = {g.index: g.name for g in sol.vertex_groups}
for v in sol.data.vertices:
    for gr in v.groups:
        if noms[gr.group] in COUCHES:
            poids[v.index // N, v.index % N, COUCHES.index(noms[gr.group])] = gr.weight
image("carte_peinture_RGBA", poids)
apercu = np.ones((N, N, 4))
apercu[..., :3] = (.25, .18, .12)
for k, c in enumerate([(.2, .7, .15), (.9, .2, .6), (.75, .75, .7), (.1, .45, .9)]):
    apercu[..., :3] = apercu[..., :3] * (1 - poids[..., k:k + 1]) + np.array(c) * poids[..., k:k + 1]
image("apercu_peinture", np.repeat(np.repeat(apercu, 8, 0), 8, 1))

# textures cuites (ce qu'Unreal recevra à la place des nodes de matériau)
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.device = "CPU"


def cuire(o, mat, nom, w, h):
    img = bpy.data.images.new(nom, w, h)
    nt = mat.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.nodes.active = t
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=4)
    img.filepath_raw = os.path.join(SORTIE, "unreal", nom + ".png")
    img.file_format = "PNG"
    img.save()
    nt.nodes.remove(t)


mod_sol = sol.modifiers[0]                      # sans la surface d'eau, sinon elle se cuit par-dessus
mod_sol.show_render = mod_sol.show_viewport = False
tmp = sol.modifiers.new("cuisson", "NODES")
tmp.node_group = rangement("tmp_cuisson", COUCHES)
cuire(sol, m_sol, "sol_cuit", 1024, 1024)
cuire(mur, m_mur, "mur_cuit", 1024, 420)
g_tmp = tmp.node_group
sol.modifiers.remove(tmp)
bpy.data.node_groups.remove(g_tmp)
mod_sol.show_render = mod_sol.show_viewport = True

# ---------- export pour Unreal : modèles FBX + liste des positions ----------
bpy.context.view_layer.update()
for c in (C_herbe, C_loin, C_jardin, C_cailloux):
    bpy.context.view_layer.layer_collection.children[c.name].exclude = False
bpy.ops.object.select_all(action="DESELECT")
for c in (C_herbe, C_loin, C_jardin, C_cailloux):
    for o in c.objects:
        o.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(SORTIE, "unreal", "prefabs.fbx"), use_selection=True,
                         apply_scale_options="FBX_SCALE_ALL")
for c in (C_herbe, C_loin, C_jardin, C_cailloux):
    bpy.context.view_layer.layer_collection.children[c.name].exclude = True
with open(os.path.join(SORTIE, "unreal", "positions.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["modele", "x_cm", "y_cm", "z_cm", "lacet_deg", "echelle"])   # repère Unreal prévu : cm, Y inversé (à confirmer au cube)
    for nom, x, y, z, rz, s in placements:
        w.writerow([nom, round(x * 100, 1), round(-y * 100, 1), round(z * 100, 1), round(-rz, 1), round(s, 3)])

rapport = {
    "blender": bpy.app.version_string,
    "zone_m": TAILLE,
    "instances": len(placements),
    "instances_par_famille": par_type,
    "triangles_par_modele": tri_modele,
    "triangles_affiches": total,
    "triangles_vraiment_stockes": tri_stocke,
    "octets_positions_csv": os.path.getsize(os.path.join(SORTIE, "unreal", "positions.csv")),
}
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SORTIE, "TEST_PINCEAUX.blend"), compress=True)
rapport["octets_blend"] = os.path.getsize(os.path.join(SORTIE, "TEST_PINCEAUX.blend"))
with open(os.path.join(SORTIE, "mesures.json"), "w") as f:
    json.dump(rapport, f, indent=2, ensure_ascii=False)
print("RAPPORT", json.dumps(rapport, ensure_ascii=False))
