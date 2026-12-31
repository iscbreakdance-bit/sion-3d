# Dépôts git et skills pour Sion 3D (2026-12-26)

Recherche seulement : rien téléchargé, cloné, installé ni activé. Aucun Blender ni Unreal lancé.
Licences et « dernière activité » (dernier envoi) lues le 26.12.2026 par l'API GitHub. Machine : Blender 5.2.6, Unreal 5.9, Mac M2 Max.
**Aucun outil ci-dessous n'a été essayé sur ce Mac.** Tout skill ou module nouveau : SkillSpector, puis accord de l'auteur.

## Résumé

Pour 1, 2 et 5, rien à installer. Pour 3 et 4, deux extensions officielles Blender à proposer (Sapling Tree Gen, MPFB). Pour 6, attendre la réponse de l'auteur.

## 1. Sol des rues (taches, parasites, z-fighting, Grand-Pont)

Lecture de `06_SCRIPTS/pavage_osm.py` : le pavé est une nappe posée 2 à 7 cm au-dessus des routes, qui restent dessous (`poser_rubans_05.py` : + 1,5 cm). **Cause probable** des motifs ondulés : couches superposées. Non confirmée en scène (point 5 de `INCOHERENCES_2026-12-26.md`).

| Choix | Licence / activité | Blender 5.2 / macOS | Avis |
|---|---|---|---|
| `mathutils.geometry.delaunay_2d_cdt` (déjà dans Blender) : découper en 2D et garder **une seule surface** par endroit (priorité pavé > route > terrain) | inclus dans Blender | oui, natif | **Recommandé** |
| [shapely](https://github.com/shapely/shapely) : union et différence de polygones, plus simple à écrire | BSD-3 ; 21.12.2026 ; v2.2.0 | bibliothèque Python à installer (accord) ; dans le Python de Blender non testé | Si la découpe native devient trop lourde à écrire |
| [osm2streets](https://github.com/a-b-street/osm2streets) : surfaces de rue propres depuis OSM | Apache-2.0 ; 02.10.2025 | Rust, hors Blender | Non : activité ancienne, refait le travail existant |

Skill local utile : `bsk-qa-review` (contrôle en image).

## 2. Façades (étages, fenêtres)

Les données sont déjà là : `REGBL_VIEILLE_VILLE.csv` a la colonne `etages_gastw`, `facades_rue.py` compare rangées et étages RegBL (225 maisons sur 664 à vérifier).

| Choix | Licence / activité | Blender 5.2 / macOS | Avis |
|---|---|---|---|
| Aucun outil neuf : faire de `etages_gastw` (puis OSM `building:levels`, puis hauteur swissBUILDINGS3D) la règle qui fixe le nombre de rangées, mesurées depuis la rue | données déjà dans le projet | oui | **Recommandé** |
| [building_tools](https://github.com/ranjian0/building_tools) : fenêtres, portes, balcons | MIT ; 24.09.2026 ; v1.0.13 (05.2025) | le README n'annonce que Blender 4.0 | Non : style générique |
| [city3d-skill](https://github.com/ildargiv/city3d-skill) : skill Claude, ville depuis OSM + liste de photos à prendre | MIT ; 02.12.2026 ; très jeune (8 étoiles) | export Blender annoncé ; 5.2 non testé | Non pour l'instant : double les scripts du projet ; au besoin, en tirer seulement l'idée de la liste de prises de vue |

Skills locaux : `3d-city-texture-mapping`, `bsk-geometry-nodes`, `geodata-acquisition`, `3d-photo-audit`.

## 3. Végétation réaliste et légère

| Choix | Licence / activité | Blender 5.2 / macOS | Avis |
|---|---|---|---|
| [Sapling Tree Gen](https://extensions.blender.org/add-ons/sapling-tree-gen/) (extension officielle) | GPL-3 ; v1.3.4 | déclaré 5.2 minimum | **Recommandé** : 2 ou 3 arbres de ville avec tronc, instanciés partout (points 3 et 4 des incohérences) |
| [EZ-Tree](https://github.com/dgreenheck/ez-tree) : application web, export GLB, niveaux de détail | MIT ; 16.07.2026 ; v1.1.0 | hors Blender, import GLB | Bonne alternative ; licence des textures d'écorce et de feuilles à vérifier avant export |
| Unreal : Procedural Vegetation Editor + PCG (plugins présents dans UE 5.9) | licence Unreal | PVE « expérimental » ; Mac non confirmé | À essayer plus tard, pas pour la maquette actuelle |

Écartés : [modular_tree](https://github.com/MaximeHerpin/modular_tree) (dernier envoi 09.2024), [tree-gen](https://github.com/friggog/tree-gen) (dernière version 2021).

## 4. Passants moins bruts

| Choix | Licence / activité | Blender 5.2 / macOS | Avis |
|---|---|---|---|
| [MPFB 2](https://github.com/makehumancommunity/mpfb2) ([extension](https://extensions.blender.org/add-ons/mpfb/)) | code GPL-3 ; personnages et vêtements fournis en CC0 ; 20.12.2026 ; v2.0.18 | minimum 4.2 ; 5.2 non testé | **Recommandé** : 6 à 10 modèles allégés, instanciés |
| Unreal : MassCrowd + AnimToTexture (ou MetaHumanCrowd), présents dans UE 5.9 | licence Unreal / MetaHuman, à lire | fonctionnement sur Mac non confirmé | Pour la foule animée, dans un second temps |
| [CharMorph](https://github.com/Upliner/CharMorph) | licence à lire ; 16.11.2026 ; dernière version 03.2025 | non vérifié | Non |

Avant tout : reculer la caméra d'audit (point 7). Aucun passant d'après une personne réelle. Skill local : `blender-personnage-ia-jeu`.

## 5. Export Unreal (instances, LOD, matériaux)

| Choix | Licence / activité | Compatibilité | Avis |
|---|---|---|---|
| Scripts du projet + skills `3d-unreal-integration`, `blender-export`, `bsk-asset-optimization` ; plugins UE Interchange, USD, PCG | local | en place | **Recommandé** |
| [Blender-For-UnrealEngine-Addons](https://github.com/xavier150/Blender-For-UnrealEngine-Addons) | GPL-3 ; 17.12.2026 ; v4.4.9 | la version annonce Unreal jusqu'à 5.9 ; Blender 5.2 non testé | Option si l'export FBX pose problème |
| [Send to Unreal](https://github.com/poly-hammer/BlenderTools) | MIT ; 22.07.2026 ; version 11.2025 | Unreal 5.9 et Blender 5.2 non confirmés | Non |

Sur Mac, Epic indique Nanite en **bêta** sur puces M2 et plus ([documentation macOS](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine)) : garder des LOD classiques en secours.

## 6. Maquette imprimable 1/1000 (non confirmée par l'auteur : ne rien lancer)

| Choix | Licence / activité | Compatibilité | Avis |
|---|---|---|---|
| [3D Print Toolbox](https://extensions.blender.org/add-ons/print3d-toolbox/) + booléen « Manifold » de Blender | GPL-3 ; v1.5.0 | minimum 4.2 | **Recommandé** |
| [manifold](https://github.com/elalish/manifold) / [trimesh](https://github.com/mikedh/trimesh) : fusion et contrôle hors Blender | Apache-2.0, v4.0.0 (12.2026) / MIT, 5.2.6 (12.2026) | Python, macOS ; non testé ici | Si la toolbox ne suffit pas |

Skills locaux : `controle-pre-tranchage-sans-blender`, `epaisseur-paroi-stl-sans-blender`, `studio-impression-3d`.
Échelle : au 1/1000, 1 m = 1 mm ; fenêtres et mobilier disparaissent, il faut un maillage d'impression séparé.

## Skills utiles / skills manquants

Fiches lues sur le Mac ; aucun skill lancé ni nouveau skill activé.

| Skill | Utile pour Sion 3D | Ce qu'il ne fait pas / limite |
|---|---|---|
| `geodata-acquisition` | **Oui** : données swisstopo, photos Commons, OSM, avec licences et crédits ; scripts `collect_photos.py` et `geodata_catalog.py` présents dans le pack | Fiche très courte. Rapport du pack (18.12) : appels Wikimedia/STAC réels non testés alors. Tout téléchargement lourd : accord de l'auteur |
| `3d-city-texture-mapping` | **Oui, pour les façades** : LV95, rectification par 4 coins (`rectify_facade.py`), projection Blender, export FBX | Fusion multi-vues « à développer » ; script Blender seulement compilé dans le rapport du 18.12. COLMAP est maintenant présent (`/opt/homebrew/bin/colmap`, 4.2.1), non essayé par moi |
| `ace-game-dev-production` | **Oui, plus tard** : jeu et Unreal (tranches verticales, tests, profilage, build) | Ne traite ni les vidéos ni le sol, les façades ou la végétation ; demande le feu vert avant tout import/export Unreal |
| `video-production-master` (+ `devlog-jeu-contenus`) | **Oui, pour le devlog** : méthode commune, montage, contrôle de l'export | N'aide pas à modéliser. Rien n'est publié sans accord |

**Manques** (aucun skill installé ne les couvre directement, d'après les noms et les fiches lues) :
1. Sol urbain propre (une seule surface : pavé, route, terrain).
2. Façades pilotées par les données (étages RegBL vers rangées de fenêtres).
3. Foule et végétation légères dans Unreal (instances, LOD).

Pour ces trois points, je ne propose **aucun skill externe** : les règles peuvent être notées dans les scripts du projet. Si l'auteur veut un jour un skill maison, ou un skill externe gratuit : SkillSpector, puis son accord.

© swisstopo · © OpenStreetMap contributors
