# Tourbillon : colline et château (recherche du 31.12.2026)

Recherche seulement. Rien modélisé, `.blend` non ouvert, aucune image téléchargée.
Photos décrites = celles déjà dans le projet (`01_REFERENCES/`, `03_GEODATA/`). « vu » = observé sur photo ; « estimé » = non mesuré.

## 1. Ce qui diffère entre la version 3D et les photos

Version comparée : `07_SUIVI/rendus_2026-12-22b/SION_tourbillon.jpg` (volume officiel + collection `15_TOURBILLON`).
Le `.blend` a été modifié le 28.12 : vérifier que ces points tiennent encore.
Les images `05_BLENDER/moderne/*TOURBILLON*APERCU.jpg` montrent l'ancien modèle en blocs (`07_TOURBILLON_DETAILS`, masqué) : ne pas s'y fier.

| # | Élément | Sur les photos (vu) | Dans la 3D | Priorité |
|---|---|---|---|---|
| 1 | Tour ronde (sud-est) | haute, bien au-dessus du mur (environ le double, estimé), sommet plat sans créneaux, petite fenêtre carrée | tourelle qui dépasse à peine le mur | 1 |
| 2 | Pignon du palais | **à gradins** (redents), percé d'ouvertures | pente lisse | 1 |
| 3 | Chapelle | petit toit sombre pointu visible derrière le mur sud ; toit en dalles sous la tour sud-est | aucun toit (`monuments.py` a tout remplacé par de la pierre) | 1 |
| 4 | Porte ouest | porte en arc brisé, mâchicoulis sur 5 à 6 corbeaux, mur à gradins qui monte le long du rocher | pas de passage ni de mâchicoulis visibles | 1 |
| 5 | Fenêtres | nombreuses baies rectangulaires et en arc, on voit le ciel à travers (ruine) | quelques arcs sombres peints à plat | 2 |
| 6 | Couleur | pierre gris-beige clair, moellons visibles | brun foncé uniforme | 2 |
| 7 | Végétation | versants sud et est boisés, arbres au pied des murs, buissons dans la cour ; herbe sèche à l'ouest | rocher presque nu | 2 |
| 8 | Roche | falaises sombres, feuilletées, très raides | relief lisse, gris clair | 2 |
| 9 | Chemin | pavé, avec marches et main courante métallique ; projecteurs au sol | ruban brun plat | 2 |
| 10 | Drapeaux | 4 à 5 mâts blancs hauts dans la cour ; motifs illisibles (rouge/blanc) | carrés rouges sans mât visible, croix suisse **supposée** | 3 |
| 11 | Créneaux | larges, réguliers, sur les murs et les tours carrées | petits cubes posés par algorithme | 3 |

Dans la 3D, fenêtres et créneaux sont placés automatiquement par `06_SCRIPTS/detailler_valere.py` : ils sont inventés, pas relevés.

## 2. Plan de la ruine

