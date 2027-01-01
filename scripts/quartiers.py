"""Enregistre plusieurs quartiers d'un coup. Usage : -- <Quartier> [<Quartier> …] enregistrer."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer
from quartier_balcons import QUARTIERS, poser

assert "enregistrer" in sys.argv
noms = [a for a in sys.argv[sys.argv.index("--") + 1:] if a in QUARTIERS]
assert noms
for q in noms:
    poser(q)
enregistrer()
print("RESULTAT=OK", flush=True)
