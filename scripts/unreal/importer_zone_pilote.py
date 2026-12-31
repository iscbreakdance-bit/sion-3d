"""À exécuter DANS l'éditeur Unreal 5.9 (projet SION_3D_Test), après l'export Blender. Testé le 24.12.2026 (calibrage et tout).
Lancement (éditeur complet, pas « -run=pythonscript », qui échouerait) : 06_SCRIPTS/unreal/lancer_import.sh calibrage
puis, si les contrôles passent : lancer_import.sh tout.
N'importe que dans /Game/Sion/Pilote et n'écrit que dans son propre niveau (L_Sion_Calibrage ou L_Sion_Pilote).
Corrigé le 24.12 d'après 07_SUIVI/audit/UNREAL_RELECTURE.md (U1 à U6)."""
import csv
import json
import sys
from pathlib import Path

import unreal

SOURCE = Path(__file__).resolve().parents[2] / "05_BLENDER" / "exports_unreal" / "zone_pilote_planta"
DEST = "/Game/Sion/Pilote"
MODE = sys.argv[1] if len(sys.argv) > 1 else "calibrage"
acteurs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if MODE not in ("calibrage", "tout"):
    raise SystemExit("mode attendu : calibrage ou tout")
# niveau propre au script : jamais le niveau ouvert par l'utilisateur
niveaux = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
NIVEAU = DEST + ("/L_Sion_Calibrage" if MODE == "calibrage" else "/L_Sion_Pilote")
existe = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem).does_asset_exist(NIVEAU)
if not (niveaux.load_level(NIVEAU) if existe else niveaux.new_level(NIVEAU)):
    raise SystemExit("REFUS : niveau non créé ou non ouvert : " + NIVEAU)
# un second passage doublerait les acteurs : ceux posés par ce script sont retirés de ce niveau
for a in acteurs.get_all_level_actors():
    if str(a.get_folder_path()).startswith(("Sion_Pilote", "Sion_Calibrage")):
        acteurs.destroy_actor(a)

# ancien importateur FBX : options explicites et conversion d'axes connue
unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")


def importer(fichier, combiner=True, nanite=False):
    opt = unreal.FbxImportUI()
    opt.set_editor_property("import_mesh", True)
    opt.set_editor_property("import_as_skeletal", False)
    opt.set_editor_property("import_materials", True)
    opt.set_editor_property("import_textures", True)
    d = opt.static_mesh_import_data
    d.set_editor_property("combine_meshes", combiner)
    d.set_editor_property("convert_scene", True)
    d.set_editor_property("convert_scene_unit", True)
    d.set_editor_property("transform_vertex_to_absolute", True)
    d.set_editor_property("auto_generate_collision", False)
    d.set_editor_property("build_nanite", nanite)
    d.set_editor_property("generate_lightmap_u_vs", False)
    t = unreal.AssetImportTask()
    t.filename = str(SOURCE / fichier)
    t.destination_path = DEST
    t.automated = True
    t.replace_existing = True
    t.save = True
    t.options = opt
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    meshes = [unreal.load_asset(p) for p in t.imported_object_paths]
    return [m for m in meshes if isinstance(m, unreal.StaticMesh)]


def poser(mesh):
    a = acteurs.spawn_actor_from_object(mesh, unreal.Vector(0, 0, 0))
    a.set_actor_label(mesh.get_name())
    a.set_folder_path("Sion_Calibrage" if MODE == "calibrage" else "Sion_Pilote")
    return a


def mesurer(mesh):
    b = mesh.get_bounding_box()
    unreal.log(f"SION {mesh.get_name()} min={b.min} max={b.max}")
    return b


def transformation(l):
    """Ligne de instances.csv (mètres, degrés, repère Blender) -> Transform Unreal (cm, Y inversé)."""
    x, y, z = (float(l[k]) for k in ("x_m", "y_m", "z_m"))
    return unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100),
                            unreal.Rotator(roll=0, pitch=0, yaw=-float(l["rz_deg"])),
                            unreal.Vector(float(l["sx"]), float(l["sy"]), float(l["sz"])))


def instancier(nom, fichier, transforms, dossier):
    """Pose un composant d'instances ; renvoie le nombre réellement compté par Unreal."""
    meshes = importer(fichier)
    if not meshes:
        unreal.log_error(f"SION modèle manquant : {nom}")
        return 0
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    biblio = unreal.SubobjectDataBlueprintFunctionLibrary
    acteur = acteurs.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
    acteur.set_actor_label("HISM_" + nom)
    acteur.set_folder_path(dossier)
    racine = sds.k2_gather_subobject_data_for_instance(acteur)[0]
    poignee, echec = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=racine, new_class=unreal.HierarchicalInstancedStaticMeshComponent))
    if not biblio.is_handle_valid(poignee):
        unreal.log_error(f"SION {nom} : composant refusé : {echec}")
        return 0
    comp = biblio.get_associated_object(sds.k2_find_subobject_data_from_handle(poignee))
    comp.set_static_mesh(meshes[0])
    comp.add_instances(transforms, should_return_indices=False, world_space=True)
    if MODE == "calibrage":
        unreal.log(f"SION composant {nom} instances={comp.get_instance_count()} mesh={comp.get_editor_property('static_mesh')}")
    return comp.get_instance_count()


