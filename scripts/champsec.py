"""Enregistre la zone Champsec : balcons et entrées des immeubles (Petit et Grand Champsec) et toits de l'hôpital."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer
from quartier_balcons import poser as balcons
from toits_hopital import poser as toits

assert "enregistrer" in sys.argv
balcons("PetitChampsec")
balcons("GrandChampsec")
toits()
enregistrer()
print("RESULTAT=OK", flush=True)
