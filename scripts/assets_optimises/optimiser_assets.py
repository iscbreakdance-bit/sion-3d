"""Identifie les assets des bibliothèques de l'auteur et écrit des copies allégées (GLB). Les fichiers sources ne sont JAMAIS enregistrés.
Lancer par optimiser_assets.sh. Sorties : 05_BLENDER/assets_optimises/<source>/*.glb, _planche.png, et 07_SUIVI/ASSETS_OPTIMISES.csv."""
import csv, math, re, traceback
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

R = Path(__file__).resolve().parents[2]
BIB = Path("~/Desktop/AC DESIGN/Suff media/Blender/04_Elementa 3d")
VEG = R / "05_BLENDER/assets_vegetation/polyhaven"
SORTIE = R / "05_BLENDER/assets_optimises"
# (fichier, catégorie, triangles visés par asset, taille maxi des images, exporter ?)
SOURCES = [(BIB / "Asset Pack - Chairs.blend", "terrasses_chaises", 4000, 1024, True),
           (BIB / "lamps.blend", "lampes", 4000, 1024, True)]
SOURCES += [(f, "vegetation", 3000 if "grass" in f.name else 15000 if "shrub" in f.name else 60000, 1024, True)
            for f in sorted(VEG.glob("*/*.blend"))]
SOURCES += [(BIB / n, "interieur", 0, 1024, False) for n in
            ("Asset Pack - HousewaresAndDecorationsV3.blend", "Asset Pack - StandingShelves.blend", "WallShelves.blend", "tvs.blend")]
COL = ["source", "asset", "categorie", "pieces", "triangles_avant", "triangles_apres", "largeur_m", "profondeur_m", "hauteur_m",
       "materiaux", "images", "fichier_optimise", "alerte"]


def propre(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:60] or "asset"


def triangles(me):
    return sum(p.loop_total - 2 for p in me.polygons)


def racine(o):
    while o.parent:
        o = o.parent
    return o


