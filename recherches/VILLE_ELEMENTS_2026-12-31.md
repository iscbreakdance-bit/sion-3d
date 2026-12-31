# Sion : éléments de la ville dans les données publiques (31.12.2026)

Recherche en lecture seule : aucun fichier de données ni PDF téléchargé, rien modélisé, aucun compte utilisé.

**VV** = rectangle de la vieille ville élargie (lon 7,355 à 7,367 ; lat 46,229 à 46,239). Il déborde un peu (Planta comprise). Les comptages « VV » ne sont pas un périmètre officiel.

## 1. Ce qu'il faut retenir

- La Ville donne les **positions** (fontaines, arbres remarquables, escaliers, murs, sol, conteneurs, WC, horodateurs), pas les formes ni les hauteurs.
- **Aucune couche de la Ville** vue pour les bancs, les poubelles, les potelets ou les lampadaires du centre. Pour ça : OpenStreetMap (incomplet) et les photos.
- **Aucune licence publiée trouvée** pour les services de la Ville. Seule mention lue : « Commune de Sion, Cadastre-Géomatique » (plan cadastral). Usage personnel comme référence ; avant de publier ou redistribuer, demander à la Ville.
- Le plus utile tout de suite : couverture du sol, escaliers et murs, fontaines par catégorie, liste des arbres remarquables.

## 2. Services de la Ville (ArcGIS, lecture publique)

Adresse de base : `https://arcgis.sion.ch/server/rest/services/cadastre/<service>/MapServer/<n°>`
Lire une couche : ajouter `/query?where=1%3D1&outFields=*&outSR=4326&f=geojson` (c'est un téléchargement de données : à décider par l'auteur). La réponse est limitée à 2000 objets par appel.
Dans cette section, `service/n°` renvoie à cette adresse. Nombre : toute la commune, puis VV (« ? » = non compté).

### Sol, escaliers, murs (`cadastre`)

| Couche | Contenu | Commune / VV | Attributs | Usage |
|---|---|---|---|---|
| `cadastre/66` | Couverture du sol (surfaces) | 18 827 / 1879 | genre | découper le sol : revêtement dur, trottoir, jardin, route |
| `cadastre/7` | Objets linéaires | 12 245 / 2587 | genre | **lignes des escaliers** |
| `cadastre/64` | Objets surfaciques | 13 392 / 1253 | genre | **murs, escaliers, couverts, tours** |
| `cadastre/63` | Objets souterrains | 488 / 71 | genre | rien à montrer |
| `cadastre/57` | Bâtiments | 8453 / ? | genre | comparer les emprises avec swissBUILDINGS3D |
| `cadastre/1` et `cadastre/22` | N° de bâtiment, adresses | 8452 / 982 ; 6201 / 938 | numéro, adresse | caler commerces et façades |
| `cadastre/0` | Rues | 802 / 119 | nom | plaques de rue |

Détail VV :
- **Couverture du sol** : autre revêtement dur 664, jardin 611, autre surface verte 195, trottoir 133, route ou chemin 100, rocher 38, sans végétation 36, vigne 31, îlot 29, pré 16, bassin 12.
- **Linéaires** : escalier important 1474, autre corps de bâtiment 997, mur 103.
- **Surfaciques** : mur 830, escalier 214, couvert 92, silo ou tour 85, cordon boisé 12, **fontaine 8** (emprise au sol des bassins), pont 5.

La couche dit « revêtement dur », **pas le matériau** (pavés, bitume, dalles) : pour le matériau, voir les photos.

### Fontaines (`fontaines_eds`, mieux classée que `sion_fontaine`)

`sion_fontaine/0` : 113 points (nom, localisation, photo, description). `fontaines_eds` : les mêmes 113, rangées en 5 catégories.

| Couche | Catégorie | Commune / VV |
|---|---|---|
| `fontaines_eds/1` | patrimoniale | 21 / 19 |
| `fontaines_eds/0` | d'agrément | 31 / 12 |
| `fontaines_eds/2` | ludique | 5 / 1 |
| `fontaines_eds/3` | à pressoir | 22 / 5 |
| `fontaines_eds/4` | fonctionnelle | 34 / 3 |

