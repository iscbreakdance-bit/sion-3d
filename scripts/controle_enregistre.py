"""Rendu de contrôle du fichier enregistré : une vue par morceau. Rien n'est enregistré.
Usage : creneau.sh controle_enregistre.py <dossier> [sans_aplats] [vues=C6_alaia,C8_sol]"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import details_villages as dv  # noqa: E402
import gare_v2  # noqa: E402
from commun import credit, sol_bvh  # noqa: E402

COLLECTIONS = ("60_RUES_SCANVAN", "61_PLANTA_V2", "62_ALAIA_BAY", "63_MONT_ORGE", "64_GARE_V2", "59_DEVANTURES_GP", "50_STADE_TOURBILLON")

args = [a for a in sys.argv[sys.argv.index("--") + 1:] if a != "--"]
sortie = Path(next(a for a in args if a != "sans_aplats" and "=" not in a))
manque = [n for n in COLLECTIONS if n not in bpy.data.collections]
print("RAPPORT collections enregistrées :", {n: len(bpy.data.collections[n].all_objects) for n in COLLECTIONS if n not in manque}, flush=True)
print("RAPPORT manquantes :", manque or "aucune", flush=True)
assert not manque
print("RAPPORT matières de sol à 0,5 m :", len([m for m in bpy.data.materials if m.name.startswith("SOL05_")]), flush=True)

if "sans_aplats" in args:
    from masquer_aplats import masquer

    assert masquer(), "aucun aplat trouvé"
if "sud" in args:
    from lisser_gare import corriger

    corriger()
if "industrie" in args:
    from pose_industrie import poser as poser_bacs

    poser_bacs()
if "campus" in args:
    from campus_facades import poser as poser_campus

    poser_campus()
if "commune" in args:
    from facades_commune import poser as poser_commune

    poser_commune()
if "pistes" in args:
    from nettoyer_pistes import poser as nettoyer

    nettoyer()
if "complement" in args:
    from ouvrages_complement import poser as poser_complement

    poser_complement()
if "cimetieres" in args:
    from cimetieres_pylones import poser as poser_cimetieres

    poser_cimetieres()
if "courgare" in args:
    from cour_de_gare import poser as poser_courgare

    poser_courgare()
if "abords" in args:
    from abords_cour_de_gare import poser as poser_abords

    poser_abords()
if "avenue" in args:
    from rez_avenue_gare import poser as poser_avenue

    poser_avenue()
if "tremies" in args:
    from tremies_gare import poser as poser_tremies

    poser_tremies()
if "lucarnes" in args:
    from toits_centre import poser as poser_lucarnes

    poser_lucarnes()
if "lampes" in args:
    from lampadaires_rues import poser as poser_lampes

    poser_lampes()
if "sports" in args:
    from terrains_sport import poser as poser_sports

    poser_sports()
if "arbressport" in args:
    from arbres_terrains import poser as poser_arbres

    poser_arbres()
if "arbresbatis" in args:
    from arbres_batis import poser as poser_arbres_batis

    poser_arbres_batis()
if "ancienssols" in args:
    from ancien_sol_sport import poser as poser_anciens_sols

    poser_anciens_sols()
if "retouche" in args:
    from retouche_terrains import poser as poser_retouche

    poser_retouche()
for a in args:
    if a.startswith("quartier="):
        from quartier_balcons import poser as poser_quartier

        poser_quartier(a.split("=")[1])
if "beauxarbres" in args:
    from beaux_arbres import poser as poser_beaux

    poser_beaux()
if "soldetail" in args:
    from sol_detail import poser as poser_sol_detail

    poser_sol_detail()
if "tohopital" in args:
    from toits_hopital import poser as poser_toits_hopital

    poser_toits_hopital()
if "maisons" in args:
    from maisons import poser as poser_maisons

    poser_maisons()
if "panneaux" in args:
    from panneaux import poser as poser_panneaux

    poser_panneaux()
if "amenagements" in args:
    from amenagements import poser as poser_amenagements

    poser_amenagements()
if "corr2" in args:
    from corrections_106 import poser as poser_c2

    poser_c2()
if "dedoub" in args:
    from dedoublonner_fenetres import dedoublonner

    dedoublonner()
for nom_c in [y for x in args if x.startswith("cacher=") for y in x[7:].split(",")]:  # essai : ce calque n'est pas rendu
    bpy.data.collections[nom_c].hide_render = True
    for o_c in bpy.data.collections[nom_c].all_objects:
        o_c.hide_render = True
if "v11" in args:
    from complements_v11 import poser as poser_v11

    poser_v11()
if "plaques" in args:
    from plaques_rues import poser as poser_pl

    poser_pl()
if "numeros2" in args:
    from numeros_complement import poser as poser_n2

    poser_n2()
if "enseignes" in args:
    from enseignes_commune import poser as poser_en

    poser_en()
if "terrasses" in args:
    from terrasses_pharmacies import poser as poser_te

    poser_te()
if "haies" in args:
    from haies_golf import poser as poser_hg

    poser_hg()
if "champsec" in args:
    from champsec_toits import poser as poser_ch

    poser_ch()
if "champsec2" in args:
    from champsec_facades import poser as poser_cf

    poser_cf()
if "toits" in args:
    from toits_photo import poser

    poser()
sol = sol_bvh()


def p(x, y, h):
    return Vector((x, y, sol(x, y) + h))


def drone(x, y, recul, haut):
    return p(x - recul * 0.6, y - recul, haut), p(x, y, 2.0)


gx, gy = gare_v2.scene(*gare_v2.VUES["GA_haut"][1][:2])
# nom : (position, cible, focale, rayon d'allègement)
VUES = {
    "C1_stade": (*drone(1150, 195, 140, 110), 32, 40),
    "C2_planta": (*drone(-232, 150, 60, 45), 28, 25),
    "C3_gare": (*drone(gx, gy, 90, 65), 28, 35),
    "C4_grand_pont": (p(-21, 215, 1.8), p(-20, 290, 3.5), 26, 30),
    "C5_rue_ritz": (p(-182.5, 419.5, 2.0), p(-200, 411, 2.0), 20, 25),
    "C6_alaia": (*drone(-2857, -1925, 160, 110), 30, 45),
    "C7_mont_orge": (*drone(-2030, -88, 90, 55), 32, 40),
    "C9_gare_sud": (p(*gare_v2.scene(-48, 74), 14.0), p(*gare_v2.scene(-22, 56), 0.5), 35, 25),
    "C10_toits": (*drone(-60, 260, 260, 210), 35, 45),
    "C11_toit_pres": (Vector((-100, 235, 720)), Vector((-100, 250, 500)), 50, 20),
    "C12_industrie": (*drone(200, -478, 55, 38), 30, 40),
    "C13_campus": (p(225, -505, 16.0), p(215, -455, 12.0), 28, 40),
    "C14_bramois": (*drone(3050, -250, 170, 130), 32, 45),
    "C15_aeroport": (*drone(-1900, -1200, 380, 300), 30, 45),
    "C16_uvrier": (*drone(4000, 1500, 300, 240), 30, 45),
    "C17_chateauneuf": (*drone(-3400, -1500, 300, 240), 30, 45),
    "C18_champsec": (*drone(1800, 0, 320, 250), 30, 45),
    "C19_hopital": (*drone(1830, 420, 210, 150), 30, 45),
    "C20_cimetiere": (*drone(-801, 2166, 110, 85), 32, 40),
    "C21_courgare": (*drone(40, -385, 120, 95), 30, 45),
    "C22_courgare_rue": (p(-20, -455, 14.0), p(20, -375, 10.0), 26, 40),
    "C23_avenue": (p(-165, -381, 4.0), p(-120, -359, 3.0), 24, 40),
    "C24_tremies": (*drone(-145, -368, 25, 110), 28, 35),
    "C25_toits": (*drone(-40, 320, 70, 75), 30, 45),
    "C26_vissigen": (*drone(1051, -847, 110, 90), 30, 40),
    "C27_vissigen_rue": (p(991, -887, 3.0), p(1071, -837, 3.0), 24, 40),
    "C28_foot": (*drone(2555, 416, 110, 75), 30, 40),
    "C29_tennis": (*drone(1364, 340, 80, 55), 30, 40),
    "C30_rhone": (*drone(647, -312, 130, 80), 28, 40),
    "C31_bramois": (*drone(3288, -582, 120, 70), 30, 40),
    "C32_quartier": (*drone(1118, -381, 95, 55), 30, 40),
    "C33_champsec": (*drone(1827, 416, 150, 90), 30, 40),
    "C34_chateauneuf": (*drone(-4351, -1374, 150, 90), 30, 40),
    "C35_stguerin": (*drone(-900, -67, 140, 85), 30, 40),
    "C36_platta": (*drone(242, 765, 140, 85), 30, 40),
    "C37_salins": (*drone(85, -1936, 130, 80), 30, 40),
    "C38_muraz": (*drone(-2103, 357, 60, 35), 35, 40),
    "C39_iles": (*drone(-2693, -2099, 220, 120), 30, 40),
    "C40_panneau": (*drone(832, -371, 22, 9), 35, 40),
    "C47_chemin": (*drone(430, -722, 22, 40), 30, 40),
    "C48_chemin2": (*drone(175, -846, 25, 45), 30, 40),
    "C49_toits": (*drone(60, 60, 70, 90), 30, 40),
    "P1_pont": (*drone(330, -784, 110, 60), 30, 45),
    "P2_pont": (*drone(1695, 504, 110, 60), 30, 45),
    "P3_pont": (*drone(397, -311, 110, 60), 30, 45),
    "P4_pont": (*drone(2118, 788, 110, 60), 30, 45),
    "P5_pont": (*drone(1063, 693, 110, 60), 30, 45),
    "P6_pont": (*drone(-735, -1514, 110, 60), 30, 45),
    "V1_piste": (*drone(-3480, -1598, 130, 120), 30, 60),
    "V2_helico": (*drone(-1149, -1101, 70, 75), 30, 60),
    "V3_hangars": (*drone(-1611, -1056, 140, 90), 30, 60),
    "C45_tourbillon": (*drone(487, 564, 120, 60), 30, 40),
    "C46_stade": (*drone(1190, 200, 140, 90), 30, 40),
    "C41_parking": (*drone(1095, 318, 55, 32), 32, 40),
    "C42_haies": (*drone(2645, -312, 55, 32), 32, 40),
    "C43_clotures": (*drone(-753, -1507, 55, 32), 32, 40),
    "C44_portails": (*drone(-2781, -1600, 55, 32), 32, 40),
    "C8_sol": (Vector((-2600, -2200, 1150)), Vector((-2500, -1500, 480)), 35, 40),
}
zone = next((x[5:] for x in args if x.startswith("zone=")), None)
if zone:  # trois vues d'un quartier : aérienne, oblique, à hauteur de piéton sur le chemin le plus proche du centre
    from quartier_balcons import QUARTIERS, local

    QUARTIERS = {**QUARTIERS, "Planta2": (46.2318, 7.3585), "Stade2": (46.2334, 7.3760)}  # absent de la liste des balcons
    c = local({"lat": QUARTIERS[zone][0], "lon": QUARTIERS[zone][1]})
    rues = [o.matrix_world @ v.co for n in ("05_ROUTES_SWISSTLM3D", "14_CHEMINS_SECTEUR", "36_ROUTES_FUSION")
            for o in bpy.data.collections[n].objects if o.type == "MESH" for v in o.data.vertices]
    ici = min(rues, key=lambda v: (v.x - c.x) ** 2 + (v.y - c.y) ** 2)
    la = min(rues, key=lambda v: abs(((v.x - ici.x) ** 2 + (v.y - ici.y) ** 2) ** 0.5 - 30))
    z = Vector((0, 0, 1.7))
    VUES = {f"{zone}_1_aerien": (*drone(c.x, c.y, 380, 300), 30, 60), f"{zone}_2_oblique": (*drone(c.x, c.y, 100, 60), 30, 45),
            f"{zone}_3_pieton": (ici + z, la + z, 24, 30)}
if "planta_vues" in args:  # cadré sur la place elle-même (61_PLANTA_V2)
    from commun import sol_bvh as _sb
    _s = _sb()
    _p = [o.matrix_world @ v.co for o in bpy.data.collections["61_PLANTA_V2"].all_objects if o.type == "MESH" for v in o.data.vertices]
    m = Vector(((min(p.x for p in _p) + max(p.x for p in _p)) / 2, (min(p.y for p in _p) + max(p.y for p in _p)) / 2, 0))
    m.z = _s(m.x, m.y)
    for cle, dx, dy, h, f in (("PL_haut", -35, -55, 45, 32), ("PL_pieton", -8, -42, 1.7, 24)):
        x_, y_ = m.x + dx, m.y + dy
        VUES[cle] = (Vector((x_, y_, (_s(x_, y_) if h < 3 else m.z) + h)), m + Vector((0, 0, 2)), f, 40)
if "plaques" in args:  # gros plans sur une plaque de rue et un numéro proches du centre
    for cle, col_n, recul in (("N1_plaque", "112_PLAQUES_RUES", 5.0), ("N2_numero", "113_NUMEROS_MAISONS", 2.5)):
        o = min(bpy.data.collections[col_n].objects, key=lambda o: (o.location.x - 3320) ** 2 + (o.location.y - 85) ** 2)
        r = o.rotation_euler.z
        vers = Vector((__import__("math").sin(r), -__import__("math").cos(r), 0))
        VUES[cle] = (o.location + vers * recul, o.location.copy(), 35, 30)
if "enseignes" in args:  # une enseigne proche du point lat/lon donné (Bramois, plus léger que le centre)
    import math as _m
    o = min((o for o in bpy.data.collections["115_ENSEIGNES_COMMUNE"].objects), key=lambda o: (o.location.x - 3320) ** 2 + (o.location.y - 85) ** 2)
    vers = Vector((_m.sin(o.rotation_euler.z), -_m.cos(o.rotation_euler.z), 0))
    cible = o.location + Vector((0, 0, 2.0))
    VUES["E1_enseigne"] = (cible + vers * 8.0, cible, 35, 30)
if "terrasses" in args:
    import math as _m
    bpy.context.view_layer.update()
    for cle, col_n, h in (("T1_terrasse", "117_TERRASSES", 1.0), ("T2_pharmacie", "118_CROIX_PHARMACIES", 0.0)):
        o = min(bpy.data.collections[col_n].objects, key=lambda o: (o.location.x - 3320) ** 2 + (o.location.y - 85) ** 2)
        e = min(bpy.data.collections["115_ENSEIGNES_COMMUNE"].objects, key=lambda e: (e.location - o.location).length)
        vers = Vector((_m.sin(e.rotation_euler.z), -_m.cos(e.rotation_euler.z), 0))
        cote = Vector((-vers.y, vers.x, 0))
        cible = o.location + Vector((0, 0, h))
        VUES[cle] = (cible + (vers * 7.0 + cote * 4.0 + Vector((0, 0, 1.5)) if h else vers * 2.2 + cote * 2.6 + Vector((0, 0, -0.6))), cible, 32 if h else 24, 30)
if "haies" in args:  # golf et plus grand groupe de haies, vus d'en haut en biais
    import json as _j
    from quartier_balcons import local as _loc
    _E = _j.loads((Path(__file__).resolve().parent.parent / "03_GEODATA/OSM_details2_2027-01-02/details.json").read_text())["elements"]
    for cle, pred in (("H1_golf", lambda t: t.get("golf") == "green"), ("H2_haie", lambda t: t.get("barrier") == "hedge")):
        pts = [_loc(e["geometry"][0]) for e in _E if pred(e.get("tags", {})) and e.get("geometry")]
        m = max(pts, key=lambda p: sum((p - q).length < 80 for q in pts))
        o = next(o for o in bpy.data.collections["120_GOLF" if cle == "H1_golf" else "119_HAIES_CLOTURES"].objects)
        z = min((v.co for v in o.data.vertices), key=lambda v: (v.xy - m).length_squared).z
        VUES[cle] = (Vector((m.x - 45, m.y - 55, z + 35)), Vector((m.x, m.y, z)), 35, 40)
if "champsec2" in args:
    from quartier_balcons import local as _lc
    from commun import sol_bvh as _sb2
    import json as _j
    _s = _sb2()
    for _e in _j.loads((Path(__file__).resolve().parent.parent / "03_GEODATA/OSM_commune/batiments_tous.json").read_text())["elements"]:
        if _e["id"] not in (236899353, 236899348):
            continue
        _r = [_lc(g) for g in _e["geometry"]]
        _c = sum(_r, Vector((0, 0))) / len(_r)
        _z = _s(_c.x, _c.y)
        cle, recul = ("F1_parking", Vector((70, -65))) if _e["id"] == 236899353 else ("F2_ibis", Vector((-38, 30)))
        VUES[cle] = (Vector((_c.x + recul.x, _c.y + recul.y, _z + 9)), Vector((_c.x, _c.y, _z + 7)), 28 if "ibis" in cle else 30, 35)
choix = next((a[5:].split(",") for a in args if a.startswith("vues=")), None)
if choix:
    VUES = {n: v for n, v in VUES.items() if n in choix}
assert VUES, "aucune vue choisie"
dv.NOM = "61_PLANTA_V2"
dv.BATIMENTS = (*dv.BATIMENTS, *COLLECTIONS, "18_FACADES", "19_NATURE_MOBILIER", "21_DETAILS_MONUMENTS", "22_RUES_VIEILLE_VILLE",
                "23_MAJORIE_PLANTA_CASINO", "24_APPORTS_VEILLE", "31_MURS_OSM", "33_MOBILIER_OSM", "37_LAMPADAIRES", "38_DETAILS_RUE",
                "49_OUVRAGES", "51_GARE_CFF", "52_GARE_ROUTIERE", "53_CASINO", "54_MENUISERIES", "57_PLANTA", "59_SOLS_VILLAGES", "68_POSE_INDUSTRIE", "69_CAMPUS_FACADES", "70_FENETRES_COMMUNE", "71_COMPLEMENT", "72_CIMETIERES_PYLONES", "73_COUR_DE_GARE", "74_ABORDS_COUR_DE_GARE", "75_REZ_AVENUE_GARE", "76_TREMIES_GARE", "77_TOITS_CENTRE", "78_LAMPADAIRES_RUES", "79_TERRAINS_SPORT", "80_RETOUCHE_TERRAINS", "81_BALCONS_VISSIGEN")
# toutes les collections numérotées après 81 (quartiers, maisons, aménagements) restent au rendu
dv.BATIMENTS = (*dv.BATIMENTS, *[c.name for c in bpy.data.collections if c.name.split("_")[0].isdigit() and int(c.name.split("_")[0]) > 81])
dv.alleger({n: ((v[1].x, v[1].y), v[3]) for n, v in VUES.items()})
sol = None
dv.vider()
sc = bpy.context.scene
credit(sc)
cam = bpy.data.cameras.new("V_controle")
cam.clip_end = 20000
oc = bpy.data.objects.new("V_controle", cam)
sc.collection.objects.link(oc)
sc.camera = oc
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples = "CPU", 16
sc.render.use_persistent_data = sc.render.use_compositing = sc.render.use_sequencer = False
sc.render.use_simplify = True
sc.cycles.texture_limit_render = "4096" if "net" in args else "1024"
sc.view_settings.exposure += 0.6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 640, 100
sc.render.image_settings.file_format = "JPEG"
for nom, (pos, but, cam.lens, _) in VUES.items():
    oc.location = pos
    oc.rotation_euler = (but - pos).to_track_quat("-Z", "Y").to_euler()
    for amb in next((x[4:].split(",") for x in args if x.startswith("amb=")), [None]):
        if amb:
            from eclairages import regler

            regler(amb)
        sc.render.filepath = str(sortie / (f"{nom}_{amb}.jpg" if amb else f"{nom}.jpg"))
        bpy.ops.render.render(write_still=True)
        if "rayons" in args:  # diagnostic : quels objets sont réellement sous ces pixels
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            q = (but - pos).to_track_quat("-Z", "Y")
            for px, py in ((678, 240), (690, 200), (750, 160), (730, 200), (45, 225), (55, 248)):
                d = q @ Vector(((px - 480) / 960 * 36 / cam.lens, -(py - 320) / 960 * 36 / cam.lens, -1)).normalized()
                ok, pt_, n_, i_, ob_, _m = sc.ray_cast(dg, pos, d)
                if ok:
                    me_ = ob_.data
                    print("RAPPORT rayon", (px, py), ob_.name, me_.materials[me_.polygons[i_].material_index].name if me_.materials and i_ < len(me_.polygons) else "?",
                          round((pt_ - pos).length, 2), flush=True)
                else:
                    print("RAPPORT rayon", (px, py), "rien", flush=True)
            print("RAPPORT restants", sorted(o.name for o in bpy.context.view_layer.objects if o.type == "MESH" and not o.hide_render and "Fenetre" in o.name)[:20], flush=True)
        print("RAPPORT vue", sc.render.filepath, flush=True)
print("RAPPORT contrôle terminé, rien enregistré")
print("RESULTAT=OK", flush=True)