def traiter(src, cat, budget, tex, exporter, lignes):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    with bpy.data.libraries.load(str(src), link=False) as (d, v):
        v.objects = list(d.objects)
    for o in v.objects:
        if o:
            sc.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    groupes = {}
    for o in v.objects:
        if o and o.type in {"MESH", "CURVE"}:
            groupes.setdefault(racine(o).name, []).append(o)
    finis, noms = [], set()
    groupe = cat == "vegetation"  # un seul fichier par plante : textures partagées
    for nom, objets in sorted(groupes.items()):
        if "geometry_nodes" in nom or "geonodes" in nom and "LOD" not in nom:
            continue  # démonstration de dispersion, pas un modèle
        cible_tri = budget // 3 if "LOD1" in nom else budget // 8 if "LOD2" in nom else budget
        morceaux = []
        for o in objets:
            ev = o.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
            if not me or not me.polygons:
                continue
            me.transform(ev.matrix_world)
            for i, s in enumerate(o.material_slots):  # matériaux portés par l'objet
                if s.link == "OBJECT" and i < len(me.materials):
                    me.materials[i] = s.material
            morceaux.append(me)
        if not morceaux:
            continue
        pts = [v_.co for me in morceaux for v_ in me.vertices]
        lo = Vector((min(p[i] for p in pts) for i in range(3)))
        hi = Vector((max(p[i] for p in pts) for i in range(3)))
        dim = hi - lo
        avant = sum(triangles(m) for m in morceaux)
        mats = {m for me in morceaux for m in me.materials if m}
        images = {n.image for m in mats if m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
        alertes = []
        if not images:
            alertes.append("aucune image : couleurs simples ou matériau procédural à refaire")
        if max(dim) > 30 or max(dim) < 0.05:
            alertes.append("échelle douteuse")
        cle = propre(nom)
        while cle in noms:
            cle += "_b"
        noms.add(cle)
        l = dict(source=src.name, asset=nom, categorie=cat, pieces=len(morceaux), triangles_avant=avant, triangles_apres="",
                 largeur_m=round(dim.x, 2), profondeur_m=round(dim.y, 2), hauteur_m=round(dim.z, 2), materiaux=len(mats),
                 images=len(images), fichier_optimise="", alerte="")
        if exporter and cat == "lampes" and max(dim) < 0.12:
            exporter_ici = False
            alertes.append("pièce de quincaillerie : non exportée")
        else:
            exporter_ici = exporter
        if exporter_ici:
            # base au sol, centrée
            recentre = Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
            temp = []
            for me in morceaux:
                me.transform(recentre)
                t = bpy.data.objects.new(cle, me)
                sc.collection.objects.link(t)
                temp.append(t)
            for x in sc.objects:
                x.select_set(False)
            for t in temp:
                t.select_set(True)
            bpy.context.view_layer.objects.active = temp[0]
            if len(temp) > 1:
                bpy.ops.object.join()
            obj = bpy.context.view_layer.objects.active
            obj.name = "SM_Sion_" + cle
            if cible_tri and avant > cible_tri:
                mod = obj.modifiers.new("allege", "DECIMATE")
                mod.ratio = cible_tri / avant
                mod.use_collapse_triangulate = True
                bpy.ops.object.modifier_apply(modifier=mod.name)
                if cat == "vegetation":
                    alertes.append("feuillage décimé : à contrôler à l'œil")
                elif cible_tri / avant < 0.1:
                    alertes.append("forte réduction : à contrôler à l'œil")
            l["triangles_apres"] = triangles(obj.data)
            for im in images:
                w, h = im.size
                if not w or not h:
                    alertes.append("image introuvable : " + im.name)
                elif max(w, h) > tex:
                    im.scale(max(1, w * tex // max(w, h)), max(1, h * tex // max(w, h)))
            dossier = SORTIE / propre(src.stem)
            dossier.mkdir(parents=True, exist_ok=True)
            cible = dossier / (f"SM_Sion_{propre(src.stem)}.glb" if groupe else f"SM_Sion_{cle}.glb")
            if not groupe:
                bpy.ops.export_scene.gltf(filepath=str(cible), use_selection=True, export_format="GLB", export_animations=False)
            l["fichier_optimise"] = str(cible.relative_to(R))
            finis.append(obj)
        l["alerte"] = " ; ".join(alertes)
        lignes.append(l)
    if finis and groupe:
        for x in sc.objects:
            x.select_set(x in finis)
        bpy.ops.export_scene.gltf(filepath=str(SORTIE / propre(src.stem) / f"SM_Sion_{propre(src.stem)}.glb"),
                                  use_selection=True, export_format="GLB", export_animations=False)
    if finis:
        planche(finis, SORTIE / propre(src.stem) / "_planche.png")


def planche(objets, cible):
    """Une image de contrôle : tous les assets allégés côte à côte."""
    sc = bpy.context.scene
    for o in sc.objects:
        o.hide_render = o not in objets
    n = max(1, math.ceil(math.sqrt(len(objets))))
    pas = max(max(o.dimensions) for o in objets) * 1.3 or 1
    for i, o in enumerate(objets):
        o.location = ((i % n) * pas, 0, -(i // n) * pas)
    lignes = math.ceil(len(objets) / n)
    cam = bpy.data.cameras.new("c")
    cam.type = "ORTHO"
    cam.ortho_scale = pas * max(n, lignes)
    c = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(c)
    c.location = ((n - 1) * pas / 2, -pas * n * 4, -(lignes - 1) * pas / 2 + pas * 0.4)
    c.rotation_euler = (math.radians(90), 0, 0)
    cam.clip_end = 100000
    sc.camera = c
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type = "TEXTURE"
    sc.render.resolution_x = sc.render.resolution_y = 1400
    sc.render.filepath = str(cible)
    bpy.ops.render.render(write_still=True)


SORTIE.mkdir(parents=True, exist_ok=True)
lignes = []
for src, cat, budget, tex, exporter in SOURCES:
    try:
        traiter(src, cat, budget, tex, exporter, lignes)
    except Exception as e:
        traceback.print_exc()
        lignes.append(dict.fromkeys(COL, "") | {"source": src.name, "categorie": cat, "alerte": f"ÉCHEC : {e}"})
    with open(R / "07_SUIVI/ASSETS_OPTIMISES.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COL)
        w.writeheader()
        w.writerows(lignes)
    print("RAPPORT", src.name, sum(1 for l in lignes if l["source"] == src.name), flush=True)
print("RAPPORT terminé", len(lignes), "assets", flush=True)
