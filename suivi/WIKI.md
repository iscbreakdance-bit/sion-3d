# Wiki Sion 3D — ce qui est listé à ce jour

Mis à jour le 31.12.2026. Une ville d'aujourd'hui, un seul fichier Blender. Détail du travail : `AVANCEMENT.md`.

## Priorité depuis le 31.12, 11 h : collecte de données, aucune 3D

### Carte du relevé sur place
![Relevé](../images/carte_releve.jpg)

Liste : `carte/A_PHOTOGRAPHIER.md`, points téléphone : `carte/releve_sion.gpx`. Refaire avec `06_SCRIPTS/carte_releve.py`.

Fait : catalogue d'assets, 116 fiches dont 60 à photographier (`catalogue_assets/`) ; hashtags (`veille/HASHTAGS_INSTAGRAM_2026-12-31.md`).

Images libres (31.12) : 293 dans `01_REFERENCES/images_libres_2026-12-31` (83 utiles, surtout alentours) ; lot A de 280 en cours dans `photos_libres_lotA_2026-12-31`. La carte changera quand le lot A sera arrivé et trié. Fiches : `quartiers/INDEX.md`.

Point par quartier : `carte/ETAT_PAR_QUARTIER.md`. Les Îles : `quartiers/ILES_REFERENCES.md`. Les photos arrivées pour St-Guérin (une borne kilométrique) et Uvrier (gare de St-Léonard) ne changent pas la carte.

ScanVan (EPFL, HES-SO Valais, CC BY 4.0) : `01_REFERENCES/scanvan_sion_2020/`, 699 photos à 360° de février 2020 sur 905 m (Mathieu-Schiner, Ritz, rue de la Tour, rue de Savièse, avenue de la Gare), dominante bleue : formes oui, couleurs non. Trait bleu sur la carte.

Résultats de l'après-midi : 90 vues tirées du 360° (`01_REFERENCES/scanvan_vues_2026-12-31`, `catalogue_assets/SCANVAN_ASSETS`), `veille/SOURCES_QUARTIERS_ROUGES` (aucune source libre de vues de rue récentes) et `veille/BATIMENTS_QUARTIERS_ROUGES`.

16 h 30 : 31 vues aériennes nettes (SWISSIMAGE 2023, © swisstopo) liées dans les fiches `quartiers/`, fiche Aproz créée ; 33 tuiles sur le Mac.

Carnet à emporter : `carte/CARNET_RELEVE.pdf` (27 quartiers, une page chacun ; script `06_SCRIPTS/carnet_releve.py`).

Bilan « ce qu'on a / ce qui manque » : `carte/AI_IL_MANQUE.md`.

**31.12, 16 h 50 : la modélisation reprend**, point par point : `PLAN_MODELISATION.md`. La collecte continue à côté.

Alignement des toits vérifié de près (C11, textures 4096, pic 13 631 Mo) : faîtes, lucarnes et fenêtres de toit tombent juste sur la zone vue (cathédrale / vieille ville). Le flou des contrôles venait de la limite de rendu à 1024, pas du fichier.

l'auteur : « Oui, les deux » : extraits ScanVan et vues 10 cm de périphérie mis à la corbeille (dossier sion_nettoyage_0101, corbeille non vidée).
Tour/arbres (lecture seule, pic 8 853 Mo) : la maquette a DÉJÀ 17 305 arbres visibles au centre (19_NATURE_MOBILIER) : les 8 773 détections ne sont pas à ajouter telles quelles. Sommet le plus haut mesuré à Tourbillon 2 173 m : hors château, mesure à refaire.

Nettoyage demandé : dossier Sion = 16,7 Go, doublons exacts 0,11 Go seulement (photos classées par lieu, gardées) ; caches à la corbeille. Candidats en attente d'accord : extraits ScanVan 5,9 Go, vues aériennes 10 cm 2,0 Go. regbl/vs.zip gardé (seule copie).

01.01 21 h : AMÉNAGEMENTS OSM de l'auteur enregistrés (101 à 104 : 449 parkings et 508 places marqués, 106 entrées, 348 haies, 29 clôtures, 144 portails/barrières ; souterrains non posés) et 153 PANNEAUX stop/cédez (100). Données dans 03_GEODATA/OSM_amenagements_2027-01-01 (© OpenStreetMap, ODbL). Correctif : le rendu de contrôle cachait les collections après la 81 ; Saint-Guérin et La Muraz revérifiés. L'archive de code d'un autre jeu n'a pas été utilisée.

01.01 20 h 10 : maisons des villages enregistrées (Maragnénaz 6, La Muraz 36, Turin 62, Salins 24, Les Agettes 83 : porte, auvent, cheminée, parfois balcon ; estimés) ; carte à jour, seules les Îles en rouge.

