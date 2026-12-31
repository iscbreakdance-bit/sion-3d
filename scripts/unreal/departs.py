"""Pose dans L_Sion_Pilote les points de départ servant à mesurer la fluidité (étiquettes GRANDPONT et PLANTA), puis enregistre.
Lancé par lancer_fluidite.sh. Rangés dans « Sion_Pilote/Departs » : un nouvel import les retire avec le reste."""
import unreal

acteurs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
niveaux = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not niveaux.load_level("/Game/Sion/Pilote/L_Sion_Pilote"):
    raise SystemExit("niveau pilote absent")
for a in acteurs.get_all_level_actors():
    if str(a.get_folder_path()).startswith("Sion_Pilote/Departs"):
        acteurs.destroy_actor(a)
# mêmes points de vue que les images de contrôle (scène en mètres)
for nom, p, vers in (("GRANDPONT", (-27, 243, 519.6), (-21, 263, 519.4)), ("PLANTA", (-120, -60, 640), (-200, 200, 520))):
    a, b = (unreal.Vector(q[0] * 100, -q[1] * 100, q[2] * 100) for q in (p, vers))
    d = acteurs.spawn_actor_from_class(unreal.PlayerStart, a, unreal.MathLibrary.find_look_at_rotation(a, b))
    d.set_editor_property("player_start_tag", nom)
    d.set_actor_label("Depart_" + nom)
    d.set_folder_path("Sion_Pilote/Departs")
unreal.log(f"SION départs posés, enregistré : {niveaux.save_current_level()}")
unreal.SystemLibrary.quit_editor()
