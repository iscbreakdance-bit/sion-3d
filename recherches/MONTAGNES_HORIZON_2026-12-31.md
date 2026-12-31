# Montagnes et horizon visibles depuis Sion

Recherche du 31.12.2026. **Rien téléchargé dans le projet**, pas de Blender, pas de commit. Calculs faits à partir des services en ligne de swisstopo (hauteur, profil, noms), sans compte.

## 1. En bref
- Depuis la Planta, le ciel est découpé **surtout par des pentes à moins de 13 km** (67 directions sur 72 dans un rectangle de 26 × 22 km). Seul le **sud-ouest** (azimut 235° à 255°) ouvre jusqu'à 20 à 45 km dans la vallée du Rhône.
- Les grands sommets célèbres (Cervin, Dent Blanche, Weisshorn, Grand Combin) sont **cachés** depuis Sion : inutile de les modéliser.
- Le terrain local ne porte que **30 directions sur 72** de l'horizon vu de la Planta : **le reste manque**.
- Proposition : télécharger un **découpage de swissALTIRegio (10 m)**, environ 100 à 200 Mo (estimé). À approuver par l'auteur.

## 2. Ce que le projet a déjà (`03_GEODATA`, lu seulement)

| Dossier | Contenu | Emprise (LV95) |
|---|---|---|
| `Secteur_fin` | swissALTI3D 0,5 m + orthophoto 10 cm | centre |
| `SurfaceModel` | swissSURFACE3D 0,5 m (avec bâtiments et arbres) | plaine et abords |
| `Terrain` | 33 tuiles swissALTI3D 2 m | E 2591-2597, N 1117-1123 |
| `Terrain_commune` | 110 tuiles swissALTI3D 2 m | **E 2589-2600, N 1113-1123 (11 × 10 km)** |

Je n'ai pas vérifié ce que la scène Blender charge réellement.

## 3. Ligne d'horizon calculée

Hauteur apparente = angle au-dessus de l'horizontale (courbure et réfraction comprises). Depuis la Planta, à l'est, les collines de Valère et Tourbillon, toutes proches, **cachent le fond** : d'où la seconde colonne.

| Azimut | Planta : hauteur apparente / distance / altitude | Tourbillon : hauteur apparente / distance / altitude |
|---|---|---|
| N 0° | 13.4° / 8.1 km / 2443 m | 11.0° / 10.3 km / 2613 m |
| NNE 15° | 11.0° / 10.9 km / 2649 m | 9.8° / 10.3 km / 2396 m |
| NNE 30° | 7.6° / 1.4 km / 700 m | 7.4° / 1.1 km / 747 m |
| NE 45° | 7.4° / 1.9 km / 758 m | 6.0° / 23.1 km / 3084 m |
| ENE 60° | 11.6° / 0.7 km / 652 m | 4.0° / 29.9 km / 2781 m |
| ENE 75° | 8.5° / 0.4 km / 578 m | 4.5° / 17.4 km / 1986 m |
| E 90° | 10.9° / 0.4 km / 586 m | 6.7° / 12.1 km / 2032 m |
| ESE 105° | 11.2° / 10.2 km / 2552 m | 11.1° / 9.2 km / 2417 m |
| ESE 120° | 10.9° / 11.7 km / 2783 m | 10.8° / 11.0 km / 2709 m |
| SE 135° | 9.3° / 3.2 km / 1036 m | 7.8° / 15.1 km / 2690 m |
| SSE 150° | 12.4° / 3.5 km / 1290 m | 8.0° / 3.3 km / 1078 m |
| SSE 165° | 14.9° / 5.3 km / 1924 m | 11.8° / 5.1 km / 1681 m |
| S 180° | 15.1° / 5.5 km / 1994 m | 13.7° / 6.1 km / 2091 m |
| SSO 195° | 11.7° / 4.9 km / 1536 m | 11.0° / 5.6 km / 1703 m |
| SSO 210° | 10.8° / 9.8 km / 2401 m | 8.8° / 10.5 km / 2249 m |
| SO 225° | 6.5° / 10.7 km / 1750 m | 6.6° / 0.2 km / 627 m |
| OSO 240° | 2.8° / 41.8 km / 2688 m | 13.2° / 0.2 km / 645 m |
| OSO 255° | 5.9° / 20.1 km / 2606 m | 13.9° / 0.2 km / 647 m |
| O 270° | 10.0° / 11.2 km / 2513 m | 9.8° / 12.3 km / 2747 m |
| ONO 285° | 10.2° / 11.4 km / 2578 m | 9.9° / 8.3 km / 2054 m |
| ONO 300° | 12.1° / 8.5 km / 2341 m | 11.6° / 9.2 km / 2488 m |
| NO 315° | 11.3° / 1.2 km / 750 m | 11.0° / 9.8 km / 2526 m |
| NNO 330° | 13.4° / 4.3 km / 1532 m | 13.5° / 4.7 km / 1740 m |
| NNO 345° | 15.2° / 5.1 km / 1909 m | 14.7° / 5.4 km / 2031 m |

