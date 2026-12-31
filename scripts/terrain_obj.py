#!/usr/bin/env python3
"""Terrain à partir de GeoTIFF swissALTI3D en EPSG:2056. Exécuter hors Blender."""
import argparse,json,pathlib
import numpy as np
import rasterio
from rasterio.merge import merge
from rasterio.enums import Resampling
R=pathlib.Path(__file__).resolve().parents[1]
cfg=json.loads((R/'02_CARTES/config.json').read_text());o=cfg['origin_lv95']
p=argparse.ArgumentParser();p.add_argument('--zone',choices=cfg['zones'],default='ville');p.add_argument('--pas',type=float,default=10);a=p.parse_args()
if a.pas<=0:raise SystemExit('Pas positif requis')
b=cfg['zones'][a.zone]['bbox_lv95'];files=sorted((R/'03_GEODATA/Terrain').glob('*.tif'))
if not files:raise SystemExit('Aucun GeoTIFF. Télécharger swissALTI3D avant.')
if (b[2]-b[0])*(b[3]-b[1])/a.pas**2>2500000:raise SystemExit('Maillage trop lourd; augmenter --pas')
ds=[rasterio.open(f) for f in files]
try:
 if any(d.crs.to_epsg()!=2056 for d in ds):raise SystemExit('Toutes les tuiles doivent être en EPSG:2056')
 arr,t=merge(ds,bounds=b,res=a.pas,nodata=np.nan,dtype='float32',resampling=Resampling.bilinear)
finally:
 for d in ds:d.close()
z=arr[0];h,w=z.shape;valid=np.isfinite(z);n=int(valid.sum())
if not n:raise SystemExit('Pas de données valides dans cette zone')
ids=np.zeros((h,w),dtype=np.int32);ids[valid]=np.arange(1,n+1)
output=R/'05_BLENDER'/f'terrain_{a.zone}.obj'
with output.open('w') as f:
 f.write('# swissALTI3D; X est, Y nord, Z altitude; origine LV95 '+str(o)+'\n')
 for row,col in zip(*np.where(valid)):
  x,y=t*(col+.5,row+.5);f.write(f'v {x-o[0]:.3f} {y-o[1]:.3f} {z[row,col]-o[2]:.3f}\n')
 for row,col in zip(*np.where(valid)):
  x,y=t*(col+.5,row+.5);f.write(f'vt {(x-b[0])/(b[2]-b[0]):.7f} {(y-b[1])/(b[3]-b[1]):.7f}\n')
 for row in range(h-1):
  for col in range(w-1):
   corners=[ids[row,col],ids[row+1,col],ids[row+1,col+1],ids[row,col+1]]
   if all(corners):f.write('f '+' '.join(f'{i}/{i}' for i in corners)+'\n')
(R/'05_BLENDER'/f'terrain_{a.zone}.json').write_text(json.dumps({'origine_lv95':o,'bbox':b,'pas_m':a.pas,'sommets':n,'couverture':n/(h*w),'source':'swisstopo swissALTI3D'},indent=2));print(output)
