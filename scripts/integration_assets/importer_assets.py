"""À exécuter DANS Unreal 5.9 (console : py "<chemin>"), extension Python activée.
Importe les lignes « importer = oui » de catalogue_assets.csv dans /Game/Sion/Assets/<categorie>/<id> et applique
Nanite, collision et taille maximale des textures. Les fichiers d'origine ne sont pas modifiés.
Arguments : [catalogue.csv] [id …]   (sans id : tout le catalogue). Écrit rapport_import.json à côté du catalogue."""
import csv, json, re, sys, traceback
from pathlib import Path

import unreal

ICI = Path(__file__).resolve().parent
args = sys.argv[1:]
CATALOGUE = Path(args.pop(0)) if args and args[0].endswith(".csv") else ICI / "catalogue_assets.csv"
CHOIX = set(args)
net = lambda t: re.sub(r"[^A-Za-z0-9_]+", "_", t).strip("_") or "Divers"
maillages = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def regler(mesh, l):
    if l["nanite"] == "oui":
        n = mesh.get_editor_property("nanite_settings")
        n.set_editor_property("enabled", True)
        maillages.set_nanite_settings(mesh, n, apply_changes=True)
    if l["collision"] == "boite" and maillages.get_simple_collision_count(mesh) == 0:
        maillages.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.BOX)


def importer(l):
    dest = f"/Game/Sion/Assets/{net(l['categorie'])}/{net(l['id'])}"
    t = unreal.AssetImportTask()
    t.filename, t.destination_path = l["fichier"], dest
    t.automated, t.replace_existing, t.save = True, True, False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    r = {"id": l["id"], "dossier": dest, "statiques": [], "squelettiques": 0, "textures": 0, "materiaux": 0}
    for chemin in unreal.EditorAssetLibrary.list_assets(dest, recursive=True):
        a = unreal.load_asset(chemin)
        if isinstance(a, unreal.StaticMesh):
            regler(a, l)
            b = a.get_bounding_box()
            r["statiques"].append({"nom": a.get_name(), "taille_cm": [round(b.max.x - b.min.x, 1), round(b.max.y - b.min.y, 1),
                                  round(b.max.z - b.min.z, 1)], "nanite": a.get_editor_property("nanite_settings").enabled,
                                  "collisions": maillages.get_simple_collision_count(a)})
        elif isinstance(a, unreal.SkeletalMesh):
            r["squelettiques"] += 1
        elif isinstance(a, unreal.Texture2D):
            r["textures"] += 1
            a.set_editor_property("max_texture_size", int(l["tex_max"] or 2048))
        elif isinstance(a, unreal.MaterialInterface):
            r["materiaux"] += 1
    r["ok"] = bool(r["statiques"] or r["squelettiques"])
    unreal.EditorAssetLibrary.save_directory(dest, only_if_is_dirty=False, recursive=True)
    return r


with CATALOGUE.open(encoding="utf-8") as f:
    lignes = [l for l in csv.DictReader(f) if l["importer"] == "oui" and (not CHOIX or l["id"] in CHOIX)]
rapport = []
for l in lignes:
    try:
        rapport.append(importer(l))
    except Exception:  # un fichier en échec n'arrête pas les autres
        rapport.append({"id": l["id"], "ok": False, "erreur": traceback.format_exc(limit=3)})
    (CATALOGUE.parent / "rapport_import.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
    unreal.log(f"SION_ASSET {rapport[-1]}")
unreal.log(f"SION_ASSET terminé : {sum(r['ok'] for r in rapport)}/{len(lignes)} importés")
