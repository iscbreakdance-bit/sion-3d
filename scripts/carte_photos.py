"""Carte des photos à prendre : HTML autonome (téléphone), GPX et KML, dans 07_SUIVI/carte/.
Fond : réseau des routes OpenStreetMap (© contributeurs, ODbL). Sans Blender."""
import json, math
from pathlib import Path
from xml.sax.saxutils import escape

RACINE = Path(__file__).resolve().parent.parent
OUT = RACINE / "07_SUIVI" / "carte"; OUT.mkdir(exist_ok=True)

# (priorité, lat, lon, lieu, ce qu'il faut photographier)
P = [
 (1, 46.23222, 7.35741, "Fontaine du Pêcheur", "La fontaine des 4 côtés et sa plaque (aucune photo trouvée)"),
 (1, 46.23222, 7.36284, "Jardin du Scex", "Fontaine, bancs, jardinières, arbres (aspect inconnu)"),
 (1, 46.23368, 7.36007, "Fontaine du Chamois (à confirmer)", "La fontaine de face et de côté ; vérifier que c'est bien elle"),
 (1, 46.23442, 7.36051, "Grand-Pont", "Lampadaire entier et sa tête, poubelle, potelet, banc, pavé vu du dessus, plaque d'égout, arcades"),
 (1, 46.23278, 7.35958, "Rue de Lausanne", "Façades de face avec numéro, lampadaire, pavé, totem"),
 (1, 46.23330, 7.35660, "Avenue de la Gare, haut", "Chaque immeuble de face, une vue dans l'axe, les arbres"),
 (1, 46.23020, 7.35840, "Avenue de la Gare, bas", "Chaque immeuble de face, une vue dans l'axe, les arbres"),
 (1, 46.22980, 7.36195, "Avenue des Mayennets", "Façades des deux côtés"),
 (1, 46.22860, 7.36440, "Cour de Gare", "Les nouveaux immeubles sur les 4 faces (absents de la maquette)"),
 (1, 46.22746, 7.35933, "Gare CFF et place", "Bâtiment, marquises, quais, arbres, bacs"),
 (2, 46.22778, 7.35841, "Gare routière", "Auvent, abris, bancs, poubelles"),
 (2, 46.23335, 7.35744, "Place de la Planta", "État du chantier, candélabres, façades tout autour"),
 (2, 46.23300, 7.35730, "Jardin de la Planta", "Cèdres et gros arbres : tronc, feuille, arbre entier avec une personne"),
 (2, 46.23273, 7.35806, "Banc et poubelle près de la Planta", "Modèles de face, avec un mètre"),
 (2, 46.23326, 7.35945, "Rue de Conthey", "Candélabre, pavé, façades"),
 (2, 46.23451, 7.36313, "Rue des Châteaux", "Lanternes, pavé, caniveaux, portes"),
 (2, 46.23499, 7.35868, "Vieille ville nord", "Lampadaires et façades"),
 (2, 46.23650, 7.36720, "Tourbillon", "Murs d'enceinte avec un mètre, chênes, amandiers, vignes au nord"),
 (2, 46.23320, 7.36750, "Entre Valère et Tourbillon", "Buissons, herbes, oponces, rochers"),
 (2, 46.22900, 7.37370, "Cours Roger-Bonvin", "Érables (feuille et port), bancs, colonne, lampadaires"),
 (2, 46.22815, 7.35130, "Avenue de France", "Façades, commerces, arbres d'alignement"),
 (2, 46.22900, 7.34850, "Rue de St-Guérin et tours", "Les tours sur plusieurs faces, l'église"),
 (2, 46.23190, 7.35100, "Petit-Chasseur", "Façades des deux côtés"),
 (3, 46.23206, 7.35731, "Carrefour Gare / Lausanne", "Feux, bouton piéton, passage jaune, panneaux"),
 (3, 46.23147, 7.36175, "Place du Midi", "Abribus, sol, fontaine à cube rouillé, façades"),
 (3, 46.23250, 7.36180, "Tanneries", "Façades sur la Sionne, saule, terrasses"),
 (3, 46.23537, 7.35928, "Abribus « Sion, Nord »", "Abri de face et de côté"),
 (3, 46.23270, 7.34754, "Vignes à l'ouest", "Rangs de vigne : écartement, hauteur, piquets, murets"),
]
# tronçons sans aucune photo de façade : (priorité, nom, [lat, lon], [lat, lon])
T = [
 (1, "Av. de la Gare", [46.23457, 7.35616], [46.23206, 7.35731]), (1, "Av. de la Gare", [46.23206, 7.35731], [46.22800, 7.35927]),
 (1, "Rue de Lausanne ouest", [46.23206, 7.35731], [46.22681, 7.33738]), (1, "Av. des Mayennets", [46.23128, 7.36078], [46.22832, 7.36315]),
 (1, "Cour de la Gare", [46.22827, 7.36289], [46.22946, 7.36663]), (2, "Av. de France", [46.22815, 7.34342], [46.22814, 7.35920]),
 (2, "Petit-Chasseur", [46.22921, 7.34616], [46.23457, 7.35616]), (2, "Rue de St-Guérin", [46.23109, 7.34815], [46.22711, 7.34951]),
 (2, "Av. Maurice-Troillet", [46.22749, 7.34136], [46.22807, 7.34624]), (2, "Rue de Condémines", [46.23001, 7.34889], [46.22999, 7.35832]),
 (2, "Av. de Pratifori", [46.23036, 7.35338], [46.23118, 7.35774]), (3, "Remparts", [46.23257, 7.35896], [46.23115, 7.36027]),
 (3, "Porte-Neuve", [46.23303, 7.36047], [46.23128, 7.36078]), (3, "Rue du Rhône", [46.23313, 7.36060], [46.23179, 7.36208]),
 (3, "Dent-Blanche", [46.23243, 7.35857], [46.23020, 7.35989]), (3, "Rue de la Tour", [46.23500, 7.35776], [46.23320, 7.35865]),
 (3, "Rue de la Cathédrale", [46.23397, 7.35828], [46.23493, 7.36051]),
]
C = {1: "#c62828", 2: "#e07b00", 3: "#1565c0"}
S, W, N, E = 46.2255, 7.3360, 46.2385, 7.3775
K = math.cos(math.radians(46.232))
LARG = 2000.0
ech = LARG / ((E - W) * K)
H = (N - S) * ech
xy = lambda lat, lon: ((lon - W) * K * ech, (N - lat) * ech)

