# DETAILS_SION — ce qu'on peut obtenir pour détailler la ville
Date : 2026-12-18. Lecture seule, sans connexion ni contournement. Fichiers produits : `DETAILS_SION.csv` (monuments, 37 lignes), `REGBL_VIEILLE_VILLE.csv` (795 bâtiments), `REGBL_RUES_STATS.csv` (71 rues).
Certitude : H haute / M moyenne / B basse.

## 0. Le gros résultat : le RegBL (registre fédéral des bâtiments) est consultable en ligne
Via l'API publique swisstopo (couche `ch.bfs.gebaeude_wohnungs_register`), chaque bâtiment donne : **position E/N LV95 (H)**, **nombre d'étages `gastw`**, **surface au sol en m² `garea`** (empreinte), **année `gbauj`** (rarement remplie) et **période de construction `gbaup`**, adresse, nb de logements.
- J'ai relevé **795 bâtiments** sur la vieille ville + centre (E 2593500-2594600, N 1119950-1120800), c.-à-d. des **objets 3D placés** : position + empreinte + étages (hauteur ≈ étages × 3 m, M).
- Étages : 5 (158), 4 (154), 3 (154), 6 (87), 2 (91), 7 (44), 1 (48), 8-9 (8), vide (51). Périodes : `8011` avant 1919 (220), `8012` 1919-45 (110), `8013` 1946-60 (104) → **434 bâtiments existent probablement déjà en 1950** (M ; 8013 couvre 1946-60 donc incertain pour une partie).
- Limites : pas de forme (juste surface), pas de toiture ni couleur ; `gbauj` rempli pour 150 seulement. Une consultation = du texte public (pas de fichier téléchargé), mais le CSV est une extraction que j'ai créée ; à utiliser comme repère, pas comme vérité.
- Exemple Grand-Pont (34 bâtiments, 3,9 étages en moyenne, max 6, surface moy. 207 m², 28 d'avant 1961). Les n°6 (ancien Lion d'Or) : 5 étages, 495 m².
- Statistiques par rue : `REGBL_RUES_STATS.csv` (les plus fournies : rue de Lausanne 40, rue du Scex 39, Grand-Pont 34, rue de Loèche 28, rue des Châteaux 27).

## 1. Monuments (CSV)
Source : Wikidata (rayon 2 km autour de la cathédrale, 171 entités) + OSM. **Positions H** (coordonnées Wikidata/OSM, ~±10 m). **Années/style/matériaux : seulement ceux que j'ai vus dans les sources (Commons, enquête précédente) ; le reste « inconnu »** — Wikidata ne donne pas de hauteur pour ces objets. Dates comme « XIIIe s. » issues de ma connaissance générale = M, à confirmer.
Repères clés (H) : cathédrale 46.23404/7.35934 ; Hôtel de Ville + horloge 46.2338/7.3607 (1657-1665) ; fontaine du Lion 46.23434/7.36034 ; Grenette 46.23446/7.36058 ; Majorie 46.23436/7.3613 ; Vidomnat 46.23419/7.36106 ; Tour des Sorciers 46.2349/7.35761 ; Tour du chien 46.23501/7.36243 ; Valère 46.23389/7.36444 ; Tourbillon 46.23646/7.36695 ; gare 46.22755/7.35920.
Autres éléments utiles sur Wikidata : maison Supersaxo, maison Ambuel, maison de la Diète, maison de la Cible, théâtre de Valère, Jésuites, palais épiscopal, Gouvernement, Casino, ancienne pharmacie Uffembort, Maison du Diable (près gare), moulin de Sion et pont de Chandoline (Sionne).

## 2. Fontaines, statues, tours, portes
- Fontaine du Lion (H, devant la Grenette, rue du Grand-Pont) ; statues « La Catherine » (46.23327/7.35777) et « Soldat inconnu » (46.23413/7.35846) (OSM, H) ; borne routière granit km 72 (H 110 cm) 46.23393/7.36058 ; mémorial Bourbaki 1871 (46.23737/7.35715, plaque pierre).
- Enceinte : Tour des Sorciers, Tour du chien, rempart rue des Tonneliers, fragment tour/rempart, vestiges enceinte orientale (46.23501/7.36915), Tour du Guet (existe sur Commons, position non relevée). Portes (Loèche, Savièse, Conthey, Porte-Neuve) : voir WEB-1 Time Machine ; positions non relevées.
- **Non obtenu** : l'API Overpass (OSM) renvoyait 502 toute la session → fontaines OSM, rues avec `surface`/`width`, passages couverts, cours/galeries : à refaire plus tard. Les passages couverts et cours restent donc **non documentés (hors portée sans photos de l'auteur)**.

## 3. Rues de la vieille ville
Obtenu : noms, nombre de bâtiments, étages moyens/max, surface moy., nb de bâtiments anciens (`REGBL_RUES_STATS.csv`) ; position centrale. Rue du Grand-Pont = axe principal avec Grenette, fontaine du Lion, Hôtel de Ville, Lion d'Or (H). **Largeur, pavage, arcades, commerces typiques, couleurs par rue : non trouvés dans les sources lisibles** (M/B si estimé à l'œil depuis les photos Commons ci-dessous). Les couleurs de façade sont à relever sur photos.