Calcul : un rayon tous les 5°, jusqu'à 45 km, profil swisstopo. Précision : environ 0,3° ; un sommet étroit peut être manqué entre deux rayons.

## 4. Sommets

« oui » = visible d'après le profil ; « limite » = à moins de 0,8° sous la crête (à vérifier en photo) ; « non » = caché. Altitudes lues au point du nom swissNAMES3D : quelques mètres d'écart possibles avec la cote officielle. Les obstacles bâtis et les arbres ne sont pas comptés.

| Nom | Alt. (m) | Distance (km) | Direction (azimut) | Planta | Gare | Tourbillon |
|---|---|---|---|---|---|---|
| Wildhorn | 3249 | 13.5 | N (1°) | non | non | limite |
| Six des Eaux Froides | 2905 | 13.1 | NNE (15°) | limite | limite | limite |
| Sex des Molettes | 2796 | 15.8 | NNE (22°) | limite | limite | limite |
| Wildstrubel | 3243 | 22.7 | NE (35°) | non | non | limite |
| Mont Bonvin | 2994 | 18.5 | NE (38°) | limite | oui | oui |
| Mont Lachaux | 2212 | 14.5 | NE (41°) | non | oui | oui |
| Bietschhorn | 3933 | 41.7 | ENE (65°) | non | oui | oui |
| Illhorn | 2716 | 20.1 | E (81°) | non | oui | limite |
| Bella Tola | 3024 | 22.7 | E (88°) | non | non | limite |
| Mont Noble | 2672 | 10.5 | ESE (106°) | oui | limite | oui |
| Mont Gautier | 2697 | 11.0 | ESE (111°) | oui | oui | oui |
| Weisshorn | 4505 | 31.2 | ESE (118°) | non | non | non |
| Pointe de Masserey | 2838 | 11.7 | ESE (119°) | oui | oui | oui |
| Becs de Bosson | 3149 | 14.3 | ESE (120°) | limite | limite | limite |
| Becca de Lovégno | 2820 | 11.7 | ESE (121°) | oui | oui | oui |
| Zinalrothorn | 4222 | 31.7 | SE (126°) | non | non | non |
| Sasseneire | 3254 | 16.6 | SE (129°) | limite | non | oui |
| Pointe du Tsaté | 3078 | 20.1 | SE (133°) | non | non | non |
| Dent Blanche | 4357 | 29.5 | SE (139°) | non | non | limite |
| Matterhorn (Cervin) | 4477 | 36.8 | SE (141°) | non | non | non |
| Dent d'Hérens | 4173 | 34.9 | SSE (147°) | non | non | non |
| Pic d'Artsinol | 2997 | 14.1 | SSE (158°) | non | non | non |
| Pigne d'Arolla | 3779 | 27.9 | SSE (165°) | non | non | non |
| Mont Blanc de Cheilon | 3870 | 27.1 | S (171°) | non | non | non |
| Mont Carré | 2468 | 8.1 | S (178°) | non | non | non |
| La Rosablanche | 3335 | 19.2 | S (181°) | non | non | non |
| Greppon Blanc | 2636 | 9.4 | S (182°) | non | non | non |
| Grand Combin | 4146 | 33.3 | S (189°) | non | non | non |
| Aiguille Verte | 3489 | 35.5 | S (189°) | non | non | non |
| Mont Fort | 3328 | 17.3 | S (191°) | non | non | non |
| Mont Gelé | 3024 | 16.4 | SSO (202°) | limite | non | limite |
| Dent de Nendaz | 2463 | 10.1 | SSO (212°) | oui | oui | oui |
| Six Blanc | 2444 | 25.6 | SSO (212°) | non | non | non |
| Pierre Avoi | 2473 | 17.8 | SO (224°) | limite | non | non |
| Grand Chavalard | 2900 | 19.9 | OSO (252°) | oui | oui | non |
| Dent Favre | 2917 | 19.9 | O (263°) | limite | oui | oui |
| Six Noir | 2607 | 18.3 | O (264°) | limite | limite | limite |
| Petit Muveran | 2810 | 18.3 | O (267°) | non | limite | non |
| Grand Muveran | 3051 | 18.0 | O (271°) | non | non | non |
| Haut de Cry | 2968 | 12.7 | O (274°) | oui | oui | oui |
| Mont à Cavouère | 2613 | 11.5 | ONO (284°) | oui | oui | oui |
| Mont Gond | 2710 | 9.4 | NO (308°) | oui | oui | oui |
| Oldenhorn | 3122 | 15.0 | NO (315°) | non | non | non |
| La Fava | 2612 | 9.8 | NO (321°) | oui | oui | limite |
| Sex Rouge | 2315 | 10.9 | NO (325°) | non | non | non |
| Arpelistock | 3036 | 12.7 | NNO (345°) | non | non | non |
| Le Sérac | 2816 | 10.6 | NNO (348°) | non | non | non |
| Prabé | 2041 | 5.7 | N (353°) | oui | oui | oui |
| Crêta Besse | 2702 | 8.2 | N (358°) | oui | oui | oui |
| Sex Noir | 2731 | 9.4 | N (359°) | limite | limite | limite |

