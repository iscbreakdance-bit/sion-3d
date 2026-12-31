# Stade de Tourbillon et ses abords — 31.12.2026

Recherche en lecture seule. Modèle comparé : `06_SCRIPTS/stade_gare.py` (collection `50_STADE_TOURBILLON`).
Le script n'a pas été modifié, Blender n'a pas été lancé.

**Repère.** x, y = mètres locaux du projet (LV95 − 2 594 000 / − 1 120 000).
**Noms des tribunes dans le script → noms d'usage.** NO = Gradin Nord · NE = Tribune Est · SE = Gradin Sud · SO = Tribune Ouest (principale).
La correspondance se déduit de la position et de l'inscription « le NORD » au dos de la tribune NO ; aucun plan officiel ne l'a confirmée.

**Mots utilisés.** *Publié* : une source l'écrit. *Mesuré* : lu sur les données swisstopo. *Estimé* : calculé ou jugé par moi. *Introuvable* : rien trouvé.

---

## 1. Corrections à faire, par ordre d'effet visuel

| n° | Dans le modèle | Ce que montrent les sources | Preuve | Sûreté |
|---|---|---|---|---|
| 1 | Sièges gris sur la tribune **NE** (travées 0 à 3) | Tribune Est **toute rouge**, avec les lettres blanches **« SION »** au centre (une lettre par bloc) | photos Commons 1, 2, 5 (2015) | haute |
| 2 | Tribune **SE** toute rouge | **Bout est sans sièges** (environ 3 travées sur 8) : terrasse en **béton gris**, places debout des visiteurs ; reste rouge | photos 2014, 2015, 2020, **2025** ; plan du club ; [Football Tripper](https://footballtripper.com/switzerland/sion-stadium/) | haute |
| 3 | Tribune **SO** : bas tout rouge, centre du haut gris | Presque l'inverse : bas **gris-vert** ; au-dessus, centre **rouge** et côtés gris-vert ; rangée haute de sièges clairs sous les loges | photo 8 (2015), `Tribuneest2014.png` | haute |
| 4 | Tribune **NO** toute rouge | Tribune de supporters **debout** (bloc B) : **gradins en béton gris** dans la partie basse. Partie haute cachée par le public en 2025 ; des sièges posés en 2015 selon Wikipédia FR | photos 2015 et 2025 ; plan | haute (bas), à vérifier (haut) |
| 5 | Têtes de mâts : panneau rectangulaire 4,4 × 3 m | **Couronne octogonale** (plateforme en treillis) d'environ 6 m de large, portant les projecteurs | orthophoto, photos | haute (forme), estimé (taille) |
| 6 | Cylindre clair de **14 m** | Il dépasse nettement le toit principal (13,6 m). Hauteur **18 à 25 m (estimé)** ; le modèle de surface donne 24,7 m vers x 1159, y 139 | photos 2014/2020, swissSURFACE3D | moyenne ; position à revoir de quelques mètres |
| 7 | Mâts de **35 m** (supposés) | **Environ 38 m (estimé, ± 3 m)** : 37,7 / 38,0 / 38,3 / 39,5 m pour les quatre | calcul sur une photo (voir § 4) | moyenne |
| 8 | Rien au bord ni sur les toits | **Petits projecteurs** au bord côté pelouse des toits, et **lampadaires courts** (2 à 3 lampes) qui dépassent au-dessus des toits, y compris sur la tribune principale | orthophoto, photos 2025 | haute |
| 9 | Pas d'écran | **Écran géant** dans l'angle entre les tribunes Est et Sud (2015). En juillet 2025, un écran est aussi visible près de l'angle Nord-Est : peut-être provisoire (Euro féminin) | photos 2015 et 2025 | haute (angle Sud-Est) |
| 10 | Pas de bancs | **Deux abris de joueurs** (armature rouge, toit arrondi, sièges gris-vert) devant la tribune principale, et l'entrée du tunnel entre les deux | photos 5 et 8 | haute |
| 11 | Toit SO : 4 champs de panneaux, rectangle simple | **5 champs** de panneaux ; les **deux bouts** sont des carrés qui débordent plus que le milieu | orthophoto | moyenne |
| 12 | Aucune enceinte | **Portails métalliques jaunes** aux angles, clôtures, inscription **« le NORD »** au dos de la tribune NO | photos 2009 à 2014 | haute |
| 13 | Pas de panneaux publicitaires | Bande de panneaux tout autour de la pelouse | photos | haute (textes à ne pas copier sans photo) |
| 14 | Pelouse unie | **Bandes de tonte** perpendiculaires à la longueur ; bande verte plus claire le long de la tribune Est | orthophoto | haute |

**Déjà juste, à garder :** quatre tribunes séparées aux angles ouverts ; trois toits en voûtes à **8, 12 et 8 travées** (vérifié : environ 9,6 m par travée) ; toit plat sur la tribune principale ; **positions des quatre mâts** (retrouvées à moins de 1 m pour les deux couronnes visibles sur l'orthophoto, nord et ouest) ; hauteurs des toits.

---

## 2. Dimensions

### Pelouse
| Valeur | Type | Source |
|---|---|---|
| 105 × 68 m, herbe naturelle | publié | [club.football.ch](https://club.football.ch/fr/club/installations-sportives/installation/place-de-sports/&v=777833&sa=512970) (résumé de recherche, page non ouverte) |
| 105 × 70 m, herbe naturelle | publié | [Wikipédia FR](https://fr.wikipedia.org/wiki/Stade_de_Tourbillon), [DE](https://de.wikipedia.org/wiki/Stade_de_Tourbillon) |
| environ 105 à 107 × 67 à 68 m | mesuré (lecture rapide, ± 2 m) | orthophoto SWISSIMAGE |
| Chauffage de pelouse | introuvable | |

### Tribunes
Longueurs et profondeurs = emprises OpenStreetMap utilisées par le script, cohérentes avec l'orthophoto à environ 3 m. Aucune cote officielle publiée.

| Tribune | Longueur × profondeur | Toit (swissSURFACE3D, médiane / maximum) | Travées | Places |
|---|---|---|---|---|
| NO — Gradin Nord | 74 × 20 m | 10,2 / 11,3 m, voûtes | 8 | introuvable |
| NE — Tribune Est | 114 × 19 m | 11,0 / 15,2 m, voûtes (le maximum vient peut-être d'un objet voisin) | 12 | introuvable |
| SE — Gradin Sud | 73 × 19 m | 10,2 / 11,2 m, voûtes | 8 | introuvable |
| SO — Tribune Ouest | 109 × 18 m | 13,6 / 16,4 m, plat | — | introuvable |

Nombre de rangs par tribune : introuvable (à compter sur photo).

### Capacité totale (les sources se contredisent)
| Places | Source |
|---|---|
| 14 283 | Wikipédia DE et EN, [Stadium Traveller](https://www.stadiumtraveller.com/en/stadium-stade-de-tourbillon-sion-switzerland-football), OpenStreetMap |
| 13 509 | Wikipédia FR, texte de Wikipédia DE |
| 14 000 dont 8 026 assises | [stades-spectateurs](https://www.stades-spectateurs.com/photos-stade-tourbillon-sion.html) |
| 16 000 ; 19 600 (ancien) | Wikipédia EN |
| 20 187 (ancien : 11 500 debout, 8 026 assises, 661 affaires) | Wikipédia FR |

À retenir : **environ 14 000 (publié, non officiel)**.

### Histoire utile
Inauguré le 11 août 1968. Grande rénovation en 1986 (Wikipédia DE) ou 1989, année de couverture des tribunes (Wikipédia FR). Sièges posés en tribune Est en 2011, au Gradin Sud en 2012, au Gradin Nord en 2015. Un nouveau stade a été présenté en décembre 2023, avec démolition de Tourbillon d'ici 2030 (Wikipédia FR).

---

## 3. Formes et couleurs vues sur photo

- **Toits en voûtes** (3 tribunes) : suite d'arches gris très clair dessus, **sombres dessous** ; bord avant festonné ; structure métallique sombre ouverte à l'arrière.
- **Tribune principale** : grand porte-à-faux plat, **dessous en béton gris foncé** ; loges vitrées en bande haute ; boîte suspendue avec bandeau rouge au centre ; façade arrière à nombreux **piliers de béton**, **escaliers extérieurs clairs** ; tour de béton au bout ; panneaux solaires récents sur le toit (les photos de 2009 à 2020 montrent un toit blanc).
- **Couleurs** : rouge vif (tribune Est), rouge plus foncé (tribune principale), gris-vert, béton brut, métal gris.

---

## 4. Mâts d'éclairage

| Mât | x, y (modèle) | Hauteur estimée |
|---|---|---|
| nord | 1135,4 ; 289,0 | 39,5 m |
| est | 1245,3 ; 216,2 | 38,3 m |
| ouest | 1087,5 ; 207,1 | 38,0 m |
| sud | 1190,0 ; 140,6 | 37,7 m |

**Méthode.** Appareil photo reconstitué sur la photo `Stade de Tourbillon (15819748945).jpg` (Björn S., CC BY-SA 2.0) à partir de 9 points connus (toits, but). Écart moyen de calage : 16 pixels ; les lignes verticales des quatre mâts retombent à 0,3–3,4 m de leur position connue. C'est une estimation, pas un relevé. Le modèle de surface swisstopo ne contient pas les mâts.

Puissance, lux, nombre de projecteurs par mât : introuvable.

---

## 5. Abords (OpenStreetMap, orthophoto, photos)

| Élément | Où (x, y environ) | Remarque |
|---|---|---|
| Grand parking du stade (deux surfaces) | à l'ouest et au nord-ouest de la tribune NO, vers 1070, 310 | places marquées dans OSM |
| P+R Stade et vélos en libre-service | 1300, 409 | |
| Arrêt de bus « Sion, Tennis de Valère » | 1323, 410 | ligne BS11 (Stadium Traveller) |
| Terrain d'entraînement éclairé | 1190, 280 (contre la tribune Est) | autres terrains au nord |
| Courts de tennis (terre battue) | 1300 à 1390, 285 | 5 à 6 courts |
| Patinoire de plein air de Tourbillon | 1261, 150 | dalle claire à coins arrondis |
| Pavillon à toit blanc bordé de rouge | 1079, 166 (bout sud de la tribune principale) | visible sur les photos ; manque peut-être dans la ville, à vérifier |
| Halles ou tentes à toit blanc | au sud | |
| Immeubles de 4 à 7 étages | nord-ouest (devant le Gradin Nord) et sud-ouest | façades beiges et blanches |
| Autoroute A9, paroi antibruit, butte engazonnée | à l'est | la butte est étiquetée « ski » dans OSM |
| Château de Tourbillon | colline au nord-ouest | point de vue des photos aériennes |

**Adresse** : rue des Echutes 38 (Stadium Traveller).
**Entrées** : aucune liste officielle trouvée. Tourniquets depuis 2012 (Wikipédia FR). Les avis d'avant-match parlent d'une ouverture des portes du **Gradin Nord** 15 minutes avant les autres secteurs.
**Parking les jours de match** : le club conseillerait le parking de l'hôpital et la passerelle ([exemple d'avis](https://www.fcsion.ch/fr/news/fc-sion--bsc-yb--les-infos-pratiques-4833)) — résumé de recherche, pages non ouvertes.
Le plan des secteurs du club est trouvé : voir § 9.

---

## 6. Photos libres (Wikimedia Commons)

Adresse d'une photo : `https://commons.wikimedia.org/wiki/File:` suivi du nom (espaces remplacés par `_`).

| Fichier | Auteur | Licence | Date | Utile pour | Dans le projet |
|---|---|---|---|---|---|
| Stade de Tourbillon depuis Tourbillon.jpg | Espandero | CC BY-SA 4.0 | 2020 | vue d'ensemble récente | oui |
| Stade de Tourbillon (15819748945).jpg | Björn S. | CC BY-SA 2.0 | 2014 | dos du Gradin Nord, mâts, sièges Sud | oui |
| Stade de Tourbillon.jpg | Tiia Monto | CC BY-SA 3.0 | 2019 | ensemble | **non** (voir note) |
| Sion - view 2.jpg | Tiia Monto | CC BY-SA 3.0 | 2019 | ville autour, très grande (8888 px) | oui |
| Stade de Tourbillon.JPG | Jamcib | CC BY-SA 4.0 | 2009 | façade de la tribune principale | oui |
| StadedeTourbillon.jpg | Amagra lacroix | CC BY-SA 3.0 | 2010 | ensemble, parkings, voisins | oui |
| Sion Stade de Tourbillon 1, 2, 10.jpg | Валерий Дед | CC BY 3.0 | 2015 | intérieur, sièges | oui |
| Sion Stade de Tourbillon 3 à 9, 11, 12.jpg | Валерий Дед | CC BY 3.0 | 2015 | détails intérieurs (5 et 8 : abris, loges) | non |
| Tribuneest2014.png | Espandero | CC BY-SA 4.0 | 2014 | **montre la tribune principale** malgré son nom | non |
| Tourbillon.sion.jpg | Fcbasel1989 | CC BY-SA 3.0 | 2012 | non regardée | non |

CC BY et CC BY-SA demandent de citer l'auteur ; CC BY-SA demande aussi de partager sous la même licence.
**Note sur une erreur du projet.** `PHOTOS_OUVRAGES/SOURCES.csv` a deux lignes pour `Stade_de_Tourbillon.jpg` (Tiia Monto et Jamcib). Les deux noms Commons ne diffèrent que par les majuscules : un seul fichier existe, et c'est la photo de **Jamcib (2009)**. La ligne « Tiia Monto » est fausse.

Rien n'a été ajouté au dossier du projet. Des photos plus récentes (2025) sont listées au § 9.

---

## 7. Photos que l'auteur devra prendre

Les photos libres datent de 2009 à 2025 ; aucune ne montre le dos des tribunes après 2014. Avant ou après un match, ou depuis la rue et le château :

1. **Gradin Nord vu de l'intérieur** (sièges ou béton, couleur).
2. **Gradin Sud entier** de face (limite entre gris et rouge).
3. **Tribune principale entière** de face (couleurs par bloc) et compter les rangs d'une tribune.
4. **Un mât complet** avec une personne au pied, puis un gros plan de sa couronne.
5. **Le cylindre clair** en entier, avec la tribune à côté.
6. **Dos des quatre tribunes** à hauteur d'homme (entrées, portails, guichets, buvettes, inscriptions).
7. **Façade arrière de la tribune principale** et ses escaliers.
8. **Les quatre angles** du stade (écran, clôtures, cabines).
9. **Plan des places** affiché à l'entrée (numéros de secteurs).
10. **Une vue depuis le château de Tourbillon**, récente (toit solaire, pavillon, parkings).

---

## 8. Résumé

- La **forme** du stade dans le modèle est bonne : tribunes, travées, toits, positions des mâts.
- Les **sièges** sont faux sur les quatre tribunes (« SION » manquant ; béton sans sièges au Nord et au bout est du Sud).
- Mâts : environ **38 m** au lieu de 35, avec une **couronne** au lieu d'un panneau. Cylindre trop bas.
- Manquent : abris de joueurs, écran, projecteurs de toit, portails jaunes, panneaux, bandes de pelouse.
- **Places par tribune : introuvables.** Capacité totale : environ 14 000, sources en désaccord.

---

## 9. Complément (même jour, deuxième passe)

### Plan officiel des secteurs
Image du club : <https://www.fcsion.ch/media/image/0/fcsion-site-billetterie2-2.png> (page [billetterie](https://www.fcsion.ch/fr/informations-billetterie/)). Regardée, non enregistrée dans le projet. Image du club : pas libre, à ne pas utiliser comme texture.

| Bloc | Tribune (script) | Découpage |
|---|---|---|
| A — Tribune Ouest | SO | 3 niveaux : bas A1, A2, A8, A9 ; milieu A3 à A7 ; haut A10 à A14 |
| B — Tribune Nord | NO | un seul bloc |
| C — Tribune Est | NE | **7 blocs** C1 à C7 (du nord au sud), les deux bouts plus étroits |
| D — Tribune Sud | SE | D1, D2, D3 derrière, D4 devant ; une **zone noire** au bout est, côté haut |

Pour le modèle : sur la tribune Est, 7 blocs de sièges séparés par 6 escaliers (sous 12 voûtes).
Un ancien plan sur [Football Tripper](https://footballtripper.com/wp-content/uploads/plan-du-stade-tourbillon.jpg) marque B, D4 et le bout est de D en **places debout** (zone visiteurs ; D4 = 37,5 % selon la page, à prendre avec prudence).
Nombre de places par bloc : toujours introuvable.

### Vu sur les photos de juillet 2025 (Wikimedia Commons)

| Fichier | Auteur | Licence | Montre |
|---|---|---|---|
| Belgium vs Italy at the Stade de Tourbillon.jpg | ILoveSport2006 | CC0 | panorama : tribune Est entière (rouge, lettres claires, 12 voûtes), deux tribunes de bout, mâts |
| BEL ITA.png | LHC88 | CC BY 4.0 | tribune Sud : sièges rouges et partie est en béton |
| Gray skies and Norwegian goal.png | LHC88 | CC BY 4.0 | tribune Nord (bas en béton), tribune principale entière, mât |
| Finnish fans.png | LHC88 | CC BY 4.0 | tribune Sud de face : voûtes, dessous sombre, lampadaires derrière |
| Minute's silence at Tourbillon.png | LHC88 | CC BY 4.0 | tribune principale : porte-à-faux plat, sièges gris-vert en bas, rouges en haut, abris rouges, mât tubulaire |

Aucune n'a été ajoutée au projet. Attention : bâches, panneaux et couleurs violettes de l'Euro sont **provisoires** ; ne pas les modéliser. Les sièges en plus pour l'Euro peuvent aussi l'être.

### Autres détails
- Mâts : **tube** rond gris (pas un treillis), couronne en haut.
- Derrière l'angle nord-ouest : un immeuble jaune pâle d'environ 7 étages, bien visible depuis la tribune Est (à vérifier dans la ville).
- Parking les jours de match (publié par le [club](https://www.fcsion.ch/fr/news/fc-sion--bsc-yb--les-infos-pratiques-4833)) : parking de l'hôpital, puis la passerelle.
- Avenir : la rénovation est abandonnée (coût estimé 100 millions) ; un nouveau stade d'environ 15 000 places est visé pour juin 2030 ([Blick, 27.06.2025](https://www.blick.ch/fr/suisse/romande/sion-le-stade-de-tourbillon-sera-remplace-par-un-nouvel-ecrin/p3kpqjq)). Le stade actuel reste en service d'ici là.
- Capacité : une source de plus donne 16 263 (Football Tripper). La valeur retenue reste environ 14 000.
- Panoramax : aucune photo utile du stade.
