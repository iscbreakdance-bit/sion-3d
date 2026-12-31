"""Planches par famille : concept IA (gauche) | rendu 3D du composant (droite) + photos RÉELLES Commons de contexte (bas). Python avec PIL :
~/.venvs/blender-skills/bin/python 06_SCRIPTS/planches_familles.py  → 01_REFERENCES/PLANCHES_FAMILLES/PLANCHE_<famille>.jpg"""
import json, glob, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parents[1]; os.chdir(R)
(R / '01_REFERENCES/PLANCHES_FAMILLES').mkdir(exist_ok=True)
reg = json.load(open('01_REFERENCES/PACK_ASSETS_IA_v1/ASSET_REGISTRY.json'))
fams = {}
for r in reg: fams.setdefault(r['famille'], []).append(r)
reels = {'01_MOBILIER': ['Place_de_la_Planta', 'Fontaines'], '02_VEGETATION': ['Place_de_la_Planta', 'Rue_de_Lausanne'], '03_SIGNALISATION_VOIRIE': ['Rues_diverses', 'Grand-Pont'],
         '04_ARCHITECTURE': ['Rue_des_Chateaux', 'Rue_du_Vieux-College'], '05_TERRASSES_ET_PATRIMOINE': ['Grand-Pont', 'Rue_des_Chateaux']}
F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18); Fs = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 14)
S = 256
for fam, items in fams.items():
    cols = 3; rows = (len(items) + cols - 1) // cols; cw = S * 2 + 10
    W = cols * cw + 20; H = 60 + rows * (S + 34) + 60 + int(S * 0.7) + 60
    im = Image.new('RGB', (W, H), (34, 34, 34)); d = ImageDraw.Draw(im)
    d.text((10, 8), f"{fam} — gauche = concept GÉNÉRÉ PAR IA, droite = rendu 3D dev (dimensions estimées)", fill=(255, 255, 255), font=F)
    d.text((10, 32), "Photos RÉELLES (Wikimedia Commons) en bas : contexte du thème, pas validation objet par objet.", fill=(255, 200, 100), font=Fs)
    for k, r in enumerate(items):
        x = 10 + (k % cols) * cw; y = 60 + (k // cols) * (S + 34)
        ia = Image.open('01_REFERENCES/PACK_ASSETS_IA_v1/' + r['image']).convert('RGBA'); bg = Image.new('RGBA', ia.size, (200, 200, 200, 255)); bg.alpha_composite(ia)
        im.paste(bg.convert('RGB').resize((S, S)), (x, y)); d.text((x + 4, y + 3), "IA", fill=(255, 60, 60), font=Fs)
        p = f"07_SUIVI/composants/{r['id']}.png"
        if os.path.exists(p):
            im.paste(Image.open(p).convert('RGB').resize((S, S)), (x + S + 4, y)); d.text((x + S + 8, y + 3), "3D", fill=(60, 255, 60), font=Fs)
        d.text((x, y + S + 2), r['nom'], fill=(230, 230, 230), font=Fs)
    y0 = 60 + rows * (S + 34) + 10
    d.text((10, y0), "RÉEL (photos Commons, contexte) :", fill=(120, 200, 255), font=F)
    ph = []
    for t in reels[fam]: ph += sorted(glob.glob(f'01_REFERENCES/Photos_Sion_rues/{t}/*.jp*g'))[:3]
    x = 10
    for f in ph[:6]:
        a = Image.open(f).convert('RGB'); a.thumbnail((int(S * 1.4), int(S * 0.9))); im.paste(a, (x, y0 + 30)); x += a.width + 8
    im.save(f'01_REFERENCES/PLANCHES_FAMILLES/PLANCHE_{fam}.jpg', quality=88)
print("planches ok")
