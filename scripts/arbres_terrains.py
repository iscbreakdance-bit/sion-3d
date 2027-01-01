"""Retire les arbres semés sur les terrains de sport (même méthode que l'aéroport : gardés dans ARBRES_RETIRES, masquée).
Contours © contributeurs OpenStreetMap. Usage : -- enregistrer ; ou « arbressport » dans le contrôle."""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import nettoyer_pistes  # noqa: E402
from terrains_sport import terrains  # noqa: E402


def poser():
    return nettoyer_pistes.poser(([], [r for _, r in terrains()]))


if __name__ == "__main__":
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser(), "aucun arbre trouvé"
    enregistrer()
    print("RESULTAT=OK", flush=True)
