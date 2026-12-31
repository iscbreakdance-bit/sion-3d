"""Images de contrôle de /Game/Sion/Pilote/L_Sion_Pilote, sans rien enregistrer. Lancé par lancer_images.sh (rendu réel, pas -nullrhi).
Soleil, ciel et caméra sont ajoutés seulement en mémoire. Vues : mêmes repères que les rendus Blender (scène en mètres).
Sorties : 07_SUIVI/unreal_images/*.png. © swisstopo · © OpenStreetMap contributors."""
import time
from pathlib import Path

import unreal

SORTIE = Path(__file__).resolve().parents[2] / "07_SUIVI" / "unreal_images"
SORTIE.mkdir(parents=True, exist_ok=True)
VUES = [("UE_planta_haut", (-120, -60, 640), (-200, 200, 520), 60),
        ("UE_grandpont_bornes", (-27, 243, 519.1), (-21, 263, 519.0), 65),
        ("UE_grenette", (-31, 322, 521.3), (-23, 340, 521.8), 75)]
ATTENTE, PAR_VUE = 60.0, 10.0  # secondes : compilation des shaders, puis stabilisation de chaque vue
acteurs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
niveaux = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not niveaux.load_level("/Game/Sion/Pilote/L_Sion_Pilote"):
    raise SystemExit("niveau pilote absent")


def ue(p):
    return unreal.Vector(p[0] * 100, -p[1] * 100, p[2] * 100)


presents = {type(a).__name__ for a in acteurs.get_all_level_actors()}
origine = ue((-120, 260, 700))
if "DirectionalLight" not in presents:
    s = acteurs.spawn_actor_from_class(unreal.DirectionalLight, origine, unreal.Rotator(roll=0, pitch=-42, yaw=-120))
    c = s.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property("atmosphere_sun_light", True)
if "SkyAtmosphere" not in presents:
    acteurs.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
if "SkyLight" not in presents:
    c = acteurs.spawn_actor_from_class(unreal.SkyLight, origine).get_component_by_class(unreal.SkyLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property("real_time_capture", True)

monde = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
cible = unreal.RenderingLibrary.create_render_target2d(monde, 1600, 1000, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cam = acteurs.spawn_actor_from_class(unreal.SceneCapture2D, origine)
comp = cam.get_component_by_class(unreal.SceneCaptureComponent2D)
comp.set_editor_property("texture_target", cible)
comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
comp.set_editor_property("always_persist_rendering_state", True)
comp.set_editor_property("capture_every_frame", False)
comp.set_editor_property("capture_on_movement", False)
etat = {"i": -1, "fin": time.time() + ATTENTE}


def placer(i):
    _, a, b, fov = VUES[i]
    a, b = ue(a), ue(b)
    cam.set_actor_location_and_rotation(a, unreal.MathLibrary.find_look_at_rotation(a, b), False, True)
    comp.set_editor_property("fov_angle", fov)


def image(_dt):
    try:
        comp.capture_scene()
        if time.time() < etat["fin"]:
            return
        if etat["i"] >= 0:
            nom = VUES[etat["i"]][0]
            unreal.RenderingLibrary.export_render_target(monde, cible, str(SORTIE), nom + ".png")
            unreal.log("SION image " + nom)
        etat["i"] += 1
        if etat["i"] < len(VUES):
            placer(etat["i"]); etat["fin"] = time.time() + PAR_VUE
            return
        unreal.log("SION images terminées")
    except Exception as e:
        unreal.log_error(f"SION ECHEC {e}")
    unreal.unregister_slate_post_tick_callback(poignee)
    unreal.SystemLibrary.quit_editor()


placer(0)
poignee = unreal.register_slate_post_tick_callback(image)
unreal.log("SION images : attente des shaders")