Écartés car le point du nom n'est pas le bon : Les Diablerets (massif). Introuvables ou hors de Suisse : Mont Blanc, Dent de Morcles, Tour Sallière. Champlan : mauvais point trouvé, retiré de la table des villages.

## 5. Cols

| Nom | Alt. (m) | Distance (km) | Direction (azimut) | Planta | Gare | Tourbillon |
|---|---|---|---|---|---|---|
| Schnidejoch | 2756 | 15.3 | N (9°) | non | non | non |
| Pas de Maimbré | 2380 | 9.2 | N (11°) | oui | oui | oui |
| Col du Rawyl | 2428 | 17.8 | NNE (21°) | non | non | non |
| Gemmipass | 2269 | 26.6 | NE (47°) | non | non | non |
| Col de Cou | 2529 | 11.0 | ESE (109°) | non | non | limite |
| Pas de Lovégno | 2696 | 11.9 | ESE (122°) | limite | limite | limite |
| Col de Torrent | 2916 | 17.6 | SE (131°) | non | non | non |
| Croix de Coeur | 2173 | 15.8 | SO (218°) | non | non | non |
| Col du Lein | 1686 | 20.5 | SO (229°) | non | non | non |
| Col des Planches | 1408 | 23.7 | SO (230°) | non | non | non |
| Col de la Forclaz | 1527 | 33.9 | SO (235°) | oui | non | non |
| Pas de Cheville | 2038 | 14.3 | ONO (295°) | non | non | non |
| Col du Pillon | 1546 | 17.9 | NO (318°) | non | non | non |
| Col du Sanetsch | 2252 | 12.3 | NNO (333°) | non | non | non |

## 6. Villages des coteaux

Point testé : 8 m au-dessus du sol au centre du village. « non » veut souvent dire que le centre est sur un replat : une partie des maisons peut se voir.

