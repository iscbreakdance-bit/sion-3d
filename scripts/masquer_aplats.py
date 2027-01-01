"""Masque les aplats de couleur unie (champs, prés, gazons, jardins, broussailles) qui cachent la photo aérienne.
Rien n'est supprimé : les objets sont seulement masqués, la géométrie reste.
Usage : creneau.sh masquer_aplats.py enregistrer   (l'essai en images passe par controle_enregistre.py)"""
import sys
from pathlib import Path

import bpy

APLATS = ("VILLAGE_champ", "VILLAGE_pre", "VILLAGE_gazon", "VILLAGE_jardins_familiaux", "VILLAGE_broussailles")


def masquer():
    trouves = [bpy.data.objects[n] for n in APLATS if n in bpy.data.objects]
    for o in trouves:
        o.hide_render = o.hide_viewport = True
    print("RAPPORT aplats masqués :", [o.name for o in trouves], "absents :", [n for n in APLATS if n not in bpy.data.objects], flush=True)
    return trouves


if __name__ == "__main__" and "enregistrer" in sys.argv:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from commun import enregistrer

    assert masquer(), "aucun aplat trouvé : rien enregistré"
    enregistrer()
    print("RAPPORT enregistré", flush=True)
    print("RESULTAT=OK", flush=True)
