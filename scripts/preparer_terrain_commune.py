"""Assemble les tuiles swissALTI3D en grille locale de 10 m pour Blender."""
from pathlib import Path
import json
import numpy as np
import rasterio
from rasterio.merge import merge

ROOT = Path(__file__).resolve().parents[1]
fichiers = sorted((ROOT / "03_GEODATA" / "Terrain_commune").glob("*.tif"))
if len(fichiers) != 110:
    raise RuntimeError(f"110 tuiles attendues, trouvé {len(fichiers)}")
sources = [rasterio.open(f) for f in fichiers]
try:
    donnees, transform = merge(sources, bounds=(2589000, 1113500, 2599500, 1123000), res=10, nodata=-9999)
finally:
    for source in sources:
        source.close()
z = donnees[0].astype(np.float32)
sortie = ROOT / "05_BLENDER" / "moderne"
sortie.mkdir(parents=True, exist_ok=True)
np.savez_compressed(sortie / "terrain_commune_10m.npz", z=z, transform=np.array(transform)[:6])
info = {
    "crs": "EPSG:2056", "bbox": [2589000, 1113500, 2599500, 1123000],
    "origine_E": 2594000, "origine_N": 1120000, "pas_m": 10,
    "shape_lignes_colonnes": list(z.shape), "sommets": int(z.size),
    "altitude_min": float(np.nanmin(z)), "altitude_max": float(np.nanmax(z)),
    "valeurs_invalides": int(np.sum(z == -9999)), "source": "swissALTI3D 2024",
}
(sortie / "terrain_commune_10m.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
print(json.dumps(info))