Les **21 patrimoniales** (à modéliser en premier, chacune avec sa propre forme) : Lion (Grand-Pont), Cygne (rue de la Cathédrale 17), Cygne (rue Ambuel 2), Colonne (rue de Lausanne 9), Passerelle de Vissigen, Soleil (Condémines), Ronde (Lombardie 8), Ronde (Majorie 10), Canards (place du Théâtre), Poisson (place de la Cathédrale), Grotte et Roseaux (jardin de la Planta), Main (Tanneries 1), Pré d'Amédée, Aigles (Platta 1), Lavoir (place du Scex), Pressoirs (Tonneliers 3), Chamois (rue de la Cathédrale 8), Sainte-Catherine (Planta), Majorie, Art Expo (rue de l'Église 5). Plusieurs ont un texte de description dans la couche. Détail du Lion : `FONTAINES_2026-12-31.md`.

Les photos liées (`https://sit.ciges.ch/sion/fontaine/photo/<id>.jpg`) répondaient en erreur 500 le 31.12.

### Arbres (`arbres_remarquables/0`)

35 points (24 en VV). Attributs : numéro, nom latin, nom français, lieu, parcelle, date du relevé, fiche PDF.

| Lieu | Arbres | Position (lat, lon) |
|---|---|---|
| Planta d'en Haut | 10 marronniers (1.0 à 1.9) | de 46,23514, 7,35622 à 46,23469, 7,35598 |
| Planta d'en Haut | ifs communs et fastigiés | vers 46,2349, 7,3560 |
| Planta d'en Haut | pin noir ; séquoia géant ; cèdre bleu | 46,23481, 7,35376 ; 46,23209, 7,35615 ; 46,23229, 7,35611 |
| Pratifori | cèdre du Liban ; sapin d'Espagne | 46,23113, 7,35469 ; 46,23110, 7,35474 |
| En ville | platane | 46,23218, 7,35800 |
| Jardin en ville | if | 46,23222, 7,35980 |
| Cimetière Saint-François | cèdres de l'Atlas (17.1 à 17.5), cèdre du Liban | vers 46,2370, 7,3580 |
| Chanterie | cyprès bleu | 46,23635, 7,35438 |
| Hors centre | chênes et bouleau (Champsec), pin et séquoia (Mayens), hêtre (Potences) | |

Fiches PDF : adresse dans l'attribut `fiche` (`https://www.sion.ch/_docn/…`). Non ouvertes ; taille inconnue.

Ce n'est **pas** l'inventaire de tous les arbres. Pour les autres : `OSM_ARBRES.csv` (déjà dans ce dossier) et l'orthophoto.

