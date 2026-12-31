"""Corrige les murs qui débordent, pose les devantures du Grand-Pont (59_DEVANTURES_GP) et enregistre SION_3D.blend.
Refuse d'enregistrer si un mur déborde encore, si le n° 42 n'est pas réparé ou si une façade manque. Accord de l'auteur nécessaire."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commun
import epaisseur_sens
import essai_devantures_gp as dev

assert dev.NOM not in bpy.data.collections, "devantures déjà enregistrées"
if not epaisseur_sens.corriger():
    raise RuntimeError("murs pas tous corrigés : rien enregistré")
col = dev.appliquer()
commun.enregistrer()
print("RAPPORT enregistré : objets", len(col.objects), flush=True)
print("RESULTAT=OK", flush=True)