| Nom | Alt. (m) | Distance (km) | Direction (azimut) | Planta | Gare | Tourbillon |
|---|---|---|---|---|---|---|
| Drône | 857 | 2.8 | N (7°) | limite | oui | limite |
| Arbaz | 1265 | 5.4 | NNE (21°) | oui | oui | oui |
| Anzère | 1472 | 7.8 | NNE (25°) | limite | limite | non |
| Saint-Romain | 1031 | 6.9 | NE (36°) | non | non | non |
| Grimisuat | 859 | 3.4 | NE (37°) | non | non | non |
| Botyre | 974 | 6.0 | NE (37°) | non | non | non |
| Icogne | 1041 | 8.9 | NE (43°) | non | non | non |
| Crans-Montana | 1503 | 12.7 | NE (48°) | non | limite | limite |
| Signèse | 725 | 4.3 | NE (51°) | non | non | oui |
| Lens | 1170 | 8.9 | NE (52°) | non | limite | limite |
| Montana | 1215 | 12.3 | NE (54°) | non | non | non |
| Chermignon | 1149 | 10.8 | NE (55°) | non | non | non |
| Flanthey | 763 | 8.3 | ENE (60°) | non | limite | limite |
| Saint-Léonard | 501 | 5.3 | ENE (66°) | non | limite | oui |
| Loye | 918 | 9.3 | E (81°) | non | non | non |
| Bramois | 506 | 3.2 | E (91°) | non | limite | non |
| Nax | 1295 | 5.9 | E (95°) | non | non | limite |
| Vernamiège | 1312 | 6.2 | ESE (114°) | oui | limite | limite |
| Mase | 1509 | 7.1 | ESE (123°) | limite | non | limite |
| Vex | 938 | 3.8 | SE (129°) | non | non | non |
| Euseigne | 965 | 8.4 | SE (144°) | non | non | non |
| Mayens-de-Sion | 1337 | 3.9 | SSE (150°) | limite | limite | limite |
| Hérémence | 1497 | 6.7 | SSE (155°) | non | non | non |
| Les Collons | 1793 | 5.9 | SSE (159°) | non | non | non |
| Les Agettes | 1152 | 3.0 | SSE (160°) | oui | oui | oui |
| Salins | 843 | 2.7 | S (188°) | oui | oui | oui |
| Veysonnaz | 1288 | 4.5 | SSO (201°) | oui | oui | oui |
| Basse-Nendaz | 996 | 6.0 | SO (218°) | oui | oui | non |
| Haute-Nendaz | 1394 | 8.0 | SO (221°) | oui | oui | non |
| Isérables | 1140 | 11.9 | SO (227°) | non | non | non |
| Vétroz | 479 | 6.4 | O (259°) | non | limite | non |
| Plan-Conthey | 508 | 4.2 | O (267°) | non | non | non |
| Aven | 933 | 6.7 | O (274°) | non | non | limite |
| Erde | 808 | 5.2 | O (278°) | non | non | non |
| Daillon | 909 | 4.8 | ONO (301°) | non | non | non |
| Ormône | 750 | 1.5 | NO (306°) | non | limite | limite |
| Granois | 861 | 2.5 | NO (318°) | non | non | non |
| Savièse (Saint-Germain) | 850 | 2.3 | NNO (339°) | non | non | limite |

## 7. Vallées

| Vallée | Direction depuis Sion | Remarque |
|---|---|---|
| Rhône aval (vers Martigny) | SO à OSO | la seule grande ouverture lointaine |
| Rhône amont (vers Sierre) | E à ENE | masquée de la Planta par les collines |
| Hérens (Borgne) | SE | entrée entre Nax et Vex |
| Nendaz (Printse) | SSO à SO | |
| Sionne (Arbaz, Grimisuat) | N à NNE | |
| Morge | NO | vers le col du Sanetsch |
| Lizerne | O | derrière Ardon |
| Liène | NE | vers le Rawyl |

## 8. Données à approuver (rien n'est téléchargé)