if MODE == "calibrage":
    for m in importer("calibrage.fbx", combiner=False):
        poser(m)
        mesurer(m)
    for m in importer("calibrage_temoin.fbx"):
        mesurer(m)
    instancier("CAL_modele", "calibrage_modele.fbx",
               [transformation({"x_m": 5, "y_m": 3, "z_m": 0, "rz_deg": 30, "sx": 2, "sy": 2, "sz": 2})], "Sion_Calibrage")
    unreal.log("SION attendu : l'instance a les mêmes min/max que CAL_temoin")
    unreal.log("SION attendu : cube X 950..1050, Y -50..50, Z 0..100 ; flèche : pointe à Y = -500")
else:
    # seuls les groupes du dernier export : d'anciens FBX peuvent rester dans le dossier
    # le dossier est déjà vide : lancer_import.sh a mis de côté l'import précédent (matériaux et maillages) avant d'ouvrir Unreal
    groupes = json.loads((SOURCE / "manifeste.json").read_text(encoding="utf-8"))["groupes"]
    for g in sorted(k for k, v in groupes.items() if v.get("faces")):
        # Nanite sur la géométrie dense et opaque ; « fondus » contient des feuillages
        for m in importer(f"SM_Sion_{g}.fbx", combiner=False, nanite=g.split("_")[0] in ("terrain", "batiments", "monuments", "facades")):
            poser(m)
        unreal.log(f"SION groupe {g} posé")
    par_modele = {}
    with open(SOURCE / "instances.csv", encoding="utf-8") as f:
        for l in csv.DictReader(f):
            par_modele.setdefault(l["modele"], []).append(transformation(l))
    poses = 0
    for nom, transforms in par_modele.items():
        poses += instancier(nom, nom + ".fbx", transforms, "Sion_Pilote/Instances")
    unreal.log(f"SION instances posées {poses} sur {sum(map(len, par_modele.values()))}")
    # lumière du niveau : soleil, ciel, lumière d'ambiance, exposition fixée par le post-traitement
    haut = unreal.Vector(-12000, -26000, 70000)
    for classe, nom in ((unreal.DirectionalLight, "Soleil"), (unreal.SkyAtmosphere, "Ciel"), (unreal.SkyLight, "Ambiance")):
        l = acteurs.spawn_actor_from_class(classe, haut if nom != "Ciel" else unreal.Vector(0, 0, 0),
                                           unreal.Rotator(roll=0, pitch=-42, yaw=-120))
        l.set_actor_label("Sion_" + nom)
        l.set_folder_path("Sion_Pilote/Lumiere")
        if nom == "Soleil":
            c = l.get_component_by_class(unreal.DirectionalLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_editor_property("atmosphere_sun_light", True)
        elif nom == "Ambiance":
            c = l.get_component_by_class(unreal.SkyLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_editor_property("real_time_capture", True)
            # le sol hors zone n'existe pas : sans ceci, le bas du ciel est noir et les ombres virent au bleu foncé
            c.set_editor_property("lower_hemisphere_is_black", True)
            c.set_editor_property("lower_hemisphere_color", unreal.LinearColor(0.25, 0.23, 0.20, 1))
            c.set_editor_property("light_color", unreal.Color(r=255, g=228, b=198, a=255))
unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 1")
# AssetImportTask n'enregistre que les maillages : sans ceci, matériaux et textures sont perdus à la fermeture (vu le 24.12)
actifs = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
enregistre = actifs.save_directory(DEST, only_if_is_dirty=False, recursive=True)
vides = [c.rsplit(".", 1)[-1] for c in actifs.list_assets(DEST) if "/SM_Sion_" in c
         and any(m.material_interface is None or "WorldGrid" in m.material_interface.get_name()
                 for m in unreal.load_asset(c).get_editor_property("static_materials"))]
unreal.log(f"SION maillages avec matériau manquant : {len(vides)} {vides[:10]}")
types = [str(unreal.EditorAssetLibrary.find_asset_data(c).asset_class_path.asset_name) for c in actifs.list_assets(DEST)]
unreal.log(f"SION actifs enregistrés : {enregistre} " + str({t: types.count(t) for t in sorted(set(types))}))
unreal.log(f"SION niveau enregistré : {niveaux.save_current_level()} {NIVEAU}")
if MODE == "calibrage":
    # relecture du niveau enregistré : l'instance doit y être, et ses sommets tomber sur ceux du témoin
    niveaux.load_level(NIVEAU)
    for a in acteurs.get_all_level_actors():
        if a.get_actor_label() != "HISM_CAL_modele":
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            unreal.log(f"SION relu : instances={c.get_instance_count()} mesh={c.get_editor_property('static_mesh')}")
            if not c.get_instance_count():
                continue
            r = c.get_instance_transform(0, world_space=True)
            r = r[-1] if isinstance(r, tuple) else r
            # flèche du modèle, repère Unreal (cm, Y inversé)
            pts = [r.transform_location(unreal.Vector(x * 100, -y * 100, 0)) for x, y in
                   ((-0.2, 0), (0.2, 0), (0.2, 4), (0.6, 4), (0, 5), (-0.6, 4), (-0.2, 4))]
            lo = unreal.Vector(min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts))
            hi = unreal.Vector(max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts))
            unreal.log(f"SION instance CAL_modele min={lo} max={hi}")
unreal.log("SION import terminé : " + MODE)