01.01 19 h 55 : balcons et entrées estimés enregistrés dans les quartiers de la carte (collections 81 à 99) ; restent en volumes (rouge) : Îles, Maragnénaz, La Muraz, Salins, Les Agettes, Turin (surtout des maisons, que le script d'immeubles ne traite pas). Prochain travail : détails réels d'après photos.

01.01 19 h 40 : SOL (grain sur 38 matières, feu superviseur), CHAMPSEC (balcons Petit/Grand, toits de l'hôpital) et CHÂTEAUNEUF (72 immeubles, 803 balcons estimés) enregistrés ; carte à jour.

01.01 19 h 07 : ARBRES enregistrés (3 formes partagées refaites, ~156 000 instances ; anciennes gardées « ancien_… » ; feu superviseur ; 1 913 377 507 octets, sha 2e190d6d18f089e7). Sol : le centre est à 10 cm, la périphérie à 50 cm ; mieux demanderait un téléchargement swisstopo (accord nécessaire).

01.01 19 h 05 : VISSIGEN enregistré (81 : balcons sud et entrées de 56 immeubles, 965 balcons estimés) ; carte des zones à jour. ChatGPT consulté : finir Vissigen, puis ARBRES de toute la ville, SOL, puis Champsec, Châteauneuf, Saint-Guérin, Platta, Bramois, Uvrier, Pont-de-la-Morge, Aéroport et Îles, Salins et Agettes. Ne pas multiplier balcons et fenêtres partout ; carte à jour après chaque zone.

01.01 18 h 55 : losanges clairs sur un terrain de foot : cause non trouvée (ni l'ancien gazon OSM_terrains_sport, ni le relief 10 m ; essais sans enregistrement). Laissé en l'état.

01.01 17 h 15 : 4 725 ARBRES retirés des bâtiments et des chaussées (gardés dans ARBRES_RETIRES, feu superviseur), ENREGISTRÉ : 1 911 792 632 octets, sha 8760052d9a0538da. Un essai avait été coupé par le garde mémoire (16,0 Go), rien enregistré ; relancé sans les toits photo (pic 14,3 Go).

01.01 17 h 05 : TERRAINS DE SPORT (79 : contours OSM, équipements estimés) enregistrés ; 438 arbres retirés des terrains (gardés dans ARBRES_RETIRES, feu superviseur ; ce feu vaut aussi pour les prochains arbres mal placés). 1 911 595 961 octets, sha 0ce4f528c3a018b1.

01.01 16 h 15 : TOITS DU CENTRE (77 : 700 lucarnes, 957 cheminées) et LAMPADAIRES DE COMMUNE (78 : 11 613 mâts le long des rues habitées) enregistrés ; positions estimées.

01.01 16 h : AVENUE DE LA GARE enregistrée (75 : 541 baies, 30 enseignes de commerces OSM ; dimensions estimées) et TRÉMIES (76 : 24 escaliers et garde-corps dans les creux du relief près de la gare, formes estimées ; quelques talus du relief restent visibles).


01.01 15 h 13 : CIMETIÈRES et PYLÔNES ENREGISTRÉS (72 : 2 901 tombes génériques dans les cimetières OSM, 6 pylônes et mâts ; 1 853 823 073 octets, sha 11f1eb885ac68ca0). La passe « en gros » est faite pour bâtiments, fenêtres, routes et principaux ouvrages ; reste : finitions (façades réelles).

01.01 15 h 08 : HÔPITAL et chantiers ENREGISTRÉS (71_COMPLEMENT : 10 bâtiments en chantier sans volume + passerelle rouge sur l'autoroute, hauteurs estimées ; 1 848 741 478 octets, sha 50b0aaa5d020223e). Essai en cours : cimetières et pylônes (72).

01.01 15 h 00 : ARBRES de l'aéroport retirés et ENREGISTRÉ (nettoyer_pistes.py, feu superviseur conditionnel) : 258 arbres/buissons isolés et 61 morceaux d'arbres de forêt, gardés dans la collection masquée ARBRES_RETIRES (rien détruit). 1 848 491 404 octets, sha 338069757cb538de. Prochain trou : extension de l'hôpital (chantier sur la photo, pas de volume).

01.01 14 h 26 : FENÊTRES de toute la commune ENREGISTRÉES (1 853 338 742 octets, sha ba53a6a9c6226d94, pic 9 565 Mo). Retrait : supprimer 70_FENETRES_COMMUNE. Feu permanent superviseur élargi à toute nouvelle collection sans modification.

01.01 14 h 25 : campus ENREGISTRÉ (14 h 21, 1 774 938 256 octets, sha 86a8d0193ce3bc58). NOUVELLE CONSIGNE de l'auteur : d'abord toute la ville en gros, finitions ensuite. Essai facades_commune.py : 617 869 fenêtres hors du centre (vue Bramois bonne), feu demandé.

01.01 14 h 10 : FAÇADES campus (campus_facades.py) : Industrie 21 et 23, peau bronze à montants verticaux et fenêtres hautes posée devant les volumes (rien de modifié), essai rendu bon (C12, C13). Retrait : supprimer 69_CAMPUS_FACADES. Trame, teinte, étages estimés.

01.01 14 h : avis ChatGPT (conversation « Plan Blender Sion ») : 1) façades réelles de Cour de Gare puis du campus, bâtiment par bâtiment, bâtiment pilote le plus visible, contrôle sur photos ; 2) avenue de la Gare ; 3) toits du centre ; 4) périphérie en commençant par Vissigen. Campus : photos RdA-CH CC BY 2.0 (industrie/) : métal bronze à montants verticaux serrés, fenêtres hautes.

