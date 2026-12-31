# Outils pour reconstruire des façades de Sion depuis des photos

Date : 2026-12-24. Lecture seule : rien installé, cloné ni téléchargé par cette session. Licence, date et statut viennent de l'API publique de GitHub (lue le 2026-12-24). Compatibilité Mac M2 et Blender 5.2 : **non testée**, indiquée d'après la documentation des projets, à vérifier avant tout essai. Swap élevé : aucun calcul lancé.

## 1. Déjà installés : à utiliser d'abord

| Skill | Ce qu'il couvre ici |
|---|---|
| `3d-city-texture-mapping` | recalage photos/maquette, rectification de façade par 4 coins, projection de texture, export Unreal. Fusion multi-vues : « à développer » selon sa fiche |
| `geodata-acquisition` | données ouvertes et photos géolocalisées avec licences et crédits |
| `3d-photo-audit` | tri local des photos (netteté, EXIF, GPS, doublons) avant toute reconstruction |
| `bsk-scene-assembly`, `bsk-geometry-nodes` | assemblage de scène et bâtiments procéduraux dans Blender |
| `blender-fspy-video-3d` | recaler une photo sur une caméra Blender (fSpy) |
| `3d-unreal-integration` | import Unreal |

Rien de neuf à proposer qui les remplace. Les entrées ci-dessous les complètent.

## 2. Outils externes (tri par utilité pour le projet)

| # | Nom et lien | Licence | Dernière activité | À quoi ça sert ici | Mac M2 / Blender 5.2 | Avis |
|---|---|---|---|---|---|---|
| 1 | [OpenCV](https://github.com/opencv/opencv) | Apache-2.0 | 2026-12-23 | rectification d'une façade (transformation en perspective à 4 coins), correction de la distorsion ; fait le même travail que la rectification décrite dans `3d-city-texture-mapping` (je n'ai pas vérifié quelle bibliothèque ce skill utilise) | Python pur, tourne sur Mac ; sans lien avec Blender | **Recommandé** |
| 2 | [COLMAP](https://github.com/colmap/colmap) | fichier LICENSE non reconnu par GitHub (à lire dans le dépôt avant usage) | 2026-12-24 | positions de caméras et nuage de points à partir de photos recouvrantes ; référence citée par le skill de texture | version Mac disponible, calcul lourd : non adapté tant que le swap est haut | **Recommandé** pour les cas où on prend nos propres photos (accord de l'auteur + SkillSpector si on ajoute un skill) |
| 3 | [Meshroom / AliceVision](https://github.com/alicevision/Meshroom) | fichier COPYING non reconnu par GitHub (lire avant usage) | 2026-12-23 | même rôle que COLMAP avec une interface graphique | support Mac incertain (calcul GPU surtout pour NVIDIA) | Non recommandé en priorité |
| 4 | [OpenMVG](https://github.com/openMVG/openMVG) | MPL-2.0 | 2026-12-14 | bibliothèque de géométrie multivue (poses) | compilation C++ nécessaire | Non (COLMAP couvre le besoin) |
| 5 | [OpenSfM](https://github.com/mapillary/OpenSfM) | BSD-2-Clause | 2026-12-08, **dépôt archivé (lecture seule)** | reconstruction depuis photos géolocalisées, dossier déjà cloné par l'auteur | dépendances à compiler (Ceres, OpenCV) | **Non recommandé** : projet archivé, plus de correctifs |
| 6 | [mapillary-python-sdk](https://github.com/mapillary/mapillary-python-sdk) | MIT | 2026-12-22 | lister des images de rues avec leurs positions et licences, via l'API Mapillary | demande un jeton que seul l'auteur peut créer | Possible plus tard, jamais sans le jeton de l'auteur |
| 7 | [BlenderGIS](https://github.com/domlysz/BlenderGIS) | GPL-3.0 | 2025-12-20 (un an sans mise à jour) | importer OSM, MNT et orthophotos dans Blender | compatibilité Blender 5.2 non confirmée | Non (le projet a déjà ses propres scripts LV95) |
| 8 | [blosm / Blender-OSM](https://github.com/vvoovv/blosm) | pas de licence affichée sur GitHub | 2026-12-10 | bâtiments OSM vers Blender | version payante probable, licence à lire | Non (même raison, licence floue) |
| 9 | [cjio (CityJSON)](https://github.com/cityjson/cjio) | MIT | 2025-05-09 | convertir CityJSON/CityGML ; pas de source CityGML de Sion confirmée ici | Python, léger | Non pour l'instant |
| 10 | [Segment Anything](https://github.com/facebookresearch/segment-anything) et [GroundingDINO](https://github.com/IDEA-Research/GroundingDINO) | Apache-2.0 | 2024-09 et 2024-08 (plus anciens) | repérer fenêtres/portes sur une photo rectifiée par texte ; poids de modèle à télécharger | modèles lourds : non adaptés tant que le swap est haut | À étudier plus tard, jamais installé sans accord de l'auteur |

Non retenus faute de vérification : `fSpy` (la page GitHub renvoie une redirection, adresse à confirmer), NeRFstudio (Apache-2.0, dernière activité 2025-07) et 3D Gaussian Splatting (licence non commerciale à lire), car aucun ne sert directement à texturer des façades planes.

## 3. Recommandation courte

1. Pour les rues sans photo récente : photos prises par l'auteur sur place (de face, hauteur d'yeux, recouvrement de 60 %), puis `3d-photo-audit`, rectification par 4 coins (OpenCV), projection dans Blender via `3d-city-texture-mapping`.
2. COLMAP seulement si l'auteur veut une reconstruction complète depuis un lot de photos, avec son accord et hors période de swap élevé.
3. Aucun skill externe à ajouter : si l'un d'eux est proposé plus tard, mention obligatoire « à scanner par SkillSpector avant activation, accord de l'auteur requis ».
