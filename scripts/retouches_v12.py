"""Retire de 114_NUMEROS_COMPLEMENT les numéros déjà présents dans 113 (même texte à moins de 60 m) et ajuste la hauteur des volumes
estimés de 106 qui ont pu être mesurés sur swissSURFACE3D (07_SUIVI/hauteurs_volumes_106.json). Usage : -- enregistrer."""
import json
import sys
from pathlib import Path

import bpy

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from commun import enregistrer

assert "enregistrer" in sys.argv


def texte(o):
    return o.data.name.split(".")[0]


vus = [(texte(o), o.location.xy.copy()) for o in bpy.data.collections["113_NUMEROS_MAISONS"].objects]
col = bpy.data.collections["114_NUMEROS_COMPLEMENT"]
retires = 0
for o in list(col.objects):
    if any(t == texte(o) and (o.location.xy - p).length < 60 for t, p in vus):
        bpy.data.objects.remove(o)
        retires += 1
    else:
        vus.append((texte(o), o.location.xy.copy()))
print("RAPPORT numéros en double retirés", retires, "restent", len(col.objects), flush=True)
assert retires < 47 + 1

me = bpy.data.collections["106_VOLUMES_MANQUANTS"].objects[0].data
mesures = json.loads((ICI.parent / "07_SUIVI/hauteurs_volumes_106.json").read_text())
sys.argv.append("")
par = list(range(len(me.vertices)))


def r(i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


for p in me.polygons:
    for v in p.vertices[1:]:
        par[r(v)] = r(p.vertices[0])
groupes = {}
for v in me.vertices:
    groupes.setdefault(r(v.index), []).append(v)
for i, g in enumerate(groupes.values()):  # même ordre que diag_volumes.py
    if str(i) in mesures:
        for v in g[len(g) // 2:]:
            v.co.z = mesures[str(i)]["toit"]
me.update()
print("RAPPORT hauteurs mesurées appliquées", len(mesures), flush=True)
enregistrer()
print("RESULTAT=OK", flush=True)
