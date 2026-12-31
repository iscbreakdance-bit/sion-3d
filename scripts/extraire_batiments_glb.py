"""Extrait les GLB Draco, conserve le repère local ENU et calcule l'origine LV95."""
import json
import math
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "03_GEODATA" / "Batiments_3D" / "tuiles"
DST = ROOT / "03_GEODATA" / "Batiments_3D" / "glb"
DST.mkdir(parents=True, exist_ok=True)

def lv95(x, y, z):
    a = 6378137.0
    e2 = 6.69437999014e-3
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - e2))
    for _ in range(8):
        n = a / math.sqrt(1 - e2 * math.sin(lat)**2)
        lat = math.atan2(z + n * e2 * math.sin(lat), p)
    rayon = a / math.sqrt(1 - e2 * math.sin(lat)**2)
    hauteur = p / math.cos(lat) - rayon
    la = (math.degrees(lat) * 3600 - 169028.66) / 10000
    lo = (math.degrees(lon) * 3600 - 26782.5) / 10000
    est = 2600072.37 + 211455.93*lo - 10938.51*lo*la - 0.36*lo*la**2 - 44.54*lo**3
    nord = 1200147.07 + 308807.95*la + 3745.25*lo**2 + 76.63*la**2 - 194.56*lo**2*la + 119.79*la**3
    altitude = hauteur - 49.55 + 2.73 * lo + 6.94 * la
    return est, nord, altitude

infos = []
for fichier in sorted(SRC.glob("*.b3dm")):
    d = fichier.read_bytes()
    h = struct.unpack_from("<4sIIIIII", d)
    feature = json.loads(d[28:28+h[3]])
    rtc = feature["RTC_CENTER"]
    offset = 28 + sum(h[3:7])
    glb = bytearray(d[offset:])
    taille_json = struct.unpack_from("<I", glb, 12)[0]
    doc = json.loads(glb[20:20+taille_json])
    # Les rotations convertissent ENU vers ECEF. On les retire pour garder ENU.
    for noeud in doc.get("nodes", []):
        if "rotation" in noeud:
            del noeud["rotation"]
    nouveau_json = json.dumps(doc, separators=(",", ":")).encode()
    nouveau_json += b" " * ((-len(nouveau_json)) % 4)
    reste = bytes(glb[20+taille_json:])
    corps = struct.pack("<II", len(nouveau_json), 0x4E4F534A) + nouveau_json + reste
    final = struct.pack("<4sII", b"glTF", 2, 12 + len(corps)) + corps
    sortie = DST / (fichier.stem + ".glb")
    sortie.write_bytes(final)
    est, nord, altitude = lv95(*rtc)
    infos.append({"glb": sortie.name, "E": est, "N": nord, "Z": altitude, "rtc": rtc})
(ROOT / "03_GEODATA" / "Batiments_3D" / "origines_lv95.json").write_text(json.dumps(infos, indent=2))
print("GLB", len(infos), "E", min(i['E'] for i in infos), max(i['E'] for i in infos), "N", min(i['N'] for i in infos), max(i['N'] for i in infos))
