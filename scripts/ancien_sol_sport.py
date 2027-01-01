"""L'ancien gazon générique (OSM_terrains_sport, 25 cm) perce les nouveaux terrains : les faces entièrement à l'intérieur d'un terrain
sont déplacées dans la collection masquée ARBRES_RETIRES (rien détruit). Usage : -- enregistrer ; ou « ancienssols » dans le contrôle."""
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from terrains_sport import dedans, terrains  # noqa: E402


def poser():
    o = bpy.data.objects["OSM_terrains_sport"]
    me, mw = o.data, o.matrix_world
    gardes = bpy.data.collections["ARBRES_RETIRES"]
    assert "retire_" + o.name not in bpy.data.objects
    polys = [(r, min(p.x for p in r), max(p.x for p in r), min(p.y for p in r), max(p.y for p in r)) for _, r in terrains()]
    bm = bmesh.new()
    bm.from_mesh(me)

    def dans(v):
        p = (mw @ v.co).xy
        return any(x0 <= p.x <= x1 and y0 <= p.y <= y1 and dedans(p, r) for r, x0, x1, y0, y1 in polys)

    inside = {v.index for v in bm.verts if dans(v)}
    bm.faces.ensure_lookup_table()
    choisies = {f.index for f in bm.faces if all(v.index in inside for v in f.verts)}
    print("RAPPORT ancien sol : faces", len(bm.faces), "retirées", len(choisies), flush=True)
    garde = bm.copy()
    garde.faces.ensure_lookup_table()
    bmesh.ops.delete(garde, geom=[f for f in garde.faces if f.index not in choisies], context="FACES")
    copie = bpy.data.meshes.new("retire_" + o.name)
    garde.to_mesh(copie)
    garde.free()
    for m in me.materials:
        copie.materials.append(m)
    ob = bpy.data.objects.new("retire_" + o.name, copie)
    ob.matrix_world = mw
    ob["origine"] = o.name
    gardes.objects.link(ob)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in choisies], context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()
    return len(choisies)


if __name__ == "__main__":
    assert "enregistrer" in sys.argv
    from commun import enregistrer

    assert poser()
    enregistrer()
    print("RESULTAT=OK", flush=True)
