"""Montage du vol drone : images + nom de chaque lieu + crédits + nappe sonore synthétisée (aucun droit tiers). Ni Blender ni Unreal.
Usage : ~/.venvs/blender-skills/bin/python video_drone_montage.py <dossier_images> <sortie.mp4>"""
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
SRC, SORTIE = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("avant", ICI.parent / "07_SUIVI" / "avancement" / "video_avancement.py")
avant = importlib.util.module_from_spec(spec)
spec.loader.exec_module(avant)
plan = json.loads((SRC / "plan.json").read_text())
FPS, N = plan["fps"], plan["images"]
manque = [k for k in range(N) if not (SRC / f"f_{k:05d}.jpg").exists()]
if manque:
    sys.exit(f"{len(manque)} images manquantes, ex. {manque[:5]}")
W, H = Image.open(SRC / "f_00000.jpg").size


def police(taille, gras=True):
    return avant.police(taille, gras)


def carte(titre, sous, fichier):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    f1, f2 = police(H // 16), police(H // 34, False)
    larg = max(d.textlength(titre, f1), d.textlength(sous, f2)) + 70
    x, y = 70, H - 250
    d.rounded_rectangle((x, y, x + larg, y + 150), 16, fill=(10, 14, 20, 170))
    d.rectangle((x, y + 24, x + 7, y + 126), fill=(255, 196, 92, 255))
    d.text((x + 34, y + 18), titre, font=f1, fill=(255, 255, 255, 255))
    d.text((x + 36, y + 96), sous, font=f2, fill=(215, 220, 228, 255))
    im.save(fichier)


with tempfile.TemporaryDirectory() as tmp:
    entrees, filtres, dernier = ["-framerate", str(FPS), "-i", str(SRC / "f_%05d.jpg")], [], "0:v"
    cred = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(cred)
    f = police(H // 54, False)
    t = "© swisstopo · © OpenStreetMap contributors"
    lg = d.textlength(t, f)
    d.rounded_rectangle((W - lg - 44, H - 52, W - 16, H - 16), 8, fill=(0, 0, 0, 120))
    d.text((W - lg - 30, H - 47), t, font=f, fill=(255, 255, 255, 230))
    cred.save(f"{tmp}/cred.png")
    entrees += ["-i", f"{tmp}/cred.png"]
    filtres.append(f"[{dernier}][1:v]overlay[c]")
    dernier = "c"
    for i, ((titre, sous), a, b) in enumerate(zip(plan["lieux"], plan["debuts"], plan["fins"])):
        ta, tb = a / FPS + 0.2, (b + 1) / FPS - 0.1
        carte(titre, sous, f"{tmp}/t{i}.png")
        entrees += ["-loop", "1", "-framerate", str(FPS), "-t", f"{tb + 0.1:.2f}", "-i", f"{tmp}/t{i}.png"]
        filtres.append(f"[{i + 2}:v]format=rgba,fade=t=in:st={ta:.2f}:d=0.4:alpha=1,fade=t=out:st={tb - 0.4:.2f}:d=0.4:alpha=1[t{i}]")
        filtres.append(f"[{dernier}][t{i}]overlay=eof_action=pass:enable='between(t,{ta:.2f},{tb:.2f})'[v{i}]")
        dernier = f"v{i}"
    duree = N / FPS
    filtres.append(f"[{dernier}]fade=t=in:st=0:d=0.6,fade=t=out:st={duree - 1:.2f}:d=1,format=yuv420p[sortie]")
    avant.son(f"{tmp}/s.wav", duree)
    n_son = len(plan["lieux"]) + 2
    entrees += ["-i", f"{tmp}/s.wav"]
    subprocess.run([avant.FF, "-v", "error", "-y", *entrees, "-filter_complex", ";".join(filtres), "-map", "[sortie]", "-map", f"{n_son}:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "2700k", "-bufsize", "6000k",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{duree:.3f}", "-movflags", "+faststart", str(SORTIE)], check=True)
print(SORTIE, f"{duree:.1f} s", round(SORTIE.stat().st_size / 1e6, 1), "Mo")
