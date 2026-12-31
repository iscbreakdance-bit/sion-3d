"""Collection 52_GARE_ROUTIERE : couvert de la gare routière « Sion, poste/gare » (dalle sur poteaux, verrières), bus jaunes.
Emprise : OpenStreetMap way 34977372 (ODbL, © OpenStreetMap contributors). Hauteur du couvert (6 m) lue dans swissSURFACE3D
(© swisstopo). Verrières : nombre et taille lus sur la photo aérienne 2023, positions régulières légèrement décalées (SUPPOSÉ).
Poteaux et bus : gabarits simplifiés, sans logo (SUPPOSÉ). Le volume officiel plein est déplacé dans 90_REMPLACES.
Relançable. Usage : creneau.sh gare_routiere.py [rendus]"""
import math
import random
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
exec((ICI / "stade_gare.py").read_text().split("# =================================================================== GARE : mesures")[0])  # outils communs

COUL.update({"verriere": ((0.45, 0.55, 0.58), 0.1), "bus_jaune": ((0.95, 0.72, 0.0), 0.35), "couvert": ((0.42, 0.44, 0.44), 0.7)})
S = Lot("52_GARE_ROUTIERE", "Bus")
A, B, C, D = (Vector((x, y, 0)) for x, y in ((-210.9, -383.0), (-189.9, -388.2), (-175.4, -439.0), (-195.1, -434.7)))  # NO, NE, SE, SO
retirer_volumes([[tuple((p + (p - (A + B + C + D) / 4).normalized() * 1.5).xy) for p in (A, B, C, D)]], zsol((A + C) / 2) + 1.2, "gare routière")
zg = float(np.median([zsol(p) for p in (A, B, C, D, (A + C) / 2)]))
H = 5.6


def Q(a, b, h=0.0):
    """a : 0 (ouest) à 1 (est) ; b : 0 (nord) à 1 (sud)."""
    r = (A + (B - A) * a) * (1 - b) + (D + (C - D) * a) * b
    return Vector((r.x, r.y, zg + h))


rng = random.Random(52)
u, v = (B - A).normalized(), (D - A).normalized()
NA, NB = 5, 14
trous = []
for i in range(NA):
    for j in range(NB):
        a, b = (i + 0.5) / NA + rng.uniform(-0.035, 0.035), (j + 0.5) / NB + rng.uniform(-0.012, 0.012)
        trous.append((Q(a, b, H + 0.42), rng.uniform(0, math.pi / 2)))
# dalle : dessous et dessus pleins, bord ; les verrières sont posées en léger relief sur la dalle
S.face("couvert", [Q(0, 0, H + 0.4), Q(1, 0, H + 0.4), Q(1, 1, H + 0.4), Q(0, 1, H + 0.4)], Z)
S.face("beton_clair", [Q(0, 0, H), Q(1, 0, H), Q(1, 1, H), Q(0, 1, H)], -Z)
for (a0, b0), (a1, b1) in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):
    p, q = Q(a0, b0), Q(a1, b1)
    S.face("couvert", [p + Z * H, q + Z * H, q + Z * (H + 0.4), p + Z * (H + 0.4)], (p + q) / 2 - Q(0.5, 0.5))
for c, ang in trous:
    e1 = u * math.cos(ang) + v * math.sin(ang)
    e2 = Z.cross(e1)
    S.pave("verriere", c - e1 * 1.2 - e2 * 1.2, e1 * 2.4, e2 * 2.4, Z * 0.18)
    S.face("verriere", [c - e1 * 1.1 - e2 * 1.1 - Z * 0.44, c + e1 * 1.1 - e2 * 1.1 - Z * 0.44, c + e1 * 1.1 + e2 * 1.1 - Z * 0.44, c - e1 * 1.1 + e2 * 1.1 - Z * 0.44], -Z)
