# Sion 3D — Avancement

## Règles de travail
- **Un seul fichier de travail : `05_BLENDER/moderne/SION_3D.blend`.** Pas de nouvelles versions ni de copies.
- Un script n'enregistre qu'à la toute fin : s'il échoue, le fichier reste comme avant.
- Ce journal est complété après chaque étape. Le plan détaillé est dans `PLAN_SION_3D.md`.

## État
| Étape (secteur Valère / Tourbillon / vieille ville) | État |
|---|---|
| 1. Bâtiments redressés et posés au sol | Fait (17.12) — `06_SCRIPTS/corriger_batiments_v04.py` |
| 2. Terrain 1 m + photo 10 cm | Fait — `06_SCRIPTS/construire_secteur_v05.py` |
| 3. Chemins, escaliers, ponts | Fait — `06_SCRIPTS/construire_chemins_v06.py` |
| 4. Monuments | Premier passage fait : Valère, Tourbillon, Majorie, Tour des Sorciers, deux églises |
| 5. Toits et façades | Fait : toute la commune en couleurs, fenêtres dans le secteur |
| 6. Détails | Fait : arbres, eau, lampadaires, drapeau |
| 7. Rendu et visite | Images faites (`07_SUIVI/rendus/`) ; vidéo en cours (`07_SUIVI/SION_visite.mp4`) |

## Journal
- 17.12 — 685 objets bâtiments sur 830 étaient sous le sol : corrigé.
- Étape 2 — 306 Mo swisstopo dans `03_GEODATA/Secteur_fin/` (© swisstopo). Ne pas déplacer ce dossier.
- Étape 3 — 83 km de chemins ; largeurs, pavés et escaliers estimés.
- Passage au fichier unique `SION_3D.blend` à la demande de l'auteur.
- Valère : pierre, toits, 189 ouvertures et créneaux sur les volumes officiels (`06_SCRIPTS/detailler_valere.py`).
  Ancien modèle en doublon masqué. Horloge retirée (mal placée).
- À revoir : créneaux sur trop de murs ; fenêtres et couleurs approximatives.
- Tourbillon (E 2594469) a déjà l'habillage pierre et créneaux (collection `15_TOURBILLON`), fait par
  erreur de ciblage ; l'ancien modèle Tourbillon s'y superpose encore : à trier.
- Les 8 anciens fichiers Blender (2,4 Go) ont été supprimés à la demande de l'auteur. Les scripts v04 et v05 partaient de ces fichiers : ils restent comme historique, non relançables.
- Ville complète (`monuments.py`, `facades.py`, `nature_mobilier.py`, `lumiere_visite.py`, `retouche1.py`, `retouche2.py`).
  38 626 volumes colorés, 146 645 vitres et 2 567 portes, environ 146 000 arbres, Rhône, 126 lampadaires.