01.01 13 h 30 : POSE rue de l'Industrie (pose_industrie.py) : 32 bacs relevés sur SWISSIMAGE 10 cm, essai rendu bon (C12), ENREGISTRÉ à 13 h 32 (1 774 399 489 octets, sha 022b5ff1946f6eee, pic 11 598 Mo). Retrait possible : supprimer la collection 68_POSE_INDUSTRIE. Les deux grands immeubles voisins ont des façades génériques : à reprendre.


01.01 12 h 43 : KIT 2 (kit_jardin.py) : bacs turquoise plantés (rue de l'Industrie, RdA-CH CC BY 2.0), pot géant rouge, arbre avec grille, colonne d'affichage, bornes à chaînes, lanterne ancienne, candélabre 3 globes, banc incliné, massif du rond-point (J. Korom). Dimensions ESTIMÉES, essences non identifiées. ENREGISTRÉ à 12 h 46 (1 774 327 198 octets, sha c158d615ddb514e0, pic 9 232 Mo). Reste à faire : poser les deux kits dans les vraies rues.

01.01 12 h 45 : KIT DE RUE (06_SCRIPTS/kit_rue.py), méthode du skill blender-batiments-modulaires : bouche d'égout « Ville de Sion », banc fonte et bois, lampadaire à losanges, potelet, corbeille, plaque de rue (texte modifiable), bordure 2 m, trottoir 2×2 m. D'après photos J. Korom (CC BY-SA 2.0, à créditer), dimensions ESTIMÉES. Planche vue ; ENREGISTRÉ à 12 h 41 dans SION_3D (66_KIT_RUE, 8 modules hors rendu ; 1 768 476 110 octets, sha e7858a90c098da3c ; pic 9 303 Mo).

01.01 12 h : Tourbillon (point 6) vérifié en lecture seule : dessus de la maquette contre swissSURFACE3D, écart médian 0,17 m sur 529 m². La grande partie bâtie au sud-est concorde ; aucune hauteur modifiée. Écarts restants : murs minces (raster 0,5 m) et tour ouest : faux écart (sans toit ; murs à 657,8 m, le sol à 653,7 m donne le niveau de la terrasse, comme le relevé).

scanvan.zip supprimé avec accord (17,5 Go libérés) ; dossiers extraits conservés. Blender débloqué.

01.01 11 h 20 : végétation réelle préparée SANS Blender (arbres_surface.py → 07_SUIVI/arbres_surface.json) : hauteur surface moins terrain, emprises OSM écartées. Vérifié à l'image sur une seule fenêtre (cathédrale/Planta) ; faux positifs de la place de la Planta écartés ; ailleurs non contrôlé. La mensuration officielle téléchargée ne couvre pas la commune de Sion.

01.01 10 h 40 : Blender BLOQUÉ, 27 Go libres (règle du jour : plus de 30 Go). Aucun nettoyage fait. scanvan.zip (17,5 Go) : suppression à décider par l'auteur.

01.01 08 h 57 : toits photo du centre ENREGISTRÉS (53 161 faces, SHA 5ec21c2d2aca4c9c, 1 766 699 820 o ; copie inchangée) et contrôlés (C10, pic 14 058 Mo : marge faible sur les grandes vues). Alignement photo/toit non vérifié de près. « © swisstopo » obligatoire sur tout rendu publié.

01.01 08 h 49 : accès sud de la gare ENREGISTRÉ (SHA d6b39ceb852099c6) et contrôlé ; question Three.js posée à ChatGPT (conseil : Blender pour la ville, Three.js pour le jeu web). Suite : toits photo du centre.

01.01 08 h 29 : carrefour Porte-Neuve ENREGISTRÉ (code 0, 1 766 552 862 o, SHA f5db5135cf43748e ; copie inchangée 5d800aa8139b7ab7) et contrôlé (C5). Les bordures manquent sur le rendu de contrôle car il n'inclut pas 39_BORDURES_LIGNES. Reste un creux à gauche près du bâtiment. Suite : accès sud de la gare.

Porte-Neuve, essai réussi (lisser_rue.py, sol aplani + chaussée continue, pic 13 350 Mo) : nettement plus lisse, il reste un creux à gauche près du bâtiment. Enregistrement en attente du feu superviseur.

01.01 08 h 15 : masquage des champs unis ENREGISTRÉ (vérifié). Les choix d'ordre des travaux passent désormais par un avis de ChatGPT. ChatGPT, consulté : A) rue Porte-Neuve / Ritz, puis C) gare, puis B) toits. Méthode : profil de route lissé, chaussée continue, terrain raccordé sur 2 à 4 m, anciens rubans masqués.

Essai « sans aplats » RÉUSSI (01.01, masquer_aplats.py : 5 objets VILLAGE masqués, pic 11 542 Mo) : la photo aérienne réapparaît autour de l'aérodrome et d'Alaïa Bay. Pas encore enregistré : accord de l'auteur demandé.

CONTRÔLE du fichier enregistré (01.01, 8 vues, pic 15 045 Mo sur 16 000, rien enregistré) : les 7 collections et les 33 sols sont présents. Les 0 doublon sur 18 et 54 sont attendus (même résultat à l'essai, tout venait de 03). Défauts vus : grands aplats de champs OSM qui cachent le nouveau sol (aérodrome, Alaïa Bay) ; sol bosselé et rubans de route rue Ritz / Porte-Neuve ; accès sud de la gare. En attente de la réponse de l'auteur.

ENREGISTRÉ le 01.01 à 06 h 52 (accord « Tout » de l'auteur, feu superviseur) : les sept passages en code 0 — murs, rues, stade, Planta, gare, Alaïa Bay/Mont d'Orge, sol (33 tuiles). SION_3D.blend = 1 766 438 013 octets. La copie d'avant reste dans SION_3D.sauvegarde.blend jusqu'à ce que l'auteur ait vu le résultat. À vérifier : 0 doublon retiré sur les ruines (54 et 18) au dernier passage ; rendu de contrôle pas encore fait.

Essai du sol RÉUSSI (tuile 2591-1118, pic 10 045 Mo, 2 vues) : piste, champs et parkings nets. Les anciens rubans de routes posés dessus font des taches sur l'autoroute : à masquer ou retirer avec le nouveau sol. Rien enregistré.

Sol : 33 tuiles aériennes à 0,5 m faites (`03_GEODATA/Orthophotos_actuelles/tuiles_05m`, 52 Mo, © swisstopo) et script `sol_05m.py` écrit pour les poser (essai d'abord sur la tuile 2591-1118, Alaïa Bay). Jamais lancé dans Blender.

État après correction : Mont d'Orge propre (295 faces de volumes officiels retirées, plus de volumes roses). Planta : 32 candélabres retirés (les 62 étaient des blocs de mât). Gare, accès sud : un peu mieux mais toujours irrégulier au bord sud. Rien enregistré ; pas de nouvelle série sans la réponse de l'auteur (superviseur).

Ensuite : l'auteur a dit « Continue » (rien sur l'enregistrement). Corrigé hors Blender, à essayer avec un feu : ruines de Mont d'Orge (volumes et fenêtres génériques retirés autour des murs ; aucun bâtiment OSM à moins de 8 m), accès sud de la gare (profil sud en enveloppe haute, ESTIMÉ, et jupe sous le bord), comptage des candélabres de la Planta.

État à 19 h 15 : tous les essais prévus sont faits, rien enregistré. Alaïa Bay (bassin, jetée, passerelle, mâts) et Mont d'Orge réussis (code 0, pic 11 590 Mo) ; à Mont d'Orge, des volumes roses restent collés aux murs (bâtiments déjà dans la maquette, à vérifier). Murs du Grand-Pont : 0 mur encore fautif sur 830 bâtiments (avant : 7568 murs dans 364 bâtiments), n° 42 réparé, 24 devantures posées (pic 12 305 Mo). Des bâtiments amincis sont dans l'emprise de la gare : à contrôler en image avant d'enregistrer. En attente de la décision de l'auteur, aucune nouvelle série.

État à 19 h : essai de la Planta RÉUSSI (code 0, pic 13 359 Mo, 3 images) : pelouses, arbres mesurés, couverts à pyramides de verre, place de jeux, candélabres. À vérifier avant d'enregistrer : 62 pieds de candélabres posés au jugé retirés (le compte inclut peut-être des morceaux séparés) ; dallage rose en marches d'escalier sur ses bords (57_PLANTA). Gare, vue sud (pic 13 297 Mo) : sol refermé au nord ; côté sud le muret et le sol restent ondulés et ouverts dessous (le profil relevé descend dans la fosse), à corriger. Rien enregistré.

PAUSE LEVÉE (relayé par superviseur), session passée sur Sonnet. Relancés : Planta puis gare vue sud, sans rien enregistrer. Rappel de 20 min remis. Toujours à faire : Alaïa Bay et Mont d'Orge, murs du Grand-Pont (nouveau feu).

PAUSE à 18 h 55 (demandée par l'auteur, transmise par superviseur). Aucun Blender en cours, rien enregistré, rappel de 20 min arrêté.
À la reprise, avec un feu de superviseur pour chaque essai :
1. `iles_mont_orge.py` vues IB_ensemble,IB_passerelle,MO_ensemble : jamais lancé, il attendait son créneau.
2. `planta_v2.py` (3 vues) : lenteur corrigée, à relancer ; lire les nombres « RAPPORT doublons ».
3. `gare_v2.py` vue GA_sud, option percer : revoir le sol le long de l'accès sud.
4. `controle_grand_pont.py` epaisseur devantures, vues DV_n6,DV_delice : murs à 1 cm, jamais essayés.
5. Réponse de l'auteur attendue : enregistrer le stade et les 90 objets de rue (copie vérifiée d'abord) ; supprimer ou non `scanvan.zip` (17,5 Go).
6. Relancer le rappel de 20 min ; 148 photos restantes à reprendre plus lentement ; prochain commit à 21 h 40.

État à 18 h 50 : essai de la gare RÉUSSI (code 0, pic 13 222 Mo, 3 images, rien enregistré) ; bande de sol ajoutée ensuite le long des murs de l'accès sud, où le terrain était creusé trop large (à revoir en image). Haut du mur sud de l'accès ondulé : il suit le relevé, à contrôler sur photo. Essai de la Planta arrêté au bout de 6 min : une ligne relisait toute la scène à chaque lampadaire ; corrigée, à relancer avec un nouveau feu. Alaïa Bay et Mont d'Orge, puis murs du Grand-Pont : essais en cours. Photos libres : 513 téléchargées sur 661 ; Wikimedia a répondu « trop de demandes », le script s'est arrêté seul, 148 restent (liste dans ECHECS.csv), à reprendre plus tard et plus lentement.

État à 18 h 40 : trois nouveaux scripts écrits et contrôlés par un second agent, jamais lancés dans Blender : `gare_v2.py` (quai central à sa vraie longueur, marquises, trémies, horloges), `planta_v2.py` (pelouses, arbres mesurés, couverts, candélabres), `iles_mont_orge.py` (Alaïa Bay, ruines de Mont d'Orge). Feu demandé à superviseur pour les essayer sans rien enregistrer, ainsi que la nouvelle version des murs du Grand-Pont.

État à 18 h 30 : essai du stade RÉUSSI (code 0, pic 12 377 Mo, 3 images, rien enregistré) : lettres SION lisibles, sièges aux couleurs des photos, pelouse plate (490,05 m), toits et panneaux solaires en place. Manquent : 3e niveau de sièges de la tribune principale, portails jaunes, clôtures, « le NORD », façade arrière. Accord de l'auteur demandé pour enregistrer le stade et les 90 objets de rue.

État à 18 h 28 : essai des rues RÉUSSI (code 0, pic 12 749 Mo, 3 images, rien enregistré). Cause de la coupure à 17,4 Go confirmée : deux calques complets étaient rendus en plus du calque allégé. Vu sur les images : feux, mâts à crosse, lanternes et globes bien posés. À corriger, défauts plus anciens du sol : chaussée absente au carrefour du Ritz (terrain nu), marquages en taches et lampadaire à globes au bord ou sur la chaussée rue de Savièse (position mesurée : c'est le ruban de route qui est à vérifier), abri de bus sur un seul poteau. Stade : essai en cours.

État à 18 h 20 : trois relectures reçues, corrections faites. (1) Allègement des essais : le calque rendu n'était sans doute pas celui qu'on allégeait (cause probable de la coupure à 17,4 Go), corrigé dans `details_villages.py`. (2) Stade : caméra qui visait le ciel, cylindre 21 m ramené à 15,9 m mesurés, bosse de terrain dans la pelouse aplanie. (3) Rues : anciens lampadaires mieux reconnus, mâts sans crosse à la bonne hauteur. (4) Murs : épaisseur 0,01 m, réglage des angles, refus d'enregistrer si un mur déborde encore ; stores en double aux n° 6 et 14 retirés. Essais rues puis stade lancés avec le feu de superviseur, rien enregistré. Consigne superviseur : trois agents au plus après les neuf en cours.

État à 18 h 10 : nettoyage des bouts de volets du n° 42 ajouté à `essai_devantures_gp.py` (pas encore essayé dans Blender). Photos : reprise lente des images approuvées manquantes (223 à la dernière passe), 15 s entre deux demandes, arrêt après 2 refus. Pas de commit dû avant 18 h 50.

État à 18 h 07 : n° 42 RÉPARÉ EN ESSAI (vu sur image : fenêtres, volets, vitrine et porte visibles) avec les murs amincis à 0,03 m sur 364 bâtiments ; il reste 113 murs qui débordent dans 48 bâtiments, et des bouts de volets coupés au-dessus des vitrines du n° 42. Rien enregistré : accord de l'auteur demandé pour enregistrer murs et devantures. Essais allégés des rues et du stade : accord de l'auteur demandé.

État à 18 h 03 : recompte de la ville avec la mesure corrigée : 7568 murs sur 317 227 débordent vers l'extérieur, dans 364 bâtiments sur 830. Retourner ces murs en laisse 3669 : abandonné. Nouvelle correction écrite, pas encore essayée : épaisseur ramenée de 0,40 à 0,03 m sur ces bâtiments seulement (réversible, maillage intact). Rien enregistré.

État à 18 h 00 (suite) : cause du n° 42 PROUVÉE sur la géométrie extraite : mur orienté à l'envers, donc épaisseur de 0,40 m vers la rue (mur dessiné à x = -20,29, rendu à -20,69 en y = 397) ; les fenêtres existent derrière (7 colonnes, 3 étages). La mesure de 18 h 00 le manquait car elle jugeait ce mur du mauvais côté (bâtiment ouvert à l'arrière) : ses chiffres pour la ville (3872 murs) sont donc à refaire. Mesure corrigée, testée hors Blender sur cette façade : elle repère le mur du n° 42. Correction pas encore essayée dans Blender. Rien enregistré.

État à 18 h 00 : CORRECTION : l'épaisseur du mur n'explique PAS la façade nue du n° 42 (mesure mur par mur : aucun mur fautif à moins de 30 m). Cause toujours inconnue ; extraction de la géométrie écrite (`extrait_n42.py`), feu demandé. Défaut réel mais séparé : 3872 murs sur 246 983 débordent vers l'extérieur, dans 301 bâtiments sur 830 ; la correction essayée en laisse 1575, donc pas prête. Rien enregistré.

État à 17 h 57 : terrasse et devanture du n° 13 (Croix Fédérale) vues et bonnes. N° 42 toujours nu : la première correction des murs comparait les boîtes des bâtiments et ne voyait pas ce mur (21 bâtiments trouvés sur 830, 10 corrigés en essai). Nouvelle version mur par mur écrite, pas encore essayée. Rien enregistré.

État à 17 h 55 : essai des rues arrêté par le garde mémoire (17,4 Go) avant la première image ; stade non lancé ; plus de relance de ces deux scripts sans l'accord de l'auteur. Version allégée écrite (zone de 120 m, objets non rendus retirés de la mémoire, enregistrement bloqué dans ce mode), pas encore essayée. Relevé EPFL / HES-SO : son altitude penche (de -1,8 à +6,3 m le long du parcours, comparée à swissALTI3D) ; les objets prennent donc leur position en plan du relevé et leur hauteur du sol de la maquette. En file avec feu superviseur : `epaisseur_sens.py`, puis 2 vues du Grand-Pont. Rien enregistré.

État à 17 h 50 : cause supposée du n° 42 (écartée à 18 h 00) : l'épaisseur de mur (0,40 m) part vers la rue et recouvre fenêtres et devanture (mur dessiné à x = -19,9, rendu à -20,3). Correction écrite pour toute la ville (`06_SCRIPTS/epaisseur_sens.py`), pas encore essayée, feu demandé. Correction du masquage lent confirmée : 42 001 objets masqués, le contrôle complet du n° 42 a pris moins de 3 min. Essai des rues en cours, stade ensuite. Rien enregistré.

État à 17 h 47 : premier essai des rues arrêté par moi après 14 min sans image (erreur dans ma correction de `details_villages.py`, corrigée, pas encore essayée). 29 objets bas ajoutés depuis le relevé EPFL / HES-SO (13 bornes, 8 arceaux à vélos, 7 conteneurs, 1 banc de pierre), soit 85 objets ; positions mesurées, formes et diamètres estimés d'après les photos. Fenêtres du n° 42 : pas enfoncées de plus de 2 cm dans le mur, cause encore à trouver (`diag_vue_n42.py`). File : n° 42, puis rues, puis stade ; dernière relance du jour pour rues et stade sans avis de l'auteur. Images : 301 en local, 223 refusées par Wikimedia (trop de demandes), à reprendre plus lentement. Rien enregistré.


État à 17 h 25 : 56 objets de rue réels mesurés dans le relevé EPFL / HES-SO (avenue Ritz, Mathieu-Schiner, la Tour, Savièse), script `06_SCRIPTS/rues_scanvan.py` prêt, essai en attente de créneau ; il retire les lampadaires posés au jugé sur ce parcours. Rien enregistré.

État à 17 h 10 : devantures du Grand-Pont corrigées à la Grenette, façade du n° 42 à réparer avant l'enregistrement ; nouveau stade écrit (`06_SCRIPTS/stade_v2.py`), essai en attente de créneau. Éléments à photographier : 20 sur 60 (`catalogue_assets/RAPPROCHEMENT_60_2026-12-31.csv`).

Plan quartier par quartier : images libres listées, accord de l'auteur, téléchargement, fiche du quartier, mise à jour de la carte ; ce qui reste vide va sur la liste du relevé.

En cours : liste des images libres à télécharger (accord nécessaire), alentours, montagnes, golf et chantiers, vidéos de drone.

## Carte par quartier
![Carte](../images/carte_zones.jpg)

Vert : le plus avancé. Orange : en partie. Rouge : volumes seulement. Refaire avec `06_SCRIPTS/carte_zones.py`.
Tous les quartiers ont une fiche (`veille/`) :

| Fiche | Quartiers | À retenir |
|---|---|---|
| ZONES_OUEST | St-Guérin, Ancien Stand, Blancherie, Potences, Corbassière, Ronquoz | église St-Guérin bien documentée ; façades presque inconnues aux Ronquoz |
| ZONES_EST | Vissigen, stade, Grand et Petit-Champsec, Maragnénaz | cylindre rose du cours Roger Bonvin à vérifier ; immeubles 2023-2026 |
| ZONES_VILLAGES | Bramois, Uvrier, Turin, Salins, Les Agettes | Salins (2013) et Les Agettes (2017) sont dans la commune ; photos manquantes |
| ZONES_NORD_SUDOUEST | Platta, Gravelone, Sitterie, La Muraz, Valère, Châteauneuf, aéroport, Pont-de-la-Morge, Îles | Îles puis Châteauneuf à modéliser en premier |

## Lieux à couvrir
`veille/ELEMENTS_A_REPRODUIRE_2026-12-31.md` (liste et sources ouvertes). Plus gros manques : intérieurs publics, détail du stade, passages sous voies de la gare, passants et véhicules.

## État du modèle

| Partie | État | Manque |
|---|---|---|
| Terrain, photo aérienne, Rhône, rail, aéroport, vignes, forêts | fait | netteté hors secteur fin |
| Bâtiments de la commune | volumes posés | hauteurs en partie approximatives, immeubles récents |
| Monuments | premier passage | détails sculptés |
| Grand-Pont : fontaine du Lion | V2 enregistrée le 31.12 | cotes estimées |
| Grand-Pont : devantures | essai en cours, non enregistré | accord après images |
| Mobilier, marquages, lampadaires, arbres | posés | positions approximatives |
| Unreal | essais d'import | suite à faire |

## Recherches (dossier `veille/`)

| Sujet | Fiches |
|---|---|
| Rue du Grand-Pont | GRAND_PONT_FACADES_2026-12-31 |
| Autres rues et places | VILLE_RUES_PLACES_2026-12-31, VILLE_ELEMENTS_2026-12-31, DETAILS_SION |
| Quartiers hors centre | VILLE_QUARTIERS_2026-12-31, VILLE_IMAGES_LACUNES_2026-12-31 |
| Bâtiments récents, chantiers | BATIMENTS_RECENTS_2026-12-31 |
| Fontaines | FONTAINES_2026-12-31 |
| Tourbillon, stade | TOURBILLON_2026-12-31, STADE_TOURBILLON_2026-12-31 |
| Réseaux sociaux | RESEAUX_SOCIAUX_2026-12-31, RESEAUX_2026-12-28 |
| Vidéos et photos | DOSSIER_VIDEOS_SION, REFERENCES_VIDEOS, PHOTOS_LIBRES_QUARTIERS_2026-12-31, PHOTOS_1946_SION |
| Sources officielles, inventaire | SOURCES_OFFICIELLES, INVENTAIRE_COMMUNE, REFS_2026-12-25 |
| Outils et méthodes | OUTILS, OUTILS_FACADES, OUTILS_METHODES_2026-12-31, GIT_ET_SKILLS_2026-12-26, MODELES_ET_DETAILS_2026-12-24_CHOIX |
| Photos à prendre sur place | GUIDE_TERRAIN |

## Photos de référence (dans le projet, non publiées)
- `01_REFERENCES/photos_libres_quartiers_2026-12-31/` : environ 263 photos libres, auteurs et licences dans les `SOURCES.csv`.
- Autres dossiers : photos de façades, d'ouvrages, de terrain, historiques et modernes.

## Résultats du 31.12, fin de matinée

| Rapport (`veille/`) | À retenir |
|---|---|
| CENTRE_FACADES_2026-12-31 | étages et commerces par numéro (Lausanne, Conthey, Midi, Planta) ; section 7 : vues de Porte-Neuve et Remparts trouvées (droits réservés, inspiration seulement), photos à prendre listées ; numéros à revérifier |
| GARE_2026-12-31 | quai 1 : 336 m, quai central : 443 m (trop court dans le modèle) ; horloges et entrées de passages absentes |
| COMPTES_VILLE_HASHTAGS_2026-12-31 | fiches « Acclimatasion » (travaux 2024-2025 datés), album « Sion aujourd'hui » ; hashtags derrière une connexion |
| BATIMENTS_MANQUANTS_2026-12-31 | manquent surtout campus santé, extension de l'hôpital, Préjeux 29-45, Casernes 59 et 61 (à confirmer dans le .blend) |

## Prochains ajouts possibles au modèle (rien fait, accord avant enregistrement)
1. Devantures du Grand-Pont (essai en cours).
2. Quai central à 443 m, horloges, entrées des passages.
3. Bâtiments manquants.

## Missions lancées à 11 h
| Mission | Rapport |
|---|---|
| Reste des lieux et vues aériennes | inventaire complété |
| Golf, chantiers, hôpital | GOLF_CHANTIERS_HOPITAL_2026-12-31 |
| Montagnes et horizon | MONTAGNES_HORIZON_2026-12-31 |
| Vidéos de drone | VIDEOS_DRONE_2026-12-31 |

## Règles des recherches
Pages publiques lisibles sans compte ; pas de collecte automatique, pas de capture Google, aucune donnée sur des particuliers ; téléchargement seulement avec accord. Crédits des rendus : © swisstopo, © OpenStreetMap contributors (ODbL).

## Commits (toutes les 3 heures)
- commit 2026-12-31 09:45
- commit 2026-12-31 12:50
- commit 2026-12-31 15:50
- commit 2026-12-31 18:40
- commit 2026-12-31 21:45
- commit 2027-01-01 06:55
- commit 2027-01-01 10:09
- commit 2027-01-01 13:08
- commit 2027-01-01 15:59
- commit 2027-01-01 18:50

## 01.01 21 h 30 : FINITION v1.0 (plan ChatGPT, 07_SUIVI/PLAN_V1.md)
Audit (07_SUIVI/audit_v1.json) puis : 130 arbres mal placés rangés dans ARBRES_RETIRES ; 105_MURS_CENTRE (42 murs, hauteurs estimées) ;
106_VOLUMES_MANQUANTS (22 bâtiments ; première version posait des blocs sur Tourbillon et le stade, corrigée) ; 107_ECLAIRAGES
(matin, midi, soir, nuit : texte « eclairages.py » dans le fichier, positions de soleil estimées, image carte/ECLAIRAGES_v1.jpg).
Vérifiés : balcons (sous les avant-toits ; au plus 4 % noyés dans un voisin, sans effet visible), chemins en hauteur (talus,
passages dénivelés ; un raccord abîmé vers scène 175/-846), aucun objet sans matériau ni image introuvable.
- commit 2027-01-01 21:48

01.01 soir : audit visuel (3 vues × 18 quartiers) fait. Défaut trouvé : hors du centre, fenêtres en double (matériau des murs
+ calque 70_FENETRES_COMMUNE). Correction testée (masquer le calque 70), enregistrement en attente du feu superviseur.

01.01 23 h : COMPLÉMENTS tirés des données déjà présentes (complements_v11.py) : 108_AEROPORT_MARQUAGES (piste, 182 voies, 24
héliports ; le seuil et le numéro viennent de la photo), 109_HANGARS_PORTES (26, estimées), 110_JARDINS_PARCS (516 arbustes dans
67 jardins et parcs hors centre, estimés), 111_BOITES_LIVRES (7, positions OSM). Ponts : six principaux contrôlés. Toits du centre :
contrôle à l'image non fait (garde mémoire, 17 Go).

01.01 23 h 35 : 112_PLAQUES_RUES et 113_NUMEROS_MAISONS enregistrés. Version 1.0 close (07_SUIVI/ARCHIVE_V1.md). Les données
déjà présentes sont pratiquement épuisées : la suite demande de nouvelles requêtes OpenStreetMap (accord de l'auteur) ou des photos.
- commit 2027-01-02 00:48

02.01 00 h 56 : 129 numéros de maison (doublons retirés), 2 hauteurs mesurées au LiDAR sur 106.
02.01 01 h 05 : vue des toits du centre retentée avec moins de couches, encore coupée par la garde (16,4 Go) ; toits du centre non vérifiés de près.
- commit 2027-01-02 03:48
- commit 2027-01-02 07:08

02.01 07 h 35 : téléchargement autorisé par l'auteur (OpenStreetMap : 1249 commerces, arrêts, feux, abris ; 03_GEODATA/OSM_poi_2027-01-02).
115_ENSEIGNES_COMMUNE : 600 devantures avec le vrai nom (24 sans mur libre), 116_ABRIS : 1. Défaut trouvé et contourné : 383 des
405 vitrines génériques de 38_DETAILS_RUE regardaient vers l'intérieur des murs (invisibles) ; remplacées côté rue pour les commerces nommés.
Feux et arrêts de bus étaient déjà tous modélisés.
- commit 2027-01-02 10:08

02.01 10 h 45 : 117_TERRASSES (124 tables, établissements notés en terrasse) et 118_CROIX_PHARMACIES (13) enregistrés ; dossier rangé (RANGEMENT.md).

02.01 : 119_HAIES_CLOTURES (444 haies, 29 clôtures), 120_GOLF (160 éléments), 121_PETITS_OUVRAGES (53) enregistrés ; 5 arbres retirés des greens (rangés, pas détruits).

02.01 11 h : carte à jour (commerces et haies ajoutés par zone). Planta contrôlée partiellement : vue de la place impossible (mémoire, 3 essais) ; dans une rue proche, des fenêtres du rez passent sous le sol (à vérifier). Reste orange.

02.01 midi : Stade de Tourbillon contrôlé (3 vues) : stade conforme à la photo depuis Tourbillon, passé au vert sur la carte (rayon 180 m, estimé). Reste : parcelle en terre peinte en rouge (feu demandé), tour et pavillon non modélisés.

02.01 : parcelle OSM 239883997 près du stade repeinte en terre (79_TERRAINS_SPORT ; ancien matériau « SPORT resine rouge », pour revenir en arrière).

02.01 : Grand-Champsec : 37 sapins retirés du chantier (rangés) ; 122_TOITS_CHAMPSEC (254 panneaux sur le parking, 9 verrières, positions relevées sur SWISSIMAGE).

02.01 : 18 photos libres ajoutées (01_REFERENCES/refs_zones_2027-01-02, SOURCES.csv par quartier). 123_FACADES_CHAMPSEC : parking de l’hôpital (lames bois) et hôtel ibis d’après photo, enregistré. Grand-Champsec reste orange : hôpital et campus sans photo de près.