Orientation selon les sources (résumées automatiquement, à revérifier avant de construire) :
- Enceinte irrégulière qui suit le bord du rocher, crénelée, bâtiments adossés ([swisscastles DE](http://www.swisscastles.ch/valais/tourbillon/default_d.htm), [Wikipédia FR](https://fr.wikipedia.org/wiki/Ch%C3%A2teau_de_Tourbillon)).
- **Donjon-palais** rectangulaire près du centre, sur un petit monticule : un mur transversal, une cage d'escalier ; évêque à l'est, salle de réception à l'ouest ([swisscastles FR](https://www.swisscastles.ch/valais/tourbillon/default.htm)).
- **Chapelle** Saint-Georges, sacristie et une tour au sud-est. Peintures vers 1320-1340, consacrée en 1447 ([fondation](https://www.tourbillon.ch/fran%C3%A7ais-1/histoire/)).
- Tour carrée ouverte côté cour sur le front sud, près de l'entrée ; grande tour au nord-est ; citerne au nord ; logement de garnison à l'ouest.
- **Portes** : porte fortifiée à l'ouest avec tour de guet semi-circulaire au nord ; porte à l'est vers le reste du plateau, murs à archères.
- Avant-ouvrages : mur traverse à mâchicoulis à mi-pente ; tour des Chiens avec fossé vers la Majorie.
- Contradiction : un ouvrage pentagonal est placé « à l'est » (version FR de swisscastles) ou « à l'ouest » (version DE).
- Plan schématique libre : [Plan_Tourbillon.svg](https://commons.wikimedia.org/wiki/File:Plan_Tourbillon.svg), Espandero, CC BY-SA 4.0 (sans échelle ni nord).
- Plan de la fondation, 8 repères : [plan et modèles 3D](https://www.tourbillon.ch/deutsch/plan-und-3d-modelle/).

Histoire utile : construit vers 1294-1308 (sources divergentes), abîmé en 1417, incendié en 1788 ([DHS](https://hls-dhs-dss.ch/fr/articles/012766/2012-10-29/)). Créneaux actuels en partie refaits au 20e s. Restaurations : 1887, années 1930 (angle du donjon), 1965-69, 1993-99, depuis 2009 ([liste](https://www.tourbillon.ch/fran%C3%A7ais-1/histoire/historique-des-restaurations/)).

## 3. Dimensions publiées

| Donnée | Valeur | Source |
|---|---|---|
| Plateau | environ 200 m est-ouest × 50 m nord-sud | [DHS](https://hls-dhs-dss.ch/fr/articles/012766/2012-10-29/) |
| Sommet | altitude 652 m | [OSM](https://www.openstreetmap.org/node/13848863734) |
| Hauteur sur la plaine | 180 m (DHS) ou 155 m (Wikipédia FR) : divergent | |
| Hauteurs et épaisseurs des murs, tours, donjon, chapelle | **introuvable** | |

Pour mesurer sans publication : swissBUILDINGS3D déjà dans la scène, ou le nuage [swissSURFACE3D](https://www.swisstopo.admin.ch/en/geodata/height/surface3d.html) (précision annoncée ±20 cm en plan, ±10 cm en hauteur ; mention de la source). Ces valeurs seraient **mesurées par nous**, pas publiées.
L'emprise OSM [way 237143474](https://www.openstreetmap.org/way/237143474) ne fait qu'environ 29 × 14 m dans notre copie : elle ne couvre pas toute l'enceinte.

## 4. Sentiers, roche, végétation

- Départ place Maurice-Zermatten, sentier rocailleux, environ 15 min ([fondation](https://www.tourbillon.ch/english/contact/)) ; il monte depuis le creux entre Valère et Tourbillon. Ouvert de mi-mars à mi-novembre.
- OSM (ODbL) : [sentier](https://www.openstreetmap.org/way/33137978), [mur](https://www.openstreetmap.org/way/232620902), portails [1](https://www.openstreetmap.org/node/3458073672) et [2](https://www.openstreetmap.org/node/6874235074). Un [escalier de 182 marches](https://www.openstreetmap.org/way/707578056) au sud-ouest : lien avec le château non vérifié.
- Roche : schistes calcaires et phyllites (Wikipédia).
- Végétation : steppe sèche, herbes à plumets (stipes), éphédra ([Rhône FM](https://www.rhonefm.ch/valais/sion-renforce-la-protection-des-collines-de-valere-et-tourbillon-1846557), lu en extrait seulement).

## 5. Relevés et modèles 3D existants

| Modèle | Accès | Réutilisation |
|---|---|---|
| [État actuel](https://www.scan2map.com/en/modeles/chateau-de-tourbillon-etat-actuel.html) (laser + photos, 2023) | visible en ligne, mesure indicative | **non** : tous droits réservés (Grammetry SA) |
| [Avant l'incendie](https://www.scan2map.com/en/modeles/chateau-de-tourbillon-etat-ancien.html) | idem | non |
| [Chapelle](https://www.scan2map.com/en/modeles/chapelle-de-tourbillon.html) (2024) | idem | non |
| [Time Machine VS](https://www.timemachinevs.ch/tourbillon3d) | liens Sketchfab désactivés | — |

Le premier est la meilleure aide visuelle pour l'auteur (voir la forme sous tous les angles). Ne pas en copier la géométrie ni les textures. Une autorisation pourrait être demandée à la fondation (décision de l'auteur).

## 6. Photos par côté (licence libre)

Déjà dans `01_REFERENCES/photos_libres_2026-12-28/tourbillon_sol/` (auteurs et URL dans `MANIFEST.csv`) :

| Ce qu'on voit | Fichier | Auteur, licence |
|---|---|---|
| Ensemble, depuis l'est / nord-est, en hauteur | `03_GEODATA/Details_modernes/References_chateaux/Tourbillon_Kateryna_Baiduzha_1600.jpg` | K. Baiduzha, CC BY-SA 4.0 |
| Longue façade, face entière (côté à confirmer) | `Sion_Burg_Tourbillon_4, 6, 7` | Zairon, CC BY-SA 4.0 |
| Façade entière avec mâts | `Sion_château_de_Tourbillon_4` | Odrade123, CC BY-SA 3.0 |
| Porte ouest | `Château_de_Tourbillon_2021c` ; `Tourbillon_Castle_..._004` | Whgler, CC BY-SA 4.0 ; Rilaak, CC BY-SA 2.0 |
| Rempart ouest | `Fortification_ouest_...` | Christian David, CC BY-SA 4.0 |
| Tour ronde de près | `Tour_de_garde_sud-est_...` | Christian David, CC BY-SA 4.0 |
| Chemin, pavage, main courante | `Château_de_Tourbillon_-_path` ; `..._2021a` | Tiia Monto, CC BY-SA 3.0 ; Whgler |
| Colline entière | `Sion_Burg_Tourbillon_2` ; panorama nord-ouest dans `reperage_libre_2026-12-28/majorie_chateaux/` | Zairon ; voir `CREDITS` |
| Vues aériennes 1949 | `aerien_historique/ETH-BIB-...` | W. Friedli, CC BY-SA 4.0 |

À consulter en ligne (non vues ; préfixe `https://commons.wikimedia.org/wiki/File:`) :
- `Donjon_-_château_de_Tourbillon.jpg`, `Citerne_-_château_de_Tourbillon.jpg`, `Fortification_est_-_château_de_Tourbillon.jpg`, `Porte_fortification_ouest_Château_de_Tourbillon.jpg` (Christian David, CC BY-SA 4.0)
- `Chapelle_et_sacristie_-_château_de_Tourbillon.jpg`, `Intérieur_chapelle_-_château_de_Tourbillon.jpg`, `Voûte_-_chapelle_de_Tourbillon.jpg` (Christian David, CC BY-SA 4.0)
- `Tour_de_garde_sud_-_château_de_Tourbillon.jpg`, `Château_de_Tourbillon_depuis_Montorge.jpg` (Espandero, CC BY-SA 4.0)
- `Tourbillon_Castle_3.jpg`, `Tourbillon_Castle_8.jpg`, `Tourbillon_Castle_panorama.jpg` (Tiia Monto, CC BY-SA 4.0 ; intérieur)
- Catégories : [château](https://commons.wikimedia.org/wiki/Category:Ch%C3%A2teau_de_Tourbillon), [chapelle](https://commons.wikimedia.org/wiki/Category:Chapelle_de_Tourbillon)

Aucune vue franche du **côté nord** de près n'a été confirmée.

## 7. Photos que l'auteur devra prendre (château ouvert de mi-mars à mi-novembre)

1. Tour complet à l'extérieur, un cliché tous les 10 pas, mur entier avec son pied (surtout le **nord**).
2. Tour ronde : en entier avec une personne ou une mire de longueur connue à côté.
3. Pignons à gradins : de face, depuis la cour.
4. Chapelle : toit, façade, porte, abside, puis intérieur (si permis).
5. Porte ouest : devant, dessous (mâchicoulis), derrière ; un mètre posé dans l'ouverture pour l'épaisseur.
6. Embrasures de porte et de fenêtre avec mètre : seule façon d'avoir de vraies épaisseurs.
7. Cour : sol, citerne, escaliers, mâts et drapeaux de près, panneaux.
8. Pierre et rocher de près, à l'ombre, sans angle (textures).
9. Depuis Valère : la face sud-ouest entière, au zoom.
10. Sentier : une photo à chaque virage, avec main courante et marches.

## 8. Valère et Majorie : seulement ce qui manque

- **Majorie** : histoire et numéros déjà dans `VILLE_RUES_PLACES_2026-12-31.md` (§ 8). Manquent les façades par côté (une seule photo de la Majorie dans le repérage, 2013) et toute cote.
- **Valère** : environ 25 photos déjà dans `photos_libres_2026-12-28/valere_sol/`. Pas de recherche en ligne nouvelle cette fois. À faire si demandé : plan de l'église et de l'enceinte, dimensions publiées, modèles officiels, comparaison avec la 3D.
