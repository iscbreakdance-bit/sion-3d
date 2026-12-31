---
name: blender-pinceaux-nodes-unreal
description: "Peindre au pinceau dans Blender (Weight Paint) pour faire apparaître herbe, jardin, cailloux, eau et pierre avec des Geometry Nodes légers, puis préparer le passage dans Unreal Engine (carte de peinture, textures cuites, liste de positions, petits modèles FBX). Déclencheurs : « peindre de l'herbe », « pinceau qui sème », « scatter avec les nodes », « passer la végétation dans Unreal ». NE PAS utiliser pour modifier SION_3D.blend sans accord."
---

# Pinceaux en nodes (Blender 5.2 → Unreal)

## Utiliser
1. Créer la scène d'essai : `bash lancer.sh` (dans ce dossier). Code 75 = machine occupée (ou swap > 12 Go), réessayer plus tard.
2. Ouvrir `sortie/TEST_PINCEAUX.blend`. Cliquer `SOL` → mode **Weight Paint** → choisir le groupe
   (`herbe`, `jardin`, `cailloux`, `eau`) → peindre. Poids 1 = ajouter, 0 = effacer. `MUR` : groupe `pierre`.
3. Contrôler : `SCRIPT=verifier.py bash lancer.sh` (peindre/effacer, carte, FBX).
4. Réglages : sur les objets `SEMIS_*`, modificateur « nodes » : densité, graine, distance LOD (herbe seulement). La taille des
   modèles semés est fixée dans le script.
5. La résolution du pinceau est celle du maillage (un sommet tous les 20 cm). Pour peindre plus fin, subdiviser.

Plan complet pour la ville entière (tuiles, LOD, budgets, eau, soleil, vent) : `PLAN_UNREAL.md`.

## Mesuré sur la scène d'essai (12 × 12 m, 24.12.2026)
3 118 instances, 34 670 triangles affichés mais 9 218 stockés ; positions.csv 122 Ko ; .blend 271 Ko ; pic mémoire 706 Mo.
Herbe effacée : 1 202 instances ; herbe partout : 6 848. Soit environ 40 herbes par m² : sur de grandes surfaces, baisser la densité.

## Règles pour rester léger
- Instances, jamais « Realize Instances » : on stocke 1 modèle, pas des milliers de copies.
- Herbe et fleurs = cartes 2D découpées (6 triangles ; l'herbe seule passe à 2 triangles au loin).
- Peindre des **zones** (jardins, berges), pas toute la commune d'un coup. Compter les instances avant de rendre
  (`sortie/mesures.json`).
- Le LOD Blender suit la caméra active. Dans Unreal, ce sont les LOD ou Nanite qui s'en chargent.

## Passer dans Unreal (projet Sion : Unreal Engine 5.9)
Plan détaillé : `PLAN_UNREAL.md`. **Ne rien ouvrir, importer ni exporter vers Unreal sans nouvelle demande de l'auteur**
(23.12 : « Réuni d'abord les assets on fera un réal plus tard »). Les Geometry Nodes et matériaux procéduraux ne passent pas : on transporte des données
(rangées dans `sortie/unreal/`).

| Fichier | Usage Unreal prévu |
|---|---|
| `carte_peinture_RGBA.png` | à séparer en 4 images grises 8 bits (couches du Landscape) |
| `sol_cuit.png`, `mur_cuit.png` | textures |
| `prefabs.fbx` | Static Meshes, puis Foliage Mode (instances) |
| `positions.csv` | déjà en cm, Y inversé ; à confirmer avec un cube avant usage |
| `herbe.png`, `fleurs.png` | matériau « Masked » |

Herbe et cailloux : de préférence, les repeindre dans Unreal (Foliage Mode, ou PCG dont le pinceau est expérimental).

## A_VALIDER (pas encore testé)
- Peinture à la main par l'auteur dans la scène d'essai (seuls des coups simulés ont été faits).
- Réglages aux extrêmes : densité 0 et très forte, distance LOD 0 et très grande.
- Essai sur une zone réelle de Sion et import dans Unreal.

## Limites connues
- `lancer.sh` dépend de ce Mac (file de calcul superviseur, `run_guarded.sh`) : à adapter ailleurs.
- Import dans Unreal **non testé** (reporté par l'auteur).
- L'eau est une surface plate à niveau fixe : convient à un bassin ou un étang, pas à une rivière en pente.
- La peinture de façades demande un maillage subdivisé et des UV propres ; les volumes de Sion n'en ont pas tous.
- Terrain de Sion (grille 10 m) trop grossier pour peindre : créer une « zone de peinture » subdivisée posée dessus.

## Sources vérifiées (23.12.2026)
- Liste des pages Unreal 5.9 : fin de `PLAN_UNREAL.md`.
- Blender, Scatter on Surface (manuel) : https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/generate/scatter_on_surface.html
