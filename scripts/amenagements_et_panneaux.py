"""Enregistre ensemble les aménagements OSM et les panneaux stop et cédez-le-passage."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from amenagements import poser as amenagements
from commun import enregistrer
from panneaux import poser as panneaux

assert "enregistrer" in sys.argv
amenagements()
panneaux()
enregistrer()
print("RESULTAT=OK", flush=True)
