"""Retire les arbres plantés dans un bâtiment ou sur une chaussée (gardés dans ARBRES_RETIRES, masquée).
Masque fait par masque_arbres.py. Usage : -- enregistrer ; ou « arbresbatis » dans le contrôle."""
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import nettoyer_pistes  # noqa: E402


def poser():
    m = np.load(ICI.parent / "03_GEODATA/masque_sans_arbres.npy")

    def masque(p):
        i = np.clip((p[:, 0] + 9000).astype(int), 0, m.shape[1] - 1)
        j = np.clip((p[:, 1] + 9000).astype(int), 0, m.shape[0] - 1)
        return m[j, i]

    return nettoyer_pistes.poser(masque=masque)


if __name__ == "__main__":
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser(), "aucun arbre trouvé"
    enregistrer()
    print("RESULTAT=OK", flush=True)
