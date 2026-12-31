"""La maquette vue depuis Valère vers l'ouest, au cadrage des photos de l'auteur (07_SUIVI/references/vue_depuis_valere).
Cadrage ESTIMÉ d'après les images. N'enregistre JAMAIS le .blend. Usage : vue_valere.py <dossier> [largeur]"""
import math
from pathlib import Path

_src = (Path(__file__).resolve().parent / "video_drone.py").read_text()
import sys

_a = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + ["vue", _a[0]] + _a[1:]
exec(_src.split("precedent = None")[0])  # mêmes réglages et allègement de la végétation que la vidéo

dg = bpy.context.evaluated_depsgraph_get()
CAP, PIQUE, FOCALE = 209.0, -9.0, 26.0  # degrés (0 = est, 90 = nord), mm


def dessus(x, y):
    hit, p, *_ = sc.ray_cast(dg, Vector((x, y, 900)), Vector((0, 0, -1)))
    return p.z if hit else zsol(x, y)


# point le plus haut du flanc ouest de Valère (terrain seul, pour ne pas monter sur un toit)


def degage(x, y, z):
    """Vrai si rien à moins de 50 m dans le champ (les toits de Valère ne masquent pas la ville)."""
    for dc in (-32, -18, 0, 18, 32):
        for dp in (PIQUE - 8, PIQUE, PIQUE + 14):
            a, t = math.radians(CAP + dc), math.radians(dp)
            d = Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t)))
            if sc.ray_cast(dg, Vector((x, y, z)), d, distance=50)[0]:
                return False
    return True


# le point dégagé le plus bas possible parmi les hauteurs du flanc ouest de Valère (les photos voient les ruines de près)
choix = [(zsol(x, y) + h, x, y) for x in range(170, 271, 5) for y in range(230, 321, 5) for h in (3, 6, 10)
         if zsol(x, y) > 600]
z, x, y = min((c for c in choix if degage(c[1], c[2], c[0])), key=lambda c: -c[0])
r.resolution_x, r.resolution_y = LARG, LARG * 3 // 4
cam.lens = FOCALE
oc.location = (x, y, z)
a, t = math.radians(CAP), math.radians(PIQUE)
oc.rotation_euler = Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t))).to_track_quat("-Z", "Y").to_euler()
moteur("eevee")
sc.eevee.taa_render_samples = 16
r.filepath = str(dossier / "vue_valere.jpg")
bpy.ops.render.render(write_still=True)
print("RAPPORT caméra", x, y, round(z, 1), "sol", round(zsol(x, y), 1))