Source : [swisstopo, données ouvertes](https://www.swisstopo.admin.ch/fr/geodata.html), mention « © swisstopo ».

| Option | Produit | Emprise | Résolution | Taille |
|---|---|---|---|---|
| **A (conseillée)** | [swissALTIRegio](https://data.geo.admin.ch/ch.swisstopo.swissaltiregio/swissaltiregio/swissaltiregio_2056_5728.tif), **découpage seulement** | E 2550000-2640000, N 1085000-1145000 (90 × 60 km, comprend la partie étrangère) | 10 m | 216 Mo bruts ; **100 à 200 Mo (estimé)** |
| B (en plus, facultative) | swissALTI3D, 462 tuiles manquantes | E 2580-2606, N 1110-1132 | 2 m | **≈ 535 Mo** (moyenne mesurée sur 25 tuiles : 1,16 Mo) |
| C (couleurs lointaines) | SWISSIMAGE par le service WMS | emprise A à 10 m | 10 m | 15 à 30 Mo (estimé) |
| D (couleurs proches) | SWISSIMAGE par le service WMS | emprise B à 2 m | 2 m | 40 à 80 Mo (estimé) |

- **Ne pas** prendre le fichier swissALTIRegio entier : **10,1 Go**. Il est « cloud-optimisé » : on peut lire seulement la fenêtre voulue avec GDAL (présence sur le Mac à vérifier).
- Pourquoi A suffit : à 10 km, une maille de 10 m ne fait que 0,06° à l'écran.
- Adresses de l'option B : `https://data.geo.admin.ch/ch.swisstopo.swissalti3d/swissalti3d_AAAA_EEEE-NNNN/swissalti3d_AAAA_EEEE-NNNN_2_2056_5728.tif` (AAAA = année de la tuile, à lire dans le [catalogue](https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissalti3d)).

Tuiles de l'option B (kilomètres E-N) :

| Rangées N | Colonnes E |
|---|---|
| 1110 à 1112 | 2580 à 2605 |
| 1113 à 1122 | 2580 à 2588 et 2600 à 2605 |
| 1123 à 1131 | 2580 à 2605 |

Pour le modèle : un maillage proche au pas de 20 à 30 m et un lointain au pas de 50 à 100 m, avec une brume bleutée. Les villages des coteaux peuvent être de simples blocs à toits sombres.

## 9. Vues de référence (en ligne, à regarder ; licences à respecter)
- [Panorama depuis le nord-ouest avec Tourbillon et Valère (2022)](https://commons.wikimedia.org/wiki/File:Panorama_of_Sion,_Switzerland_from_the_north-west,_with_Tourbillon_Castle_and_Valère_Basilica_(2022).jpg) (CC BY-SA 4.0)
- [Sion depuis Nax (2022)](https://commons.wikimedia.org/wiki/File:Sion_depuis_Nax_-_2022.jpg) · [Savièse (2022)](https://commons.wikimedia.org/wiki/File:Savièse_-_2022.jpg) · [Grimisuat depuis Savièse](https://commons.wikimedia.org/wiki/File:Grimisuat_depuis_Savièse_-_panorama_-_2022.jpg)
- [Sion, panorama](https://commons.wikimedia.org/wiki/File:Sion_-_panorama.jpg) · [Ouest de Sion depuis Tourbillon (2018)](https://commons.wikimedia.org/wiki/File:West_Sion_panorama_from_Tourbillon_2018.jpg)
- [Vallée du Rhône depuis Tourbillon](https://commons.wikimedia.org/wiki/File:Rhone_Valley_from_Tourbillon_Castle_(1).jpg)
- [Haut de Cry depuis Sion](https://commons.wikimedia.org/wiki/File:Haut_de_Cry_Sion.jpg) · [Valère et Haut de Cry](https://commons.wikimedia.org/wiki/File:Valère_et_Haut_de_Cry.jpg)
- [PeakFinder depuis la Planta](https://www.peakfinder.com/?lat=46.2334&lng=7.3593&azi=270) : silhouette avec noms, pour contrôler ce rapport (non consulté par moi).

**Photo à prendre par l'auteur** : un tour complet (360°) depuis Tourbillon et un depuis la Planta, par temps clair.
