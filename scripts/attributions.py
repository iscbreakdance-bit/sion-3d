"""Écrit 07_SUIVI/ATTRIBUTIONS.md à partir des relevés de sources déjà présents (sans Blender, sans réseau)."""
import csv, json
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
L = ["# Sources et crédits — Sion 3D", "",
     "## À afficher sur TOUTE image ou vidéo publiée ou transmise", "",
     "> © swisstopo · © OpenStreetMap contributors (ODbL)", "",
     "Maquette : terrain, orthophotos, bâtiments et limites (swisstopo) ; rues, emprises et mobilier (OpenStreetMap, ODbL,",
     "https://www.openstreetmap.org/copyright). Une base de données dérivée d'OSM diffusée hors du projet reste sous ODbL.", ""]
L += ["## Textures et végétation (Poly Haven, CC0 : aucun crédit obligatoire)", ""]
for f in ("05_BLENDER/assets_textures/polyhaven/SOURCES.json", "05_BLENDER/assets_vegetation/polyhaven/SOURCES.json"):
    for nom, d in json.loads((R / f).read_text()).items():
        L.append(f"- {nom} : {d.get('licence', '?')} — {d.get('source', '')}" + (f" ({', '.join(d['auteurs'])})" if d.get("auteurs") else ""))
L += ["", "## Photos de référence", "",
      "Elles servent à observer (formes, teintes). Auteur et licence à citer si une photo elle-même est montrée ;",
      "les licences NC interdisent tout usage commercial de la photo.", ""]
for f in ("01_REFERENCES/PHOTOS_FACADES/CREDITS.csv", "01_REFERENCES/Photos_Sion_rues/CREDITS.csv",
          "01_REFERENCES/PHOTOS_OUVRAGES/SOURCES.csv", "03_GEODATA/Details_modernes/References_chateaux/sources.json"):
    t = (R / f).read_text(encoding="utf-8-sig")
    if f.endswith(".json"):
        lignes = json.loads(t)
    else:
        lignes = list(csv.DictReader(t.splitlines(), delimiter=";" if ";" in t.splitlines()[0] else ","))
    lic = Counter((l.get("licence") or "?").strip() for l in lignes)
    L += [f"### `{f}` — {len(lignes)} fichiers", "",
          "Licences : " + ", ".join(f"{k} ({n})" for k, n in lic.most_common()), "",
          "Auteurs : " + ", ".join(sorted({(l.get('auteur') or '?').strip() for l in lignes})), ""]
(R / "07_SUIVI/ATTRIBUTIONS.md").write_text("\n".join(L) + "\n")
print("\n".join(x for x in L if x.startswith(("Licences", "###"))))