`paz/1` « Plan Arbre et éclairage **Aproz** » : 123 arbres et 52 mâts, mais 0 en VV (village d'Aproz seulement).

### Mobilier et équipements

| Couche | Contenu | Commune / VV | Attributs | Usage |
|---|---|---|---|---|
| `dechets/2` à `8` | Conteneurs par type (surtout papier, incinérables, GastroVert) | env. 670 / 100 | type | placer les couvercles de conteneurs enterrés (Molok) ; forme à vérifier sur photo |
| `dechets/1` | Écopoints | 28 / 3 | nom | idem |
| `dechetterie/0` | Déchetteries | 11 / 1 | nom, adresse, horaires | peu utile |
| `parking/13` | Horodateurs | 26 / 10 | aucun | placer les horodateurs |
| `parking/18` | Bornes de recharge | 8 / 0 | aucun | hors VV |
| `parking/5`, `24` | Parkings gratuits, payants | 270 / 35 ; 78 / 17 | nom, type, places | cases et voitures garées |
| `parking_sout/1` | Parkings souterrains | 6 / 4 | nom, places, hauteur | entrées à modéliser |
| `mobilite_reduite/16` | Places handicapées | 40 / ? | type | marquage au sol |
| `wc/0`, `wc/1` | WC publics, WC accueillants | 16 / 7 ; 43 / 15 | type, nom | édicules (les « accueillants » sont dans des commerces) |
| `vignettes/1` | Places de parc à vignette | 128 / 31 | nom, places | marquage |

### Patrimoine, règlement, divers

| Couche | Contenu | Commune / VV | Usage |
|---|---|---|---|
| `paz/57` | Zone de protection des sites construits | 1 / 1 | délimiter le centre à soigner en priorité |
| `paz/59` | Zones d'affectation | 359 / 33 | contexte |
| `archeologie/0` | Secteurs archéologiques | 4 / 1 | aucun effet visuel |
| `voies_historiques/0` | Voies historiques (IVS) | 595 / 17 | ruelles anciennes ; attribut `dokument` |
| `tourisme/22` | Culture | 26 / 18 | liste des musées, théâtres, cinémas, sites |
| `tourisme/25` | Religion | 28 / 11 | liste des églises et chapelles |
| `tourisme/2` | Administration | 83 / 36 | noms officiels des bâtiments publics |
| `tourisme/3`, `20`, `21`, `23`, `24` | Hébergement, santé, transport, formation, sports | 9/1, 11/4, 29/9, 30/3, 54/4 | enseignes et équipements |
| `tourisme/6` | Balade découverte | 1 / 1 | parcours marqué au sol |
| `bus/34` | Lignes de bus | 4 / 3 | trajets des bus animés |
| `mob_loisir/3, 5, 6` | Vélo, chemins pédestres, VTT | 102, 1009, 89 / ? | panneaux jaunes, pistes |
| `encepagement/1` | Secteurs viticoles | 10 / 3 | vignes autour de Valère et Tourbillon |
| `recherche/0…5` | Index de recherche | doublons du cadastre | rien de plus |

Sans intérêt pour le modèle : `Bisse_de_Vex` (hors VV), `ere`, `foret`, `protection_eaux`, `liaison_plaine_montagne`, `sion_depot`, `zone_cad`, `Ramassage_*`, `sion_om`, `sion_pcm`, `sion_biodechets` (jours de ramassage), `configuration` (vide). `r21_projets` renvoie une erreur.

La couche `arbres_remarquables` et les autres ne contiennent **aucun classement des bâtiments** : voir section 3.

## 3. Sources fédérales et cantonales

| Source | Adresse | Conditions | Contenu |
|---|---|---|---|
| Inventaire des biens culturels (PBC) | `api3.geo.admin.ch`, couche `ch.babs.kulturgueter` | données ouvertes de la Confédération, citer la source (à confirmer sur la fiche de la couche) | 17 objets autour du centre |
| ISOS 5131 (sites construits) | https://api.isos.bak.admin.ch/ob/5131/doc/ISOS_5131.pdf | document officiel ; PDF à décider par l'auteur (taille non relevée) | descriptions et valeur par périmètre |
| swisstopo (bâtiments 3D, orthophoto, relief) | voir `SOURCES_OFFICIELLES.md` | libre avec mention « © swisstopo » | géométrie |
| RegBL | `ch.bfs.gebaeude_wohnungs_register` | registre public | étages ; déjà extrait dans le projet |
| Géoportail Valais | https://www.vs.ch/web/egeo | variable par jeu de données : lire le champ licence ; certains jeux demandent une autorisation pour l'usage commercial | cadastre, patrimoine |
| Jeux cantonaux | https://opendata.swiss (éditeur Valais) | idem | pas de mobilier urbain repéré |

**Biens culturels au centre** : Vidomnat, cathédrale Notre-Dame du Glarier, église et château de Valère, église Saint-Théodule, Hôtel de Ville, Majorie, maison Supersaxo, ruines de Tourbillon, couvent des Capucins, musées d'art, d'histoire et de la nature, archives (État, Évêché, archéologie), Médiathèque. Le niveau (national ou régional) n'a pas été lu : voir les catégories Commons « Cultural properties of national / regional significance in Sion ».

Le service de la Ville pour le géoportail ne publie pas de conditions lues. Les contrats cantonaux du pool SIT-Valais interdisent la transmission à des tiers ; ils visent communes, écoles et mandataires ([contrat communes](https://www.vs.ch/documents/17311/17591/Contrat+pour+les+communes)).

## 4. OpenStreetMap (relevé du 30.12.2026, licence ODbL)

Attribution à afficher : « © les contributeurs d'OpenStreetMap ». Comptages par Overpass ; « centre » = lat 46,222 à 46,245, lon 7,340 à 7,375.

| Élément | VV | Centre | Fiabilité |
|---|---|---|---|
| Arbres (`natural=tree`) | 543 | 1620 | bonne base de placement |
| Bancs | 47 | 106 | partiel |
| Passages piétons | 85 | 300 | bon |
| Arrêts de bus | 28 | 112 | bon |
| Parcs à vélos | 30 | 61 | partiel |
| Fontaines / eau potable | 19 / 9 | 26 / 16 | moins complet que la Ville |
| Potelets | 11 | 26 | **très incomplet** |
| Boîtes aux lettres | 10 | 19 | partiel |
| Poubelles | 8 | 32 | très incomplet |
| Mâts de drapeau | 5 | 8 | partiel |
| Lampadaires | 5 | 18 | **quasi vide** : ne pas s'y fier |
| Œuvres d'art / mémoriaux | 6 / 3 | 10 / 3 | partiel |

**Œuvres et monuments repérés** (lat, lon) :
- Monument au mulet (M. Sandoz) : 46,235694, 7,358198
- La Catherine (statue, Planta) : 46,233267, 7,357774
- Statue du Soldat inconnu : 46,234133, 7,358463
- Mémorial Bourbaki (plaque) : 46,237368, 7,357152
- Sculpture de Michel Favre (cour de la Maison de la Diète) : 46,233883, 7,36146
- L'Arbre musicien : 46,232662, 7,364359
- « Fleur de métal » (Jacques Barman) : 46,233414, 7,369052
- Une statue sans nom : 46,234488, 7,361859 ; un buste sans nom : 46,235155, 7,364661

Aucun inventaire officiel des œuvres publiques de la Ville n'a été trouvé. « VerSion d'Art » est une exposition **temporaire** (été) : ne pas la mettre comme décor permanent.

## 5. Photos de référence : vues et réseaux

### Google Street View (regarder seulement ; les images ne sont pas réutilisables)

**Rue du Grand-Pont, devant le n° 24, septembre 2013** ([ouvrir](https://www.google.com/maps/@46.2343794,7.3604403,3a,75y,290h,90t/data=!3m4!1e1!3m2!1sCGgaxDk9GnebdeB4cq9NGQ!2e0)) :
- **Fontaine du Lion** vue en entier : bassin octogonal, consoles d'angle à enroulements, deux écussons côte à côte sur une face, motif végétal sur une autre, fleurs autour de la colonne, mascaron avec goulot, chapiteau corinthien, lion avec hampe à fanion.
- **Sol** : petits pavés posés en arcs, avec de grandes dalles claires géométriques au milieu de la rue.
- **Lampadaire** : mât sombre et mince avec une tête plate ronde.
- **Potelets** fins et sombres ; **boîte aux lettres jaune** ; banc ; conteneur roulant gris.
- **Bannière du Valais** tendue en travers de la rue.

Image de 2013 : le mobilier peut avoir changé.

**Rue de Lausanne, côté Planta, décembre 2021** (photo d'un particulier, « Itinéraire photo ») : grands platanes d'alignement, **lampes à globes blancs**, bornes de stationnement avec panneaux bleus.

Méthode qui marche : ouvrir la carte, bouton « Parcourir les images Street View », cliquer une **ligne** bleue. Une adresse directe par coordonnées tombe souvent sur une photo d'intérieur.

### Images sous licence libre

| Source | Licence | Ce qu'il y a |
|---|---|---|
| Wikimedia Commons, « Streets in Sion » | propre à chaque fichier | 25 fichiers et des sous-catégories par rue, dont « Street furniture in Sion » et « Urban squares in Sion » |
| Commons, « Fountains in Sion » | idem | 12 fichiers + catégorie « Fontaine du Lion (Sion) » |
| Commons, « Buildings in Sion » | idem | 93 fichiers et sous-catégories par bâtiment |
| Commons, « Sculptures in Sion » | idem | 6 fichiers |
| Panoramax (https://panoramax.xyz) | CC BY-SA 4.0 | **seulement 4 vues en VV** (2024 à 2026) |

### Réseaux sociaux

Voir `RESEAUX_2026-12-28.md` (Archives de la Ville, @archives_sion) : sols, places, bâtiments, surtout des images **anciennes**. Aucune nouvelle consultation des réseaux dans cette passe ; les recherches web n'ont pas trouvé de compte consacré au mobilier ou aux œuvres de Sion.

## 6. Ce qui manque et comment l'obtenir

| Manque | Solution |
|---|---|
| Forme exacte des lampadaires, bancs, poubelles, potelets | l'auteur photographie un exemplaire de chaque, de face, avec un mètre visible |
| Position des lampadaires du centre | photos de rue, ou demander à la Ville / au distributeur (OIKEN) |
| Matériau des sols | photos vues du dessus + orthophoto |
| Formes des fontaines patrimoniales autres que le Lion | 4 photos par fontaine |
| Licence des données de la Ville | courriel au service Cadastre-Géomatique (à envoyer par l'auteur si besoin) |

## 7. Ordre conseillé pour le modèle

1. Sol, escaliers et murs (`cadastre/66`, `7`, `64`).
2. Les 19 fontaines patrimoniales de la VV.
3. Arbres : remarquables d'abord, puis OSM.
4. Mobilier répété : lampadaire du Grand-Pont, potelet, banc, conteneur, horodateur, sur photos.
5. Œuvres et monuments, un par un, avec leurs propres photos.