## 4. Photos libres Wikimedia Commons (liens seulement, rien téléchargé)
Format : fichier — auteur — licence — ce qu'on voit. Lien : `https://commons.wikimedia.org/wiki/File:<nom>`.
- Fontaine du Lion : `Sion - Fontaine du Lion 20160629-01.jpg` (Pymouss, CC BY-SA 4.0, rue du Grand-Pont) ; `Löwenbrunnen auf der Rue du Grand-Pont in Sion VS (2013).jpg` (JoachimKohler-HB, CC BY-SA 4.0, fontaine + Grenette) ; `Fontaine du Lion (Löwenbrunnen) 2013-09-14 13-40-59.jpg` (vaquins, CC BY-SA 3.0).
- Grenette : `Maison de la Grenette, Sion.jpg`, `La Grenette, Sion, Rue du Grd-Pont.jpg` (Steve Vaquin, CC BY-SA 3.0) ; `La Grenette (15212914023).jpg` (Björn S., CC BY-SA 2.0).
- Hôtel de Ville : `Hauptportal am Rathaus von Sion.jpg` (CC0) ; `Sion town hall astronomical clock.jpg` (Whgler, CC BY-SA 4.0) ; `Hôtel de Ville de Sion.jpg` (Emil Wick, 1864, domaine public).
- Tour des Sorciers : `Tour des Sorciers 2019.jpg` (Tiia Monto, CC BY-SA 4.0) ; vue 1902 `CH-NB - Sion, Tour des Sorciers, vue d'ensemble - Collection Max van Berchem - EAD-7675.tif` (domaine public).
- Tour du chien/Vidomnat : `Sion, le Vidomnat.jpg` (Odrade123, CC BY-SA 3.0) ; `Tour-des-chiens-1a.jpg` (Albins, CC BY-SA 3.0).
- Majorie/Vidomnat : `Le Vidomnat et la Majorie, les deux châteaux abritant le Musée d'art du Valais.jpg` (Michel Martinez, CC BY-SA 4.0) ; `Château de la Majorie in Sitten-Sion VS (2013).jpg` (JoachimKohler-HB, CC BY-SA 4.0).
- Remparts : `Festungsmauer 2013-09-14 13-45-01.jpg` (vaquins) ; `Tour du Guet de Sion.jpg` (Chelin, CC BY-SA 4.0) ; `Sion Porte Neuve, 1864.jpg` (Emil Wick, domaine public).
- Façades/rues : Lion d'Or `Ehemalige Herberge Le Lion d’Or 2013-09-17 17-49-19.jpg` ; Casino `Casino, rue du Grd-Pont, Sion.jpg` ; Maison de la Cible `Maison de la Cible 2013-09-19 11-46-36.jpg` ; Palais épiscopal `Bischofspalast 2013-09-17 18-22-48.jpg` ; pharmacie Uffembort `Ehemalige Apotheke Uffembort (Fresken) 2013-09-17 18-39-29.jpg` ; Théâtre `Theater 2013-09-19 11-42-34.jpg` ; Jésuites `Kollegiumskirche (Sainte-Trinité) 2013-09-19 11-41-20.jpg` ; Maison du Diable `Maison du Diable Sion.jpg` (tous vaquins/Vaquins, CC BY-SA 3.0).
- Arsenaux : `Les Arsenaux - Médiathèque Valais - Sion.jpg` (Pimentvert, CC BY-SA 4.0). Gare : `Gare de Sion.jpg` (CC BY-SA 3.0). Aéroport : `Control tower.jpg` (CC BY-SA 4.0).
- Catégories Commons à parcourir : Sion, Fortifications of Sion, Tour des Sorciers, La Grenette Sion, Sion town hall, Fontaine du Lion (Sion), Palais épiscopal de Sion, Les Arsenaux (Sion).
- Dans ces résultats, les photos « vaquins » 2013 sont des biens culturels d'importance régionale, toutes sous CC BY-SA 3.0 : bien pour façades/rues. À toute réutilisation : attribuer l'auteur, même licence.

## 5. Hauteurs / étages
- **RegBL** : étages + empreinte + position (voir §0) — **le plus exploitable**, consultable gratuitement (API swisstopo, sans login). Pour tout le canton : tableau OpenData (non téléchargé).
- **swissBUILDINGS3D 3.0 Beta** : modèles 3D avec hauteurs de toit ; couverture de Sion **non confirmée** ; téléchargement nécessaire → demander l'accord de l'auteur.
- **OpenData Valais / mensuration officielle (MO)** : empreintes précises des bâtiments (GeoPackage) ; téléchargement → accord de l'auteur.
- OSM : `building:levels`/`height` pour Sion non obtenu (Overpass indisponible).
- Hauteur 3D simple : étages × ~3,0 m (M) + toit ; vérifier sur photos pour la vieille ville où les rez peuvent être plus hauts.

## 6. Pour 1950 (liens, pas de téléchargement)
- **Images aériennes 1946** swisstopo (consultées, voir `PHOTOS_1946_SION.md`).
- **Max van Berchem (1902-06, domaine public)** sur Commons : Tour des Sorciers, fontaine du Lion, portes Hôtel de Ville, Supersaxo (fichiers EAD-76xx) → détails architecturaux.
- **Emil Wick 1864** : Hôtel de Ville, Porte-Neuve (domaine public).
- **ETH e-pics (Swissair/Comet Photo, années 1930-50)**, **Médiathèque Valais**, **Archives de Sion** : voir `SOURCES_OFFICIELLES.md` et `DOSSIER_VIDEOS_SION.md` (films « Sion vers 1940 », « Hiver en famille 1934 »).
- Photo ETH-BIB de la gare, 1964 (Werner Friedli, CC BY-SA 4.0) : `ETH-BIB-Sion-LBS H1-024943.tif`, proche de 1950 pour le quartier de la gare.
- RegBL `gbaup` 8011-8013 → filtre « existait en 1950 » (M).

