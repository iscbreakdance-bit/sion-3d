"""Repose les anciens rubans 05_ROUTES_SWISSTLM3D sur le terrain (+0,015 m). Ils flottaient d'environ 0,7 m.
Seuls les sommets entre +0,15 et +1,5 m sont abaissés (les ponts et les creux restent). Hauteur d'origine gardée dans
l'attribut de sommet « z_origine ». Usage : poser_rubans_05.py <appliquer|annuler>. Ensuite relancer marquages_route.py."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import enregistrer, sol_bvh
mode = sys.argv[-1]
if mode not in ("appliquer", "annuler"): sys.exit("usage : poser_rubans_05.py <appliquer|annuler>")
sol = sol_bvh(); total = 0
for o in bpy.data.collections["05_ROUTES_SWISSTLM3D"].objects:
    me = o.data; mw = o.matrix_world; inv = mw.inverted()
    att = me.attributes.get("z_origine")
    if mode == "annuler":
        if att is None: continue
        for v, a in zip(me.vertices, att.data): v.co.z = a.value; total += 1
        me.attributes.remove(att)
    else:
        if att is not None: continue
        att = me.attributes.new("z_origine", "FLOAT", "POINT")
        att.data.foreach_set("value", [v.co.z for v in me.vertices])
        for v in me.vertices:
            p = mw @ v.co; z = sol(p.x, p.y)
            if z is not None and 0.15 < p.z - z < 1.5:
                p.z = z + 0.015; v.co = inv @ p; total += 1
    me.update()
print("RAPPORT rubans 05", mode, "sommets modifies", total)
enregistrer(); print("RAPPORT enregistre")
