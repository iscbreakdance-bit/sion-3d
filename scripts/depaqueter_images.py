"""Ressort du .blend les images qui existent à l'identique sur le disque (photos aériennes…), pour alléger le rendu.
Les textures des plantes restent incluses. N'enlève une copie incluse que si le fichier externe est identique octet pour octet."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer
plantes = ("shrub_0", "tree_small", "island_tree", "grass_medium")
n, gain = 0, 0
for i in bpy.data.images:
    if not i.packed_file:
        continue
    f = Path(bpy.path.abspath(i.filepath, library=i.library)) if i.filepath else None
    if i.name.startswith(plantes):
        continue
    if f and f.is_file() and f.stat().st_size == i.packed_file.size and f.read_bytes() == i.packed_file.data:
        gain += i.packed_file.size; n += 1
        print("RAPPORT ressortie", i.name, round(i.packed_file.size / 1e6, 1), "Mo")
        i.unpack(method="REMOVE")
    else:
        print("RAPPORT gardée incluse", i.name, i.filepath)
print("RAPPORT total", n, round(gain / 1e6), "Mo")
if n:
    enregistrer()
    print("RAPPORT enregistré")
