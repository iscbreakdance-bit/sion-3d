"""Télécharge les routes swissTLM3D sur toute l'emprise par tuiles, avec découpage si nécessaire."""
from pathlib import Path
import json
import time
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"03_GEODATA"/"Details_modernes"/"routes_commune_swisstlm3d.geojson"
HEAD={"User-Agent":"SionModern3D/1.0"}
BBOX=(2589000.0,1113500.0,2599500.0,1123000.0)

def request(bbox):
    params={
        "layers":"all:ch.swisstopo.swisstlm3d-strassen",
        "geometry":",".join(str(v) for v in bbox),"sr":"2056",
        "geometryFormat":"geojson","geometryType":"esriGeometryEnvelope",
        "imageDisplay":"100,100,96","mapExtent":",".join(str(v) for v in bbox),
        "tolerance":"0","returnGeometry":"true","limit":"200",
    }
    url="https://api3.geo.admin.ch/rest/services/api/MapServer/identify?"+urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url,headers=HEAD),timeout=90) as r:
        return json.load(r).get("results",[])

features={}
truncated=[]
def tile(bbox,depth=0):
    xmin,ymin,xmax,ymax=bbox
    rows=request(bbox)
    if len(rows)>=200 and depth<3:
        xm=(xmin+xmax)/2; ym=(ymin+ymax)/2
        for b in [(xmin,ymin,xm,ym),(xm,ymin,xmax,ym),(xmin,ym,xm,ymax),(xm,ym,xmax,ymax)]:
            tile(b,depth+1)
        return
    if len(rows)>=200:
        truncated.append(bbox)
    for f in rows:
        features[str(f.get("featureId",f.get("id")))]=f
    print("TUILE",depth,len(rows),"TOTAL",len(features),flush=True)
    time.sleep(0.08)

nx=5; ny=5
for iy in range(ny):
    for ix in range(nx):
        tile((BBOX[0]+(BBOX[2]-BBOX[0])*ix/nx,BBOX[1]+(BBOX[3]-BBOX[1])*iy/ny,
              BBOX[0]+(BBOX[2]-BBOX[0])*(ix+1)/nx,BBOX[1]+(BBOX[3]-BBOX[1])*(iy+1)/ny))
out={"type":"FeatureCollection","source":"swisstopo swissTLM3D via api3.geo.admin.ch","bbox":BBOX,"features":list(features.values())}
OUT.write_text(json.dumps(out,ensure_ascii=False),encoding="utf-8")
print("ROUTES_TOTAL",len(features),"TUILES_A_CONTROLER",len(truncated),"OCTETS",OUT.stat().st_size,flush=True)