- 667 volumes sans terrain dessous rangés dans la collection masquée `20_HORS_TERRAIN_MASQUE`.
- Calculs : toujours par `06_SCRIPTS/blender.sh` (file superviseur, run_guarded.sh).
- Limites : couleurs et fenêtres inventées (pas les vraies façades) ; arbres et eau devinés d'après les photos ;
  monuments reconnaissables mais non sculptés (pas d'horloge, ni de rosaces).
- Vidéo de visite arrêtée à la demande de l'auteur (41 images gardées, `06_SCRIPTS/video.sh` pour reprendre).
- Détails d'après photos Wikimedia Commons (`details_monuments.py`) : cathédrale (arcades, horloge, créneaux, contreforts),
  Tour des Sorciers, Saint-Théodule (façade, rosace, portail), Hôtel de Ville (façade, horloge astronomique, dôme).
- Rues de la vieille ville : vitrines, stores, corniches (`rues_vieille_ville.py`). Commerces inventés.
- Suivi en images et mini-vidéo : `07_SUIVI/avancement/` (mise à jour avec `maj.sh`).
- À faire ensuite : Majorie, place de la Planta, maisons à arcades du Grand-Pont, Valère (horloge, détails).
- Majorie (pierre brute, petites fenêtres), Palais du Gouvernement et place de la Planta (volets rouges, fronton, mâts,
  candélabres), maison à arcades Grand-Pont 4 (`majorie_planta_casino.py`). Détails approximatifs, d'après photos.
- Session séparée « Veille vidéos et outils Sion 3D » : résultats attendus dans `07_SUIVI/veille/`.
- À faire ensuite : intégrer les apports de la veille, Valère (détails), fontaines, terrasses, gare.
- Apports de la veille (`apports_veille.py`) : fontaines (place des Théâtres, Grand-Pont), statues de la Planta, terrasses
  (arcades, Tanneries), saule, borne K72. Positions tirées des coordonnées de la veille
  (approchées, à vérifier sur place) ; la fontaine du Grand-Pont est placée au jugé.
- Pas encore faits : (porche refait depuis), Sionne à ciel ouvert, Maison du Chapitre, rue de Lausanne 21-23, lettres « SION », cour à galeries.
- Objectif et liste des manques : `07_SUIVI/PLAN_OBJECTIF.md`. Audit en parallèle : `07_SUIVI/audit/`.
- Sionne à ciel ouvert (`sionne_chapitre.py`, tracé swissTLM3D, terrain creusé, hauteur d'origine gardée) et Maison du Chapitre.
  Corrigé : les contreforts et vitraux de la cathédrale débordaient sur la Maison du Chapitre.
- Rue de Lausanne 21/23, place des Théâtres, rues Saint-Théodule, de l'Église, des Châteaux, bancs de la Planta,
  bassin de la cathédrale (`lieux_vieille_ville.py`, onze façades). Formes approximatives, positions à vérifier.
- `blender.sh` a un verrou : un seul calcul à la fois entre les sessions.
- Audit (`07_SUIVI/audit/AUDIT.md`) : corrections lancées (`corrections_audit.py`), détail dans `07_SUIVI/audit/SUITE_DONNEE.md`. Crédit « © swisstopo » ajouté à `rendre.py` ; les anciennes images de
  `07_SUIVI/rendus` sont refaites (`rendus_tous.py`).
- Le tracé de la Sionne vient du service en ligne swisstopo (réseau des eaux), recopié en dur dans `sionne_chapitre.py`.
- Quartier au sud de la cathédrale (9 volumes approximatifs), toits gris, statue Saint-Théodule, entrée du tunnel,
  lettres « SION », balcons et drapeaux du Grand-Pont (`balcons_drapeaux.py`). Positions approximatives.
- Erreur corrigée : un essai sur les volumes flottants avait déformé des toits ; hauteurs restaurées depuis les tuiles
  d'origine (`restaurer_hauteurs.py`, contrôle : 0 écart). `corrections_audit2.py` est désactivé.
- Restent : volumes flottants (n° 9), rues sous maisons (n° 10), cours à galeries et passages couverts (photos à prendre,
  voir `07_SUIVI/veille/GUIDE_TERRAIN.md`).
- 18.12 : saule des Tanneries refait (rameaux, sans dôme plein), vues rapprochées éclaircies, planche et vidéo à jour.
  Objectif de `07_SUIVI/PLAN_OBJECTIF.md` atteint au sens de ses critères (les points non faits y sont expliqués).
  Vues faibles : `LIEU_st_theodule_gauche` et `droite` (cadrage), `LIEU_eglise_rue_b`.

## 18.12 (suite) — vues mal cadrées
- `rendus_tous.py` : nouvelles caméras pour LIEU_st_theodule_gauche et LIEU_eglise_rue_b (vues surélevées, plus lisibles). Pas encore rendues : le garde-fou a refusé (swap 9,6 Go, seuil 9 Go). À relancer quand le swap baisse :
  `sh 06_SCRIPTS/blender.sh 06_SCRIPTS/rendus_tous.py LIEU_st_theodule_gauche LIEU_eglise_rue_b 07_SUIVI/rendus`
- 18.12 : les 2 vues sont rendues (LIEU_st_theodule_gauche, LIEU_eglise_rue_b), lisibles. Rendu fait avec l'accord de superviseur (règle du jour : swap < 13 Go, mémoire libre ≥ 50 %). Swap 8547 → 8539 Mo, pic mémoire 16,4 Go. File libre après. Le rendu de contrôle d'audit-sion peut passer.

## 18.12 (suite) — couverture de toute la commune
- Inventaire de la scène et 9 vues du dessus : `07_SUIVI/inventaire/` (`COUVERTURE.md`, `zones/`, `zones_osm/`).
- Liste des éléments à représenter par zone, écrite par la session de veille : `07_SUIVI/veille/INVENTAIRE_COMMUNE.md`.
- Téléchargement OpenStreetMap autorisé par l'auteur (17,7 Mo, ODbL, « © OpenStreetMap contributors ») : `03_GEODATA/OSM_commune/` + `SOURCES.json`, script `06_SCRIPTS/telecharger_osm_commune.py`.
- Nouvelle collection `29_OSM_COMMUNE` (`06_SCRIPTS/osm_commune.py`, relançable) : plans d'eau et Rhône, canaux, voie ferrée, 24 clochers (hors vieille ville), ponts avec piles, pistes et aire de l'aéroport, terrains de sport, vignes, forêts (~25 000 arbres), vergers, arbres isolés, tours et cheminées.
- Limites connues : formes simples, positions OSM (±5 à 20 m) ; les polygones d'eau qui sortent du terrain sont écartés ; arbres de forêt en nuage clairsemé ; pas de façades détaillées hors secteur.
- Lancements Blender faits avec `06_SCRIPTS/blender_regle_du_jour.sh` (règle superviseur du 18.12 : swap < 13 Go, mémoire libre ≥ 50 %). Swap stable (8467 Mo).
- 18.12 : Tour des Sorciers : 66 morceaux d'ouvertures enterrés retirés (`06_SCRIPTS/corriger_sorciers.py`). `blender.sh` appelle désormais `blender_regle_du_jour.sh` (sauvegarde : `blender.sh.avant-2026-12-18`). Guide de tournage vidéo ajouté à `GUIDE_TERRAIN.md` (section 6).
- 18.12 : collection `30_TOPONYMES` (296 noms : quartiers, villages, sommets, cours d'eau, bâtiments publics ; OSM ; masquée au rendu par défaut, à activer pour une vue annotée) via `06_SCRIPTS/toponymes_osm.py` ; vue annotée `07_SUIVI/inventaire/VUE_ANNOTEE_COMMUNE.jpg` (`06_SCRIPTS/vue_annotee.py`). Données `toponymes.json` ajoutées à `03_GEODATA/OSM_commune/` (même source et même objet que le téléchargement autorisé).
- 18.12 : 1 878 arbres posés sur l'eau ou la voie ferrée OSM retirés de `19_NATURE_MOBILIER` (`06_SCRIPTS/arbres_sur_eau_rail.py`). Contrôle d'audit : lampadaires et arbres sans défaut ; Tour des Sorciers corrigée ; couverture du quartier manquant 45 → 53 % (témoin 72 %) ; 276 volumes à plus de 1,5 m du sol, dont 29 à plus de 5 m (liste dans `07_SUIVI/audit/AUDIT.md`).
- 18.12 : contrôle visuel des volumes flottants (`06_SCRIPTS/vues_points.py`, images dans `07_SUIVI/inventaire/points/`) : vers (1160,250) ce sont des toits voûtés de halles ou serres (formes réelles, sans parois) ; vers (-257,136) de petites dalles plates qui flottent (terrasses ou auvents, à traiter au cas par cas). Terrains de sport OSM : parcs retirés, vert plus sombre (la grande prairie de la Planta cachait la photo). `29_OSM_COMMUNE` refaite.
- 18.12 : fenêtres de façade par shader (grille 3,4 m × 3 m) sur les 8 matériaux « Mur » des bâtiments, uniquement hors secteur fin (> 1000 m), sans géométrie ajoutée (`06_SCRIPTS/fenetres_facades_shader.py`). Contrôle visuel : `07_SUIVI/inventaire/points/PT_facade1.jpg` et `PT_facade2.jpg` (fenêtres lisibles, bâtiments du centre inchangés). Murs et falaises OSM téléchargés (`03_GEODATA/OSM_commune/murs.json`, 245 éléments : 100 murs de soutènement, 65 murs, 14 murs de ville, 53 falaises, 13 talus), à modéliser ensuite.
- 18.12 : `06_SCRIPTS/murs_osm.py` prêt (collection `31_MURS_OSM` : murs de soutènement, murs, remparts, falaises) mais PAS ENCORE LANCÉ : la règle du jour a refusé 12 fois (charge machine ≈ 30, due au processus système `mediaanalysisd`, pas à Blender). À lancer via `sh 06_SCRIPTS/blender.sh 06_SCRIPTS/murs_osm.py` dès que la charge redescend sous 8.

## 18.12.2026 — Murs OSM posés (collection 31_MURS_OSM)
- murs_osm.py lancé avec succès (durée 49 s, pic mémoire ≈ 9,6 Go, swap inchangé 6,3 Go). Remplace la note « pas encore lancé » plus haut.
- Résultat : 98 murs de soutènement (4 570 m), 21 murs (1 332 m), 53 falaises (7 662 m), remparts 0 (hors secteur) — 9 540 faces. .blend : 1 065 648 021 → 1 066 594 373 octets.
- Contrôle visuel (07_SUIVI/inventaire/points/PT_murs1.jpg, PT_murs2.jpg) : murs et falaises lisibles sur le coteau Valère/Tourbillon, plaine sans défaut. Défaut mineur : certaines falaises en dents de scie (rubans OSM) — à lisser plus tard.
- Le seuil disque de blender_regle_du_jour.sh a été abaissé de 100 à 30 Go par superviseur (Unreal), sauvegarde .avant-disque-2026-12-18.
- © swisstopo · © OpenStreetMap contributors

## 18.12.2026 — Noms de lieux triés (collection 30_TOPONYMES)
- toponymes_osm.py : avions exposés exclus, communes voisines affichées en petit (55 %), noms qui se chevauchent supprimés (priorité aux grands). 296 → 177 noms, enregistré. Toujours masqués au rendu (hide_render).
- Reste : falaises en dents de scie (lissage non fait, besoin d'une vue ciblée), volumes flottants du centre, fenêtres des autres matériaux.

## 18.12.2026 — Volumes flottants (audit n°9)
- Nouveau 06_SCRIPTS/volumes_flottants.py (mesure à blanc, puis « appliquer »). Sur 15 379 groupes de 03_BATIMENTS_OFFICIELS_3D : 408 petits groupes (≤ 300 faces) à 1,5–8 m du sol ont leur base prolongée jusqu'à sol − 0,3 m (9 918 sommets). Laissés : 1 gros groupe (> 300 faces, halles/serres) et 14 groupes à plus de 8 m (ponts/auvents possibles). Enregistré.
- Contrôle visuel PT_flot5.jpg (place près de (−257,136)) : pas de défaut visible ; les structures légères posées sur la place sont désormais ancrées au sol (pieds). À revoir si certains auvents deviennent des piliers pleins.

## 18.12.2026 — Fenêtres : matériau « Batiments — pierre claire »
- fenetres_facades_shader.py étendu (Mur N + Batiments*). 19 037 faces verticales de plus concernées (hors secteur fin, |x| ou |y| > 1000 m). Enregistré. Pas encore vérifié par un rendu dédié.
- Restent sans fenêtres shader : matériaux de monuments (Valère, Tourbillon, église tuf, Detail*), volontairement laissés.
- Contrôle visuel des fenêtres (PT_fen3.jpg, vers (1500,−300)) : rangées de fenêtres lisibles sur les façades des immeubles hors centre, y compris pierre claire. Point faible vu : l'orthophoto au sol est floue hors secteur fin (texture basse résolution). PT_fal1.jpg (centre-nord) : rien d'anormal.

## 18.12.2026 — Falaises lissées
- murs_osm.py : le haut des falaises suit une altitude lissée (±16 m) au lieu du terrain brut ; relancé, enregistré (mêmes comptes : 98 soutènements, 21 murs, 53 falaises). Contrôle PT_murs3.jpg : dents de scie nettement réduites, bords plus nets sur le coteau Valère/Tourbillon.
- Note : l'ancien essai automatique de volumes flottants avait tiré des bords de toit au sol (annulé) ; volumes_flottants.py ne touche que la base de groupes entiers ≤ 300 faces. À surveiller si un auvent devient un pilier plein.

## 18.12.2026 — Quartier manquant (zone −130…10, 150…260) : comparaison visuelle
- Nouveau 06_SCRIPTS/vue_dessus.py (vue orthographique du modèle). Comparaison côte à côte avec la photo aérienne 10 cm découpée (07_SUIVI/quartier/ortho_zone.jpg vs modele_zone.jpg, zone −160…40 × 120…290).
- Constat : plus de bloc entier manquant ; la rue du Grand-Pont, la place et les îlots à l'ouest sont présents avec des toits de formes proches. Écarts restants : détail des toits (lucarnes, cours intérieures), couleurs (toits d'ardoise de la photo vs bruns de certains volumes), ruelles un peu larges dans le modèle. Les repères du plan de ville Sion Tourisme n'ont pas été nécessaires.
- La mesure « 53 % de couverture » de l'audit sous-estime donc probablement (rues étroites et cours comptées comme vides) ; pas de volumes ajoutés, rien modifié dans le .blend.
- Marches vers (60,115) (PT_marches.jpg) : vérifiées. Le canal de la Sionne est bordé d'une rampe ; l'escalier clair à droite descend vers le canal, il n'est pas suspendu. Rien à corriger.

## 18.12.2026 — Couleur des toits d'après la photo aérienne (centre, |x|,|y| < 700 m)
- Constat : la photo montre surtout des toits d'ardoise grise dans le centre ; le modèle posait au hasard 4 teintes de tuile brune.
- Nouveaux scripts : toits_export.py (37 642 faces de toit exportées dans 07_SUIVI/toits/), échantillonnage de la photo 10 cm (médiane sous chaque face, couleurs_ortho.json), toits_photo_appliquer.py.
- Résultat : 25 213 faces passées en gris/ardoise (6 niveaux, matériaux « Toit photo 0..5 »), tuile conservée là où la photo est rouge (rouge−bleu ≥ 12, ~12 % des faces). Monuments et toits plats non touchés. Enregistré. Contrôle (07_SUIVI/quartier/modele_zone2.jpg vs ortho_zone.jpg) : couleurs nettement plus proches de la photo.
- Réserve : la photo contient déjà ses ombres, donc certains toits peuvent sortir un peu clairs ou sombres.
- Toits recolorés étendus à tout le secteur fin (|x|,|y| < 1000 m) : 7 075 faces de plus en gris/ardoise (36 objets). Nouveau toits_echantillonner.py (échantillonnage hors Blender). Contrôle PT_toits4.jpg (vers (800,−400)) : toits cohérents avec la photo.
- Échange avec la session ITK World (jeu Unreal) : chemins et CRS transmis en lecture seule ; rappel qu'aucun export Unreal n'est préparé (décision l'auteur/superviseur du 18.12).

## 18.12.2026 — Rendus de suivi refaits
- rendus_tous.py : les 35 images de 07_SUIVI/rendus refaites avec toutes les corrections du jour (murs/falaises, toits d'après la photo, volumes ancrés, fenêtres). Crédit « © swisstopo · © OpenStreetMap contributors » sur chacune. Vue d'ensemble : 07_SUIVI/rendus/SION_ensemble.jpg.

## 18.12.2026 — Forêts densifiées (collection 29_OSM_COMMUNE)
- osm_commune.py : plafond d'arbres de forêt relevé de 160 000 à 420 000 → espacement réel de 11 m partout (avant : plus clairsemé). OSM_foret : 537 000 faces de conifères + 376 032 de feuillus. Collection refaite et enregistrée (le reste de 29 est identique).
- Contrôle PT_foret1.jpg (vers (−1200,1700), village au nord) : bosquets et lisières présents ; les arbres sont toujours des formes simples (cônes et cristaux), sans détail de feuillage.

## 18.12.2026 — Contrôle rapproché de la vieille ville (PT_rue1.jpg, PT_rue2.jpg)
- Grand-Pont/place : façades avec fenêtres et volets, fontaine, toits d'ardoise cohérents avec la photo. Rien d'anormal.
- À regarder plus tard : (1) sol des places d'aspect tacheté (photo aérienne avec ombres et reflets collée au sol) ; (2) vers (−120,300), une rangée de montants clairs sur le toit d'un bâtiment (créneaux/pinacles de l'église ? à comparer à une photo) ; (3) arbres et façades en formes simples.
- Suite du contrôle (07_SUIVI/quartier/ortho_eglise.jpg vs modele_eglise.jpg, zone −190…−50 × 250…350) : l'église et ses toits en croix sont à la bonne place et à la bonne forme. Les montants clairs sont une rangée de petits éléments le long de la toiture (vue du dessus : points alignés), sans équivalent net sur la photo : à comparer à une photo de monument avant de les garder. Autres écarts : toit de l'église plus sombre que la photo (matériau « Monument ardoise ») ; rubans de rues plus larges et plus sombres que le pavage clair de la photo.
- Dossier vidéos mis à jour par la session veille : 7 vidéos YouTube ouvertes (auteur/date/durée), YT-K (vues aériennes de Valère et Tourbillon, Raphy Favre, 2022) la plus utile ; notes « ce qu'on y voit » à confirmer (pages lues, vidéos non regardées).
- « Monument ardoise » (toit de l'église) : couleur pilotée par un nœud (texture), pas modifiée par toit_monument_ardoise.py (le script ne change que les couleurs fixes). À reprendre en éditant le nœud si on veut éclaircir.
- Pictorial Guides (visite 360°) : bloqué par un certificat de sécurité invalide côté site ; non contourné. Plan PDF Sion Tourisme demandé à la session veille en lecture seule, sans enregistrement.
- « Monument ardoise » éclairci (rampe de couleur ×2,2, repère mat['eclairci']) : toit de l'église plus proche de la photo (PT_eglise2.jpg). Les montants clairs vus plus tôt sont des contreforts/pinacles de la nef gothique, cohérents : à garder.
- Machine : disque revenu à 308 Go libres, mémoire 84 %, charge ~4–6 ; les lancements passent de nouveau sans attente. Rendus de suivi relancés après ces corrections.

## 18.12.2026 — Mobilier urbain OSM (collection 33_MOBILIER_OSM)
- Téléchargement OSM supplémentaire (petit, 578 Ko, dans l'accord OSM du 18.12) : 03_GEODATA/OSM_commune/mobilier.json (2 198 éléments). SOURCES.json régénéré (9 fichiers, sha256).
- Nouveau 06_SCRIPTS/mobilier_osm.py : 490 passages piétons (rayures blanches orientées selon la route la plus proche), 400 arrêts de bus, 250 bancs, 38 fontaines, 53 bornes d'eau, 49 poubelles, 98 points de recyclage, 46 parkings vélos, 30 boîtes aux lettres, 20 toilettes, 69 bornes/distributeurs, 4 abris, 12 mâts de drapeau, 137 panneaux d'information, 39 croix/monuments — 34 899 faces, un objet « OSM_mobilier ». Objets sous bâtiment ignorés ; lampadaires OSM non posés (114 existent déjà). Enregistré.
- Contrôle visuel rapproché (PT_mob1/PT_mob2) : statue et petits objets visibles, rien d'aberrant ; à revoir de plus près pour les rayures des passages piétons.

## 18.12.2026 — Marquages relevés sur la photo (collection 34_MARQUAGES)
- Demande de l'auteur : générer ce qu'on déchiffre sur les vues du dessus (trottoirs, routes, feux, passages).
- 06_SCRIPTS/marquages_ortho_extraire.py : détecte le jaune de chaussée sur la photo 10 cm (secteur ±1 km) → 25 345 cellules de 0,5 m (07_SUIVI/marquages/cellules_jaunes.npy).
- 06_SCRIPTS/marquages_route.py : pose 4 276 carrés jaunes à +3 cm là où le ruban de route cache la photo (collection 34_MARQUAGES). Rendu un peu en damier (cellules de 0,5 m) : à affiner (cellules plus fines, ou lignes continues).
- mobilier_osm.py : les passages piétons OSM sont maintenant jaunes (couleur suisse, pas blanche), posés sur la surface des routes et chemins, et seulement hors du secteur fin (734 relevés OSM au total).
- Prochains : trottoirs (bords clairs entre route et bâti), feux (OSM traffic_signals 17 + détection d'ombres/poteaux), lignes blanches continues.
- Veille-sion sollicitée pour monuments, fontaines, rues, photos libres, hauteurs (07_SUIVI/veille/DETAILS_SION.md attendu).

## 18.12.2026 — Veille : détails Sion + contrôle des hauteurs par le RegBL
- veille-sion a livré 07_SUIVI/veille/DETAILS_SION.md/.csv (37 monuments avec positions), REGBL_VIEILLE_VILLE.csv (795 bâtiments : E/N, étages, surface, période), REGBL_RUES_STATS.csv. Rien téléchargé. Pas obtenu (Overpass 502 pour elle) : fontaines OSM, largeur/pavage des rues, passages couverts, cours. Hauteurs swissBUILDINGS3D = téléchargement → accord de l'auteur.
- 06_SCRIPTS/controle_regbl.py (lecture seule) : 744 points RegBL, 679 tombent sur un bâtiment du modèle, 65 sans bâtiment, 62 avec écart > 6 m entre étages×3 m et hauteur modèle → 07_SUIVI/veille/REGBL_CONTROLE_HAUTEURS.csv (à examiner, pas corrigé).
- Utile plus tard : 434 bâtiments probablement présents en 1950 (périodes 8011-8013) pour la version 1950.
- Examen du contrôle RegBL : écart médian modèle − RegBL = +1,2 m (hauteurs bonnes dans l'ensemble). Les 62 gros écarts viennent surtout de points RegBL (entrées) tombant sur le bâtiment voisin ou une annexe ; les 65 « sans bâtiment » sont des points d'entrée hors emprise ou des immeubles récents (périodes 8022-8023). Vérifié en vue (PT_san, PT_gare, PT_matze) : les bâtiments sont bien présents. Aucune correction nécessaire.
- Marquages affinés : cellules de 0,2 m (160 656 détectées, 24 517 posées sur les rubans de route). Passages piétons maintenant en vraies rayures (PT_pp2). Reste : trottoirs, feux, lignes blanches continues.
- Lignes blanches de chaussée : détection du blanc sur la photo 10 cm (5,67 M cellules de 0,2 m, filtre clair/peu saturé), posées seulement sur la chaussée (rubans) : 604 560 carrés « Marquages_blancs » (collection 34_MARQUAGES). Visible : flèches, lignes d'arrêt, bords (PT_pp2). Peut contenir un peu de bruit (reflets, éclats) ; à nettoyer si gênant. Reste : trottoirs, feux.
- Feux de signalisation : 17 feux OSM posés (mât, boîtier, 3 lampes) dans 33_MOBILIER_OSM. Trottoirs : pas de relevé fiable possible depuis la photo seule (ombres, pavés) ; les chemins/trottoirs SwissTLM3D et la photo au sol rendent déjà les bords ; à compléter avec les vidéos de l'auteur.
- Veille (2e envoi) : DETAILS_SION.md §8 : 12 fontaines nommées, 15 passages couverts (Châteaux, Église, Vieux-Collège, Raphy-Dallèves…), pavage des rues (pavés : Grand-Pont, Châteaux, Cathédrale, Midi…), 206 bâtiments avec étages OSM ; bruts OSM_FONTAINES_RUES_PASSAGES.json et OSM_ETAGES.json. Les fontaines sont déjà dans 33_MOBILIER_OSM (38). À faire : passages couverts (ouvrir sous les volumes) et pavage des rues vieille ville.
- Veille §9 (4 vidéos vues en images fixes) : Grand-Pont large, dalles irrégulières gris-rose ; rues piétonnes en petits pavés gris ; façades crème / jaune pâle / ocre / rose, volets à lamelles ; fontaine du Grand-Pont à bassin rectangulaire en pierre claire avec colonne centrale ; arcades en plein cintre sur colonnes de pierre ; ruelle étroite en pente avec passage voûté (1940). Cohérent avec la maquette actuelle (façades crème/ocre/rose, volets verts/bruns). À faire : pavé gris sur les rues piétonnes de la vieille ville, arcades du Grand-Pont, fontaine à bassin rectangulaire.
- Veille §10 (drones Shelduck et Tourbillon, Archives de Sion) : Valère = église-forteresse, tour carrée crénelée, enceinte ; Tourbillon = ruines à donjon carré, tours d'angle, créneaux, rocher nu, pierre beige-brun, annexe à toit sombre ; tour de la cathédrale = base carrée, baies géminées, flèche pyramidale ; vieille ville : façades 4-5 niveaux, toits très pentus ; vignes en terrasses. Rien d'exploitable pour les couleurs de 1950. Aucune correction nécessaire (cohérent avec les volumes déjà modélisés).
- Fontaines : forme changée en bassin rectangulaire en pierre claire (3 × 1,6 m, haut. 0,8 m) avec colonne centrale, d'après la fontaine du Grand-Pont (vidéo vue par veille). Pavé gris des rues piétonnes : NON fait — les données OSM de la veille n'ont que des centres de rues (pas de tracés) : il faut les tracés (nouvelle petite requête OSM avec géométrie) puis poser un matériau pavé sur les rubans.
- Veille §12-13 : hauteurs lisibles dans les .b3dm de 03_GEODATA/Batiments_3D/tuiles (2 856 bâtiments dans 1,2 km, UUID + lat/lon + Height) croisées avec le RegBL (663 sur 795 à < 12 m). ATTENTION : Height/étage ≈ 4,5 m en médiane (hauteur au faîte probable) → ne pas utiliser étages × 3 m. Aussi 810 arbres OSM (OSM_ARBRES.csv), parcs/loisirs (OSM_LOISIRS_PARCS.csv). La veille indique avoir téléchargé 2 tuiles swissBUILDINGS3D .gdb (03_GEODATA/swissbuildings3d_3_0_2020, 44 Mo, non ouvertes) en disant que l'accord de l'auteur était donné : non vu dans cette session, à confirmer par l'auteur.
- Veille §14 : BATIMENTS_COMMUNE_HAUTEURS.csv = 47 713 bâtiments (uuid, lat, lon, hauteur m) tirés des .b3dm locaux, déborde sur les communes voisines (à filtrer par Limites_communales). Le modèle utilise déjà ces géométries (03_BATIMENTS_OFFICIELS_3D) : repère de contrôle seulement. RegBL commune entière (~30 000 requêtes) : seulement avec accord de l'auteur.
- Téléchargements faits par la session veille (accords donnés par l'auteur dans le chat de la veille : « oui continue » pour swissBUILDINGS3D 2 tuiles .gdb 44 Mo → 03_GEODATA/swissbuildings3d_3_0_2020 ; « vasy » pour swissimage 2023 10 cm 4 tuiles 240 Mo → 03_GEODATA/swissimage_2023_10cm, réponse ambiguë 10 cm/2 m). Les 4 tuiles swissimage sont identiques à celles de Secteur_fin (doublon). Rien utilisé, rien supprimé ; suppression seulement si l'auteur le dit. Aucun autre téléchargement.

## 2026-12-18 — Routes fusionnées + pavage
- `routes_fusion.py` exécuté (rc=0) : collection 36_ROUTES_FUSION, 7 090 tronçons OSM (330 km : ruelles 3442, trottoirs 1264, piétons 968, sentiers 626, chemins 478…), ponts/tunnels ignorés (113). Google Maps NON utilisé (droits). Largeurs estimées.
- `pavage_osm.py` exécuté (rc=0) : collection 35_PAVAGE, 83 voies pavées, 1 481 faces.
- Contrôle visuel : 07_SUIVI/controle_routes/PT_rf1..rf3.jpg (rubans visibles, pas de doublon évident avec SwissTLM3D ; pavage pas encore regardé de près).
- Pavé rendu plus clair (matériau "Pavé clair", grain fin) ; pavage relancé, 83 rues.
- `lampadaires_rues.py` (collection 37_LAMPADAIRES, rc=0) : 88 lampadaires OSM + 5 058 ajoutés AU JUGÉ (tous les ~35 m, côté alterné, rues/routes bordées de bâtiments à <40 m, >14 m d'un autre lampadaire) = positions NON relevées, à remplacer par un relevé. 102 920 faces. Vues : 07_SUIVI/controle_lampadaires/.

## 2026-12-19 — Détails de rue (collection 38_DETAILS_RUE)
- Petite requête OSM (même source ODbL) : `telecharger_osm_details_rue.py` → 03_GEODATA/OSM_commune/details_rue.json (994 objets, centre ±1,3 km), SOURCES.json mis à jour. Pas de bouches d'égout dans OSM.
- `details_rue_osm.py` (rc=0) : 28 potelets, 13 bornes d'incendie, 4 défibrillateurs, 9 socles d'œuvres, 423 vitrines (cadre + vitre + enseigne colorée selon le commerce, posées sur la façade la plus proche ; 104 commerces sans façade à <10 m ignorés), 3 405 bouches d'égout AU JUGÉ (1 tous les 40 m sur rues/ruelles). 45 966 faces. Vues : 07_SUIVI/controle_details/.
- Déjà présents avant : 6 652 arbres OSM, 256 bancs, poubelles, fontaines, arrêts de bus (33_MOBILIER_OSM). Trottoirs : OSM seulement (1 264 tronçons). Pas encore : vrais dessins/fresques et photos de vitrines (besoin de photos/vidéos de l'auteur), modèles 3D externes (aucun téléchargé).

## 2026-12-19 — Photos réelles de Sion (références) + pavé corrigé
- `telecharger_refs_commons.py` (accord de l'auteur : « oui mais éléments réels de Sion ») : 54 photos de Wikimedia Commons (Grand-Pont, fontaines, rue des Châteaux, rue de Conthey), 1280 px, 28 Mo → 03_GEODATA/References_Sion/ + CREDITS.csv (auteur, licence CC BY-SA 2.0–4.0 / domaine public, page source). Crédit d'auteur obligatoire en cas de republication. Aucun pack d'assets générique téléchargé.
- Constats sur les photos : pavés brun-rouge en arcs sur le Grand-Pont (pas gris) ; fontaine à bassin de granit carré sur socle octogonal à gradins (Place des Théâtres) ; lampadaires fins, sombres, tête plate ; stores bleus devant les commerces ; volets en lamelles de bois ; grilles/bouches d'égout rondes en fonte dans le pavé.
- Pavé repeint brun-rouge (« Pavé brun-rouge Sion »), pavage relancé rc=0 (83 rues). Vues : 07_SUIVI/controle_pavage/PT_pv3, pv4.
- À faire d'après ces photos : fontaine octogonale à gradins, lampadaires fins, stores bleus, enseignes en fer forgé.

## 2026-12-19 — Refaits d'après les photos réelles (Commons)
- Fontaines (38, mobilier_osm.py) : socle octogonal à 2 gradins, pied, bassin carré en granit, jet (d'après Place des Théâtres). Même forme pour toutes (les fontaines nommées — Lion, Scex, Pêcheur — n'ont pas encore leur forme propre).
- Lampadaires (lampadaires_rues.py, relancé, 5 146) : mât fin sombre 5 m, tête plate ronde, sans bras (d'après Grand-Pont).
- Vitrines (details_rue_osm.py, relancé) : stores inclinés bleus (1 sur 4 rouge) au-dessus des commerces (sauf banques/services). 423 vitrines.
- Contrôle : 07_SUIVI/controle_refaits/PT_fl1 (fontaine du Lion), PT_gp1 ; lu : fontaine octogonale visible, lampadaires fins, stores bleus/crème visibles.
- Fontaine du Lion (Grand-Pont) : forme propre d'après photo Commons (bassin octogonal en pierre claire, colonne de marbre, chapiteau, lion en bronze simplifié), mobilier_osm.py relancé rc=0. Vue 07_SUIVI/controle_refaits/PT_li2 : visible. Fontaines du Scex et du Pêcheur : AUCUNE photo trouvée sur Commons, laissées à la forme générique (octogonale à bassin carré) ; à faire avec tes photos/vidéos.

## 2026-12-19 — Dossier de références photo regroupé
- `01_REFERENCES/Photos_Sion_rues/` : 101 photos réelles de Sion (Wikimedia Commons, 1280 px, 48 Mo) classées par thème (Grand-Pont 19, Rue des Châteaux 21, Fontaines 12, Place de la Planta 7, Rue du Vieux-Collège 7, Rue de Lausanne 4, Rue de Conthey 3, Art public 2, Rues diverses 25, Saint-Théodule 1), galerie `INDEX.html`, crédits `CREDITS.csv`, `LISEZMOI.md`. Déplacées depuis 03_GEODATA/References_Sion (supprimé, vide). Script : telecharger_refs_commons.py (ne retélécharge pas l'existant).
- Vu (Place de la Planta) : pavage brun-rose à bandes claires, candélabres à globes multiples, Palais du Gouvernement rose/ocre, volets rouges, toit d'ardoise.
- Manque : fontaines du Scex et du Pêcheur, fresques, vitrines réelles, bancs, bouches d'égout.

## 2026-12-19 — Candélabres de la Place de la Planta
- lampadaires_rues.py : zone Planta (centre estimé (-215,150), rayon 75 m, repérée sur vue PT_pl3 ; la place n'est pas dans OSM) : tous les lampadaires de la zone deviennent des candélabres (mât sombre 4 m + 3 globes blancs, d'après photos Commons) + 17 candélabres ajoutés AU JUGÉ sur une grille de 22 m. Nouveau matériau "Globe blanc". Relancé rc=0 (103 908 faces). Vues : 07_SUIVI/controle_planta/PT_cd1, cd2 (cd2 lu : globes visibles sur la place).
- Position réelle des candélabres non relevée ; Palais du Gouvernement rose/ocre à volets rouges : à vérifier dans le modèle.

## 2026-12-19 — Pack d'assets : planches par famille + 30 composants 3D réutilisables
- Pack reçu (ITK_SION_Assets_References_v1.0.zip) extrait tel quel dans 01_REFERENCES/PACK_ASSETS_IA_v1/ (marqué « IMAGES GÉNÉRÉES PAR IA »). Les directives du pack disent de travailler sur une copie DEV ; je garde la règle de l'auteur (un seul SION_3D.blend, pas de copie) : le .blend d'images du pack n'est PAS importé (11 Mo d'images dans un fichier de 1,15 Go), les références restent sur disque.
- 01_REFERENCES/PLANCHES_FAMILLES/ : 5 planches (mobilier, végétation, signalisation/voirie, architecture, terrasses/patrimoine) : concept IA | rendu 3D | photos RÉELLES de contexte (Commons). Script : planches_familles.py.
- `composants_sion.py` (rc=0, relancé 3 fois après corrections banc courbe/porte/lanterne) : collection 40_COMPOSANTS dans SION_3D.blend = 30 composants low-poly (origine au sol, avant -Y, 2 120 sommets au total), marqués asset, salle d'expo à (3000,-9000) hors ville, exclus du rendu, propriétés : famille, statut MESH_DEV_CONCEPT_IA, dimensions ESTIMÉES, concept IA, preuve. Rendus de contrôle : 07_SUIVI/composants/ (30 PNG).
- Registre du projet : 01_REFERENCES/REGISTRE_ASSETS_SION.csv (statut, preuve, conformité). LISEZMOI_REFERENCES_SION.md.
- Conformité aux références réelles : NON validée pour les 30 (silhouettes génériques ; aucune photo du modèle exact de banc/poubelle/totem de Sion). Seuls le lampadaire fin (Grand-Pont) et la fontaine octogonale (Place des Théâtres) suivent des photos réelles. Fontaines nommées (Lion fait ; Scex, Pêcheur, Chamois, Roseaux, Sainte-Catherine, Matze, Aigles, Service social) : pas substituées par la fontaine générique.
- Pas encore intégré dans la ville : les composants ne remplacent aucun objet existant (géométrie préservée). Prochaine étape proposée : zone test limitée (ex. Grand-Pont) avec instances de bancs/jardinières/terrasses.

## 2026-12-19 — PAUSE (ordre de l'auteur via superviseur)
- Blender 5.2.6 LTS devient le Blender officiel, la 4.5.0 sera désinstallée. Aucun Blender de ce projet ne tourne (vérifié : aucun process, pas de verrou). Dernier job terminé et enregistré : composants_sion.py (rc=0). File Blender rendue libre, aucun lancement suivant. Scripts (06_SCRIPTS) écrits/testés pour 4.5.0 : à revalider en 5.2 avant reprise. Pause maintenue jusqu'à nouvel ordre.

## 2026-12-19 — REPRISE (superviseur) : essai Blender 5.2.6
- Ouverture de SION_3D.blend en lecture seule sous Blender 5.2.6 LTS (via blender.sh, rien enregistré, pas de copie) : rc=0, 145 347 objets, 38 collections, 14 412 649 faces, 40_COMPOSANTS = 30, aucun avertissement ni erreur dans le journal, pic mémoire 6,1 Go, swap inchangé. Les scripts qui modifient le fichier ne sont pas encore rejoués en 5.2.
- Préparation sans Blender de la zone test : 06_SCRIPTS/zone_test_preparation.py → 07_SUIVI/zone_test/candidats_grand_pont.json (rayon 120 m autour de la rue du Grand-Pont, centre (-29, 370) : 4 bancs OSM, 3 arceaux vélo, 0 poubelle). Rien posé dans la ville.

## 2026-12-19 — PAUSE (superviseur, priorité session Fusion/médailles) : aucun job Blender en cours, file libre, reprise sur « REPRISE » de superviseur.
- Script zone test écrit, NON lancé (pause superviseur) : 06_SCRIPTS/zone_test_grand_pont.py (collection 41_ZONE_TEST_GRAND_PONT, instances liées, anciens bancs masqués seulement, réversible).

## 2026-12-19 — Épaisseur du sol (demande de l'auteur : « corrige sol ajoute épaisseurs »)
- Constat (capture de l'auteur, vue de dessous) : le terrain n'était qu'une feuille sans épaisseur ; les bâtiments qui descendent sous le sol pendaient dessous, creux et visibles.
- Script 06_SCRIPTS/socle_terrain.py (rc=0, un seul Blender, SION_3D.blend enregistré sans copie) : nouvelle collection 42_SOCLE_TERRAIN, objet SOCLE_TERRAIN = 3 996 parois (tout le tour du grand terrain, hors trou du secteur 1 m) + un fond plat à z=400 m. 7 992 sommets, 3 997 faces, normales vérifiées (parois vers l'extérieur, fond vers le bas). Matériau SOCLE_COUPE_TERRAIN (terre brune).
- Rien d'existant modifié ni supprimé : les parties de bâtiments sous le sol sont maintenant enfermées dans le bloc (non découpées).
- Rendus de contrôle : 07_SUIVI/socle/SOCLE_dessous.jpg (fond plein, plus de bâtiments suspendus), SOCLE_coupe_sud.jpg (paroi sud). Cadrage simple, pas de vue d'ensemble.
- Pas fait : épaisseur des murs des bâtiments, découpe nette des bâtiments au niveau du sol, réglage fin de la couleur/strates de la coupe.

## 2026-12-19 — Épaisseur des murs des bâtiments (l'auteur : « Murs des bâtiments »)
- Constat : les 830 bâtiments officiels (03_BATIMENTS_OFFICIELS_3D) étaient des coques ouvertes d'une seule face (murs+toit, sans sol ni épaisseur).
- Script 06_SCRIPTS/epaisseur_murs.py (rc=0, enregistré dans le fichier unique, sans copie) : 2 modificateurs par bâtiment, EPAISSEUR_Weld puis EPAISSEUR_Solid (0,40 m vers l'intérieur, façade extérieure inchangée, fenêtres de 18_FACADES toujours posées dessus). Réversible : supprimer ces 2 modificateurs.
- Seule modification de maillage : 12 302 faces retournées (sur 860 716, dans 459 bâtiments) dont la normale pointait vers l'intérieur ; la forme ne change pas.
- Garde-fou : aucun bâtiment ne dépasse sa boîte d'origine de plus de 1,5 m (0 retiré). Rendus : 07_SUIVI/murs/MURS_dessus.jpg, MURS_dessous.jpg (murs épais visibles sous le sol, sans terrain).
- Pic mémoire 18,5 Go (plafond 20 Go) : prochains jobs lourds sur toute la scène à surveiller. Un premier lancement a été refusé (charge 9,6, code 75), relancé plus tard sans contourner la règle.
- Pas fait : sol/plancher des bâtiments (coques toujours ouvertes dessous, murs seulement), bâtiments hors 03 (modernes OSM), longues barres diagonales visibles sur la vue du dessus (déjà dans la scène avant, origine à identifier).

## 2026-12-19 — Barres diagonales : cause trouvée et corrigée (l'auteur : « Barres diagonales »)
- Cause : c'était MOI. Le mode « Non-manifold » du modificateur Solidify (EPAISSEUR_Solid, entrée précédente) faisait jaillir des pointes sur certains bâtiments (ex. Batched_Building_ID_18434C12… : emprise verticale 6 715 m). Les maillages d'origine sont sains (z 522–664 m). Mon garde-fou précédent comparait deux boîtes déjà évaluées : il ne pouvait rien détecter (erreur de ma part, corrigée).
- Correction (epaisseur_murs.py, rc=0, enregistré, fichier unique) : garde-fou comparé aux sommets bruts. 122 bâtiments passés en mode simple (Extrude), 69 sans épaisseur (modificateurs retirés, débordement persistant), les 639 autres gardent l'épaisseur 0,40 m. Rendu de contrôle 07_SUIVI/murs/MURS_dessus.jpg : plus aucune barre.
- Pic mémoire 18,4 Go. Scripts de recherche : chercher_barres.py, corriger_barres.py (rapport seul, rien appliqué), debug_barre.py.
- Reste : les 69 bâtiments sans épaisseur à traiter autrement (soudure/maillage à nettoyer), planchers.

## 2026-12-19 — Les 69 bâtiments sans épaisseur (l'auteur : « Les 69 bâtiments »)
- 06_SCRIPTS/epaisseur_reste.py (rc=0, enregistré, fichier unique) : Solidify mode simple, sans soudure ni épaisseur égale, 0,40 m vers l'intérieur. Les 69 passent le garde-fou (0 débordement). Rendu 07_SUIVI/murs/MURS_reste_dessus.jpg : aucune barre.
- Bilan 830 bâtiments officiels : tous ont maintenant 0,40 m d'épaisseur (639 précis, 122 + 69 en mode simple, quelques angles vifs sans raccord parfait). Pic mémoire 18,8 Go.
- Reste : planchers (coques ouvertes dessous), bâtiments hors collection 03.

## 2026-12-19 — Planchers des bâtiments
- Script `06_SCRIPTS/planchers.py` : fermeture du dessous à partir des arêtes basses des murs (boucles fermées), plancher tourné vers le bas, épaissi de 0,40 m vers le haut par le modificateur existant.
- Résultat sur les 830 bâtiments officiels : 503 ont un plancher (19 601 faces), 325 n'en ont pas (murs mal reliés, pas de boucle fermée), 2 retirés par le garde-fou (débordement). Enregistré dans SION_3D.blend (pic 16,4 Go).
- Réversible : propriétés `plancher_nv` / `plancher_nf` sur chaque objet traité.
- Rendu de contrôle : `07_SUIVI/planchers/PLANCHERS_dessous_tout.jpg` (vue de dessous, Grand-Pont).
- Reste : 325 bâtiments sans plancher (données source en morceaux), bâtiments hors collection 03.

## 2026-12-19 — Planchers : les 325 restants (diagnostic, rien modifié)
- Ces objets sont des morceaux de quartier (100 à 1 600 faces, 80 à 95 % d'arêtes libres) : murs et toits ne sont pas reliés, le bas des murs ne forme pas de contour.
- Test (lecture seule, `06_SCRIPTS/planchers_pont.py`) : combler des trous jusqu'à 10 m ne donne un plancher qu'à 41 bâtiments sur 327. Non appliqué : trop peu fiable.
- Piste sérieuse : planchers à partir des empreintes au sol (OSM ou cadastre) au lieu de la géométrie cassée. Décision à prendre.
- Scripts de diagnostic (lecture seule) : debug_planchers.py, debug_sans_plancher.py, debug_sans_plancher2.py.

## 2026-12-19 — Planchers par empreintes OSM (les 327 restants)
- Téléchargement accepté par l'auteur : `03_GEODATA/OSM_commune/batiments_tous.json` (13,7 Mo, 21 284 éléments, © OpenStreetMap contributors, ODbL), script `telecharger_osm_batiments.py`, ajouté à SOURCES.json.
- Script `planchers_osm.py` : chaque empreinte dont ≥ 60 % de la surface est recouverte par les sommets d'un objet sans plancher (≤ 4 m) devient un plancher triangulé, posé à l'altitude du terrain, ajouté à l'objet le plus touché (épaissi par le modificateur existant).
- Résultat : 11 831 empreintes → 39 204 faces dans 305 objets ; 5 objets annulés par le garde-fou (débordement). Enregistré, pic 15,7 Go.
- Réversible : propriété `plancher_osm` (+ `plancher_nv`/`plancher_nf`).
- Limites : vérifié seulement sur une vue de dessous (un secteur) ; l'appariement par toits peut poser un plancher sur une empreinte voisine ; les 105 relations OSM (multipolygones) sont ignorées ; planchers à l'altitude du terrain, pas du bas réel des murs.

## 2026-12-19 — Vérification des planchers OSM (lecture seule)
- Script `verifier_planchers_osm.py`. Test chiffré sur 3 000 triangles de plancher tirés au hasard (rayon vers le haut, 80 m) : 2 829 (94,3 %) ont un bâtiment officiel au-dessus ; 8 touchent un autre objet (forêt, arbre, vigne) ; 163 (5,4 %) n'ont rien au-dessus (planchers « flottants », faux positifs probables).
- Six rendus de dessous : `07_SUIVI/planchers/verif/VERIF_1..6.jpg` (secteurs les plus riches : est x≈3400, nord x≈-1900/-1060 y≈1970, ouest x≈-4020/-4030, sud-ouest x≈-4900 y≈-4930). Vus : VERIF_1 et VERIF_5. Planchers sous les bâtiments dans l'ensemble ; quelques dalles plus grandes que le bâtiment ou inclinées (altitude du terrain ≠ bas réel du mur), et une longue dalle courbe en VERIF_5 (empreinte OSM étroite et longue, à contrôler).
- Rien modifié dans le .blend. Pic mémoire 18,4 Go.

## Planchers flottants retirés (2026-12-20)
- Ordre de l'auteur : « Retirer ». Script `06_SCRIPTS/retirer_planchers_flottants.py` (BVH des bâtiments, rayon vers le haut depuis chaque triangle de plancher OSM ; retrait si < 20 % touchent un bâtiment).
- 1er essai (scene.ray_cast sur toute la scène) : arrêté par la garde à 3000 s, rien modifié. 2e essai (BVH) : 39 204 triangles testés, **2 264 retirés** (5,8 %) sur 237 objets, 1 objet n'a plus de plancher OSM ; pic 6,95 Go ; enregistré.
- Non vérifié visuellement après retrait ; planchers de la géométrie (503 objets) non touchés.

## Contrôle visuel après retrait des planchers flottants (2026-12-20)
- Script `06_SCRIPTS/controle_planchers_apres.py` (lecture seule, 4 rendus de dessous `07_SUIVI/planchers/verif/APRES_1..4.jpg`), rc=0, pic 13,8 Go. 36 940 triangles de plancher OSM restent (39 204 − 2 264).
- Vus : APRES_1 (comparé à VERIF_1 : quasi identique, peu de flottants dans cette zone) et APRES_2. Les planchers sont bien sous les bâtiments. Restent : quelques bandes longues et fines qui relient des bâtiments (empreintes étroites OSM), et des dalles un peu plus grandes ou inclinées que le bâtiment (plancher posé à l'altitude du terrain). APRES_3 et APRES_4 non regardés.

## Bandes fines retirées (2026-12-20)
- Ordre de l'auteur : « Bandes fines ». Script `06_SCRIPTS/retirer_planchers_bandes.py` (largeur < 2 m et longueur > 5 × largeur). 10 103 empreintes testées, **42 retirées** (60 triangles, 38 objets) ; pic 6,4 Go ; enregistré, rc=0.
- Peu d'effet : les grandes bandes vues sur APRES_1/2 ne sont probablement pas de simples empreintes étroites (empreintes voisines soudées par les coordonnées, ou dalles allongées plus larges que 2 m). Pas de nouveau rendu de contrôle.

## Contrôle visuel après retrait des bandes (2026-12-20)
- `06_SCRIPTS/controle_planchers_apres2.py` (lecture seule), 4 rendus `07_SUIVI/planchers/verif/APRES2_1..4.jpg`, rc=0, pic 13,5 Go. 36 880 triangles de plancher OSM restent.
- Vus : APRES2_2 (identique à APRES_2 : la longue bande fine à gauche est toujours là) et APRES2_3 (grande dalle en arc fin entre bâtiments + planchers corrects sous les bâtiments). Les bandes restantes ne sont pas retirées par le critère largeur < 2 m / longueur > 5 × largeur : elles sont probablement soudées à d'autres empreintes ou courbes. À traiter autrement (par exemple, retirer les planchers dont la dalle dépasse le bâtiment de plus de x m).

## Dalles dépassantes retirées (2026-12-20)
Critère surface dalle vs bâtiment (script `dalles_surface_vs_batiment.py`) : 10 061 empreintes, 49 avec moins de 60 % de leur surface sous un bâtiment (3 142 m², 94 triangles) retirées. Liste : `07_SUIVI/planchers/dalles_depassantes.csv`. Un premier essai « rien au-dessus » avait retiré 0 triangle. Données : © OpenStreetMap contributors, © swisstopo.

## Contrôle visuel après dalles dépassantes + dalles fines (2026-12-20)
- Rendus `07_SUIVI/planchers/verif/APRES3_1..4.jpg` (rc=0) : planchers corrects sous les bâtiments ; la longue bande fine (vue 2) et l'arc fin (vue 3) sont toujours là.
- Test lecture seule `dalles_fines_essai.py` : 4 810 triangles longs et fins (plus long côté > 8 m, hauteur < 2 m) sur 36 786, dont 4 258 couverts à 4/4 par un bâtiment au-dessus. Ce sont des triangles normaux de découpe de polygones : les retirer percerait des planchers valables. Liste : `07_SUIVI/planchers/triangles_fins.csv`.
- Décision : planchers clos. Reste visible seulement par-dessous (invisible depuis les vues normales). Retrait à la main possible dans Blender sur demande.
- Existant routes/détails (inchangé) : 36_ROUTES_FUSION, 35_PAVAGE, 34_MARQUAGES, 37_LAMPADAIRES, 38_DETAILS_RUE, 33_MOBILIER_OSM (17 feux, 490 passages piétons). Pas encore : bordures de trottoir, lignes blanches continues, marquages plus fins.

## Bordures de trottoir et lignes de rive (2026-12-20)
- `bordures_et_lignes.py` (rc=0, pic 9 404 Mo) : collection 39_BORDURES_LIGNES. BORDURES_TROTTOIR : 1 264 trottoirs OSM, 231 624 faces (liseré granit 0,15 m, haut 0,12 m, sur les deux bords : côté route inconnu). LIGNES_RIVE : 1 218 routes/autoroutes ≥ 5 m, 81 460 faces (ligne blanche continue 0,12 m à 0,25 m du bord, +5 cm). Positions déduites du réseau, largeurs estimées, pas relevées. Ponts/tunnels ignorés.
- Contrôle visuel (`07_SUIVI/controle_bordures/PT_trot1, PT_trot2, PT_route1.jpg`, rc=0) : lignes blanches visibles le long des routes et des bords de trottoir, rien d'aberrant vu sur PT_trot1 et PT_route1 ; PT_trot2 non regardé. Bordures peu visibles à cette distance, à revoir de plus près.
- Prochains détails : lignes d'axe, marquages jaunes plus fins, bordures côté route seulement.

## Lignes d'axe et contrôle des bordures (2026-12-20)
- Nouvelle collection `40_LIGNES_AXE` : 9 856 traits blancs discontinus (3 m de trait, 6 m de vide, 0,12 m de large) sur les routes de 5,5 m et plus, hors ponts, tunnels et autoroutes (29 568 faces). Script `06_SCRIPTS/lignes_axe.py`, enregistré, rc=0, pic 9 046 Mo.
- Contrôle visuel (`07_SUIVI/controle_bordures/PT_trot2b.jpg`, `PT_axe1.jpg`) : bordures, lignes de rive et traits d'axe visibles, rien d'aberrant. Le rendu `PT_trot2.jpg` était noir (caméra mal placée) : refait en `PT_trot2b`.
- Positions déduites du réseau, largeurs estimées, pas relevées sur le terrain.
- Reste à faire : bordures côté route seulement, marquages jaunes plus fins, étages et escaliers dans les maisons (pas commencé).

## Étages et escaliers dans les maisons : vieille ville (2026-12-21)
- Nouvelle collection `41_INTERIEURS` (script `06_SCRIPTS/interieurs.py`, relançable) : planchers d'étage de 0,20 m et escaliers en U. Enregistré, rc=0, pic 14 543 Mo.
- 108 maisons sur 519 traitées (107 avec escalier, 303 planchers d'étage). Écartées : 298 où une dalle aurait percé un mur ou dépassé, 83 sans toit fiable, 25 à un seul niveau, 5 au contour impossible.
- Sources : empreintes OSM, nombre d'étages RegBL, hauteur sous toit mesurée sur les volumes swissBUILDINGS3D. Plan intérieur inventé (place des escaliers choisie par le script), pas d'après des photos.
- Contrôle : `07_SUIVI/controle_interieurs/` (vue normale et vue « intérieurs seuls » sur l'essai).
- À faire : récupérer les 298 maisons écartées (découper la dalle au ras des murs réels), portes et cloisons, autres quartiers.

## Intérieurs : maisons écartées récupérées (2026-12-21)
- `interieurs.py` : pour les maisons écartées, dalle découpée au ras des vrais murs (grille de 0,35 m, à plus de 0,15 m des murs). Enregistré, rc=0, pic 19 887 Mo.
- 438 maisons sur 519 ont des étages (108 par contour + 330 découpées), 437 avec escalier, 1 334 planchers d'étage. Non traitées : 25 à un seul niveau, 51 sans toit fiable, 5 autres.
- Les dalles découpées ont un bord en escalier (pas de 0,35 m), visible seulement bâtiments masqués.
- Vue normale contrôlée sur un secteur près du Grand-Pont (essai) : rien ne perce. Pas vérifié maison par maison. Plan intérieur toujours inventé.

## Routes : bordures côté route et marquages (2026-12-21)
- Bordures (`39_BORDURES_LIGNES`) : côté route seulement, déduit de l'axe le plus proche : 1 019 morceaux à un seul bord, 245 gardés à deux bords (pas de route à moins de 12 m ou doute). Lignes de rive inchangées. rc=0, pic 9 375 Mo.
- Marquages relevés sur photo (`34_MARQUAGES`, cellules de 0,2 m depuis le 18.12) : trous bouchés et points isolés retirés (jaunes détectés 160 656 -> 147 329 ; 23 205 posés ; blancs posés 610 103). Gain visuel faible. rc=0, pic 9 658 Mo.
- Contrôle : `07_SUIVI/controle_bordures/PT_cote1.jpg`, `PT_cote2.jpg`.
- À vérifier : (1) sur PT_cote2, larges bandes beiges en hauteur avec ombre dessous (passerelles réelles ou rubans flottants ?) ; (2) dans le secteur photo, les lignes déduites (39, 40) peuvent doubler les lignes blanches relevées (34).

## Bandes suspendues et doublons de lignes (2026-12-21)
- Cause : les anciens rubans `05_ROUTES_SWISSTLM3D` flottaient d'environ 0,7 m au-dessus du terrain. 549 802 sommets (entre +0,15 et +1,5 m) reposés à +0,015 m ; ponts et creux laissés. Réversible : `poser_rubans_05.py annuler` (hauteur d'origine dans l'attribut `z_origine`), puis relancer `marquages_route.py`. Marquages photo reposés, rc=0.
- Contrôle : `PT_cote2b.jpg`, les bandes sont à plat.
- Doublons : sur `PT_dbl1.jpg` et `PT_dbl2.jpg`, seules les lignes relevées sur photo se voient ; pas de double ligne sur ces deux vues, aucune correction. Les lignes déduites semblent masquées là par des rubans plus hauts (probablement `14_CHEMINS_SECTEUR`, +0,2 à 0,4 m, non vérifié). Les lignes relevées sur photo restent crénelées.

## Cloisons et portes (2026-12-21)
- Nouvelle collection `43_CLOISONS` (dans `interieurs.py`) : cloisons de 0,10 m environ tous les 4,5 m, perpendiculaires au grand axe, avec porte de 0,90 x 2,05 m et battant ouvert. 5 828 portes. Enregistré, rc=0, pic 16 463 Mo. Réversible : supprimer la collection.
- Étages supérieurs seulement : pas de cloisons au rez-de-chaussée. Plan inventé, circulation entre escalier et pièces non vérifiée.
- Contrôle : vues de l'essai près du Grand-Pont (`INT_*_test.jpg`) ; cloisons qui perçaient un toit en pente corrigées (hauteur prise au point le plus bas). Pas vérifié maison par maison. Validation visuelle : à l'auteur.
- Ensuite : lissage des marquages crénelés.

## Marquages lissés et cloisons du rez-de-chaussée (2026-12-21)
- `marquages_route.py` : cellules soudées et bords lissés (2 passes). 23 205 jaunes, 610 103 blanches. Contrôle `PT_liss2.jpg` : plus de crénelures, mais certaines lignes restent ondulées et des taches blanches subsistent (détection photo). rc=0, pic 10 210 Mo.
- Cloisons au rez (`43_CLOISONS`) : 1 736 portes de plus, 7 564 au total. Posées au niveau médian du terrain, là où aucun mur n'est à moins de 0,25 m. Enregistré, rc=0, pic 14 691 Mo.
- Vue normale de l'essai (secteur Grand-Pont) : rien ne perce. Le rez n'a pas de vue intérieure dédiée (hauteur sur terrain en pente non vérifiée). Validation visuelle : à l'auteur.

## Sol du rez et pied des escaliers : écrit, pas encore testé (2026-12-21, 21 h)
- `interieurs.py` modifié : dalle de rez au-dessus du terrain le plus haut sous la maison (cloisons et départ d'escalier posés dessus ; abandonné s'il reste moins de 2,35 m sous le 1er étage), escalier retourné si besoin pour garder 0,7 m libres au pied.
- Seule la syntaxe est vérifiée. Essai Blender bloqué par la règle du jour (swap 13,3 Go pour 13 000 Mo maximum). `SION_3D.blend` inchangé.
- Ensuite : essai `test` (30 maisons), contrôle des rendus, puis `tout`.
- 21 h 35 : relecture indépendante (agent en lecture seule) : 3 défauts trouvés et corrigés dans `interieurs.py` (cloisons devant l'escalier, battant vers la trémie, fente de 0,20 m sur escalier retourné). Non testé sous Blender.
- `marquages_route.py` : retrait des amas blancs de 1,4 m de large et plus posés sur les rubans (taches). Calcul vérifié sur données synthétiques seulement, pas encore appliqué à la ville. À lancer après les intérieurs. Lignes ondulées : non traitées.
- Relance automatique de l'essai `test` toutes les minutes, 8 h au plus.
- 21 h 50 : corrections après l'audit du 21.12 (rien lancé sous Blender, syntaxe seule) : escalier non enterré quand le rez est abandonné, fente à l'arrivée ; lignes d'axe, de rive et bordures posées sur les rubans ; crédit sur les rendus des intérieurs et planchers ; `video.sh` s'arrête s'il manque des images ; `planchers_osm.py tout` refuse un second passage ; `poser_rubans_05.py` exige `appliquer` ou `annuler` ; `BLENDER_EEVEE`.
- File Blender, un à un : `interieurs.py test` (contrôle des vues) puis `tout` ; `routes_fusion.py` (correction de la session tracés) ; `lignes_axe.py` ; `bordures_et_lignes.py` ; `marquages_route.py`.
- Restent de l'audit : rendus de `rendus/` à refaire, église des Théâtres à finir, vues 19 et 25 mal cadrées, dalle du rez à contrôler à l'image.

## 21.12 23 h 15 — Intérieurs appliqués à toute la ville (enregistré dans SION_3D.blend)
- 519 maisons candidates, 1 334 étages, 437 avec escalier, 1 796 portes au rez, 7 634 portes de cloisons.
- Sol du rez gardé sur les pentes (terrain au-dessus du sol du rez : 273 / 438, maisons à demi enterrées côté amont).
- Plans intérieurs inventés (pas de relevés). Pas encore vérifié : sol du rez contre façades/arcades. À valider à l'œil par l'auteur.

## 21.12 23 h 45 — Routes et lignes appliquées (enregistré dans SION_3D.blend)
- routes_fusion.py : 7 090 rubans, 329 km, 113 lignes sur ponts/tunnels ignorées.
- lignes_axe.py : 9 856 traits. bordures_et_lignes.py : 1 264 tronçons de bordure, 1 218 de lignes (posés sur les rubans).
- marquages_route.py : taches blanches retirées (329 346 cellules sur 610 103), 280 757 faces blanches restantes, 23 205 jaunes.
- Contrôle visuel : 2 vues (zone Rhône / industrielle), lignes fines, pas de grosses taches. Pas encore vérifié : vieille ville, passages piétons, les 43 segments détectés sur photo.

## 22.12 — Rendus refaits, marquages nettoyés
- 35 vues refaites avec les crédits dans 07_SUIVI/rendus_2026-12-22 (anciennes conservées).
- marquages_route.py : nouveau filtre des amas ronds (test unitaire hors Blender ok). 47 433 cellules blanches retirées, 233 324 faces restantes (enregistré). Vue fontaine du Lion : pastilles parties, une reste. Risque : des lettres ou symboles compacts retirés aussi (non vérifié).
- Église des Théâtres (Trinité / des Jésuites) : la version actuelle est fausse (portique à colonnes). Code réécrit d'après une photo Wikimedia Commons (vaquins, CC BY-SA 3.0), proportions à l'œil ; exécution et contrôle en attente.
- Défauts vus sur les vues : fresque (place des Théâtres) posée contre un toit, vues Lausanne 21/23 sombres. Non corrigés.

## 22.12 — Église des Théâtres refaite (enregistré)
- lieux_vieille_ville.py relancé : façade beige, soubassement, 3 arcatures aveugles, oculus, porche à 2 colonnes et toit d'ardoise, porte en bois.
- Contrôle : 07_SUIVI/rendus_2026-12-22/LIEU_eglise_face.jpg (vue_eglise.py).
- Écarts restants avec la photo : pas de pignon ni de croix (toit en croupe du modèle swisstopo), façade plus étroite, clocher et fenêtres latérales non faits. Proportions à l'œil, à valider par l'auteur.
- La vue LIEU_eglise_theatres.jpg est prise en plongée (le porche bloque la caméra automatique) : utiliser LIEU_eglise_face.jpg.

## 22.12 — Références et carte des photos
- Trois recherches (végétation, mobilier/voirie, façades) : 01_REFERENCES/RECHERCHE_2026-12-22_*.md ; inventaire 07_SUIVI/INVENTAIRE_MANQUES.md. Rien téléchargé dans le projet. Crédits à reprendre à la fin.
- Carte des photos à prendre : 07_SUIVI/carte/CARTE_PHOTOS.html (+ GPX, KML), 28 points et 17 tronçons de rue (06_SCRIPTS/carte_photos.py).

## 22.12 — Falaises, Grand-Pont, maison ouverte (enregistré, contrôlé)
- murs_osm.py : rubans de falaise retirés (le relief suffit) ; Valère et Tourbillon propres. Vues : 07_SUIVI/rendus_2026-12-22b/.
- pavage_osm.py : Grand-Pont pavé sur 10 m (largeur estimée), lignes de route retirées ; une bande sombre reste côté droit.
- retirer_interieur.py 98.2,-15.1 : intérieur d'une maison ouverte retiré (à relancer après interieurs.py). Pas revu à l'image.
- Sols du rez (audit 28) : 3 morceaux dépassaient à ciel ouvert ; seul le cas ci-dessus était visible.

## 22.12 — Drapeaux, immeubles manquants, passants (enregistré ; partiellement contrôlé)
- mobilier_osm.py : croix blanche sur les mâts (drapeau suisse supposé) ; vu sur Tourbillon.
- batiments_manquants.py : 79 immeubles OSM sans volume officiel ajoutés (≥ 200 m²) ; 71 sans nombre de niveaux → 3 supposés ; fenêtres inventées. PAS ENCORE VU à l'image.
- personnages.py : 350 passants fictifs au centre. PAS ENCORE VU à l'image.
- Rendu de contrôle (vue_nouveaux.py) coupé deux fois : Mac fermé sur batterie, mise en veille. À relancer Mac ouvert.

## 23.12 — Voies nettoyées, plantes Poly Haven (enregistré ; plantes PAS vérifiées à l'image)
- arbres_sur_eau_rail.py : 226 arbres retirés de l'eau et des voies ; vérifié sur la vue de la gare.
- Téléchargé (accord de l'auteur) : 5 plantes Poly Haven CC0, 152 Mo, sommes vérifiées, 05_BLENDER/assets_vegetation/.
- plantes_polyhaven.py : 220 arbres détaillés (boîtes dans la vue 3D), 2324 buissons, 22471 touffes ; textures incluses. Fichier passé de 1,25 à 1,58 Go. Essences génériques.
- vue_plantes.py : arrêté deux fois par la garde mémoire (croissance du swap), même sans les arbres détaillés. Ensuite, sans autre calcul : arrêt à la limite de 20 Go, même sans les plantes et sans les intérieurs. La maquette entière demande un peu plus de 20 Go au rendu (la mesure baisse quand le Mac compresse la mémoire). Photos aériennes ressorties du .blend (1,39 Go). En attente : décision de l'auteur sur la limite.

## 23.12 — Plantes vues à l'image (limite de rendu 28 Go)
- blender_regle_du_jour.sh : plafond 20000 → 28000 Mo (accord de l'auteur). Rendu : pic 20,7 Go, swap stable.
- vue_plantes.py : arbres détaillés réussis. Herbe trop clairsemée, buissons maigres (tiges), sapins toujours schématiques. Vues : 07_SUIVI/rendus_2026-12-22b/PLANTES_*.jpg.

## 23.12 — Herbe et buissons épaissis (enregistré, contrôlé)
- 42261 touffes élargies, 4648 pieds ajoutés aux 2324 buissons (modèle plus détaillé). Fichier 1,44 Go. Rendu : pic 22,1 Go.
- Vu : herbe mieux mais encore en touffes espacées ; buissons un peu plus fournis mais toujours fins (le modèle est ainsi). Au-delà des 220 arbres détaillés, les arbres restent schématiques.

## 23.12 — Couleurs des façades par rue (enregistré, contrôlé sur 4 vues)
- facades_rues.py : 85 immeubles et 22459 volets recolorés (enduits/volets vus sur des photos Commons CC BY-SA ; teintes à l'œil, une par immeuble tirée dans la palette de la rue ; 3 adresses précises). Toits inchangés (photo aérienne). À relancer après facades.py.
- Vues : 07_SUIVI/rendus_2026-12-23/. Reste : fines lignes blanches sur un mur (rue de Lausanne 23) ; saumon du 21 peut-être trop vif.
- Crédits à citer : Tournasol7, Tiia Monto, Zairon, János Korom, Björn S., JoachimKohler-HB (Wikimedia Commons, CC BY-SA).

## 23.12 — Vignes et murets (enregistré, contrôlé sur 2 vues)
- vignes_parcelles.py puis vignes.py : 176 parcelles à moins de 2,5 km (© OSM) ; rangs orientés d'après SWISSIMAGE sur 35 parcelles, sinon SUPPOSÉS dans la pente, 2 m ; murets SUPPOSÉS. 637 000 faces. Rendu : pic 19,8 Go.
- Défauts vus : arbustes et arbres posés dans les rangs ; plaques d'eau qui débordent sur la pente et la voie (au bord de la vue large).

## 23.12 — Vignes et eau nettoyées (enregistré, contrôlé)
- nettoyer_vignes_eau.py : 2760 arbres et arbustes retirés des parcelles ; 12537 cellules sur 13623 de l'ancienne eau « photo » retirées (hors eaux OSM). Route dégagée, Rhône visible sur la vue large. À relancer après nature_mobilier.py.
- Recherche (sous-agent) : 01_REFERENCES/RECHERCHE_2026-12-23_modeles3d.md (sélection ~27 Mo, apparence non vérifiée, rien téléchargé). Recherche monuments en cours.

## 23.12 — Recherche grands ouvrages (sous-agent, non revérifiée)
- 01_REFERENCES/RECHERCHE_2026-12-23_monuments.md. Modélisables : Palais du Gouvernement, Saint-Théodule, tour de la cathédrale, Casino à arcades, gare, stade, tour de contrôle, piste. À photographier : piscine/patinoire, hôpital, marquises et quais.
- « SION_1950 » = code postal : la maquette reste celle de la ville actuelle.

## 23.12 — Monuments complétés (enregistré, contrôlé sur 3 vues)
- monuments_details2.py : palais du Gouvernement (étages rose pâle, pilastres, balcon, drapeau), Saint-Théodule (corniche, oculus, croix, clocheton bulbeux), cathédrale (4 arcs en haut, flèche brun-rouge) ; 96 blocs de contrefort détachés retirés. Cotes SUPPOSÉES.
- Reste : croix de la tourelle sud de Saint-Théodule (mal placée, cachée sous le clocheton) ; quelques piliers détachés derrière la cathédrale.
- Session « nodes-pinceaux » lancée (scripts dans 06_SCRIPTS/nodes_pinceaux/).

## 23.12 — Cible Unity (demande de l'auteur)
- La maquette doit servir à des animations et peut-être un jeu dans Unity : optimisée, navigable, vivante (eau, soleil, vent, arbres animés), sans être trop lourde. Étude en cours dans la session « nodes-pinceaux ».

- 23.12 : l'auteur choisit URP pour Unity (06_SCRIPTS/nodes_pinceaux/PLAN_UNITY.md). Skill non installé, Unity non installé.

- 23.12 : moteur choisi = Unreal Engine 5.9 (et non Unity). Plan mis à jour ; aucun import/export lancé (consigne du 18.12).

## 23.12 — Plan Unreal, feuille de route, briques automatiques
- PLAN_PROJET_SION.md et FEUILLE_DE_ROUTE.md (racine) : décisions de l'auteur, 5 systèmes, priorité façades puis composants. Rôles SION_* listés, aucun créé.
- 01_REFERENCES/BIBLIOTHEQUE_COMPOSANTS.md (sous-agent) : 30 objets réutilisables (40_COMPOSANTS, d'après images IA, cotes estimées) ; 10 premiers listés ; doublons possibles (candélabre Planta, bancs).
- 06_SCRIPTS/facades_photos/ (sous-agent) : index photos GPS → façade visée. Lancé : « aucune photo ». Testé sur données inventées seulement (GPS simulé : 30/40 justes, 23/23 quand jugé sûr).
- Saint-Théodule : croix de la tourelle replacée et vue au rendu. Piliers détachés derrière la cathédrale : encore là.
- Contrôle de la maquette (controle_scene.py) : 1re passe coupée à 3000 s (recherche de collection trop lente), corrigé et relancé.

## 23.12 — Cathédrale, lampadaires et rues piétonnes (vérifié sur images)
- 7 blocs détachés derrière la cathédrale retirés (10 au total avec la passe).
- lampadaires_lausanne.py : 7 lampadaires à losanges, tête en cône (photo Sion_Svizzera_1.JPG), maillage partagé, ~5 m estimés.
- pavage_osm.py : toutes les rues piétonnes OSM pavées sur 6,4 m (estimé) ; 629 faces de lignes blanches retirées. Reste : bandes grises sur les côtés.
- Contrôle : 189 641 objets, 170 M triangles affichés (07_SUIVI/base/CONTROLE.md).

## 23.12 — Stade et tour de contrôle (vérifié sur images)
- ouvrages.py → 49_OUVRAGES : lignes des 2 terrains, buts, 4 mâts (25 m supposés), 12 arbres retirés des pelouses ; tour : 2 vigies vitrées, balustrades, antennes, fût en béton. Tailles supposées. Reste : quelques fenêtres sur un côté du fût.
- Lancé : 3 sous-agents de recherche de références (façades, mobilier, ouvrages) → 01_REFERENCES/REFS_2026-12-23_*.csv, liens seulement.

## 23.12 — Lampadaires du Grand-Pont
- Même modèle qu'à la rue de Lausanne (vu sur la photo Korom 0292) : 10 posés.
- Sur ces deux rues, l'ancien jeu générique doublait les lampes : 5 doubles retirés, 5 autres remplacés par le modèle à cône. Vérifié sur `07_SUIVI/rendus_2026-12-23/PIETON_grandpont.jpg`.
- Ailleurs en ville, ces doubles peuvent encore exister : pas vérifié.
- Recherche mobilier : `01_REFERENCES/REFS_2026-12-23_mobilier.csv` (128 références, 127 regardées, pas de dimensions sourcées). Ouvrages : `REFS_2026-12-23_ouvrages.csv`.
- Ouvert : bande sombre et ligne blanche à droite au Grand-Pont, à comparer aux photos. Façades : recherche en cours.
- Recherche façades reçue : `01_REFERENCES/REFS_2026-12-23_facades.csv` (141 lignes, 138 vues selon le sous-agent, 73 sous licence ouverte). Aucune photo enregistrée. Bonnes rues : Grand-Pont, Lausanne côté est, Midi, Planta. À photographier : Porte-Neuve, Scex, Rhône, Conthey, Lombardie, Gare.

## 23.12 — Nouvelle mission « jumeau numérique » (texte : `07_SUIVI/MISSION_SION3D_2026-12-23.md`)
- Autorisé par la mission : rechercher et télécharger les ressources légalement utilisables ; exports de test vers Unreal Engine (remplace l'ancienne interdiction d'export du 18.12). Aucun achat ni publication.
- Unreal Engine 5.9 est installé : `~/Epic Games/UE_5.9`. Aucun export encore fait.
- Sous-session créée : MASTER_1 — SION_3D_ORCHESTRATION (coordination et registre des missions).
- `SION_3D.blend` : écriture réservée à la session Blender (réservation dans le registre superviseur).
- Une seule copie de sauvegarde : `05_BLENDER/moderne/SION_3D.sauvegarde.blend`, à actualiser avant une série de modifications (`cp -c`).
- Photos de façades sous licence ouverte : téléchargement lancé vers `01_REFERENCES/PHOTOS_FACADES/` (avec CREDITS.csv).
- 23.12, soir : 70 photos de façades libres enregistrées dans `01_REFERENCES/PHOTOS_FACADES/` (38 Mo, `CREDITS.csv`) ; 3 photos Commons ont échoué. Planche de contrôle regardée : Grand-Pont bien couvert (25), Hôtel de Ville, La Grenette.
- 23.12, 22 h 45 : La Grenette construite (`06_SCRIPTS/la_grenette.py`, collection 50_GRENETTE), vérifiée sur `07_SUIVI/rendus_2026-12-23/GRENETTE.jpg` ; cotes estimées sur photo. Restent sous l'arcade le sol en pente (photo aérienne) et l'escalier.
- 23.12, nuit : bâtiments OSM sans volume officiel ajoutés (`batiments_manquants.py`, sans seuil de 200 m² ni limite de 3 km) : 1956 volumes, hauteurs ESTIMÉES pour 1938, environ 1016 dans les communes voisines. Mesure : 894 emprises sans volume avant, 10 après, sur 7221. 79 buissons retirés des vignes.

## 24.12 — Hauteurs réelles des bâtiments ajoutés (mesurées, PAS encore appliquées)
- 43 tuiles swissSURFACE3D raster (591 Mo, © swisstopo) dans `03_GEODATA/SurfaceModel/` ; `06_SCRIPTS/hauteurs_toits.py` → `07_SUIVI/hauteurs_toits.json`.
- 940 bâtiments de la commune mesurés : 518 avec un volume visible (2 à 45 m), 422 sans (récents, enterrés ou disparus : à vérifier).
- `batiments_manquants.py` modifié (hauteurs mesurées quand OSM n'indique pas les niveaux, liste `immeubles_a_verifier.json`) : NON exécuté, attente d'un créneau (swap). Ensuite : controle_batiments_absents.py, carte_progression.py, rendu de contrôle.
- Vérification aérienne (SWISSIMAGE) des 59 emprises de 100 m² ou plus sans hauteur visible : 15 sans bâtiment (ne seront plus construites), 14 basses (serres, garages), 30 récentes ou à confirmer → `07_SUIVI/controle_aerien.json`, planches dans `07_SUIVI/controle_aerien_2026-12-24/`. Les 363 plus petites regardées ensuite (planches pet0 à pet5).
- Étages officiels (registre fédéral des bâtiments) pour 23 bâtiments récents → `07_SUIVI/registre_batiments.json` ; Cour de Gare 7 à 9 niveaux (OSM disait 5). Branché dans `batiments_manquants.py`, NON exécuté. Après la relance, `controle_batiments_absents.py` comptera ces 15 emprises comme sans volume : c'est voulu.
- Photos libres par coordonnées (`chercher_refs_rues.py` → `01_REFERENCES/REFS_2026-12-24_rues.csv`, 124 liens, beaucoup hors sujet) : rien d'utile pour Scex, Rhône, Porte-Neuve et avenue de la Gare. « Portes-Neuves » était une erreur : la rue s'appelle Rue de la Porte-Neuve.
- `01_REFERENCES/PHOTOS_A_FAIRE.html` (`document_photos.py`) : tournée photo de l'auteur, 17 arrêts, 2 cartes. Photos à déposer dans `01_REFERENCES/PHOTOS_TERRAIN/`.
- Tri complet des 422 : 34 vides (non construites), 340 basses (2,5 à 2,9 m), 48 neuves ou industrielles (35 avec étages officiels). Lecture à l'œil sur vignettes : quelques erreurs possibles.
- Après la relance (audit 40 et 42) : retirer arbres et buissons situés dans les volumes ajoutés (163 et 60 selon l'audit). Fait dans batiments_manquants.py, exécuté avec la même relance.
- 24.12 : l'auteur autorise l'export d'essai vers Unreal (zone pilote). `export_zone_pilote.py` corrigé avant essai : les couleurs passaient par des nœuds et seraient arrivées grises. Non exécuté (swap 14,0 Go).
- 24.12 : comparaison photos / rendu du Grand-Pont : la rue est pavée de façade à façade, la maquette avait un ruban de 10 m, du bitume, un trottoir et une ligne blanche. `largeur_rue.py` (nouveau) calcule la largeur libre d'après les emprises OSM (12,4 à 18 m, médiane 14,7 m ; bords vérifiés sur la vue swisstopo). `pavage_osm.py` corrigé. NON EXÉCUTÉ, à lancer après `batiments_manquants.py`.
- Les 34 emprises vides sont exclues de `carte_progression.py` (elles auraient compté comme bâtiments manquants).
- `03_GEODATA/Details_modernes/ruelles_centre_osm.json` est une page d'erreur, pas des données : ne pas l'utiliser. Les rues sont dans `Routes_fusion/osm_highway.json`.
- Reste au Grand-Pont : dalles grises dispersées dans le pavé, chaînes et bornes devant l'Hôtel de Ville, façades maison par maison.
- 24.12, 09 h 47 : `batiments_manquants.py` EXÉCUTÉ et enregistré (code 0, pic 10,9 Go, swap stable) : 1 922 bâtiments (34 vides retirés), 515 hauteurs mesurées appliquées, 322 arbres et buissons retirés des volumes. `SION_3D.sauvegarde.blend` = état d'avant (23.12, 22 h 58), à mettre à jour après contrôle visuel. Lancement par `creneau.sh` (nouveau : limites superviseur du 24.12, arrêt si swap > 12 Go).
- 24.12 : contrôles lancés ensuite (`controle_scene.py`, `controle_batiments_absents.py`, 3 rendus dans `07_SUIVI/rendus_2026-12-24/`).
- 24.12 : `assets_optimises_essai1` inventorié (1,1 Go, 206 modèles) : mêmes chaises, lampes et plantes que `assets_optimises` (85 Mo). 1,1 Go vient des images recopiées dans chaque fichier. Seuls en plus : 12 petites pièces de lampes (vis, bagues, douilles) et des copies d'arbres non allégées. Originaux Poly Haven présents dans `assets_vegetation/polyhaven/`. Rien à récupérer ; suppression non demandée, dossier laissé.
- 24.12 : l'auteur autorise l'import d'essai dans Unreal (`SION_3D_Test`) après l'export de la Planta. Le swap et le créneau superviseur restent à respecter.
- 24.12 : superviseur accorde `pavage_osm.py` puis l'export d'essai, par `creneau.sh`. Import Unreal autorisé par l'auteur. Copie de réserve du projet Unreal : `~/Documents/Unreal Projects/SION_3D_Test.sauvegarde-2026-12-24` (130 Mo, identique). Unreal à ouvrir seulement avec swap < 12 Go, charge < 8 et aucun Blender. Contrôles en attente (charge 16, SolidCraft).
- 24.12 : `assets_optimises_essai1` mis à la corbeille du Mac à la demande de l'auteur.
- 24.12 : veille reçue : modèles libres candidats (voiture, bus, train, vélo, cyprès, épicéa, lampadaire) dans `07_SUIVI/veille/MODELES_ET_DETAILS_2026-12-24_CHOIX.md`, rien téléchargé. Marronnier introuvable, platane incertain. Bornes et chaînes de l'Hôtel de Ville : visibles sur f008.jpg.
- 24.12, contrôles après mise à jour : `controle_scene.py` sans objet non fini, 1 objet vide, 2 190 faces nulles (dont 2 162 dans les volumes officiels, déjà présentes). `controle_batiments_absents.py` : 44 emprises sans volume sur 7 221 (dont les 34 vides voulues). Rendus en attente (charge machine).
- 24.12 : relevé des façades du Grand-Pont reçu (`07_SUIVI/facades/grand_pont.json` : 7 sûrs, 6 probables, 1 incertain, 16 emprises sans photo). Matériau `materiau_pave_grand_pont.py` reçu et branché dans `pavage_osm.py` (dalles grises seulement au Grand-Pont). Relecture Unreal reçue : U1 à U6 corrigés dans `importer_zone_pilote.py`, `lancer_import.sh` créé, témoin de rotation ajouté à l'export. Rien de cela n'est encore exécuté.
- 24.12 : écrits, NON EXÉCUTÉS : `facades_grand_pont.py` (teintes de murs et volets de 12 maisons, dont 2 incertaines ; à lancer après `facades_rues.py`) et `bornes_hotel_de_ville.py` (collection `51_BORNES_GRAND_PONT`, cotes estimées sur f008 ; à lancer après `pavage_osm.py`). Balcons, frontons et rez-de-chaussée propres à chaque maison : à faire ensuite.
- 24.12 : 3 images regardées (`07_SUIVI/rendus_2026-12-24/`). Bramois : volumes ajoutés bas et crédibles à côté des maisons, pas de tour ni d'arbre dans un toit visible. Planta : les carrés rouges et blancs (audit 43) sont les drapeaux des mâts devant le Palais, ils ne flottent pas ; point clos. Grenette : sous l'arcade, le sol en pente, l'escalier et le bloc à store bleu restent à corriger ; les voisins roses doivent devenir blanc cassé (`facades_grand_pont.py`).
- Défaut visible à Bramois : les arbres des jardins sont encore des pyramides vertes.
- 24.12 : écrits, NON EXÉCUTÉS : `arbres_jardins.py` (remplace les pyramides vertes des jardins par des instances d'arbres et d'arbustes, ancien objet masqué) et `inspecter_zone.py` (lecture seule, liste le contenu d'une boîte ; servira sous la Grenette). Référence f005/f015 : sol dallé plat sous les arcades, deux rangs de piliers carrés, une à deux marches côté rue, escalier au fond à droite.
- 24.12 10:32 : `pavage_osm.py` EXÉCUTÉ (code 0, pic 10,9 Go) : Grand-Pont pavé de façade à façade, 48 faces de trottoirs/bordures et 205 faces de lignes retirées. Images `PIETON_grandpont` et `MONUMENT_grandpont` regardées : pavés bruns et dalles grises ondulées crédibles ; pose en arcs non faite. Défaut : une bande grise dépasse du pavage côté est et de fines lignes restent côté ouest ; objet en cause pas encore identifié (mesure `grand_pont_bande.json` en file).
- 24.12 10:35–10:52 : EXÉCUTÉS (code 0) : `facades_grand_pont.py` (7 maisons sur 12 : côté est + n° 3 ; les 5 autres côté ouest n'ont pas de matériau « Mur … », à identifier), `bornes_hotel_de_ville.py` (10 bornes sur le pavage), `arbres_jardins.py` (1 687 arbres, 13 refusés car dans un bâtiment). Images regardées : teintes du n° 6, du n° 14 et du voisin de la Grenette conformes aux photos.
- 24.12 : les pyramides de Bramois ne venaient PAS de cet objet mais de `OSM_arbres_isoles_*` / `OSM_vergers_*` (osm_commune.py) : `arbres_osm.py` écrit, en file. `inspecter_zone.py` sait maintenant écrire les sommets (`poly:`).
- 24.12 11:00 : mesures (`grand_pont_faces.json`) : la bande grise était l'ancien ruban `CHEMINS_paves` (16 cm au-dessus du pavage) ; les 5 maisons ouest sont dans `IMMEUBLES_MANQUANTS` (matériau « NEUF mur clair », absentes de swissBUILDINGS3D) ; sous la Grenette le terrain monte de 519,8 à 523. Scripts corrigés, en file : `pavage_osm.py` (retire le ruban), `facades_grand_pont.py` (murs + volets créés côté ouest), `la_grenette.py` (piliers carrés sur deux rangs et sur toute la terrasse, sol dallé, escalier, vitrine ; second rang, escalier et vitrine ESTIMÉS d'après f005/f015). Le résultat reste à regarder.
- 24.12 10:58 : `arbres_osm.py` EXÉCUTÉ (code 0, pic 9,2 Go) : 17 319 arbres en losange remplacés par des instances (5 153 + 163 isolés, 12 003 de vergers) ; image à regarder. `CHEMINS_paves` : dans la rue on n'enlève que les faces, les sommets restent car une dizaine de scripts y lisent le niveau du sol.
- 24.12 11:10 : EXÉCUTÉS et REGARDÉS en image (code 0) : `pavage_osm.py` (2 123 faces de l'ancien ruban retirées, bande grise disparue), `facades_grand_pont.py` (12 maisons sur 12, volets ouest créés), `la_grenette.py` (sol dallé, piliers carrés sur deux rangs, escalier, vitrine), `bornes_hotel_de_ville.py`, `arbres_osm.py`. `SION_3D.sauvegarde.blend` = copie identique vérifiée (1 544 654 993 octets, 24.12 11:04).
- Reste visible : fenêtres des maisons ouest trop larges (1,6 m, génériques) ; forêts encore en losanges vues de près ; pavés sans arcs ; mince liseré rose sur le bord de la terrasse de la Grenette.
- 24.12 11:12 : en file, export puis import `calibrage` dans Unreal (accord de l'auteur).
- 24.12 11:13 : export `calibrage` OK (3 FBX). 11:14–11:56 : import `calibrage` NON FAIT malgré un code 0 : Unreal a lu un chemin de script vide (espaces + guillemets), est resté ouvert puis a été arrêté par le lanceur ; rien n'a été ajouté au projet. `lancer_import.sh` corrigé (relais sans espace, réussite seulement si « SION import terminé » est dans le journal). À relancer.
- 24.12 12:08 : import `calibrage` FAIT dans Unreal (SION_3D_Test, /Game/Sion/Pilote). Mesuré : cube 950..1050 / -50..50 / 0..100 cm et pointe de flèche à Y = -500 : échelle, axes et sens JUSTES. Contrôle des instances : 0 partout, cause à trancher (instance absente ou bornes non calculées) ; l'importateur relit maintenant le niveau enregistré.
- 24.12 12:09 : `facades_grand_pont.py` relancé (code 0) : fenêtres ouest ramenées à 1,0 m, chant de terrasse de la Grenette en pierre ; image à refaire. La sauvegarde date d'avant ce passage.
- 24.12 12:27 : export `tout` arrêté par moi après 14 min sans progrès (7 groupes FBX écrits, pas les instances ni le manifeste) : `o.users_collection` relisait toute la scène pour chaque objet. Corrigé dans `export_zone_pilote.py`, relancé.
- 24.12 12:31 : contrôle des instances JUSTE (niveau relu : 1 instance, mêmes bornes que le témoin à moins d'1 mm). La mesure à 0 venait de `get_actor_bounds`, pas de l'import. Le calibrage est complet ; `tout` peut être importé après l'export en file.
- 24.12 12:40 : export `tout` en cours (21 642 instances, 25 modèles). Écrits, NON TESTÉS : `unreal/images_zone_pilote.py` + `lancer_images.sh` (3 images de contrôle dans Unreal, rien d'enregistré) ; en file après l'import.
- 24.12 12:39 : export `tout` OK (code 0, pic 11,6 Go, 220 Mo ; 21 642 instances, 25 modèles ; 9 matériaux sur 256 à refaire : herbe, arbres, arbustes Poly Haven).
- 24.12 12:40 : import `tout` FAIT dans Unreal (SION_3D_Test, /Game/Sion/Pilote/L_Sion_Pilote, 50 Mo) : 8 groupes, 21 642 instances sur 21 642, niveau enregistré ; journal `07_SUIVI/unreal_import_tout.log`. À corriger : un maillage à 69 matériaux (Nanite : 64 au plus). Collection `09_FACADES_CENTRE_APPROX` non prévue par l'export. Aspect et fluidité NON vérifiés (images en cours). © swisstopo, © OpenStreetMap contributors.
- 24.12 12:45 : 3 images prises dans Unreal (`07_SUIVI/unreal_images/`) : ville en place, bonne échelle, mais TOUT GRIS : les matériaux n'avaient pas été enregistrés (LoadErrors). Corrigé dans l'importateur (save_directory + soleil/ciel dans le niveau) ; export découpé en lots de 60 matériaux au plus pour Nanite. Relance en file. Vu aussi : façades isolées au bord de la zone (bâtiment coupé par la limite).
- 24.12 12:58 : réimport OK mais 46 matériaux seulement : Unreal garde les emplacements vides des maillages remplacés. Corrigé : les maillages SM_Sion_* du dossier pilote (produits par le script) sont retirés avant l'import, et les matériaux manquants sont comptés. Export : bâtiments et terrain débordent de 40 m (façades isolées au bord). Relance en file ; images Unreal pas refaites (mémoire libre 51 %, seuil 60 %).

### 24.12 ~14:15 — Unreal : couleurs arrivées, trois défauts traités
- Vérifié : import complet, 21 642/21 642 instances, 248 matériaux, 0 alerte Nanite, 0 LoadErrors. 3 images dans `07_SUIVI/unreal_images/`.
- Vu sur les images : sol du Grand-Pont blanc, ombres bleues, taches noires au sol et sur les murs, 2 maillages avec faces sans matériau (batiments, voirie).
- Cause du sol blanc : l'export moyennait aussi les masques blancs du pavé. Taches noires : cause probable = maillages de 500 m d'un seul tenant (Lumen).
- Corrigé dans `export_zone_pilote.py` / `importer_zone_pilote.py`, PAS ENCORE TESTÉ : couleur calculée en suivant les mélanges, découpe en carrés de 50 m, 9 matériaux de plantes = couleur moyenne de leur image, liste des faces sans matériau au manifeste.
- 24.12 ~14:25 : rendus Blender GP_ouest, GRENETTE, GP_arcades contrôlés (fenêtres 1,0 m, chant de terrasse en pierre : bons). Sauvegarde unique mise à jour et vérifiée identique (cmp).
- 24.12 ~14:40 : export en carrés de 50 m et import vérifiés dans les journaux : 661 maillages, 248 matériaux, 0 matériau manquant, 0 « A REFAIRE », 0 alerte Nanite, 21 642/21 642 instances. Images pas encore refaites (charge du Mac > 8).
- Nouveau : `06_SCRIPTS/unreal/lancer_fluidite.sh` (+ `departs.py`, `lire_fluidite.py`) mesure les images/s à 1920x1080 depuis le Grand-Pont et la Planta → `07_SUIVI/unreal_fluidite.txt`. En file, pas encore testé.
- 24.12 ~14:45 : images Unreal refaites : taches noires disparues (découpe 50 m confirmée), bâtiments du fond à la bonne couleur. Sol encore blanc : FBX juste (0,19), mais Unreal ne met pas à jour un matériau existant → l'import retire maintenant aussi ses Material/Texture2D. Lumière du ciel adoucie. À vérifier au prochain import (suite15).
- 24.12 ~14:50 : FLUIDITÉ mesurée (1920x1080, réglages Epic, mode jeu de l'éditeur, matériaux encore en couleurs unies) : Grand-Pont 37,7 images/s (pire 1 % : 23,0), Planta vue de haut 34,3 (32,4). Minimum 30 tenu en moyenne, objectif 60 non atteint ; limite = carte graphique (25 à 29 ms). Détail : `07_SUIVI/unreal_fluidite.txt`. Script corrigé (dossier de sortie, 900 images au lieu de 2500).
- 24.12 14:56 : import (matériaux neufs) ARRÊTÉ par la garde swap (12,6 Go) pendant l'effacement des anciens maillages dans Unreal ; niveau L_Sion_Pilote de l'essai à moitié vidé, sans perte (tout se régénère depuis l'export). Deux calculs Python d'une autre session (12 Go chacun) tournaient à 15:00.
- Corrigé : `lancer_import.sh tout` met de côté l'import précédent avant d'ouvrir Unreal (`SION_3D_Test.import-precedent/`), pas encore testé. File suite18 : import, images, puis mesure en qualité Élevée ; elle attend jusqu'à 3 h par étape.
- 24.12 ~15:20 : pavés du Grand-Pont en image répétable de 9,6 m (`06_SCRIPTS/texture_pave.py` → `05_BLENDER/textures_generees/`, tailles et couleurs estimées comme le matériau Blender), branchée dans l'export Unreal, pas encore testée. Départ des calculs seulement sous 11 264 Mo de swap (1 Go de marge sous l'arrêt). File suite19 : export, import, images, mesure en qualité Élevée.

## 2026-12-24 (15:57) — Vidéo d'avancement (demande de l'auteur, priorité)
- `07_SUIVI/avancement/SION_avancement_2026-12-24.mp4` : 73 s, 1920x1080, 30 i/s, avant/après sur les mêmes vues, chiffres de CARTE_PROGRESSION.md, premier test Unreal, suite. Crédits swisstopo et OpenStreetMap à l'image.
- Script relançable : `07_SUIVI/avancement/video_avancement.py` (environ 1 min, sans Blender ni Unreal ; `apercu <image.jpg>` pour une planche). Son synthétisé par le script : aucun droit tiers.
- Contrôlé : planche d'images, pas de noir ni d'image figée, son −16 LUFS. Les anciennes vidéos sont conservées.

## 2026-12-24 (soir) — Stade, gare CFF, voies, trains, gare routière (demande de l'auteur)
- Références : 19 photos libres (CC BY / CC BY-SA, auteurs dans `01_REFERENCES/PHOTOS_OUVRAGES/SOURCES.csv`) du stade et de la gare ; dalle photo aérienne swisstopo 2595-1120 (10 cm, 55 Mo) ajoutée pour le stade (`03_GEODATA/swissimage_2023_10cm`, empreinte dans SHA256_ajout_2026-12-24.txt).
- Mesuré hors Blender (swissSURFACE3D) : tribunes à voûtes 10 à 12 m, tribune principale 13,9 m, gradin bas découvert ; couvert de la gare routière 6 m ; ailes de la gare 7,5 m à l'égout, corps central 11,5 m.
- Écrit : `06_SCRIPTS/stade_gare.py` (50_STADE_TOURBILLON, 51_GARE_CFF : tribunes, mâts aux vraies positions, habillage de la gare, quais, abri, rails de toute la commune, traverses et fil de contact autour de la gare, portiques, 20 véhicules ferroviaires) et `06_SCRIPTS/gare_routiere.py` (52_GARE_ROUTIERE : couvert à 70 verrières, 5 bus). Volumes officiels pleins déplacés dans 90_REMPLACES (masquée), rien supprimé. `ouvrages.py` ne refait plus les anciens mâts.
- État : stade_gare.py EN FILE (attend charge du Mac < 8 ; d'autres sessions calculent). gare_routiere.py PAS ENCORE LANCÉ. Rien de vérifié en image pour l'instant.
- Export Unreal avec pavés (16:14) : arrêté après 50 min sans résultat (durée dépassée), cause non trouvée. À reprendre.
- 24.12 17:55 : `stade_gare.py` exécuté (code 0) : 50_STADE_TOURBILLON 2 250 faces, 51_GARE_CFF 61 015 faces ; 4 218 faces de blocs officiels du stade déplacées dans 90_REMPLACES ; rails sur 166 voies, 16 890 traverses, 11 portiques, 393 mâts, 20 véhicules. Murs de la gare trouvés par rayons (17 à 48 par façade), égouts 8,1 / 11,8 / 8,2 m.
- 24.12 18:05 : `gare_routiere.py` exécuté (code 0) : 52_GARE_ROUTIERE, 70 verrières, couvert à 5,6 m, 5 bus.
- Vu sur images (`07_SUIVI/rendus_2026-12-24/` STADE_haut, STADE_tribunes, GARE_quais, GARE_quai_pieton, GARE_haut, GARE_ville, BUS_haut, BUS_pieton, RHONE) : stade, quais, trains, couvert des bus, façade ville (baies, horloge, auvent fleuri, enseigne) présents. Rhône : eau, berges et arbres déjà corrects, rien changé.
- Défauts vus, non corrigés : rez de la gare côté ville sombre et comme ouvert sous l'auvent ; fenêtres des ailes trop grandes et trop rares ; sièges peu visibles depuis la pelouse ; portes des trains trop larges ; première vue GARE_ville était noire (caméra dans un immeuble).
- Sauvegarde unique mise à jour et vérifiée identique (cmp) après ces deux scripts.
- 24.12 22h : corrections gare et stade exécutées et vues sur images (rez fermé avec vitrines et portes, fenêtres des ailes resserrées, parement du corps central, portes de train 1,1 m, dossiers des sièges). `mobilier_osm.py` : 250 bancs à lames, dossier et pieds, orientés vers la route la plus proche (vus : BANC_1, BANC_2). Sauvegarde mise à jour et vérifiée.
- 24.12 nuit : vidéo « vol drone » demandée. `06_SCRIPTS/video_drone.py` (11 étapes, 1 870 images 1920x1080 à 24 i/s, EEVEE ; arbres fusionnés en formes simples EN MÉMOIRE seulement, .blend non enregistré) + `video_drone_montage.py` (titres, crédits, son synthétisé). Repères de chaque étape vus en image. Calcul des images lancé.

- 25.12 00h : vidéo drone livrée : 07_SUIVI/avancement/SION_drone_2026-12-24.mp4 (77,9 s, 1080p, 27,5 Mo, -15,9 LUFS ; 1870 images lisibles, ni noir ni image figée détectés ; planche contrôlée). Végétation simplifiée en mémoire pour le film seulement, .blend non modifié. Point faible vu : la fin du plan Tourbillon cadre surtout le rocher.

- 25.12 00h45 : Casino du Grand-Pont reconstruit (`06_SCRIPTS/casino.py`, collection 53_CASINO) : portique de 10 arcs sur colonnes, marches, terrasse à balustrade, étage orné, fronton 1863 et lanternon, maison voisine à volets. Référence : Rue_du_Grand-Pont_Sion_VS_02.png (Martin Thurnherr, CC BY-SA 4.0). Longueur 27,2 m et égout 529,5 mesurés ; le reste des cotes ESTIMÉ. Anciens éléments déplacés dans 90_REMPLACES. Vérifié sur 3 images (07_SUIVI/rendus_2026-12-25). Sauvegarde identique vérifiée.

- 25.12 01h30–02h : tour à hauteur d’homme (`audit_pietons.py`), besoins dans 07_SUIVI/BESOINS_2026-12-25.md. `menuiseries.py` → 54_MENUISERIES : 5989 fenêtres encadrées (appui, meneaux), 245 devantures avec menuiseries et porte, 4 drapeaux Valais/Suisse ; dalles du Grand-Pont assombries et sans vagues (matériau + textures). Cotes ESTIMÉES. +376 884 faces (impact FPS Unreal non mesuré). Rendu Cycles : pic 26 à 29 Go (plafond 28) → 3 vues maximum par passage. Vérifié sur images ; sauvegarde identique.

## 25.12 matin — Grand-Pont et Planta
- ERREUR CORRIGÉE : `casino.py` avait construit une seconde Grenette au n° 4 (mauvaise photo, année mal lue). Signalée par la session audit, vérifiée sur f005/f012. `53_CASINO` écartée dans `90_REMPLACES`, faces d'origine remises, vrai casino rose dans `56_CASINO_N4` (`casino_n4.py`). `casino.py` neutralisé ; les images `CASINO_*.jpg` du 25.12 sont fausses.
- `55_REZ_GRAND_PONT` (`rez_grand_pont.py`, session pinceaux) : arcades, portes cintrées, stores, terrasses, 10 façades, aucune baie non posée.
- `57_PLANTA` (`planta.py`) : pavage à bandes, terrasse du Palais avec mur, garde-corps et escalier ; terrain officiel non modifié.
- Vérifié sur images (`07_SUIVI/rendus_2026-12-25/`). Cotes ESTIMÉES. Sauvegarde identique.
- Export Unreal : collections 54 à 57 ajoutées à `export_zone_pilote.py`, export NON relancé.

## 25.12 — détails à hauteur de piéton (`details_pietons.py`)
- Passants redessinés (8 modèles, mêmes emplacements), globes de candélabres ronds, 28 chaises à quatre pieds sous les anciens parasols. Anciennes géométries gardées (`90_REMPLACES`, maillages `PASSANT_ancien_*`).
- Ruelles piétonnes pavées (OSM `surface=sett`, rue de Lausanne) : faces d'asphalte passées au matériau pavé (29 puis 3959 faces), rien supprimé.
- Caméra d'audit LAUSANNE replacée dans la rue de Lausanne ; vue `N14_face` ajoutée.
- Restent : au n° 14, fenêtre basse derrière un store et traits blancs fins sur la façade (cause non cherchée) ; dalles grises dans le pavé ; bosses au nord du Palais = relief du terrain ; bacs à plantes simples.
- À relancer après `personnages.py`, `apports_veille.py`, `lampadaires_rues.py` ou `majorie_planta_casino.py`.
- Vue CATHEDRALE contrôlée : bâtiment correct ; les arbres en fuseau sans tronc devant sont le défaut le plus visible (à remplacer en priorité). Buissons à grandes feuilles trop près de la caméra.
- Fuseaux verts de `lieux_vieille_ville.py` remplacés (`details_pietons.py`) : 7 arbres avec tronc près de la cathédrale, 8 touffes dans les bacs de la Planta (formes fictives). Modèles des forêts (sapins/feuillus, ~150 000 instances) inchangés. Relancer `details_pietons.py` après `lieux_vieille_ville.py`.

## 25.12 après-midi — traits blancs sur les façades (`cloisons_retrait.py`)
- Cause : les cloisons intérieures (`INT_CLOISONS`) affleuraient les façades et scintillaient à travers. 37 879 sommets reculés de 5 cm sur toute la ville ; ancien maillage gardé (`INT_CLOISONS_ancien`). À relancer après `interieurs.py`.
- Vérifié sur image au n° 14 (`07_SUIVI/rendus_2026-12-25/N14_sans_traits.jpg`) ; sauvegarde identique.
- Reste au n° 14 : la fenêtre du 1er étage à gauche chevauche l'arcade et le store (rue en pente), non corrigé.

## 25.12 après-midi — vue depuis Valère comparée aux photos de l'auteur
- Photos : `07_SUIVI/references/vue_depuis_valere/` (auteur et licence à confirmer, ne pas publier). Rendu au même point : `vue_valere.py` (cadrage estimé, n'enregistre pas).
- `teintes_photos.py` : toits en ardoise sombre, ocres adoucis, 296 faces de Valère passées en pierre (liste dans `07_SUIVI/teintes_valere_faces.json`, anciennes teintes sur les matériaux). Valeurs estimées. À relancer après `toits_photo_appliquer.py`.
- Écarts restants : ciel nuageux et sommets lointains absents, maquette en été (photos début d'hiver), arbres ronds devant Valère (nus en vrai), piste de l'aérodrome peu visible, marché de Noël absent.

## 25.12 — Vidéo « balade à travers les rues »
- `07_SUIVI/avancement/SION_balade_rues_2026-12-25.mp4` (32 s, rendu 720p) : marche dans le Grand-Pont, façades qui montent devant la caméra, envol final ; son de synthèse, crédits © swisstopo · © OpenStreetMap contributors.
- Script `06_SCRIPTS/video_rues.py` (modes essai/film, ne modifie pas le .blend) ; montage `video_drone_montage.py`.

## 25.12 — Sol du Grand-Pont
- Dalles grises gravées (vraies, photos f008 / VS_01) : gris chauffé et vagues plus lisibles (`materiau_pave_grand_pont.py`), elles paraissaient bleues.
- `chemins_grand_pont.py` : sommets de CHEMINS_paves au-dessus du pavage OSM rabattus (plaques à la Grenette) ; ancienne forme : maillage CHEMINS_paves_ancien.
- Reste : bord de pavage irrégulier au pied de l’arcade nord de la Grenette (y ≈ 355-360).
- Les lampadaires dans la rue sont conformes aux photos (positions « au jugé », pas relevées).

## 25.12 — PAUSE demandée par l'auteur (priorité aux autres sessions)
À reprendre seulement sur sa demande. Préparé, PAS encore appliqué au .blend :
1. `materiau_pave_grand_pont.py` : dalles gravées limitées au Grand-Pont (à appliquer en rappelant pave_grand_pont sur les deux matériaux de pavé).
2. `plantes_sur_pave.py essai|enregistrer` : plantes sauvages sur les pavés (cathédrale, Planta) mises dans 90_REMPLACES.

## 25.12 — Reprise
- Dalles gravées limitées au Grand-Pont (Conthey contrôlée) ; 347 plantes sauvages posées sur pavés/routes mises dans 90_REMPLACES (`plantes_sur_pave.py`). Les points 1 et 2 de la pause sont faits.

## 25.12, soir : couverture et immeuble manquant
- Carte de progression régénérée. Ajout d'un immeuble neuf au sud de la gare (OSM 1151997202, 1 391 m² construits, jusqu'à 20 m) : `06_SCRIPTS/bloc_gare_sud.py`, collection 44. Toit mesuré (swissSURFACE3D), fenêtres SUPPOSÉES. Rendu regardé, enregistré, sauvegarde identique vérifiée. À relancer après tout `batiments_manquants.py`.
- Mesure : les 3 « absents » à Champsec sont les tribunes du stade (collection 50), que le contrôle ne regardait pas ; contrôle corrigé et relancé (22 h 59) : tribunes couvertes à 100 %, 9 emprises sans volume sur 7 187 (le château de Tourbillon, ruine, une annexe de 64 m² et 7 abris de moins de 12 m²).
- Nouvel outil `06_SCRIPTS/sonde_secteur.py` (lecture seule, BVH limité au secteur), pas encore testé (swap trop haut).

## 26.12, matin : travail sans calcul (Mac chargé)
- `07_SUIVI/ATTRIBUTIONS.md` écrit (script `06_SCRIPTS/attributions.py`) : crédits swisstopo et OpenStreetMap, textures CC0, photos de référence par licence.
- Grand-Pont 14 : `06_SCRIPTS/fenetres_basses_n14.py` écrit, PAS exécuté.
- PROCHAINE ÉTAPE AVEC CALCUL (feu superviseur demandé, charge < 8 et swap < 9216 Mo) : `creneau.sh fenetres_basses_n14.py essai <dossier>` (un Blender, une image, pic environ 27 Go, quelques minutes) ; regarder, puis `enregistrer` avec sauvegarde. Ensuite : test de `sonde_secteur.py`, bord du pavage sous la Grenette.

## 26.12, 13 h : Grand-Pont 14 corrigé et enregistré
- `fenetres_basses_n14.py enregistrer` (feu superviseur, code 0, swap stable 9210 Mo). 7 baies basses retirées : 4 niveaux, comme au RegBL (EGID 954978).
- Anciens maillages gardés sous `<nom>_ancien_n14`. SION_3D.blend : 1,71 Go (avant 1,62 Go).
- **SION_3D.sauvegarde.blend non mise à jour** (état du 25.12, 22 h 55) : superviseur demande le « commit » de l'auteur avant de l'écraser.
- À vérifier par l'auteur : la façade n°14 (bande de mur nue entre stores et premières fenêtres).

## 26.12, après-midi : façades à vérifier (sans Blender)
- `07_SUIVI/facades/FACADES_A_CORRIGER.md` : candidats estimés contre le RegBL (239 « trop », 47 « manque »), Grand-Pont d'abord.
- `06_SCRIPTS/releve_rangees.py` (lecture seule, PAS exécuté) : mesure les rangées réelles ; feu superviseur nécessaire.
- Mesure du 26.12, 16 h 51 (lecture seule) : NON fiable (compte des vitres sous le terrain ; n° 14 donné à 5 rangées). Script corrigé, à relancer avec feu superviseur.
- 26.12, 17 h 18 : relevé relancé (`RANGEES_MESUREES.csv`) : 225 maisons sur 664 avec plus de rangées que le RegBL, 6 917 vitres sous le terrain. Indicatif : mélange façades arrière et voisins (n° 14 donné à 5 alors que la façade sur rue en a 3). Aucune correction automatique. Liste des incohérences : `07_SUIVI/INCOHERENCES_2026-12-26.md`.
- 26.12, 17 h 45 : `menuiseries.py` enregistré (zone jusqu'à y = 90, rue de Lausanne) : 7 008 fenêtres encadrées, 234 devantures, 4 drapeaux. SION_3D.blend 1,72 Go ; sauvegarde toujours au 25.12. Pas encore vu en image.
- 26.12 soir : `releve_rangees.py` écrit aussi `PLANS_MESURES.csv` (par façade) ; nouveau `facades_rue.py` (sans Blender) pour ne garder que les façades sur rue. Pas encore exécutés : un passage Blender en lecture seule (feu superviseur) après le rendu de contrôle.
- 26.12, 19 h 17 : rendu de contrôle (`07_SUIVI/rendus_2026-12-26/`) : rue de Lausanne, les fenêtres ont leurs cadres ; n° 14 inchangé et correct.
- 26.12 soir : mesure côté rue (`FACADES_SUR_RUE.csv`) : 155 maisons avec plus de rangées que le RegBL (110 d'une rangée seulement). Encore bruité (n° 14 donné à 5, sa façade en montre 3) : contrôle en image nécessaire avant tout retrait.
- 26.12 : 10 façades douteuses rendues (`07_SUIVI/facades/planche_10_facades_2026-12-26.jpg`). Les écarts viennent surtout de niveaux RegBL peu crédibles (1 ou 2 pour un volume swisstopo de 5 rangées) : rien retiré. Vue 9 inutilisable (coupe). Sous la ligne du sol : fenêtres enterrées, invisibles.
- 26.12 soir : `harmoniser_arbres.py` et `couleurs_vie.py` écrits (teintes chaudes, volets, jardinières et vêtements : INVENTÉS). Essais sans enregistrement armés avec feu superviseur.
- 26.12 nuit : essais faits, rien enregistré. Arbres (468 remplacés, 54 buissons retirés du pavé) : un modèle a des troncs tordus, à remplacer. Couleurs (14 teintes, 1306 jardinières) : lisibles rue de Lausanne ; vue Grand-Pont noire (caméra mal placée).
- 27.12 : extensions téléchargées du site officiel (empreintes OK) et analysées. Sapling Tree Gen 1.3.4 : 12/100 LOW, installation en attente du feu superviseur. MPFB 2.0.18 : 82/100 DO_NOT_INSTALL (537 « fichier non analysé », 1 faux positif de texte) ; non installé, décision de l'auteur attendue. Rapports : 07_SUIVI/veille/scan_2026-12-27/.
- 27.12 00h17 : Sapling Tree Gen 1.3.4 installée (créneau superviseur, code 0). MPFB 2.0.18 était DÉJÀ installée depuis le 19.12 (pas par cette session) ; rien changé.

## 30.12.2026 — Nettoyage (demandé par l'auteur)
1,72 Go mis à la Corbeille dans `~/.Trash/Sion_nettoyage_2026-12-30/` (chemins d'origine conservés), rien de supprimé définitivement. Liste : `~/Documents/Claude/reports/nettoyage_20261230/Sion-3D_corbeille.tsv`.
Notamment : `regbl/extrait` (redécompresser `regbl/vs.zip` si besoin), `exports_unreal/zone_pilote_planta` (relancer `06_SCRIPTS/unreal/export_zone_pilote.py`), doublons `swissimage_2023_10cm` (mêmes fichiers dans `Secteur_fin/`), anciens rendus PNG, `OpenSfM`.
Puis, avec accord : `searxng` (outil de recherche local) et `07_SUIVI/visite_images` (à re-rendre avant tout remontage par `06_SCRIPTS/video.sh`).

## 30.12.2026 — Grand-Pont : essai fontaine du Lion et dalles (rien enregistré dans le .blend)
- Images avant/après : `07_SUIVI/rendus_2026-12-30_grand_pont/` (© swisstopo · © OpenStreetMap contributors).
- `06_SCRIPTS/essai_grand_pont.py` : fontaine du Lion détaillée d'après photo (cotes ESTIMÉES), dalles grises presque unies. Après le rendu : volutes aplaties et vagues encore atténuées dans le script, PAS encore vues en image.
- Rendu : `controle_grand_pont.py` (pic 15,0 Go avec l'essai).

## 31.12.2026 — Recherche confiée à trois sessions
- Façades du Grand-Pont, fontaines nommées, outils et méthodes. Chacune écrit un seul fichier daté 31.12 dans `07_SUIVI/veille/` ; rien téléchargé, rien installé, pas de Blender.
- Recherches rendues : `GRAND_PONT_FACADES_2026-12-31.md`, `FONTAINES_2026-12-31.md` (bassin du Lion ~4,6 m et deux goulots, mesurés sur images, ~10 % de marge), `OUTILS_METHODES_2026-12-31.md`. Modèle inchangé.
- Rendues : `STADE_TOURBILLON_2026-12-31.md`, `TOURBILLON_2026-12-31.md`, `VILLE_QUARTIERS_2026-12-31.md`. Modèle inchangé. Écarts signalés (non vérifiés dans le .blend) : tour du château trop basse, couleurs des sièges du stade.
- 01 h 30 : rendu fontaine non lancé (garde, swap 11 974 Mo > 11 264). Script prêt, aucune image ; redemandé à superviseur.
- 31.12 : rendu de la fontaine V2 (mesures du 31.12) : `07_SUIVI/rendus_2026-12-30_grand_pont/V2_GP_fontaine*.jpg`, pic 15,8 Go, rien enregistré (© swisstopo · © OpenStreetMap contributors).

## 31.12.2026, 8 h 48 : fontaine du Lion V2 enregistrée dans SION_3D.blend
- Accord de l'auteur (« Oui, enregistrer ») et feu superviseur. `06_SCRIPTS/enregistrer_fontaine_lion.py` : 94 faces de l’ancienne vasque retirées, 21 objets dans `58_FONTAINE_LION`, dalles inchangées. Pic 9,2 Go, swap 0.
- Copie datée vérifiée avant écriture (dans le dossier temporaire de la session, pas dans le projet). `SION_3D.sauvegarde.blend` toujours au 25.12. Pas de rendu de contrôle depuis le fichier enregistré.
- Ne pas relancer `apports_veille.py` sans retirer son ancienne fontaine.

## 31.12.2026, matin : photos libres téléchargées (accord de l'auteur)
- `01_REFERENCES/photos_libres_quartiers_2026-12-31/` : 49 Wikimedia (1920 px, 1 manquante : limite du site) + 214 Flickr (RdA-CH CC BY, rouilleralain CC BY-SA), auteurs et licences dans les SOURCES.csv.
- 6 captures Google reprises par l’auteur mises dans `flickr/_captures_google_ne_pas_utiliser/`.
- Vues en planches : Grand-Pont (devantures, terrasses, Hôtel de Ville), place de la Gare (couvert des bus, vélos), rue de l’Industrie (bacs bleus, bornes), Aubépines, Chanoine-Berchtold (bancs), passerelle de Vissigen.
