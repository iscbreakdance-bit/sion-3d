#!/usr/bin/env python3
"""Récupération ciblée, sans scraping Google. Python 3.10+, bibliothèque standard."""
import argparse,csv,json,os,re,time,urllib.request,urllib.parse,pathlib,html,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
UA=os.getenv('SION_USER_AGENT','Sion1950Research/1.0 (personal historical research; Python urllib)')
CFG=json.loads((ROOT/'02_CARTES/config.json').read_text())
STAC='https://data.geo.admin.ch/api/stac/v1'
COMMONS='https://commons.wikimedia.org/w/api.php'
LOG=ROOT/'07_SUIVI';LOG.mkdir(exist_ok=True)
def url(base,params):return base+'?'+urllib.parse.urlencode(params)
def req(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=90)
def get(u):
 with req(u) as r:return json.load(r)
def clean(s):return html.unescape(re.sub('<[^>]+>','',str(s))).strip()
def download(u,p,limit):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.stat().st_size>0:return 'existant'
 tmp=p.with_suffix(p.suffix+'.part')
 try:
  with req(u) as r, tmp.open('wb') as f:
   if int(r.headers.get('Content-Length') or 0)>limit:raise ValueError('taille supérieure à la limite')
   n=0
   while True:
    b=r.read(1024*1024)
    if not b:break
    n+=len(b)
    if n>limit:raise ValueError('taille supérieure à la limite')
    f.write(b)
  if not n:raise ValueError('fichier vide')
  tmp.replace(p);return 'téléchargé'
 finally:
  if tmp.exists():tmp.unlink()
def save(name,items):
 (LOG/name).write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
def commons(args):
 targets=json.loads((ROOT/'01_REFERENCES/photos_cibles.json').read_text());out=[]
 for x in targets:
  try:
   q=get(url(COMMONS,{'action':'query','format':'json','titles':'File:'+x['title'],'prop':'imageinfo','iiprop':'url|extmetadata|size|mime','iiurlwidth':args.largeur}))
   p=next(iter(q['query']['pages'].values()));i=p['imageinfo'][0];m=i.get('extmetadata',{});v=lambda k:clean(m.get(k,{}).get('value',''))
   lic=v('LicenseShortName');allowed=bool(re.search(r'CC BY(?:-SA)?\b|CC0|public domain|pdm',lic,re.I)) and not re.search(r'\b(NC|ND)\b',lic,re.I)
   r={**x,'licence':lic,'licence_url':v('LicenseUrl'),'auteur':v('Artist'),'credit':v('Credit'),'date_archive':v('DateTimeOriginal'),'source':i.get('descriptionurl'),'url_originale':i['url']}
   out.append(r)
   if not allowed:r['etat']='licence à vérifier';continue
   u=i.get('thumburl',i['url']) if not args.originaux else i['url'];filename=urllib.parse.unquote(urllib.parse.urlsplit(u).path.split('/')[-1]);folder='Photos_historiques' if x['group']=='historique' else 'Photos_modernes';p=ROOT/'01_REFERENCES'/folder/filename
   r['fichier']=str(p.relative_to(ROOT));r['etat']=download(u,p,args.max_mo*1024**2)
  except Exception as e:out.append({**x,'etat':'échec','erreur':str(e)})
  finally:save('photos_credits.json',out);time.sleep(1)
 return out
def items(collection,bbox):
 u=url(STAC+'/collections/'+collection+'/items',{'bbox':','.join(map(str,bbox)),'limit':100});out=[];seen=set()
 while u and u not in seen:
  seen.add(u);j=get(u);out+=j.get('features',[]);u=next((urllib.parse.urljoin(u,l['href']) for l in j.get('links',[]) if l.get('rel')=='next' and l.get('method','GET')=='GET'),None)
  if len(seen)>=100:raise ValueError('pagination >100, réduire le périmètre')
 return out
def stac(args):
 bbox=CFG['zones'][args.zone]['bbox_wgs84'];out=[]
 # Terrain 2m, orthophoto actuelle 2m, bâtiments 3.0 si collection disponible; sinon 2.0.
 specs=[('Terrain',['ch.swisstopo.swissalti3d']),('Orthophotos',['ch.swisstopo.swissimage-dop10']),('Batiments',['ch.swisstopo.swissbuildings3d_3_0','ch.swisstopo.swissbuildings3d_2'])]
 for folder,ids in specs:
  found=False
  for c in ids:
   try:
    fs=items(c,bbox);selected={}
    for feat in fs:
     dt=feat.get('properties',{}).get('datetime') or feat.get('properties',{}).get('end_datetime') or '';fid=feat['id']
     for key,a in feat.get('assets',{}).items():
      u=a.get('href','');name=urllib.parse.unquote(urllib.parse.urlsplit(u).path.split('/')[-1]);low=name.lower()
      if folder in ('Terrain','Orthophotos'):
       if not low.endswith(('.tif','.tiff')) or not re.search(r'_2_2056(?:_|\.)',low):continue
      elif not low.endswith('.zip') or not any(k in low for k in ('gdb','gpkg','shp','dxf')):continue
      tile=re.search(r'\d{4}-\d{4}',name) or re.search(r'\d{4}-\d{4}',fid)
      if not tile:continue # no national/cantonal bulk downloads
      k=tile.group();score=(dt,fid,'gdb' in low,'dxf' in low)
      if k not in selected or score>selected[k][0]:selected[k]=(score,{'collection':c,'item':fid,'asset':key,'date':dt,'url':u,'fichier':str(pathlib.Path('03_GEODATA')/folder/name),'etat':'identifié'})
    for _,r in selected.values():
     if args.telecharger:
      try:r['etat']=download(r['url'],ROOT/r['fichier'],args.max_mo*1024**2)
      except Exception as e:r['etat']='échec : '+str(e)
     out.append(r);save('stac_manifest.json',out)
    if selected:found=True;break
    out.append({'collection':c,'etat':'aucune tuile compatible; consulter le catalogue officiel'})
   except Exception as e:out.append({'collection':c,'etat':'échec : '+str(e)})
  if not found:out.append({'dossier':folder,'etat':'à récupérer manuellement'})
 save('stac_manifest.json',out);return out
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['photos','geodata','tout']);p.add_argument('--zone',choices=CFG['zones'],default='ville');p.add_argument('--largeur',type=int,default=2000);p.add_argument('--originaux',action='store_true');p.add_argument('--telecharger',action='store_true',help='Télécharger les tuiles; sinon inventaire STAC seul');p.add_argument('--max-mo',type=int,default=250,help='Taille maximale par fichier');a=p.parse_args()
 if a.mode in ('photos','tout'):print(json.dumps(commons(a),ensure_ascii=False,indent=2))
 if a.mode in ('geodata','tout'):print(json.dumps(stac(a),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
