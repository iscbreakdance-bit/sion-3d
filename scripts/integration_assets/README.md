# Intégrer vos modèles dans Unreal 5.9
1. `python3 inventaire.py <fichiers ou dossiers>` : écrit `catalogue_assets.csv` (triangles, taille réelle, réglages conseillés). Sans Unreal.
2. Corriger à la main les colonnes `importer`, `nanite`, `collision`, `tex_max`.
3. Dans Unreal (extension Python activée) : `py "<ce dossier>/importer_assets.py"` ; résultat dans `rapport_import.json`.
Essai sans interface : `bash tester.sh <dossier_temporaire> <id> <id>` (code 75 = machine occupée).

- Les fichiers d'origine ne sont jamais modifiés. L'import va dans `/Game/Sion/Assets/`, à part de la zone pilote (`06_SCRIPTS/unreal`).
- Les dossiers `backup` et `archive` sont ignorés ; les fichiers des dossiers `essai…` sont listés mais non cochés.
- Relancer `inventaire.py` réécrit le catalogue : vos corrections à la main sont alors perdues.
- Nanite est coché pour les maillages fixes opaques ; pas pour les maillages à squelette ni transparents.
- Les modèles de 1,4 à 15 millions de triangles sont signalés « très lourd » : leur version allégée reste à faire (dans Blender, à part).
- Pas encore traité : composants `40_COMPOSANTS` du .blend et végétation Poly Haven (.blend), à exporter d'abord en .glb ; placement dans la ville.