fond = []
for f in json.loads((RACINE / "03_GEODATA/Routes_fusion/osm_highway.json").read_text())["elements"]:
    g = f.get("geometry")
    if not g or not any(S < p["lat"] < N and W < p["lon"] < E for p in g):
        continue
    d = "M" + "L".join("%.0f %.0f" % xy(p["lat"], p["lon"]) for p in g)
    grand = f.get("tags", {}).get("highway") in ("primary", "secondary", "tertiary", "trunk", "motorway", "residential", "pedestrian")
    fond.append('<path d="%s" class="%s"/>' % (d, "g" if grand else "p"))

svg = ['<svg id="s" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">' % (LARG, H)] + fond
for pr, nom, a, b in T:
    (x1, y1), (x2, y2) = xy(*a), xy(*b)
    svg.append('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f" stroke="%s" stroke-width="7" stroke-dasharray="14 9" opacity=".6"><title>%s</title></line>' % (x1, y1, x2, y2, C[pr], escape(nom)))
for i, (pr, lat, lon, lieu, quoi) in enumerate(P, 1):
    x, y = xy(lat, lon)
    svg.append('<a href="#p%d"><circle cx="%.0f" cy="%.0f" r="15" fill="%s" stroke="#fff" stroke-width="3"/><text x="%.0f" y="%.0f">%d</text></a>' % (i, x, y, C[pr], x, y + 6, i))
svg.append("</svg>")