## 7. Hors de portée sans les photos de l'auteur
Largeurs réelles des ruelles, pavage, couleurs exactes des façades et volets, toitures (tuile/ardoise/tôle), passages couverts et cours intérieures, enseignes, mobilier urbain, numéros précis des maisons historiques (Ambuel n°29, Grenette n°22 non reconfirmés), tout état 1950 des rez-de-chaussée et des commerces. Les OSM Overpass (fontaines, rues, hauteurs) sont à refaire quand le serveur répond.

---

## 8. Complément OSM (2026-12-18, lecture seule, miroir Overpass maps.mail.ru)

Le miroir principal restait en erreur ; un miroir public a répondu. Données OpenStreetMap, licence ODbL. Brut : `OSM_FONTAINES_RUES_PASSAGES.json`. Certitude position : H. Largeur des rues : non renseignée dans OSM (aucune valeur `width`).

**Fontaines (12 points)** : Fontaine du Lion (46.23439, 7.36037, Wikidata Q29928164), Fontaine du Scex (46.23222, 7.36284), Fontaine du Pêcheur (46.23222, 7.35741), 9 autres sans nom (dont une datée 1920 en 46.23094, 7.35599). Hauteur et matériau : non renseignés.

**Passages couverts (15 tronçons `building_passage`)** : Passage Raphy-Dallèves (46.23203, 7.35802), passage de la rue des Châteaux (46.23405, 7.36147), de la rue de l'Église (46.23382, 7.36037), de la rue du Vieux-Collège (46.23366, 7.36133), plus 11 sans nom. Longueur/hauteur libre : non données.

