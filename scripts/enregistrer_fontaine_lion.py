"""Enregistre la fontaine du Lion (V2, accord de l'auteur du 31.12) dans SION_3D.blend. Les dalles ne changent pas."""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import essai_grand_pont

assert "58_FONTAINE_LION" not in bpy.data.collections, "fontaine déjà enregistrée"
col = essai_grand_pont.appliquer(dalles=False)
col.name = "58_FONTAINE_LION"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_mainfile(relative_remap=False)
print("RAPPORT enregistré : objets", len(col.objects), flush=True)
