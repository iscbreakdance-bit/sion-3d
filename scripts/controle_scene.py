"""Lecture seule (rien n'est enregistré). (1) Base géographique : une ligne par objet de la maquette, position LV95,
dimensions, triangles, maillage partagé. (2) Contrôle : objets vides, faces d'aire nulle, sommets non finis.
Sorties : 07_SUIVI/base/elements.csv.gz, controle.json et CONTROLE.md."""
import csv, gzip, json, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

R = Path(__file__).resolve().parents[1] / "07_SUIVI/base"; R.mkdir(parents=True, exist_ok=True)
cache, lignes, res = {}, 0, {}
# une seule passe sur les collections : o.users_collection reparcourt tout le fichier à chaque appel
col_de = {}
for c in [*bpy.data.collections, *(s.collection for s in bpy.data.scenes)]:
    for o in c.objects: col_de.setdefault(o.name, c.name)
def mesure(me):
    if me.name not in cache:
        n = len(me.polygons)
        tot = np.empty(n, dtype=np.int32); me.polygons.foreach_get("loop_total", tot)
        aire = np.empty(n, dtype=np.float32); me.polygons.foreach_get("area", aire)
        co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", co)
        cache[me.name] = (n, int((tot - 2).sum()), int((aire < 1e-8).sum()), int((~np.isfinite(co)).sum()))
    return cache[me.name]
with gzip.open(R / "elements.csv.gz", "wt", newline="") as f:
    w = csv.writer(f)
    w.writerow(["nom", "collection", "type", "E_LV95", "N_LV95", "altitude", "largeur", "profondeur", "hauteur", "triangles", "maillage", "utilisateurs_maillage", "visible_rendu"])
    for o in bpy.data.objects:
        col = col_de.get(o.name, "")
        c = res.setdefault(col, {"objets": 0, "triangles_affiches": 0, "triangles_stockes": 0, "maillages": set(), "vides": 0, "faces_nulles": 0, "non_finis": 0})
        c["objets"] += 1
        m = o.matrix_world
        pts = [m @ Vector(b) for b in o.bound_box] if o.type == "MESH" else [m.translation]
        mn = [min(p[i] for p in pts) for i in range(3)]; mx = [max(p[i] for p in pts) for i in range(3)]
        tri, nom_me, users = 0, "", 0
        if o.type == "MESH":
            me = o.data
            n, tri, nulles, nf = mesure(me); nom_me, users = me.name, me.users
            c["triangles_affiches"] += tri
            if me.name not in c["maillages"]:
                c["maillages"].add(me.name); c["triangles_stockes"] += tri; c["faces_nulles"] += nulles; c["non_finis"] += nf
            c["vides"] += n == 0
        w.writerow([o.name, col, o.type, round((mn[0] + mx[0]) / 2 + 2594000, 2), round((mn[1] + mx[1]) / 2 + 1120000, 2), round(mn[2], 2),
                    round(mx[0] - mn[0], 2), round(mx[1] - mn[1], 2), round(mx[2] - mn[2], 2), tri, nom_me, users, int(not o.hide_render)])
        lignes += 1
for c in res.values(): c["maillages"] = len(c["maillages"])
tot = {k: sum(c[k] for c in res.values()) for k in ("objets", "triangles_affiches", "triangles_stockes", "maillages", "vides", "faces_nulles", "non_finis")}
(R / "controle.json").write_text(json.dumps({"total": tot, "collections": res}, ensure_ascii=False, indent=1))
md = ["# Contrôle de la maquette (lecture seule)", "", "Positions LV95 du centre de la boîte englobante, objet par objet : elements.csv.gz. Les bâtiments groupés en un objet ne sont pas séparés.", "",
      "| Collection | Objets | Triangles affichés | Triangles stockés | Maillages | Vides | Faces nulles |", "|---|---|---|---|---|---|---|"]
for k, c in sorted(res.items(), key=lambda x: -x[1]["triangles_affiches"]):
    md.append(f"| {k} | {c['objets']} | {c['triangles_affiches']} | {c['triangles_stockes']} | {c['maillages']} | {c['vides']} | {c['faces_nulles']} |")
md.append(f"| **Total** | {tot['objets']} | {tot['triangles_affiches']} | {tot['triangles_stockes']} | {tot['maillages']} | {tot['vides']} | {tot['faces_nulles']} |")
(R / "CONTROLE.md").write_text("\n".join(md) + "\n")
print("RAPPORT lignes", lignes, "total", tot)

# diagnostic : blocs hauts et fins de la pierre des monuments près de la cathédrale
import bmesh
for o in [o for o in bpy.data.objects if o.name.startswith("Monuments_pierre")]:
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    par = list(range(len(bm.verts)))
    def rac(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    pos = {}
    for v in bm.verts:
        k = tuple(round(c, 2) for c in v.co)
        if k in pos: par[rac(v.index)] = rac(pos[k])
        else: pos[k] = v.index
    for fa in bm.faces:
        for v in fa.verts[1:]: par[rac(v.index)] = rac(fa.verts[0].index)
    blocs = {}
    for v in bm.verts: blocs.setdefault(rac(v.index), []).append(v.co)
    vus = []
    for vs in blocs.values():
        e = [max(p[i] for p in vs) - min(p[i] for p in vs) for i in range(3)]
        c = [sum(p[i] for p in vs) / len(vs) for i in range(3)]
        if math.dist(c[:2], (-101, 303)) < 7: vus.append((tuple(round(x, 1) for x in c), tuple(round(x, 1) for x in e), len(vs)))
    print("RAPPORT blocs", o.name, len(blocs), vus[:12])
    bm.free()
