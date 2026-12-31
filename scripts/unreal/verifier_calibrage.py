"""Lit 07_SUIVI/unreal_import_calibrage.log et compare aux cotes attendues (cm). Code 0 seulement si tout est juste à 1 cm."""
import re, sys
from pathlib import Path
t = (Path(__file__).resolve().parents[2] / "07_SUIVI/unreal_import_calibrage.log").read_text(errors="replace")
B = {}
for l in t.splitlines():
    m = re.search(r"SION (?:instance )?(\S+) min=(.*) max=(.*)", l)
    if m:
        B[m[1]] = [[float(v) for v in re.findall(r"[xyz]: *(-?[\d.]+)", g)] for g in (m[2], m[3])]
for k, v in B.items(): print(k, v)
nom = lambda s: next((v for k, v in B.items() if s in k.lower()), None)
pres = lambda a, b: a and b and all(len(p) == 3 and abs(x - y) <= 1 for p, q in zip(a, b) for x, y in zip(p, q))
cube, fleche, temoin, inst = nom("cube"), nom("fleche"), nom("temoin"), nom("modele")
ok = {"cube": pres(cube, [[950, -50, 0], [1050, 50, 100]]), "fleche": bool(fleche) and abs(fleche[0][1] + 500) <= 1,
      "instance = temoin": pres(inst, temoin), "import terminé": "SION import terminé" in t and "SION ECHEC" not in t}
for k, v in ok.items(): print("JUSTE" if v else "FAUX ", k)
sys.exit(0 if all(ok.values()) else 1)
