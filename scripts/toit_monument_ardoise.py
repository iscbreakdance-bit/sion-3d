"""Éclaircit le matériau « Monument ardoise » (toit de l'église, plus sombre que la photo aérienne). Relançable."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer  # noqa: E402

m = bpy.data.materials["Monument ardoise"]
b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
av = tuple(b.inputs["Base Color"].default_value)
print("RAPPORT avant", [round(v, 3) for v in av], "liens", bool(b.inputs["Base Color"].links))
rampe = next((x for x in m.node_tree.nodes if x.type == "VALTORGB"), None)
if rampe is not None and not m.get("eclairci"):
    for e in rampe.color_ramp.elements:
        e.color = tuple(min(c * 2.2, 0.45) for c in e.color[:3]) + (1.0,)
    m["eclairci"] = True
    enregistrer()
    print("RAPPORT rampe éclaircie ×2,2 et enregistré")
else:
    print("RAPPORT rien changé (pas de rampe ou déjà éclairci)")
