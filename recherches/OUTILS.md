# Sion — skills, outils et données utiles

Recherche du 17.12.2026. **Rien n'a été installé ni téléchargé.** Tout nouveau skill ou module doit passer par SkillSpector et avoir l'accord de l'auteur.
Licences et activité GitHub relevées le 17.12.2026 avec `gh api`. Blender installé : **4.5.0**.

## Recommandation courte

1. **Aucune installation nécessaire pour la prochaine étape.** Les skills locaux et les scripts du projet suffisent pour modéliser façades, mobilier et places.
2. Commencer par des **façades à la main ou procédurales sur 5 lieux** (voir `REFERENCES_VIDEOS.md`).
3. Seul outil nouveau à envisager ensuite : la photogrammétrie avec les **photos de l'auteur** (Object Capture d'Apple), pour les fontaines, portes et statues.

## 1. Skills déjà présents sur le Mac (rien à installer)

| Skill | Utilité pour Sion |
|---|---|
| `bsk-geometry-nodes` | Façades procédurales : fenêtres, volets, arcades répétées ; dispersion du mobilier |
| `bsk-procedural-modeling` | Bâtiments, routes, végétation, terrain |
| `bsk-blender-modeler` | Pièces à la main : fontaines, porche, encorbellement |
| `bsk-asset-optimization` | Garder le fichier fluide (instances) |
| `blender-fspy-video-3d` | Recaler une caméra sur **une photo** pour comparer la maquette à la réalité ; utile avec les photos CC BY-SA géolocalisées |
| `video-frames`, `video-analysis` | Lire des vidéos image par image (demande un fichier local, donc l'accord de l'auteur pour le téléchargement) |
| `claude-blender-3d-multiagent` | Méthode pour beaucoup de pièces ; lourd, pas nécessaire ici |

Ces skills n'ont pas été re-scannés dans cette mission.

## 2. Données 3D suisses

