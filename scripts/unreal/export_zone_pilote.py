"""Export de la zone pilote (Planta + Grand-Pont, 500 x 500 m) vers Unreal. LECTURE SEULE : aucun enregistrement.
Lancement (session Blender seulement) :
    sh 06_SCRIPTS/blender.sh 06_SCRIPTS/unreal/export_zone_pilote.py [calibrage|tout]
« calibrage » (défaut) : un cube de 1 m et une flèche, pour vérifier échelle et axes avant le reste.
Sorties : 05_BLENDER/exports_unreal/zone_pilote_planta/ (FBX, instances.csv, manifeste.json).
© swisstopo · © OpenStreetMap contributors."""
import csv, json, math, sys
from pathlib import Path

import bpy
import numpy as np

R = Path(__file__).resolve().parents[2]
SORTIE = R / "05_BLENDER" / "exports_unreal" / "zone_pilote_planta"
# repère scène = LV95 - (2594000, 1120000). Centre entre la Planta (-215,150) et le Grand-Pont (-29,370).
X0, X1, Y0, Y1 = -370.0, 130.0, 10.0, 510.0
mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else "calibrage"

# fichier FBX -> collections dont les faces sont découpées à la zone (géométrie fondue ou par bâtiment)
GROUPES = {
    "terrain": ["13_TERRAIN_SECTEUR_1M"],
    "batiments": ["03_BATIMENTS_OFFICIELS_3D", "44_BATIMENTS_OSM_MANQUANTS"],
    "facades": ["18_FACADES", "28_BALCONS_DRAPEAUX", "22_RUES_VIEILLE_VILLE", "26_LIEUX_VIEILLE_VILLE", "54_MENUISERIES", "55_REZ_GRAND_PONT", "57_PLANTA"],
    "monuments": ["06_VALERE_DETAILS", "07_TOURBILLON_DETAILS", "08_MAJORIE_DETAILS", "15_TOURBILLON", "49_OUVRAGES", "16_VALERE", "17_MONUMENTS", "21_DETAILS_MONUMENTS", "23_MAJORIE_PLANTA_CASINO", "24_APPORTS_VEILLE",
                  "27_CORRECTIONS", "48_MONUMENTS_DETAILS", "50_GRENETTE", "56_CASINO_N4"],
    "voirie": ["05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "34_MARQUAGES", "35_PAVAGE", "36_ROUTES_FUSION", "39_BORDURES_LIGNES", "40_LIGNES_AXE"],
    "eau_murs": ["25_SIONNE_CHAPITRE", "29_OSM_COMMUNE", "31_MURS_OSM", "47_VIGNES"],
    "mobilier_fondu": ["33_MOBILIER_OSM", "37_LAMPADAIRES", "38_DETAILS_RUE", "51_BORNES_GRAND_PONT"],
}
MATERIAUX = {}  # nom -> traitement appliqué à l'export
ECRITES = set()
# matériaux procéduraux remplacés par une image répétable (06_SCRIPTS/texture_pave.py), posée à plat selon X et Y
COTE_IMAGE = 9.6  # m couverts par l'image
TEXTURES = {"Pavé Grand-Pont Sion": "pave_grand_pont.png", "Pavé brun-rouge Sion": "pave_brun_rouge.png"}
SANS_MATERIAU = {}  # objet -> nombre de faces sans matériau (gris neutre à l'export)
INSTANCES = ["19_NATURE_MOBILIER", "46_PLANTES", "45_PERSONNAGES"]
# volontairement hors export ; toute autre collection numérotée inconnue est signalée dans le manifeste
EXCLUES = ["01_TERRAIN_PHOTO_ACTUEL", "02_CAMERA_ET_LUMIERE", "04_CAMERAS_DETAILS", "10_VEGETATION_ORTHOPHOTO_APPROX",
           "11_TERRAIN_NAVIGATION_LEGER", "12_ANIMATION_VISITE", "20_HORS_TERRAIN_MASQUE", "30_TOPONYMES", "40_COMPOSANTS",
           "41_INTERIEURS", "42_SOCLE_TERRAIN", "43_CLOISONS",
           "41_ZONE_TEST_GRAND_PONT", "43_ANOMALIES"]


# objets présents dans une collection masquée (calculé une fois : o.users_collection relit toute la scène à chaque appel)
MASQUES = {o.name for c in bpy.data.collections if c.hide_render for o in c.objects}


def visibles(nom):
    """Objets maillés d'une collection, sans ce qui est masqué au rendu."""
    col = bpy.data.collections.get(nom)
    if not col or col.hide_render:
        return []
    return [o for o in col.all_objects if o.type == "MESH" and not o.hide_render and o.name not in MASQUES]


def teinte(prise, prof=0):
    """Couleur moyenne attendue d'une prise, en suivant les mélanges réels ; None si elle ne vient pas d'une couleur.
    (La simple moyenne de toutes les couleurs trouvées comptait les masques blancs : pavé du Grand-Pont blanc, 24.12.)"""
    if not prise.is_linked:
        return np.array(prise.default_value[:3]) if prise.type == "RGBA" else None
    if prof > 40:
        return None
    n = prise.links[0].from_node
    if n.type == "VALTORGB":
        return np.mean([e.color[:3] for e in n.color_ramp.elements], axis=0)
    if n.type == "RGB":
        return np.array(n.outputs[0].default_value[:3])
    if n.type == "TEX_IMAGE":
        return moyenne_image(n.image)
    if n.type in {"MIX", "MIX_RGB"}:
        c = [i for i in n.inputs if i.type == "RGBA" and i.enabled]
        f = next((i for i in n.inputs if i.type == "VALUE" and i.enabled), None)
        A, B = (teinte(i, prof + 1) for i in c[:2])
        t = 0.5 if f is None or f.is_linked else f.default_value
        if A is None or B is None:
            return A if B is None else B
        genre = n.blend_type
        r = {"MULTIPLY": A * B, "ADD": A + B, "SCREEN": 1 - (1 - A) * (1 - B), "MIX": B}.get(genre, A)
        return np.clip(A * (1 - t) + r * t, 0, 1)
    for i in n.inputs:
        if i.type == "RGBA" and i.enabled:
            c = teinte(i, prof + 1)
            if c is not None:
                return c
    return None


def moyenne_image(img):
    """Couleur linéaire moyenne des pixels opaques d'une image."""
    if not img or not img.size[0]:
        return None
    px = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(px)
    px = px.reshape(-1, img.channels)
    if img.channels < 3:
        return None
    if img.channels == 4 and (px[:, 3] > 0.5).any():
        px = px[px[:, 3] > 0.5]
    c = px[:, :3]
    if not img.is_float and img.colorspace_settings.name == "sRGB":
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c.mean(axis=0)


def image_amont(noeuds):
    """Première image de couleur en amont d'une liste de nœuds."""
    file, vus = list(noeuds), set()
    while file:
        n = file.pop(0)
        if n.name in vus:
            continue
        vus.add(n.name)
        if n.type == "TEX_IMAGE" and n.image and n.image.colorspace_settings.name == "sRGB":
            return n
        file += [l.from_node for i in n.inputs for l in i.links]
    return None


def aplatir(m):
    """Le FBX ne lit que la valeur simple ou l'image branchée directement sur « Base Color » : sinon tout arrive gris.
    Reporte la couleur moyenne des nœuds en amont (en mémoire seulement, rien n'est enregistré).
    Renvoie ce qui a été fait, pour le manifeste."""
    if not m or not m.node_tree:
        return "sans nœuds"
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b:  # feuillages : autre nuanceur ; remplacé en mémoire par la couleur moyenne de leur image
        im = image_amont([n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]) or image_amont(nt.nodes)
        c = moyenne_image(im.image) if im else None
        if c is None:
            return "A REFAIRE : pas de Principled"
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        for s in [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]:
            nt.links.new(b.outputs[0], s.inputs["Surface"])
        b.inputs["Base Color"].default_value = (*map(float, c), 1)
        return "couleur moyenne de l'image"
    entree = b.inputs["Base Color"]
    if not entree.is_linked:
        return "couleur simple"
    image = image_amont([entree.links[0].from_node])
    if image:
        v = image.inputs["Vector"]
        if not v.is_linked or v.links[0].from_node.type == "UVMAP" or v.links[0].from_socket.name == "UV":
            nt.links.new(image.outputs["Color"], entree)
            return "image"
    c = teinte(entree)
    if c is None:
        return "A REFAIRE : couleur non trouvée"
    nt.links.remove(entree.links[0])
    entree.default_value = (*map(float, c), 1)
    return "couleur moyenne de l'image" if image else "couleur moyenne"


def images_sur_disque(m):
    """Une image empaquetée dans le .blend, ou au chemin perdu, ne serait pas copiée avec le FBX : écrite dans textures/."""
    for n in (m.node_tree.nodes if m.node_tree else ()):
        img = n.image if n.type == "TEX_IMAGE" else None
        if img and img.packed_file and img.name not in ECRITES:
            nom = "".join(c if c.isalnum() or c in "._-" else "_" for c in img.name)
            if Path(nom).suffix.lower() not in (".png", ".jpg", ".jpeg", ".tga", ".exr", ".tif"):
                nom += {"JPEG": ".jpg", "OPEN_EXR": ".exr", "TARGA": ".tga"}.get(img.file_format, ".png")
            (SORTIE / "textures").mkdir(exist_ok=True)
            (SORTIE / "textures" / nom).write_bytes(img.packed_file.data)
            img.filepath = str(SORTIE / "textures" / nom)
            ECRITES.add(img.name)


def poser_texture(m):
    """Remplace en mémoire le motif procédural par son image répétable."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(R / "05_BLENDER" / "textures_generees" / TEXTURES[m.name]), check_existing=True)
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    return "image répétable"


def exporter(objets, fichier):
    for m in {m for o in objets for m in o.data.materials if m}:
        if m.name not in MATERIAUX:
            images_sur_disque(m)
            MATERIAUX[m.name] = poser_texture(m) if m.name in TEXTURES else aplatir(m)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objets:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objets[0]
    bpy.ops.export_scene.fbx(filepath=str(SORTIE / fichier), use_selection=True, object_types={"MESH"},
                             axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                             mesh_smooth_type="FACE", path_mode="COPY", embed_textures=False, bake_anim=False)


def temporaire(nom, me):
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def decoupe(o, dg, marge=0):
    """Copie en repère scène des faces dont le centre tombe dans la zone (modificateurs appliqués)."""
    ev = o.evaluated_get(dg)
    coins = np.array([ev.matrix_world @ __import__("mathutils").Vector(c) for c in ev.bound_box])
    if coins[:, 0].max() < X0 - marge or coins[:, 0].min() > X1 + marge or coins[:, 1].max() < Y0 - marge or coins[:, 1].min() > Y1 + marge:
        return None
    me = ev.to_mesh()
    try:
        nv, np_, nl = len(me.vertices), len(me.polygons), len(me.loops)
        if not np_:
            return None
        co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co)
        M = np.array(ev.matrix_world, np.float64)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        centres = np.empty(np_ * 3, np.float32); me.polygons.foreach_get("center", centres)
        c = centres.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        garde = (c[:, 0] >= X0 - marge) & (c[:, 0] < X1 + marge) & (c[:, 1] >= Y0 - marge) & (c[:, 1] < Y1 + marge)
        if not garde.any():
            return None
        tot = np.empty(np_, np.int32); me.polygons.foreach_get("loop_total", tot)
        mat = np.empty(np_, np.int32); me.polygons.foreach_get("material_index", mat)
        vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi)
        boucles = np.repeat(garde, tot)
        vi = vi[boucles]
        utiles, vi = np.unique(vi, return_inverse=True)
        faces = np.split(vi, np.cumsum(tot[garde])[:-1])
        neuf = bpy.data.meshes.new("x_" + o.name)
        neuf.from_pydata(co[utiles].tolist(), [], [f.tolist() for f in faces])
        nus = sum(int((mat[garde] == i).sum()) for i in range(max(len(me.materials), int(mat[garde].max()) + 1))
                  if i >= len(me.materials) or not me.materials[i])
        if nus:
            SANS_MATERIAU[o.name] = nus
        for m in me.materials:
            neuf.materials.append(m)
        neuf.polygons.foreach_set("material_index", mat[garde])
        if me.uv_layers.active:
            uv = np.empty(nl * 2, np.float32); me.uv_layers.active.uv.foreach_get("vector", uv)
            neuf.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.reshape(-1, 2)[boucles].ravel())
        neuf.update()
        return neuf
    finally:
        ev.to_mesh_clear()


def tuiles(maillages, cote=50.0, maxi=60):
    """Fond les maillages puis les redécoupe en carrés de `cote` m, d'au plus `maxi` matériaux chacun.
    Un seul maillage de 500 m donne des taches noires (Lumen) ; Nanite refuse plus de 64 matériaux. Renvoie [(suffixe, maillage)]."""
    neutre = bpy.data.materials.get("Sion sans matériau") or bpy.data.materials.new("Sion sans matériau")
    mats, rang, co, vi, tot, mi, uv, base = [], {}, [], [], [], [], [], 0
    for me in maillages:
        nv, nf, nl = len(me.vertices), len(me.polygons), len(me.loops)
        a = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", a); co.append(a.reshape(-1, 3))
        a = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", a); vi.append(a + base)
        a = np.empty(nf, np.int32); me.polygons.foreach_get("loop_total", a); tot.append(a)
        a = np.empty(nf, np.int32); me.polygons.foreach_get("material_index", a)
        table = []
        for i in range(max(len(me.materials), int(a.max()) + 1)):
            m = (me.materials[i] if i < len(me.materials) else None) or neutre
            if m.name not in rang:
                rang[m.name] = len(mats); mats.append(m)
            table.append(rang[m.name])
        mi.append(np.array(table, np.int32)[a])
        a = np.zeros(nl * 2, np.float32)
        if me.uv_layers.active:
            me.uv_layers.active.uv.foreach_get("vector", a)
        uv.append(a.reshape(-1, 2)); base += nv
        bpy.data.meshes.remove(me)
    co, vi, tot, mi, uv = map(np.concatenate, (co, vi, tot, mi, uv))
    plat = np.repeat(np.isin(mi, [i for i, m in enumerate(mats) if m.name in TEXTURES]), tot)
    uv[plat] = co[vi[plat]][:, :2] / COTE_IMAGE
    debut = np.concatenate(([0], np.cumsum(tot)[:-1]))
    centre = np.add.reduceat(co[vi][:, :2], debut, axis=0) / tot[:, None]
    case = np.floor((centre - (X0, Y0)) / cote).astype(int)
    sortie = []
    for ix, iy in np.unique(case, axis=0):
        ici = (case[:, 0] == ix) & (case[:, 1] == iy)
        utiles = np.unique(mi[ici])
        for k in range(0, len(utiles), maxi):
            part = utiles[k:k + maxi]
            f = ici & np.isin(mi, part)
            b = np.repeat(f, tot)
            som, v = np.unique(vi[b], return_inverse=True)
            me = bpy.data.meshes.new("tuile")
            me.from_pydata(co[som].tolist(), [], [q.tolist() for q in np.split(v, np.cumsum(tot[f])[:-1])])
            for i in part:
                me.materials.append(mats[i])
            me.polygons.foreach_set("material_index", np.searchsorted(part, mi[f]).astype(np.int32))
            me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv[b].ravel())
            me.update()
            sortie.append((f"{ix + 2:02d}_{iy + 2:02d}" + (f"_{k // maxi + 1}" if k else ""), me))
    return sortie


def exporter_groupe(groupe, maillages, manifeste):
    lot = tuiles(maillages)
    objets = [temporaire(f"SM_Sion_{groupe}_{suffixe}", me) for suffixe, me in lot]
    bpy.context.view_layer.update()
    exporter(objets, f"SM_Sion_{groupe}.fbx")
    manifeste["groupes"][groupe] = {"objets": len(objets), "faces": sum(len(me.polygons) for _, me in lot),
                                    "materiaux": sorted({m.name for _, me in lot for m in me.materials})}
    for o in objets:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)


def calibrage():
    cube = bpy.data.meshes.new("CAL_cube")
    s = [(x, y, z) for x in (9.5, 10.5) for y in (-0.5, 0.5) for z in (0.0, 1.0)]
    cube.from_pydata(s, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    fleche = bpy.data.meshes.new("CAL_fleche")
    fleche.from_pydata([(-0.2, 0, 0), (0.2, 0, 0), (0.2, 4, 0), (0.6, 4, 0), (0, 5, 0), (-0.6, 4, 0), (-0.2, 4, 0)], [],
                       [(0, 1, 2, 6), (6, 2, 3, 4, 5)])
    objets = [temporaire("CAL_cube", cube), temporaire("CAL_fleche", fleche)]
    exporter(objets, "calibrage.fbx")
    for o in objets:
        bpy.data.objects.remove(o)
    # instances : la même flèche, une fois seule (à instancer dans Unreal), une fois déjà placée (5, 3, 0), 30°, échelle 2
    from mathutils import Matrix
    modele = temporaire("CAL_modele", fleche)
    exporter([modele], "calibrage_modele.fbx")
    bpy.data.objects.remove(modele)
    place = fleche.copy()
    place.transform(Matrix.Translation((5, 3, 0)) @ Matrix.Rotation(math.radians(30), 4, "Z") @ Matrix.Scale(2, 4))
    temoin = temporaire("CAL_temoin", place)
    exporter([temoin], "calibrage_temoin.fbx")
    bpy.data.objects.remove(temoin)


def tout():
    dg = bpy.context.evaluated_depsgraph_get()
    manifeste = {"zone_scene_m": [X0, X1, Y0, Y1], "origine_LV95": [2594000, 1120000], "groupes": {}, "absents": []}
    connues = set(EXCLUES) | set(INSTANCES) | {c for cols in GROUPES.values() for c in cols}
    manifeste["non_prevues"] = sorted(c.name for c in bpy.data.collections if c.name[:2].isdigit() and c.name not in connues)
    for groupe, cols in GROUPES.items():
        maillages = []
        for nom in cols:
            if nom not in bpy.data.collections:
                manifeste["absents"].append(nom)
            for o in visibles(nom):
                me = decoupe(o, dg, 40 if groupe in ("terrain", "batiments") else 0)  # sinon façades isolées au bord
                if me:
                    maillages.append(me)
        if not maillages:
            manifeste["groupes"][groupe] = {"faces": 0}
            continue
        exporter_groupe(groupe, maillages, manifeste)
        dg = bpy.context.evaluated_depsgraph_get()

    # objets répétés : un modèle par maillage + un tableau de positions
    modeles, lignes, larges = {}, [], []
    for nom in INSTANCES:
        for o in visibles(nom):
            # maillage fusionné (un seul exemplaire, très étendu) : son origine ne dit rien, on découpe ses faces
            if o.data.users == 1 and max(o.dimensions[:2]) > 50:
                me = decoupe(o, dg)
                if me:
                    larges.append(me)
                continue
            p = o.matrix_world.translation
            if not (X0 <= p.x < X1 and Y0 <= p.y < Y1):
                continue
            p, r, s = o.matrix_world.decompose()
            cle = modeles.setdefault(o.data.name, (f"SM_Sion_modele_{len(modeles):03d}", o.data))[0]
            lignes.append((cle, nom, o.name, p.x, p.y, p.z, math.degrees(r.to_euler().z), s.x, s.y, s.z))
    if larges:
        exporter_groupe("fondus", larges, manifeste)
        dg = bpy.context.evaluated_depsgraph_get()
    print("RAPPORT instances relevées", len(lignes), "modèles", len(modeles), flush=True)
    for cle, me in modeles.values():
        o = temporaire(cle, me)
        exporter([o], cle + ".fbx")
        bpy.data.objects.remove(o)
    with open(SORTIE / "instances.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["modele", "collection", "objet", "x_m", "y_m", "z_m", "rz_deg", "sx", "sy", "sz"])
        w.writerows(lignes)
    manifeste["modeles"] = {v[0]: k for k, v in modeles.items()}
    manifeste["instances"] = len(lignes)
    manifeste["sans_materiau"] = SANS_MATERIAU
    manifeste["materiaux_traites"] = dict(sorted(MATERIAUX.items()))
    (SORTIE / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=1))
    print("RAPPORT export", {g: v.get("faces") for g, v in manifeste["groupes"].items()}, "instances", len(lignes),
          "modèles", len(modeles), "matériaux à refaire", sum(v.startswith("A REFAIRE") for v in MATERIAUX.values()), "sur", len(MATERIAUX),
          "faces sans matériau", SANS_MATERIAU)


SORTIE.mkdir(parents=True, exist_ok=True)
calibrage()
if mode == "tout":
    tout()
print("RAPPORT export terminé", mode, "- rien enregistré dans le .blend")