**Revêtement des rues piétonnes ou résidentielles (tag `surface`)** :
- Pavés (`sett`) : Rue du Grand-Pont, Rue du Rhône, Rue de Lausanne (partie vieille ville), Rue des Châteaux, Rue de la Porte-Neuve, Rue de la Cathédrale, Place de la Cathédrale, Place Ambuel, Rue Supersaxo, Rue de l'Église, Rue du Midi, Rue des Tanneries, Place des Tanneries, Rue de la Lombardie, Rue des Galeries, Ruelle des Princes, Ruelle du Chapitre, Rue de Conthey, Rue de Savièse, Rue du Tunnel, Espace des Remparts.
- Dalles (`paving_stones`) : Ruelle du Guet.
- Asphalte : Rue du Scex, Avenue du Midi, Rue de la Dixence, Rue Mathieu-Schiner, Place du Scex, etc.
(Le tag décrit l'état actuel ; en 1950, le Grand-Pont et les rues anciennes étaient vraisemblablement déjà pavés ou empierrés, certitude M, à confirmer par photos.)

**Reste non obtenu** : largeur réelle des rues (à mesurer sur la mensuration officielle ou les photos), couleurs de façades, étages OSM (`building:levels`).

**Étages OSM (`building:levels`)** : 206 bâtiments renseignés dans la zone (0 avec `height`). Répartition : 1 étage 14, 2: 10, 3: 27, 4: 53, 5: 52, 6: 41, 7: 5, 8: 3. Brut : `OSM_ETAGES.json`. À recouper avec le registre fédéral (RegBL, 795 bâtiments) : le RegBL reste la source principale, OSM sert de contrôle.

---

## 9. Observation des vidéos prioritaires (2026-12-18, lecture seule, images fixes via le navigateur intégré)

Méthode : lecture en ligne, saut à des instants précis, une image par instant. Rien téléchargé, aucune connexion. Les pubs YouTube ont ralenti l'opération ; seules 4 des 6 vidéos ont été regardées. Certitude : H = vu nettement, M = vu mais flou ou ambigu, B = déduit.

### 9.1 « Sion vers 1940 » (Médiathèque Valais) — https://www.youtube.com/watch?v=-n3WG5WCcRs — durée 1:49, film noir et blanc
- 0:08 : rue pavée avec bétail mené en main, passants en costume (H). 0:22 : vaches qui se battent sur sol de terre battue ou gravier, sans pavé visible (H). 0:40 : grand tonneau couché contre un mur de planches (H). 1:00 : âne bâté et charrette à bras devant une façade à vitrine, quelques bicyclettes (H). 1:25 : **ruelle étroite en pente avec passage voûté** : façades crépies claires, volets en bois battants sur la gauche, enseigne en lettres sur la droite, sol pavé ou empierré (H pour la forme, M pour la rue exacte, non identifiée).
- Apport pour 1950 : circulation encore animale, très peu de voitures, ruelles étroites. Couleurs : impossibles (noir et blanc).

### 9.2 « Le Grand-Pont autrefois » (Canal9, ancien archiviste Patrice Tschopp) — https://www.youtube.com/watch?v=guFqgp5DF2E — 3:11, couleur, état actuel
- 0:20 : **fontaine du Grand-Pont** : bassin rectangulaire en pierre claire à rebord épais, panneau en losange sculpté sur la face, colonne centrale, fleurs plantées autour (H). À droite, **arcades à arcs en plein cintre sur colonnes de pierre**, façade au-dessus crépie, commerces vitrés en rez (H).
- 1:00 à 2:30 (fond de l'interview) : place pavée de grandes dalles irrégulières gris-rose avec bandes plus claires, bornes basses noires, banc en bois, rue qui s'étrécit vers le fond avec lampadaire métallique sur fût simple (H). Bâtiments de 3 à 4 niveaux, façades en tons beige, ocre, rose pâle, gris ; volets à lamelles ouverts (M). Toits à pente moyenne, tuiles ou ardoise sombre (M). Largeur apparente : une quinzaine de mètres à la fontaine (B, estimation visuelle).
- Ne montre PAS d'images d'archives dans les instants vus ; le titre « autrefois » est un récit oral.

### 9.3 « Sion Time Machine » (7:30) — https://www.youtube.com/watch?v=gygo6kJDrqY
- 0:45 : **maquette 3D schématique de la vieille ville** : blocs gris avec un quartier surligné en orange, entouré d'un cours d'eau (la Sionne) (H). 2:00 : manuscrits anciens. 3:40-5:30 : intérieur d'archives et de bibliothèque. Aucun détail de rue, façade ou couleur. Intérêt : montre que le projet Time Machine reconstitue Sion en 3D, ce qui suggère une source de données à demander (non obtenue).

### 9.4 Marche « Sion Old Town Winters » (My Wandering Soul, 22:49) — https://www.youtube.com/watch?v=bA3at6oQKL4 — hiver, 2025
- 2:00 : rue large à revêtement d'enrobé avec arbres d'alignement, grilles tuteurs, enseigne Manor sur façade rez vitré (H). 5:02 : place avec **pergola métallique** (structure à poteaux et poutres) et grand immeuble à façade rose ornée, 4-5 niveaux, volets (M). 7:00 : carrefour avec passage piéton, kiosque en bois orange (H). 10:00 : **rue piétonne pavée de petits pavés gris**, commerces avec stores, panneaux A-boards, mur de pilier en pierre à droite, façades jaune pâle et crème (H). 13:02 : **Grand-Pont** vu de l'est : large place pavée, arcades à arcs sur colonnes à droite, fontaine à gauche, montagnes enneigées en fond, lampadaire (H).
- Aucun passage couvert ni numéro de rue lisible dans les images retenues.

### 9.5 Non regardés en détail (à faire)
- Drone Shelduck (4912N7eAz3Y, 2:52) et LK Marketing Tourbillon (6lVShQWNqys) : non ouverts, pubs et temps ; utiles pour toits et volumes.
- Archives de Sion (Instagram @archives_sion, YouTube @archives_sion) : seul le profil a été lu ; fouiller la rubrique FLASH BACK demande de faire défiler les publications.

### 9.6 Ce qu'on retient pour la 3D
1. Arcades du Grand-Pont : arcs en plein cintre, colonnes en pierre claire, 1 niveau d'arcades sous 3 niveaux de façade (H).
2. Fontaine du Grand-Pont : bassin rectangulaire en pierre claire, colonne centrale, panneaux à losange (H).
3. Pavage : dalles irrégulières gris-rose sur le Grand-Pont, petits pavés gris dans les rues piétonnes (H pour 2025, 1950 non confirmé).
4. Façades : crème, jaune pâle, ocre, rose pâle, beige ; volets à lamelles (M, état actuel).
5. Ruelles anciennes : 2 à 4 m de large, passages voûtés (M).
6. 1940 : bétail, charrettes, vélos, très peu de voitures (H).
Reste hors de portée : couleurs réelles de 1950, enseignes d'époque, numéros de rues.

---

## 10. Drone Shelduck, drone Tourbillon, Archives de Sion (2026-12-18, lecture seule, images fixes)

Rien téléchargé, aucune connexion. Certitude : H nette, M floue ou ambiguë.

### 10.1 « Sion | Switzerland Drone Cinematic » (Shelduck Production) — https://www.youtube.com/watch?v=4912N7eAz3Y — 1:26, nuit, éclairage de Noël
- 0:12 : **Valère** vu du nord-ouest : église-forteresse à tour carrée crénelée, nef à toit en pente double, bâtiments annexes bas, enceinte ; éclairage jaune orangé (H pour les volumes, couleurs invisibles de nuit). Au pied, maisons à toits en pente, façades claires éclairées.
- 0:25 : **Tourbillon** vu de côté : enceinte à créneaux, donjon carré, ruines sans toit, posé sur un rocher abrupt de roche nue (H).
- 0:40 : **Valère** vu d'en haut avec la ville illuminée derrière : plan d'ensemble de la colline, enceinte, tour, rues en réseau dense au pied (H).
- 0:55 : **clocher de la cathédrale / tour à flèche** : tour carrée à baies géminées sur 3-4 niveaux, flèche pyramidale en pierre ou ardoise ; en fond Tourbillon et Valère éclairés (H). La tour est à environ 20-25 fois la largeur d'une ruelle voisine (B, estimation visuelle).
- 1:12 : **rue piétonne de la vieille ville vue de haut**, décorée de sapins lumineux, façades de 4-5 niveaux à fenêtres alignées, toits à forte pente (H). Une vitrine allumée et un bâtiment d'angle à pignon éclairé (M).

### 10.2 « Sion – Château de Tourbillon (Drone 4k) » (LK Marketing) — https://www.youtube.com/watch?v=6lVShQWNqys — 1:13, jour, été
- 0:08 : vue verticale sur le rocher de Tourbillon : roche nue grise, sentier en lacets, partie du mur d'enceinte et un toit d'abri plat en haut à droite (H).
- 0:25 : **Tourbillon de loin** : tour-donjon carrée, murs d'enceinte crénelés, colline à herbe jaunie, vignes à gauche, plaine du Rhône et immeubles modernes à droite (H).
- 0:42 : ruines vues de plus près : murs en pierre brun-beige, créneaux, tours rondes ou carrées partiellement conservées, **tours de guet en angle**, sans toiture, chemin de ronde (H).
- 1:00 : enceinte du premier plan avec créneaux, donjon au fond, **toit sombre en ardoise ou bardeaux sur un bâtiment annexe** à droite, vignobles en terrasses sur le versant, montagnes enneigées au fond (H).
- Couleur des pierres : beige à brun chaud, joints sombres (M).

### 10.3 Archives de la Ville de Sion (YouTube @archives_sion, 98 vidéos) — https://www.youtube.com/@archives_sion/videos
- Liste des titres : séries « #FLASHBACK » (Une chambre aubergiste ; Du football sur la Planta ; L'eau de Sion ; Les Mayens-de-Sion ; Le carnaval de Sion ; La piscine de la Blancherie ; Un monument d'importance (inter)nationale ; etc.) et « Chroniques de Ferdinand » #1 à #9 dont **#4 La fontaine du lion** (1:26, https://www.youtube.com/watch?v=NrS-EZ7tM20) et **#9 La Grenette** (1:41, https://www.youtube.com/watch?v=P_SdQdHC06I).
- Ce qu'on voit réellement : « La Grenette » (0:15 à 1:05) est un décor de studio avec un acteur costumé en gendarme du XIXe (képi, moustache), poutres, briques, étagères : aucune image du bâtiment réel (H). « Du football sur la Planta » est un montage vertical d'interview (historienne) et de vues actuelles de la place (arbres, drapeau du Valais) : pas de photo d'archive dans les 3 instants vus (M). Source officielle du projet : flash-sion.ch (indiquée dans la bannière).
- **Instagram @archives_sion** : non ouvert dans cette passe (nécessite de faire défiler sans connexion, peu fiable). Non regardé = inconnu.
- Conclusion : ces archives vidéo n'apportent pas de matière géométrique ou colorimétrique exploitable ; utiles seulement pour l'histoire et les noms.

### 10.4 Ce qu'on retient
1. Valère : église à tour carrée crénelée + enceinte ; Tourbillon : ruines à donjon carré, tours d'angle, enceinte crénelée, pierre beige-brun (H).
2. Tour de la cathédrale : base carrée, baies géminées, flèche pyramidale (H).
3. Vieille ville vue de haut : 4-5 niveaux, toits à forte pente, réseau de rues étroites (H).
4. Un bâtiment annexe de Tourbillon a un toit sombre (ardoise ou bardeaux) (M).
5. Pour 1950, ces vidéos sont postérieures : à utiliser pour les volumes, pas pour les couleurs d'époque.

---

## 11. Couverture des données 3D officielles (2026-12-18, métadonnées seulement, RIEN téléchargé)

Source : catalogue STAC de swisstopo (data.geo.admin.ch/api/stac/v0.9), requête sur la zone 7.35-7.37 E / 46.228-46.238 N (vieille ville). Les tailles viennent d'une requête HEAD (en-tête), sans télécharger le fichier. Licence : données ouvertes swisstopo (réutilisation libre, citer la source ; à reconfirmer sur la page officielle avant publication).

| Donnée | Couvre Sion ? | Format et taille | Remarque |
|---|---|---|---|
| **swissBUILDINGS3D 3.0** (bâtiments en 3D, toits modélisés) | **OUI** (confirmé, lève le doute du §5) | tuiles 1306-12 (ouest, jusqu'à 7.3576 E) et 1306-21 (est) ; millésimes 2016 et 2020 par tuile ; + versions nationales 2023 à 2026. Par tuile : **.gdb.zip ≈ 23,2 Mo** ; **.dwg.zip ≈ 179 Mo** | la limite des tuiles tombe à 7.3576 E, juste à l'ouest de la cathédrale (7.3593) : il faut les 2 tuiles pour la vieille ville. La tuile 1306-12 est vérifiée (2016) ; la taille de la 1306-21 n'a pas été mesurée |
| **swissALTI3D** (relief) | oui | GeoTIFF 0,5 m ou 2 m, tuiles de 1 km (2593-1119, 2593-1120, 2594-1119, 2594-1120, millésime 2019) | le relief de Valère/Tourbillon est couvert |
| **swissSURFACE3D** (nuage de points LAS, surface avec bâtiments et arbres) | oui | LAS zippé par km (mêmes 4 tuiles, 2022) | gros fichiers, utile pour toits réels |
| swissBUILDINGS3D 2.0 | non trouvé (collection absente) | | |

Liens directs (à télécharger SEULEMENT avec l'accord de l'auteur) :
- https://data.geo.admin.ch/ch.swisstopo.swissbuildings3d_3_0/swissbuildings3d_3_0_2016_1306-12/swissbuildings3d_3_0_2016_1306-12_2056_5728.gdb.zip
- tuile voisine : même motif, remplacer 1306-12 par 1306-21 (identifiant du catalogue : swissbuildings3d_3_0_2016_1306-21)

Usage pour le modèle 3D (modèle moderne) : positions exactes des empreintes, hauteurs d'égout et de faîte, formes de toits réelles, remplaçant l'estimation « étages × 3 m » du §5. Le format .gdb nécessite GDAL/FileGDB pour être converti ; je n'ai rien installé. Pour 1950, ces volumes ne valent que pour les bâtiments restés inchangés depuis (les ~434 bâtiments « avant 1961 » du RegBL, certitude M).

---

## 12. Hauteurs par bâtiment : swissBUILDINGS3D (tuiles déjà présentes) croisées avec le RegBL (2026-12-18)

Rien installé, rien téléchargé de plus. Lecture, en Python seul, du tableau d'attributs des fichiers `.b3dm` déjà dans `03_GEODATA/Batiments_3D/tuiles/` (service 3D swisstopo, version sb2_0). Les `.glb` sont compressés en Draco : illisibles sans outil, donc non utilisés. Les deux tuiles `.gdb` de §11 ne sont pas ouvertes (il faudrait GDAL, non installé).

- Le tableau d'attributs donne, par bâtiment : identifiant UUID, latitude/longitude (centre), **Height** (hauteur en mètres), type. 2 856 bâtiments dans un rayon de 1,2 km du Grand-Pont.
- Hauteur : médiane 14,1 m ; 90 % sous 24,6 m ; maximum 104,4 m (tour). Valeur 0 pour des annexes ouvertes.
- Appariement avec le RegBL (795 bâtiments) par la position la plus proche : médiane 3,2 m d'écart ; **663 sur 795 à moins de 12 m** (les autres : à vérifier à la main). Résultat : `HAUTEURS_B3DM_CROISE_REGBL.csv` (colonnes : egid, adresse, E/N, étages, période, surface, hauteur, distance d'appariement, UUID). Certitude : M (appariement par proximité, pas par identifiant commun).
- **Correction de mon hypothèse du §5** : le rapport hauteur / nombre d'étages vaut en médiane **4,5 m par étage** (621 bâtiments comparables), pas 3 m. La valeur « Height » inclut probablement le toit jusqu'au faîte et des rez-de-chaussée hauts ; je ne peux pas le confirmer sans la définition officielle du champ (à vérifier dans la fiche produit swisstopo). Ne pas utiliser « étages × 3 m » ; utiliser la hauteur du CSV en précisant qu'elle est probablement au faîte (M).
- Limite : valeur de hauteur de 2017 à 2020, donc moderne ; pour 1950 seuls les bâtiments d'avant 1961 (période 8011-8013 du RegBL) sont des candidats, certitude M.

---

## 13. Végétation, loisirs, recommandations (2026-12-18, lecture seule)

Sources : OpenStreetMap via miroir Overpass (licence ODbL), zone 46.227-46.240 N / 7.353-7.368 E ; guides de voyage trouvés par recherche web. Rien téléchargé en dehors de ces requêtes de lecture. Fichiers : `OSM_ARBRES.csv` (+ `.json`), `OSM_LOISIRS_PARCS.csv`, `OSM_PARCS_VIGNES.json`, `OSM_LOISIRS_TOURISME.json`.

### 13.1 Végétation
- **810 arbres isolés positionnés** (certitude H pour la position). Espèce renseignée pour seulement 28 d'entre eux (26 « feuillus », 1 conifère, 1 cèdre) ; hauteur et diamètre de couronne : absents. Les 782 autres : espèce inconnue.
- Zones : 76 surfaces d'herbe, 16 de vignes, 5 parcs, 1 verger. Parcs nommés : **Parc public de la Planta** (46.23298, 7.35726), Espace des Remparts (46.23214, 7.35902), Jardins de l'Évêché (46.23363, 7.35783), Jardin de la Préfecture (46.23232, 7.35995), Square des Mayennets (46.22915, 7.36181), Parc de l'Arbre Musicien (46.23295, 7.36428), **La vigne du Verre à pied** (46.23214, 7.36338, en pleine ville).
- Pour la 3D : placer les arbres à partir du CSV ; choisir feuillus par défaut (M). Un arbre de la liste peut ne pas exister en 1950 (certitude B pour l'époque). Autres sources non exploitées : cadastre des arbres de la Ville de Sion (non trouvé en ligne), nuage de points swissSURFACE3D (hauteur de canopée, §11, téléchargement à valider).

### 13.2 Loisirs, culture, tourisme (OSM, 52 points)
- Musées : Musée d'art du Valais (46.23412, 7.36112), Musée de la nature (46.2343, 7.36195), Musée de l'Évêché (46.23343, 7.35834), Musée d'histoire du Valais (46.23395, 7.36421), Le Pénitencier (46.23476, 7.36353), Maison du Diable (46.22873, 7.3584), Maison Supersaxo (46.2332, 7.35992).
- Cinémas : Lux (46.23081, 7.36112), Cèdres (46.2305, 7.36083), L'Arlequin (46.2302, 7.36079). Théâtres : Theatro Comico (46.23519, 7.35899), Le Spot (2 points).
- Autres : Office du Tourisme (46.23186, 7.35994), Marché de la vieille ville (46.23315, 7.36062), bibliothèques/médiathèques (4), escape games (3), Monument au mulet (46.23569, 7.3582), 6 points de vue, 5 œuvres d'art.
- Sport : Centre sportif de l'Ancien Stand (46.22742, 7.35233), Piscine de plein air de la Sitterie (46.23963, 7.35845), 4 terrains.
- Attention : OSM décrit l'état actuel. Pour 1950, le cinéma, le marché du vendredi et les musées anciens sont à confirmer par archives (certitude B).

### 13.3 Recommandations et sites qui parlent de Sion (guides de voyage, lus par résumé de recherche, non visités en entier)
- Tous les guides recommandent : Valère (basilique, orgue ancien), Tourbillon (ruines), vieille ville et Grand-Pont (façades peintes, fontaines, Hôtel de Ville Renaissance, horloge astronomique XVIIe), place de la Planta, marché du vendredi matin dans la vieille ville, caves et vignobles.
- Sites avec références : [valais.ch – région de Sion](https://www.valais.ch/en/destinations/sion-region), [Activités à Sion (valais.ch)](https://www.valais.ch/en/destinations/sion/sion-sitten/activities), [Carnet d'escapades](https://www.carnetdescapades.com/europe/suisse/visiter-sion-valais.html), [Vio Vadrouille](https://vio-vadrouille.com/visiter-sion-valais-suisse/), [Sur les traces](https://surlestraces.fr/villes/sion), [Audrey Moulin – itinéraire vieille ville](https://audreymoulin.com/2020/12/15/visiter-la-vieille-ville-de-sion-itineraire/), [Travel of Emotions](https://travelofemotions.com/visiter-sion/), [Winalist](https://www.winalist.com/blog/switzerland/valais/sion-things-to-do), [Take Your Backpack](https://www.takeyourbackpack.com/backpacking-in-switzerland/visit-sion/). Droits des photos : non vérifiés, usage en référence seulement.
- Lieux cités à photographier/chercher en vidéo : Café des Châteaux, Le Verre à pied (Grand-Pont, bar à vin).
- **Hashtags Instagram** : la recherche web n'en a rapporté aucun résultat vérifié, et Instagram sans connexion ne montre pas les pages de hashtag. À tester par l'auteur (connecté) : #sion, #sionvalais, #visitsion, #sionmaville, #valais, #lavillesion, #sionsuisse, #vieillevillesion. Comptes déjà ouverts : @visitsion, @sionmaville, @archives_sion, @histoire_de_sion_valais (DOSSIER_VIDEOS_SION.md). Nombre de publications non vérifié.

### 13.4 Photos et vidéos taguées « Sion » sur Instagram / Snapchat (2026-12-18)
- **Instagram, pages de hashtag (#sionvalais testé)** : renvoient à l'écran de connexion. Je n'ai pas de compte et je ne me connecte pas, donc je ne peux pas lister les publications ni leurs auteurs.
- **Snapchat (Spotlight, Snap Map)** : visibles dans l'application seulement ; pas d'accès public par le web trouvé.
- **Ce qui est consultable sans connexion** : les comptes institutionnels déjà ouverts (@visitsion, @sionmaville, @archives_sion, @histoire_de_sion_valais), les pages « meilleurs spots photo du Valais » de [valais.ch](https://www.valais.ch/fr/explorer/inspirations/les-meilleurs-spots-photo-du-valais) et [MySwitzerland – photo spot Sion](https://www.myswitzerland.com/en/experiences/photo-spot-sion/), et l'annuaire [Divisare – photographes à Sion](https://divisare.com/photographers/europe/western-europe/switzerland/sion).
- **Règle suivie (consigne de l'auteur : uniquement les détails de la ville, aucune donnée sur les personnes)** : aucun particulier n'est repéré ni listé ; seuls des comptes institutionnels et des pages de tourisme sont cités. Les photos des auteurs restent protégées ; usage = référence visuelle seulement, ou demander une autorisation écrite à l'auteur.

---

## 14. Toute la commune, pas seulement la vieille ville (2026-12-18, lecture seule)

La zone d'étude passe de la vieille ville (1,2 km) à l'ensemble du territoire (rectangle 46.17-46.30 N / 7.28-7.45 E, avec marge : il déborde sur les communes voisines).

### 14.1 Bâtiments : 47 713 avec hauteur (fichier `BATIMENTS_COMMUNE_HAUTEURS.csv`)
Source : tableau d'attributs des 780 fichiers `.b3dm` déjà dans `03_GEODATA/Batiments_3D/tuiles/` (swissBUILDINGS3D, service 3D swisstopo). Colonnes : tuile, uuid, lat, lon, hauteur_m, objektart. Aucun téléchargement. Certitude : H pour la position, M pour la hauteur (probablement au faîte, voir §12). Le fichier couvre aussi les communes voisines ; il faut le filtrer avec les limites communales (`03_GEODATA/Limites_communales`) avant usage. Pas de nombre d'étages ni de date de construction hors vieille ville : le registre fédéral n'a été relevé que sur 795 bâtiments (§1) ; le relever sur toute la commune demanderait environ 30 000 requêtes ; à n'envisager qu'avec un téléchargement du registre complet, sur ton accord.

### 14.2 Quartiers et lieux de la commune (OSM, 261 points : `OSM_LIEUX_COMMUNE_ELARGIE.json`)
- **Quartiers/villages rattachés à Sion (à confirmer avec les limites communales)** : Bramois (46.2322, 7.4039), Uvrier (46.2498, 7.4164), Châteauneuf (46.219, 7.3038), Pont-de-la-Morge (46.2241, 7.314), Les Mayens-de-Sion (46.203, 7.3717), Grand et Petit Champsec (46.2328/7.3881 et 46.2257/7.3819), Molignon (46.2504, 7.3924), Les Fermes (46.2521, 7.3825), Coméraz (46.2507, 7.3732), Champlong, Le Villard, Ypresse, Vuisse, Les Sâles, La Muraz, Diolly, Ormône, Préjeux (voisins de la ville).
- **Communes voisines dans le rectangle (hors Sion)** : Savièse, Grimisuat, Arbaz, Ayent, Les Agettes, Salins, Veysonnaz, Nendaz, Vex, Vétroz, Conthey, Saint-Léonard, Lens.
- **Points d'intérêt hors vieille ville** : avions de combat exposés (Hawker Hunter 46.2195/7.3354, « Real Fly » 46.2198/7.3518, avion abandonné 46.2199/7.3243) sur la base aérienne, Balcon du Ciel (Nax), Pyramides d'Euseigne, Lac souterrain de Saint-Léonard, œuvre « Fleur de métal » (46.2334/7.3691), « L'envol » (46.2187/7.2994).
- Pour 1950 : la plupart de ces points sont modernes ou à confirmer ; la base aérienne militaire de Sion existe depuis 1930 mais l'aéroport civil actuel est postérieur (certitude B, à vérifier).
- **Essai par hashtag sans connexion (2026-12-18)** : YouTube #sionvalais = 2 vidéos commerciales seulement (taxi, débarras), sans intérêt pour les lieux. Flickr (recherche « sion valais vieille ville », licences ouvertes) : résultats chargés au défilement, 1 photo lue (« Old city »), non retenue. Instagram et Snapchat : connexion obligatoire. Conclusion : la voie « hashtags de particuliers » rapporte peu et touche à des personnes ; la remplacer par des sources de lieux à licence ouverte (Wikimedia Commons déjà listé §4, Mapillary pour les rues, archives).

### 13.5 Photos géolocalisées Wikimedia Commons, toute la commune (2026-12-18, métadonnées seulement)
`COMMONS_PHOTOS_COMMUNE.csv` : 2 234 fichiers (nom, lat, lon, licence, taille, description, lien), rayon couvrant la commune ; aucun nom de personne, l'auteur se lit sur la page du fichier (obligatoire pour citer). Licences : 1 052 « Attribution-Swisstopo » (photos aériennes en noir et blanc de swisstopo), 339 CC BY-SA 4.0, 298 CC BY 2.0, 293 CC BY-SA 3.0, 91 CC BY-SA 2.0, 84 CC BY 3.0, 49 domaine public, 17 CC BY 4.0. Environ 1 000 sont des photos aériennes anciennes (à croiser avec PHOTOS_1946_SION.md). Rien téléchargé ; les licences CC exigent d'indiquer l'auteur, et SA de partager à l'identique.

---

## 15. Images de Sion consultables (2026-12-18, liste seulement, RIEN téléchargé)

| Source | Contenu | Accès / licence | Utilité |
|---|---|---|---|
| **SWISSIMAGE 10 cm** (swisstopo, catalogue STAC) | orthophotos couleur 2017, 2020, 2023 ; 4 tuiles de 1 km couvrent le centre (2593-1119, 2593-1120, 2594-1119, 2594-1120) ; fichiers `swissimage-dop10_AAAA_2593-1120_0.1_2056.tif` sur data.geo.admin.ch | données ouvertes swisstopo, citer la source ; téléchargement à valider | toits, tracé des rues, cours, arbres, couleurs de toits (vue du dessus, état actuel) |
| **Photos aériennes anciennes swisstopo** (via Commons, `COMMONS_PHOTOS_COMMUNE.csv`) | environ 1 000 fichiers « Attribution-Swisstopo », noir et blanc | Commons, citer swisstopo | structure de 1946 à d'autres dates ; à relier à PHOTOS_1946_SION.md |
| **Wikimedia Commons** | 2 234 fichiers géolocalisés sur la commune (rues, Hôtel de Ville, Grand-Pont, panoramas) | licences CC (auteur à citer) | façades, couleurs, détails |
| **HelveticArchives** (Archives fédérales) | photographies anciennes de Sion : vue de rue de 1902, Tourbillon en 1909, etc. ([exemple 1902](https://www.helveticarchives.admin.ch/detail.aspx?ID=215947)) | consultation en ligne ; droits à lire fiche par fiche | état ancien de la ville |
| **ETH Bildarchiv / e-pics** | environ 100 000 photos aériennes de la Fondation Luftbild Schweiz reprises par l'ETH en 2012 | en ligne ; aucune photo de Sion vers 1950 confirmée par ma recherche | à interroger directement (mot-clé « Sion », « Luftbild ») |
| Archives de la Ville de Sion, Médiathèque Valais | photos et films anciens (voir DOSSIER_VIDEOS_SION.md) | droits à demander | 1934-1940 vus dans les vidéos |
| Mapillary | photos de rues géolocalisées | demande une clé de développeur (compte à créer par l'auteur) | rues actuelles |

Pour reconstruire en 3D à partir d'images (OpenSfM, dossier `OpenSfM/` déjà cloné par l'auteur, non installé) : les photos aériennes de swisstopo se recoupent et sont géolocalisées, donc les plus adaptées ; les photos de Commons sont trop disparates.