for i in range(3):
    for j in range(7):
        a, b = 0.14 + 0.36 * i + rng.uniform(-0.04, 0.04), 0.05 + 0.15 * j + rng.uniform(-0.01, 0.01)
        S.barre("metal", Q(a, b, 0), Q(a + rng.uniform(-0.02, 0.02), b, H), 0.16, 8)
for j in range(4):  # bancs sous le couvert
    c = Q(0.5, 0.2 + 0.2 * j, 0)
    S.pave("bois", c - v * 0.9 - u * 0.22, v * 1.8, u * 0.44, Z * 0.45)


def bus(c, d, mat="bus_jaune", L=12.0):
    c = Vector((c.x, c.y, zsol(c, zg)))
    d = d.normalized()
    lat = Z.cross(d)

    def X(x, y, zz):
        return c + d * x + lat * y + Z * zz

    S.pave(mat, X(-L / 2, -1.27, 0.35), d * L, lat * 2.54, Z * 2.75)
    S.pave("blanc", X(-L / 2 + 0.3, -1.15, 3.1), d * (L - 0.6), lat * 2.3, Z * 0.12)
    for cote in (-1, 1):
        y = cote * 1.285
        S.face("train_noir", [X(-L / 2 + 0.5, y, 1.45), X(L / 2 - 0.4, y, 1.45), X(L / 2 - 0.4, y, 2.75), X(-L / 2 + 0.5, y, 2.75)], lat * cote)
        for x in (-L / 2 + 2.6, L / 2 - 2.9):
            S.barre("chassis", X(x, cote * 1.05, 0.5), X(x, cote * 1.3, 0.5), 0.5, 10)
    for x, sens, bas in ((L / 2 + 0.015, 1, 1.2), (-L / 2 - 0.015, -1, 1.6)):
        S.face("train_noir", [X(x, -1.15, bas), X(x, 1.15, bas), X(x, 1.15, 2.85), X(x, -1.15, 2.85)], d * sens)


bus(Q(-0.22, 0.24), v)
bus(Q(-0.22, 0.52), v)
bus(Q(1.2, 0.35), v)
bus(Q(1.2, 0.66), v)
bus(Q(0.5, 1.07), u)
n = S.finir()
print("RAPPORT 52_GARE_ROUTIERE", n, "faces ;", len(trous), "verrières ; couvert à", H, "m ; sol", round(zg, 1))
for l in RAPPORT:
    print("RAPPORT", l)
enregistrer()
print("RAPPORT enregistré")

if "rendus" in sys.argv:
    scene = bpy.context.scene
    sortie = ICI.parent / "07_SUIVI" / "rendus_2026-12-24"
    r = scene.render
    for a in dir(r):
        if a.startswith("use_stamp_"):
            setattr(r, a, False)
    r.use_stamp = r.use_stamp_note = True
    r.stamp_note_text = "© swisstopo · © OpenStreetMap contributors"
    r.image_settings.file_format = "JPEG"
    r.resolution_x, r.resolution_y = 1000, 700
    scene.cycles.samples = 20
    cam = bpy.data.cameras.new("V")
    oc = bpy.data.objects.new("V", cam)
    scene.collection.objects.link(oc)
    scene.camera, cam.clip_end = oc, 1e5
    for nom, pos, but, lens in (("BUS_haut", (-262, -368, zg + 42), (-190, -415, zg + 3), 32),
                                ("BUS_pieton", tuple(Q(0.5, -0.45, 1.8)), tuple(Q(0.5, 0.6, 3.0)), 22),
                                ("RHONE", (350, -900, 575), (690, -250, 488), 30),
                                ("GARE_ville", (-110.2, -405.5, zg + 1.8), (-129.5, -428.4, zg + 6.0), 20),
                                ("GARE_ville_haut", (-150.0, -385.0, zg + 22.0), (-128.0, -432.0, zg + 5.0), 28)):
        oc.location, cam.lens = pos, lens
        oc.rotation_euler = (Vector(but) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        r.filepath = str(sortie / f"{nom}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RAPPORT image", nom)
