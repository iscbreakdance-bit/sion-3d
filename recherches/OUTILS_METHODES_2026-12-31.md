# Façades, pavés, vie de rue et tuiles : outils et méthodes (31.12.2026)

Licences et dates de dernier commit lues le 31.12.2026 sur l'API publique de GitHub.
**Rien n'a été essayé sur ce Mac.** « 5.2 non testé » veut dire exactement cela.
Tout skill ou extension nouveau : SkillSpector, puis accord de l'auteur.
Ce fichier ajoute aux quatre veilles précédentes, sans les répéter.

## En bref

- Je n'ai trouvé **aucun outil gratuit tout fait** pour des vitrines et façades détaillées de vieille ville.
- Je n'ai trouvé **aucun pipeline tout fait** swisstopo + OSM vers Unreal avec tuiles.
- Le gain viendra surtout de nos scripts : une petite bibliothèque d'éléments, réutilisée partout.

## 1. Façades et vitrines

| Piste | Licence / dernier commit | Blender 5.2 / Unreal | Apport | Risque |
|---|---|---|---|---|
| Méthode « grammaire » maison : la façade est découpée en rez (vitrine, porte), étages (fenêtres, volets, balcons), corniche ; chaque case reçoit un module | notre code | Blender natif ; 5.2 oui | Variété et cohérence avec RegBL ; prolonge `facades_rue.py` | Travail d'écriture |
| [geo-skills](https://github.com/orttak/geo-skills), skill `building-lod3-facades` | MIT ; 29.12.2026 ; 1 étoile | méthode ; 5.2 non testé | Règles pour ajouter fenêtres, portes, balcons **d'après des preuves** (photo) : observé, déduit ou incertain | Très jeune ; lié à CityGML ; en lire les idées suffit. Installation par `npx` |
| [blender-building-generator](https://github.com/outerreaches/blender-building-generator) | GPL-3.0 ; 16.11.2026 ; 11 étoiles | extension Blender 4.5+ ; 5.2 non testé | Arcades, vieille ville, intérieurs de boutiques, export de ville | Style moderne et ruines ; pas Sion. Source d'idées |
| [OSM2World](https://github.com/tordanik/OSM2World) | MIT ; 23.12.2026 ; 917 étoiles | programme Java à part ; export glTF et 3D Tiles | Code de fenêtres et de mobilier (`StreetFurnitureModule`) tiré des tags OSM | Doublon avec nos données ; rendu schématique |
| [environments-worldbuilding](https://github.com/SaifMHAlrefay/environments-worldbuilding) (skill) | MIT ; 18.12.2026 ; 1 étoile | scripts annoncés testés sur Blender 5.2 ; notes Unreal | Kits modulaires, dispersion, vieilles villes, découpage en îlots | Très jeune, seul auteur |

## 2. Atlas de textures et cuisson

| Piste | Licence / dernier commit | Blender 5.2 / Unreal | Apport | Risque |
|---|---|---|---|---|
| [BakeWorks](https://github.com/SharpstermanJS/BakeWorks) v0.4.6 | GPL-3.0 ; 26.12.2026 ; 1 étoile | exige 5.0+ ; l'auteur développe sur **5.2** ; export GLB | Un objet : un atlas, un matériau, cartes PBR, décalques cuits (enseignes, taches) | Bêta, très peu d'utilisateurs ; cuisson sur processeur, gourmande en mémoire |
| [GrabDoc](https://github.com/oRazeD/GrabDoc) | GPL-3.0 ; 09.02.2026 | annonce 4.2 à 5.0+ ; 5.2 non testé | Cuire une planche de moulures (« trim sheet ») réutilisable | Pas de commit depuis onze mois |
| [Trimmer](https://github.com/LaXHeXLuX/Trimmer) | **aucune licence** ; 02.06.2025 | 4.2+ | Coller des faces sur une planche existante | À écarter (licence absente) |
| [Textures OSM2World](https://github.com/tordanik/OSM2World-default-style) | CC0 (annoncé) ; 21.12.2026 | images, tous moteurs | Fenêtres, une façade, toits de tuiles en PBR | Dépôt de 432 Mo ; peu de choix pour les façades ; ses seuls modèles 3D trouvés sont des voitures. Vérifier la source de chaque image choisie |
| [ambientCG](https://ambientcg.com/view?id=Facade001) | [CC0](https://docs.ambientcg.com/license/) | images | Enduits, pierre, bois, métal ; aussi des « Facade » | Les façades toutes faites paraissent modernes : préférer les matières |

## 3. Bibliothèque d'éléments de façade

| Piste | Licence / dernier commit | Blender 5.2 / Unreal | Apport | Risque |
|---|---|---|---|---|
| Nos modules (conseillé) : 3 fenêtres, 3 volets, 2 balcons, 3 portes, 3 vitrines, 2 lucarnes, 2 cheminées, 1 arcade ; en instances | à nous | Blender natif ; Unreal : instances | Le plus fidèle à Sion, léger en mémoire | Modélisation à la main |
| [free-3d-models (Mint)](https://github.com/mintdotgg/free-3d-models) | CC0 (dépôt) ; 30.12.2026 ; 20 étoiles | GLB | Portes, fenêtres, balcons, mobilier | Modèles d'un site commercial avec génération IA : qualité et origine à contrôler un par un |
| [sketch3d masonry](https://github.com/alexderbin/sketch3d-blender-masonry) | MIT ; 06.11.2026 ; 0 étoile | annonce **Blender 5.2** (Python 3.13 à part) | Murs en pierre, 22 couvertures de toit, voûtes et encadrements, détail selon la distance (utile pour Valère, Tourbillon, toits) | Gros, sans communauté ; géométrie lourde si mal réglée |

## 4. Pavés en arcs

| Piste | Licence / dernier commit | Blender 5.2 / Unreal | Apport | Risque |
|---|---|---|---|---|
| Ajouter l'arc dans `06_SCRIPTS/texture_pave.py` (position de chaque pavé sur des arcs répétés, au lieu du semis actuel) | notre code | image lisible par Unreal | Rien à installer ; texture à nous ; répétable | Raccords à régler ; arc ou éventail : à choisir d'après une photo |
| [Material Maker](https://github.com/RodZill4/material-maker), nœud [Arc Pavement](https://rodzill4.github.io/material-maker/doc/node_pattern_arc_pavement.html) | MIT ; 24.12.2026 ; 6892 étoiles | programme à part ; exporte des images | Arcs prêts avec masque, couleur par pavé, relief | Installation à accorder ; c'est un motif en arcs, pas un vrai éventail |
| sketch3d masonry (ci-dessus) | idem | 5.2 | 11 sortes de pavages en vrais blocs | Aucun motif en arcs trouvé dans sa description |

## 5. Mobilier et vie de rue

Déjà couvert : arbres (Sapling), passants (MPFB), `mobilier_osm.py`.

| Piste | Licence | Apport | Risque |
|---|---|---|---|
| Nos petits objets : lampadaire propre à la rue, table et parasol, bac à fleurs, drapeau, plaque, pigeon | à nous | Ce qu'on remarque le plus à hauteur d'homme ; quelques centaines de triangles chacun | Aucune marque ni logo réel sans droit |
| Mint (section 3), [Kenney](https://kenney.nl/support) | CC0 | Tables, chaises, bancs | Style simplifié, peu réaliste (Kenney) |
| Quaternius | à vérifier pack par pack | Personnages, objets | Sa licence aurait changé en 2026 (information de seconde main, non vérifiée) |

Je n'ai trouvé ni ensemble « terrasse de café » ni pigeon CC0 vérifié.

## 6. Tuiles et niveaux de détail

| Piste | Licence / dernier commit | Compatibilité | Apport | Risque |
|---|---|---|---|---|
| Découpe maison : une collection Blender par tuile (100 à 200 m, repère LV95), trois niveaux : proche (modules), moyen (façade plate avec atlas), loin (volume et toit) ; export tuile par tuile | notre code | 5.2 natif | Mémoire bornée : on ouvre et exporte une tuile à la fois | Coutures entre tuiles à contrôler |
| Unreal [World Partition](https://dev.epicgames.com/documentation/unreal-engine/world-partition-in-unreal-engine) + HLOD | licence Unreal | intégré à 5.9 | Charge seulement les tuiles proches | Sur Mac avec 5.9 : aucune confirmation trouvée ; des bogues HLOD/Nanite sont signalés sur des versions plus anciennes |
| Unreal [PCG Shape Grammar](https://dev.epicgames.com/documentation/unreal-engine/using-shape-grammar-with-pcg-in-unreal-engine) | licence Unreal | intégré ; page non propre à 5.9 | La même grammaire de façade, faite dans Unreal avec des instances | Second système à maintenir ; à essayer sur une seule rue |
| [meshoptimizer](https://github.com/zeux/meshoptimizer) (`gltfpack`) | MIT ; 30.12.2026 ; 9783 étoiles | hors Blender, GLB ; macOS | Alléger et compresser les niveaux « moyen » et « loin » | Outil de plus ; utile surtout si on vise le navigateur |
| [cityflight3d](https://github.com/razibu17/cityflight3d) | MIT ; 20.12.2026 ; 0 étoile | Python + three.js, pas Unreal | Exemple lisible swissBUILDINGS3D + OSM, proche et loin | À lire seulement |
| [streets-gl](https://github.com/StrandedKitty/streets-gl) | MIT ; 21.08.2025 | navigateur | Idées d'atlas de façades et de toits depuis OSM | Autre technologie |
| [Cesium for Unreal](https://github.com/CesiumGS/cesium-unreal) | Apache-2.0 ; 29.12.2026 | v2.33.0 : UE 5.6 à 5.8, **pas 5.9** ([ticket ouvert](https://github.com/CesiumGS/cesium-unreal/issues/1933)) | Aurait permis de diffuser des tuiles 3D | Pas maintenant ; nos maillages suffisent |

À lire avec prudence : [unreal-agent-harness](https://github.com/per-simmons/unreal-agent-harness) (UE 5.8, ville + façades Blender, 24.06.2026) n'a **pas de licence** : on ne reprend pas son code.

## Skills déjà installés utiles (rien à ajouter)

Absents ou peu cités dans les veilles précédentes :

| Skill | Pour quoi |
|---|---|
| `blender-uv-texturing` | Atlas, dépliage, décalques, cuisson |
| `materials-to-game` | Cuire le détail d'un module sur un maillage léger |
| `assets-legers-imposteurs` | Niveaux de détail, instances, images à la place des objets lointains |
| `bsk-asset-optimization` | Contrôle des triangles et des matériaux avant export |
| `assets-jeu-controle-import-credits` | Fiche des sources et licences (la partie import vise Godot, pas Unreal) |
| `unreal-a-z`, `3d-unreal-integration` | World Partition, PCG, import |

Ils n'ont pas été rescannés ni essayés dans cette mission.

## Les trois pistes à essayer en premier

1. **Bibliothèque de modules et grammaire de façade, sur une seule rue** (par exemple rue du Grand-Pont). Rien à installer. Mesurer avant et après : image à hauteur d'homme, triangles, mémoire. C'est ce qui répond directement à « façades trop pauvres ».
2. **Pavés en arcs dans `texture_pave.py`.** Rien à installer, petit travail, effet visible sur toutes les places. Choisir le motif (arc ou éventail) d'après une photo de Sion.
3. **Atlas sur une façade d'essai avec BakeWorks**, après SkillSpector (ou relecture du code pour une extension) et accord de l'auteur. Comparer avec une cuisson Blender native ; si le gain est faible, rester au natif.

Ensuite seulement : découper en tuiles, puis essayer World Partition dans Unreal.

© swisstopo · © OpenStreetMap contributors
