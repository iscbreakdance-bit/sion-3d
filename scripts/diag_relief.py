"""Lecture seule : grille des hauteurs du sol autour de l'avenue de la Gare, écrite dans le dossier de travail de la session."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import sol_bvh  # noqa: E402

sortie = sys.argv[sys.argv.index("--") + 1]
sol = sol_bvh()
g = np.array([[(lambda z: np.nan if z is None else z)(sol(x, y)) for x in range(-210, -79)] for y in range(-440, -299)])
np.save(sortie, g)
print("RAPPORT z", np.nanmin(g), np.nanmax(g), flush=True)
print("RESULTAT=OK", flush=True)