| Source | Lien | Licence | Utilité | Limites |
|---|---|---|---|---|
| swissBUILDINGS3D 3.0 | [opendata.swiss](https://opendata.swiss/en/dataset/swissbuildings3d-3-0-beta) | Libre, citer « © swisstopo » | Déjà utilisé : volumes et toits | Pas de façades ; fiche encore notée « Beta » |
| swissSURFACE3D (nuage LiDAR) | [opendata.swiss](https://opendata.swiss/en/dataset/swisssurface3d-die-klassifizierte-punktwolke-der-schweiz) | Libre, citer la source | **Le plus utile de ce qui manque** : hauteurs réelles des arbres, murs, remparts, rochers de Valère et Tourbillon | Fichiers lourds, dalles de 1 km² ; à annoncer avec la taille avant tout téléchargement |
| Orthophoto SWISSIMAGE 10 cm | swisstopo | Libre, citer la source | Déjà utilisée : dessin des pavés et des places | — |
| Recherche d'adresses | api3.geo.admin.ch | Libre | Coordonnées des lieux | Point par adresse |

## 3. Outils Blender

| Outil | Lien | Licence | Activité | Utilité | Risques / avis |
|---|---|---|---|---|---|
| Blosm (blender-osm) | [vvoovv/blosm](https://github.com/vvoovv/blosm) | GPL selon le projet (GitHub n'affiche pas de licence), version Pro payante | Très active (10.12.2026) | Import OpenStreetMap : escaliers, fontaines, arbres, mobilier | Ferait doublon avec swisstopo. Son import « Google 3D » est soumis aux conditions de Google : ne pas l'utiliser. **Pas maintenant** |
| BlenderGIS | [domlysz/BlenderGIS](https://github.com/domlysz/BlenderGIS) | GPL-3.0 | Ralentie (dernier envoi 20.12.2025, 323 tickets) | Import de cartes et terrain | **Non retenu** : les scripts du projet le font déjà |
| Swisstopo SWISSBuildings Importer | [GitChuppy/swissbuildings_2_blender](https://github.com/GitChuppy/swissbuildings_2_blender) | GPL-3.0 | Récent (10.2026), 0 étoile | Import CityGML | **Non retenu** : demande Blender 5.2, projet tout neuf, import déjà fait |
| Buildify, Building Tools | à rechercher avant décision | non vérifiée | non vérifiée | Façades modulaires | Style générique, peu fidèle à Sion. Liens non vérifiés ici |

## 4. Photogrammétrie

| Outil | Lien | Licence | Activité | Avis |
|---|---|---|---|---|
| Object Capture (Apple, intégré à macOS) | [présentation Apple](https://developer.apple.com/videos/play/wwdc2021/10076/) | Apple, fermé | maintenu par Apple | **Le plus simple sur ce Mac** pour fontaines, portes, statues |
| video-to-3d-photogrammetry | [jakubfrasunek](https://github.com/jakubfrasunek/video-to-3d-photogrammetry) | MIT | 08.2026, 2 étoiles | Petite application autour d'Object Capture ; code à relire avant tout usage |
| G-Model | [aymenaiblu](https://github.com/aymenaiblu/G-Model) | MIT | créé le 10.12.2026 | Trop neuf : attendre |
| COLMAP | [colmap/colmap](https://github.com/colmap/colmap) | BSD (à confirmer, GitHub : « autre ») | très active | Utile pour aligner des caméras ; non installé |
| Brush (Gaussian splatting) | [ArthurBrussee/brush](https://github.com/ArthurBrussee/brush) | Apache-2.0 | très active | Rendu « photo » d'un lieu, mais pas un maillage propre : faible intérêt pour la maquette |
| MapAnything (Meta) | [facebookresearch/map-anything](https://github.com/facebookresearch/map-anything) | Code Apache-2.0 ; poids : voir ci-dessous | 12.12.2026, 4 097 étoiles | Guide de volumes seulement, **à évaluer plus tard**, pas maintenant |
| Meshroom | [alicevision/Meshroom](https://github.com/alicevision/Meshroom) | ouvert | très active | Peu adapté au Mac (dépend des cartes NVIDIA) |

**MapAnything** (demandé par l'auteur via la session _ANALYSE) :
- Ce qu'il fait, d'après sa documentation : à partir de photos, estime les positions de caméra, la profondeur en mètres et un nuage de points ; export au format COLMAP.
- Poids : `facebook/map-anything` est sous **CC BY-NC 4.0** (non commercial). Prendre `facebook/map-anything-apache` (**Apache-2.0**, fichier de 4,9 Go).
- Mac : les exemples n'utilisent que CUDA (NVIDIA), sinon le processeur ; aucune prise en charge du GPU Apple annoncée. Sur ce Mac (M2 Max, 64 Go) : sans doute lent, **non testé**.
- Utilité : vérifier des volumes et des hauteurs. Ne donne pas les détails de façade.
- Conditions : ni installation ni téléchargement des poids sans accord de l'auteur ; calcul lourd sous `run_guarded.sh` avec accord de superviseur.

**Important :** les vidéos YouTube ne doivent pas servir de matière à photogrammétrie sans l'accord de leur auteur (les télécharger est contraire aux conditions de YouTube). Utiliser des images prises par l'auteur : tourner lentement autour de l'objet, lumière douce, 60 à 150 photos qui se recouvrent.

Tout calcul lourd : sous `run_guarded.sh`, un seul à la fois, selon les règles superviseur.

## 5. Avis de superviseur

Reçu le 17.12.2026 : **d'accord avec la sélection, rien à ajouter ni retirer** (MapAnything a été ajouté après cet avis). N'installer rien. Object Capture et tout téléchargement restent sur accord explicite de l'auteur.

## 6. Citer swisstopo

Condition vérifiée le 17.12.2026 ([FAQ officielle](https://www.swisstopo.admin.ch/en/faq-free-geodata)) : usage libre, y compris commercial, sans autorisation, mais **la source doit être indiquée** dès qu'on publie ou transmet à un tiers un rendu, une vidéo ou un jeu : « © swisstopo » ou « Source : Office fédéral de topographie swisstopo ».
