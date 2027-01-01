"""Masque 70_FENETRES_COMMUNE : hors du centre, le matériau des murs dessine déjà les fenêtres (fenetres_facades_shader.py) ;
les deux se superposaient. Rien n'est supprimé : réafficher la collection pour revenir en arrière. Usage : -- enregistrer."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer

assert "enregistrer" in sys.argv
c = bpy.data.collections["70_FENETRES_COMMUNE"]
c.hide_render = c.hide_viewport = True
enregistrer()
print("RESULTAT=OK", flush=True)
