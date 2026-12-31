"""Assemble les PNG du vol drone en MP4 1920x1080 avec légendes (histoire) et crédit. Lecture seule sur les images."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

dossier, mp4 = Path(sys.argv[1]), Path(sys.argv[2])
imgs = sorted(dossier.glob("v*.png"))
if not imgs:
    sys.exit("aucune image")
n = len(imgs)
CREDIT = "© swisstopo · © OpenStreetMap contributors"
F = lambda t, g=False: ImageFont.truetype("/System/Library/Fonts/Supplemental/" + ("Arial Bold.ttf" if g else "Arial.ttf"), t)
CHAPITRES = [(0.00, "Sion : le terrain, avant la ville"), (0.12, "La rue se construit"),
             (0.40, "Le Grand-Pont"), (0.75, "Cap sur Valère")]
ff = subprocess.Popen(["/opt/homebrew/bin/ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                       "-r", "25", "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                       str(mp4)], stdin=subprocess.PIPE)
for i, p in enumerate(imgs):
    im = Image.open(p).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 960, 1920, 1080), fill=(10, 12, 15, 150))
    titre = [t for f, t in CHAPITRES if i / n >= f][-1]
    d.text((48, 1000), titre, font=F(46, True), fill="white")
    d.text((48, 1060), CREDIT, font=F(22), fill=(210, 214, 220), anchor="ls")
    ff.stdin.write(im.tobytes())
ff.stdin.close()
sys.exit(ff.wait())