fiches = "".join(
    '<li id="p%d"><label><input type="checkbox" data-i="%d"> <b style="color:%s">%d. %s</b></label><p>%s</p>'
    '<a href="https://maps.apple.com/?daddr=%f,%f&amp;dirflg=w">Y aller à pied</a> <small>%.5f, %.5f</small></li>'
    % (i, i, C[pr], i, escape(lieu), escape(quoi), lat, lon, lat, lon) for i, (pr, lat, lon, lieu, quoi) in enumerate(P, 1))

html = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sion : photos à prendre</title>
<style>body{margin:0;font:16px system-ui,sans-serif;background:#faf8f4;color:#222}header,ol,footer{padding:0 14px}h1{font-size:20px}
#carte{height:60vh;overflow:auto;border-block:1px solid #ccc;background:#fff}#s{width:2000px;display:block}
.g,.p{fill:none;stroke:#b9b2a6}.g{stroke-width:4}.p{stroke-width:1.5}text{fill:#fff;font:bold 17px system-ui;text-anchor:middle}
button{font-size:18px;padding:6px 16px}li{list-style:none;border-bottom:1px solid #ddd;padding:10px 0}ol{margin:0}li p{margin:4px 0}
input{width:20px;height:20px;vertical-align:middle}li:has(input:checked){opacity:.4}li:target{background:#fff3c4}</style></head><body>
<header><h1>Sion : photos à prendre</h1><p><b style="color:#c62828">Rouge</b> d'abord, <b style="color:#e07b00">orange</b> ensuite, <b style="color:#1565c0">bleu</b> si tu as le temps. Pointillés : rues sans photo de façade.</p>
<p>De jour, ciel couvert. Par immeuble : une photo de face avec le numéro. Par rue : une vue dans l'axe à chaque bout. Pour un objet : entier, de face avec un mètre ou une personne, puis la matière de près.</p>
<p><button onclick="z(1.4)">+</button> <button onclick="z(1/1.4)">−</button></p></header>
<div id="carte">__SVG__</div><ol>__FICHES__</ol>
<footer><p><small>Fond et positions : © les contributeurs d'OpenStreetMap (ODbL). Positions approchées. Évite de cadrer des personnes reconnaissables ou des plaques de voiture.</small></p></footer>
<script>var s=document.getElementById('s'),c=document.getElementById('carte'),w=2000;
function z(f){var x=(c.scrollLeft+c.clientWidth/2)/w,y=(c.scrollTop+c.clientHeight/2)/w;w=Math.max(500,Math.min(6000,w*f));s.style.width=w+'px';c.scrollLeft=x*w-c.clientWidth/2;c.scrollTop=y*w-c.clientHeight/2}
c.scrollLeft=__X__-c.clientWidth/2;c.scrollTop=__Y__-c.clientHeight/2;
document.querySelectorAll('input').forEach(function(i){var k='sion-photo-'+i.dataset.i;try{i.checked=localStorage.getItem(k)==='1'}catch(e){}
i.onchange=function(){try{localStorage.setItem(k,i.checked?'1':'0')}catch(e){}}});</script></body></html>"""
cx, cy = xy(46.2325, 7.3600)
(OUT / "CARTE_PHOTOS.html").write_text(html.replace("__SVG__", "".join(svg)).replace("__FICHES__", fiches).replace("__X__", "%.0f" % cx).replace("__Y__", "%.0f" % cy))

wpt = "".join('<wpt lat="%f" lon="%f"><name>%d P%d %s</name><desc>%s</desc></wpt>' % (lat, lon, i, pr, escape(l), escape(q)) for i, (pr, lat, lon, l, q) in enumerate(P, 1))
(OUT / "photos_sion.gpx").write_text('<?xml version="1.0" encoding="UTF-8"?><gpx version="1.1" creator="carte_photos" xmlns="http://www.topografix.com/GPX/1/1">%s</gpx>' % wpt)
pm = "".join('<Placemark><name>%d P%d %s</name><description>%s</description><Point><coordinates>%f,%f</coordinates></Point></Placemark>' % (i, pr, escape(l), escape(q), lon, lat) for i, (pr, lat, lon, l, q) in enumerate(P, 1))
(OUT / "photos_sion.kml").write_text('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document>%s</Document></kml>' % pm)
print(len(P), "points,", len(T), "tronçons,", len(fond), "routes")
