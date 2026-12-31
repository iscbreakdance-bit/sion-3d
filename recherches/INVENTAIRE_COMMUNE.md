# INVENTAIRE_COMMUNE — éléments à représenter dans la maquette de Sion

Écrit le 2026-12-18 (session veille). Lecture + recherche web seulement : rien téléchargé, rien installé, Blender et .blend non touchés.

## Comment lire ce fichier
- **Coordonnées** : WGS84 (lat, lon), tirées d'OpenStreetMap via l'API Overpass (requête du 18.12.2026, bbox 46.19–46.27 / 7.28–7.44). Source : © contributeurs OpenStreetMap, licence ODbL. Un point OSM est un **centre approximatif** (±10–50 m pour un bâtiment, ±100 m et plus pour un quartier ou un lieu-dit).
- **Confiance** (position ET existence) : **H** = objet nommé et pointé dans OSM, cohérent avec ce que je sais ; **M** = point OSM approximatif ou nom incertain ; **B** = pas de point fiable, je donne seulement une zone. Rien n'est inventé : « ? » = je ne sais pas.
- **Volume** : bloc = boîte simple ; tour ; pont ; plan = surface plate (parc, eau) ; ligne = ruban (voie, canal) ; veg = vignes/arbres.
- **Priorité** : P1 = repère visible de loin, à faire d'abord ; P2 = important pour qu'on reconnaisse la ville ; P3 = remplissage / détail.
- **Piège commune** : la bbox de recherche déborde sur d'autres communes (Conthey, Vétroz, Savièse, Grimisuat, Saint-Léonard, Ayent, Les Agettes, Vex, Nendaz, Veysonnaz, Nax, Mase). Je les marque « hors Sion ? » quand c'est probable ; **à vérifier avec la limite communale officielle** (swisstopo swissBOUNDARIES3D, à consulter en ligne, non téléchargé).
- **Déjà détaillés dans le .blend** (donnés par la session principale, non répétés en détail) : Valère, Tourbillon, cathédrale, Saint-Théodule, Hôtel de Ville, Tour des Sorciers, Majorie, Planta (Palais du Gouvernement), Grand-Pont. Voir aussi `REFERENCES_VIDEOS.md` (tunnel, fontaine Saint-Théodule, lettres SION, façades rue de Lausanne, toits, ruelles) : non refait ici.

---

## 0. Relief et grandes formes (à poser en premier)

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Colline de Valère (sommet basilique) | 46.23379, 7.36466 | H | relief | P1 | OSM basilique ; déjà modélisé |
| Colline de Tourbillon | 46.23649, 7.36718 | H | relief | P1 | château + ruines (2 objets OSM presque confondus) |
| Plaine du Rhône (fond de vallée) | ~46.22, 7.33 (centre) | M | plan | P1 | relief = swissALTI3D / MNT à consulter, pas à inventer |
| Coteaux nord (Platta → Drône → Savièse/Grimisuat) | 46.24–46.27, 7.33–7.40 | M | relief | P2 | en grande partie hors Sion |
| Versant sud (Mayens de Sion, Les Agettes, Vex) | 46.20–46.21, 7.37–7.43 | M | relief | P3 | hors Sion pour l'essentiel |

---

## 1. Vieille ville (déjà largement faite — compléments)

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Église des Jésuites | 46.23351, 7.36196 | H | bloc+clocher | P2 | OSM `place_of_worship` |
| Maison Supersaxo | 46.23320, 7.35992 | H | bloc | P2 | OSM `community_centre` ; façade connue (rue de Conthey) |
| Fontaine du Lion | 46.23439, 7.36037 | H | petit objet | P3 | |
| Fontaine de la Catherine | 46.23327, 7.35777 | H | petit objet | P3 | aussi marquée « mémorial » |
| Fontaine du Pêcheur | 46.23222, 7.35741 | H | petit objet | P3 | |
| Fontaine du Scex | 46.23222, 7.36284 | M | petit objet | P3 | |
| Fontaine place de la Planta + Grotte du Salut | 46.23353, 7.35744 / 46.23356, 7.35755 | H | petit objet | P3 | |
| Ancienne préfecture française | 46.23251, 7.36019 | H | bloc | P2 | |
| Musée d'art du Valais | 46.23412, 7.36112 | H | bloc | P3 | |
| Musée d'histoire du Valais (Château de Valère, côté) | 46.23395, 7.36421 | M | — | P3 | dans l'ensemble Valère |
| Musée de la nature | 46.23430, 7.36195 | H | bloc | P3 | |
| Le Pénitencier (musée) | 46.23476, 7.36353 | M | bloc | P3 | |
| Chapelle de Tous-les-Saints | 46.23465, 7.36520 | H | petit bloc | P3 | sur la colline de Valère |
| Théâtre « Le Spot » / Petithéâtre | 46.23358, 7.36164 | M | bloc | P3 | 2–3 points OSM voisins |
| Theatro Comico | 46.23519, 7.35899 | M | bloc | P3 | |
| Statue du Soldat inconnu | 46.23413, 7.35846 | H | statue | P3 | |
| Mémorial Bourbaki | 46.23737, 7.35715 | H | mémorial | P3 | |
| Jardins de l'Évêché | 46.23363, 7.35783 | H | plan | P3 | |
| Parc public de la Planta | 46.23298, 7.35726 | H | plan | P2 | |
| Espace des Remparts (parc) | 46.23214, 7.35902 | H | plan | P3 | |
| Parc de l'Arbre musicien | 46.23295, 7.36428 | M | plan | P3 | |
| Musée de l'Évêché | 46.23343, 7.35834 | H | bloc | P3 | |
| Lycée-Collège de la Planta | 46.23400, 7.35614 | H | bloc | P2 | |
| Remparts / murs d'enceinte | tracé ? | B | ligne | P2 | pas de tracé trouvé ; à voir sur plan historique |

---

## 2. Gare / centre (Sion-Ouest de la vieille ville)

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Gare de Sion | 46.22746, 7.35933 | H | bloc long + quais | P1 | OSM `railway=station` |
| Église du Sacré-Cœur | 46.23019, 7.36172 | H | bloc+clocher | P2 | |
| École primaire du Sacré-Cœur | 46.23025, 7.36271 | H | bloc | P3 | |
| Square des Mayennets | 46.22891, 7.36197 | H | plan | P3 | |
| Fontaine des Kid's | 46.22942, 7.36062 | M | petit objet | P3 | |
| Médiathèque Valais – Sion | 46.23112, 7.35529 | H | bloc | P3 | |
| Église évangélique | 46.22610, 7.35790 | M | petit bloc | P3 | |
| Centre culturel islamique | 46.22673, 7.36551 | M | petit bloc | P3 | |
| Centre Islamique El Falah | 46.22131, 7.36321 | M | petit bloc | P3 | |
| Paroisse protestante de Sion | 46.23618, 7.36091 | M | bloc | P3 | |
| Parohia orthodoxe (St-Georges et St-Maurice) | 46.23985, 7.35764 | M | petit bloc | P3 | |
| Chapelle St-François | 46.23983, 7.36141 | M | petit bloc | P3 | |
| Pôle EPFL Valais / Energypolis | 46.22575, 7.36111 / 46.22691, 7.36095 | H | blocs modernes | P2 | |
| HES-SO Valais-Wallis (ingénierie) | 46.22742, 7.36382 | H | bloc | P2 | |
| Parc des Anciens Abattoirs | 46.22830, 7.36800 | H | plan | P3 | |
| Théâtre Indocile | 46.22153, 7.36845 | M | petit bloc | P3 | |

---

## 3. Platta, Sitterie, Gravelone (nord, au pied des coteaux)

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| École primaire de Platta | 46.24010, 7.36629 | H | bloc | P3 | |
| Piscine de plein air de la Sitterie | 46.23963, 7.35845 | H | plan + bassins | P2 | |
| HES-SO Valais (nord) | 46.24310, 7.36255 | M | bloc | P3 | |
| Centre scolaire de Gravelone | 46.23613, 7.35626 | H | bloc | P2 | |
| HES-SO Haute École de Santé | 46.23587, 7.35133 | H | bloc | P3 | |
| Tribunal cantonal (bibliothèque) | 46.23432, 7.35656 | M | bloc | P3 | |
| Nécropole du Petit-Chasseur (site archéologique) | 46.23181, 7.35141 | H | petit site | P3 | dolmens ; à décider si utile |
| Sionne (rivière) | 46.24183 → 46.26538, 7.36115 → 7.37071 | H | ligne | P2 | tracé nord ; la partie en ville est couverte/canalisée (voir REFERENCES_VIDEOS §2.8) |
| Chapelle de Drône / Drône | 46.25986, 7.36691 / 46.26060, 7.36724 | M | hameau | P3 | Drône = **Savièse ? hors Sion ?** |

---

## 4. Ouest : Mont d'Orge, Gravelone, Ormône, Diolly, La Muraz

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Château de Montorge | 46.23061, 7.33464 | H | bloc | P2 | |
| Notre-Dame de Montorge (mémorial) | 46.23018, 7.33366 | H | petit objet | P3 | |
| Lac de Mont d'Orge | 46.23313, 7.33687 | H | plan d'eau | P2 | |
| Maison de la nature Montorge | 46.23311, 7.33894 | H | petit bloc | P3 | |
| La Muraz (quartier) | 46.23465, 7.33359 | M | quartier | P3 | |
| Ormône (quartier) / Chapelle d'Ormône | 46.24108, 7.34479 / 46.24278, 7.34793 | M | quartier | P3 | |
| Diolly (quartier) | 46.23885, 7.34425 | M | quartier | P3 | |
| Les Potences (gibet historique) | 46.22605, 7.33906 | M | repère | P3 | |
| Saint-Guérin (église + école) | 46.23079, 7.34957 / 46.23181, 7.35071 | H | blocs | P3 | |
| Château de la Soie | 46.24353, 7.32685 | H | bloc | P3 | **Savièse ? hors Sion ?** |
| Lac de Mouchy, étangs (Binii, Motone, Arvisi, Rochers) | ~46.25–46.264, 7.32–7.355 | H | plans d'eau | P3 | probablement Savièse, hors Sion |

---

## 5. Sud-ouest : Aéroport, Îles, Châteauneuf, Pont-de-la-Morge, Aproz

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Aéroport de Sion (LSGS) | 46.21934, 7.32880 (centre) | H | plan + piste | P1 | OSM : segments de piste entre 46.2168,7.3150 et 46.2220,7.3394 ; orientation ~ O-SO → E-NE ; longueur ≈ 2 km (déduite des points, à confirmer) |
| Aéroport : hangars / tour / terminal | ? | B | blocs | P2 | pas de détail trouvé ; à prendre sur swisstopo ortho |
| Avions exposés (De Havilland Hunter, Hawker Hunter, avions abandonnés) | 46.21870, 7.34778 ; 46.21954, 7.33540 ; 46.21988, 7.32445 | M | petits objets | P3 | repères ludiques |
| Real Fly | 46.21977, 7.35185 | M | petit bloc | P3 | attraction aviation |
| Centre sportif de la Garenne | 46.22068, 7.32272 | M | plan | P3 | |
| Alaïa Bay (vague de surf) | 46.21405, 7.32390 | H | plan + bassin | P2 | repère moderne marquant ; **hors Sion ? à vérifier** |
| Centre de sports et loisirs des Îles | 46.21367, 7.32221 | M | plan | P3 | |
| Le Domaine des Îles | 46.21261, 7.32823 | M | plan | P3 | |
| Îles Bourgeoisiales | 46.21208, 7.32543 | M | zone verte | P3 | |
| Pont des Îles | 46.21816, 7.33548 | H | pont | P3 | |
| Châteauneuf (village) | 46.21901, 7.30382 | H | quartier | P2 | |
| École d'agriculture / EPASC Châteauneuf | 46.21707, 7.30702 / 46.21671, 7.30634 | H | blocs | P3 | |
| Chapelle de Châteauneuf (2 points OSM) | 46.22176, 7.30466 ; 46.22496, 7.33146 | M | petit bloc | P3 | l'un des deux est peut-être mal pointé |
| Gare Châteauneuf-Conthey | 46.21599, 7.30459 | H | bloc | P3 | **commune Conthey ?** |
| Pont-de-la-Morge (village) | 46.22409, 7.31402 | H | quartier | P3 | Conthey ? |
| École de Châteauneuf (2e point) | 46.22297, 7.32852 | M | bloc | P3 | |
| La Morge (rivière et plan d'eau) | 46.21789, 7.30926 (eau) ; 46.26847, 7.30679 (amont) | H | ligne/plan | P2 | limite côté ouest |
| Aproz | 46.20568, 7.31233 | H | village | P3 | **commune Nendaz ?** |
| Parc du Foyer | 46.20897, 7.31281 | M | plan | P3 | |

---

## 6. Est : Champsec, Wissigen/Vissigen, Châtroz, Bramois, Uvrier

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Hôpital de Sion (Hôpital du Valais) | 46.23534, 7.38692 | H | blocs hospitaliers | P1 | grand complexe |
| Clinique romande de réadaptation (CRR) | 46.23628, 7.38885 | H | bloc | P2 | |
| Stade de Tourbillon | 46.23339, 7.37605 | H | bloc + terrain | P1 | stade du FC Sion ; capacité ? |
| Cours Roger-Bonvin (parc) | 46.22909, 7.37376 / 46.23083, 7.37593 | H | plan | P3 | |
| « Plage de Sion » (parc) | 46.23027, 7.37484 | M | plan | P3 | |
| Halle Barbara | 46.22637, 7.37945 | M | bloc | P3 | |
| Centre sportif de l'Ancien Stand + piscine olympique couverte | 46.22742, 7.35233 / 46.22742, 7.35003 | H | blocs | P2 | |
| Piscine de la Blancherie | 46.22532, 7.35563 | M | plan | P3 | |
| Lycée-Collège Ella Maillart | 46.22898, 7.37268 | H | bloc | P3 | |
| École de la Bruyère | 46.22893, 7.38262 | M | bloc | P3 | |
| École primaire de Champsec | 46.22996, 7.37848 | H | bloc | P3 | |
| Grand Champsec / Petit Champsec | 46.23276, 7.38807 / 46.22574, 7.38190 | M | quartiers | P2 | zone industrielle / commerciale |
| Chapelle de Vissigen | 46.22983, 7.37418 | H | petit bloc | P3 | |
| Passerelle de Vissigen | 46.23252, 7.37023 | H | pont piéton | P3 | |
| Canal de Vissigen | 46.22257,7.36364 → 46.24017,7.38030 | H | ligne | P2 | |
| Pont Sainte-Marguerite | 46.22846, 7.36976 | H | pont | P2 | |
| Fondation universitaire Kurt Bösch | 46.22994, 7.39782 | H | bloc | P3 | **Bramois/Sion** |
| Bramois (village) | 46.23218, 7.40390 | H | quartier | P1 | historiquement commune séparée, fusionnée avec Sion en 1968 |
| Église Saint-Laurent (Bramois) | 46.23084, 7.40384 | H | bloc+clocher | P2 | |
| École de Bramois | 46.23138, 7.40049 | H | bloc | P3 | |
| La Borgne (rivière) | 46.23331, 7.39550 | H | ligne | P2 | rivière à l'est ; digue de la Borgne : 46.24331, 7.38364 |
| Uvrier (village) | 46.24981, 7.41641 | H | quartier | P2 | |
| Chapelle d'Uvrier | 46.25074, 7.41248 | H | petit bloc | P3 | |
| Centre sportif des Glareys | 46.23493, 7.39476 | M | plan | P3 | |
| Préjeux | 46.23888, 7.39538 | M | quartier | P3 | |
| Les Fermes (hameau) | 46.25205, 7.38248 | M | hameau | P3 | |
| Chemin de Maurifer / La Vernaz / Crête-à-l'Œil | 46.2187,7.3775 ; 46.2106,7.3740 ; 46.2115,7.3704 | M | lieux-dits | P3 | sud, coteau |

---

## 7. Rhône, digues, canaux

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Le Rhône (cours dans la commune) | points OSM 46.18219, 7.22395 → 46.26815, 7.47125 (cours entier) | H | ligne/plan d'eau | P1 | tracé précis à prendre sur swisstopo (swissTLM3D) ; la 3e correction a canalisé le fleuve (digues) |
| Digues du Rhône | ? | B | ligne | P2 | à mesurer sur MNT / ortho |
| Canal du Levant | 46.20810,7.29268 → 46.22114,7.28645 | H | ligne | P3 | **Vétroz/Conthey ? hors Sion ?** |
| Grand Canal | 46.19004,7.25352 → 46.20604,7.29464 | H | ligne | P3 | hors Sion |
| Bisse de Clavau (+ ponts) | 46.26251, 7.40549 / 46.26369, 7.40586 | H | ligne | P3 | bisse historique sur coteaux nord-est |
| Bisse de Savièse (Torrent-Neuf) | 46.26077, 7.33090 … | M | ligne | P3 | Savièse |

---

## 8. Voie ferrée, autoroute, ponts, routes

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Voie ferrée (ligne du Simplon) | passe par la gare 46.22746, 7.35933 ; tracé complet ? | M | ligne | P1 | tracé : swisstopo swissTLM3D |
| Autoroute A9 | passe à l'ouest/sud de Sion ; échangeurs « Bretelle Autoroute » 46.2124–46.2221, 7.2921–7.2935 | M | ligne | P1 | tracé précis à relever sur ortho ; les échangeurs OSM cités sont côté Vétroz |
| Passages sur l'autoroute / voie ferrée (ponts OSM) | liste ci-dessous | M | ponts | P2 | |
| « Transversale Hérens-Platta » (série de ponts/viaducs) | 46.2334 → 46.2382, 7.3734 → 7.3833 (12 points) | H | ponts/viaduc | P2 | route moderne reliant l'est ; viaduc structurant |
| Rue de la Dixence (série de ponts) | 46.2281–46.2291, 7.3657–7.3707 | H | ponts | P2 | |
| Route des Carolins (2 ponts) | 46.22102, 7.36313 ; 46.22520, 7.36812 | M | ponts | P3 | |
| Route des Ateliers | 46.22637, 7.36893 | M | pont | P3 | |
| Route des Ronquoz (2), Route des Aviateurs, Route des Écussons (2) | 46.2138–46.2148, 7.3064–7.3161 | M | ponts | P3 | autour de l'aéroport / Îles |
| Route de Nendaz, Route des Fontaines, Route des Dailleys | 46.2223,7.3759 ; 46.2206,7.3767 ; 46.2155,7.3788 | M | ponts | P3 | sud |
| Route de Chippis, Route d'Hérens, Rue de Clodevis, Rue des Marèches | 46.2332,7.3939 ; 46.2253,7.3903 ; 46.2321,7.3968 ; 46.2388,7.3883 | M | ponts | P3 | est (Rhône / Borgne) |
| Route du Simplon, Route d'Italie, Route de la Plaine… (Uvrier) | 46.2533,7.4170 ; 46.2531,7.4156 ; 46.2453,7.4121 | M | ponts | P3 | |
| Grand-Pont | — | — | — | — | déjà fait |

---

## 9. Vignes, terrasses, mayens

| Élément | Coordonnées | Conf. | Volume | Prio | Note |
|---|---|---|---|---|---|
| Vignes en terrasses sous Tourbillon / Valère (coteau) | ~46.236–46.240, 7.360–7.375 | B | veg | P2 | je n'ai trouvé qu'un objet OSM : « La vigne du Verre à pied » 46.23214, 7.36338 (H) |
| Vignes d'Erbio | 46.21784, 7.41422 ; 46.22014, 7.41577 | H | veg | P3 | Vex ? hors Sion ? |
| Vignes de Clavau / coteaux de Bramois-Uvrier | ~46.25–46.27, 7.40–7.42 | B | veg | P3 | à relever sur ortho |
| Mayens de Sion (hameau) | 46.20296, 7.37168 | H | hameau + chalets | P3 | **commune Les Agettes ?** ; chapelle protestante 46.20250, 7.37013 |
| Les Agettes (village) | 46.20818, 7.37527 | H | village | P3 | hors Sion |
| Vex, Salins, Veysonnaz, Nax, Mase | voir OSM (46.2114,7.3984 ; 46.2111,7.3571 ; 46.1955,7.3363 ; 46.2268,7.4250 ; 46.1947,7.4314) | H | villages | P3 | hors Sion — ne faire que si l'auteur veut le Val d'Hérens/Nendaz |
| Balcon du Ciel (panorama) | 46.22760, 7.42323 | H | repère | P3 | Nax ? hors Sion |

---

## 10. Éléments non trouvés / à confirmer (ne pas inventer)

- **Limite communale** exacte de Sion (avec Bramois, Uvrier, Châteauneuf) : non téléchargée ; à lire en ligne (swissBOUNDARIES3D, api3.geo.admin.ch).
- **Hauteurs** des bâtiments modernes (hôpital, gare, EPFL, stade) : OSM n'a pas de niveaux fiables ici ; à relever sur swissBUILDINGS3D (consultation en ligne) ou sur le terrain.
- **Capacité du stade de Tourbillon** : non vérifiée.
- **Tracé du chemin de fer, de l'A9 et des digues du Rhône** : non vectorisé ici (à prendre dans swissTLM3D en visionneuse).
- **Remparts de la vieille ville** : tracé non trouvé.
- **Lettres « SION »**, **ruelles à escaliers**, **cours à galeries** : voir `REFERENCES_VIDEOS.md` §6 (restent « à vérifier » sur place).

---

## 11. Ordre de construction recommandé

1. **P1 d'abord** : relief + Rhône + voie ferrée/A9 + gare + aéroport (plan + piste) + hôpital + stade de Tourbillon + Bramois.
2. **P2** : écoles et églises de quartier (Sacré-Cœur, Saint-Laurent), pôle EPFL/HES-SO, piscines, ponts de la Transversale et de la Dixence, Mont d'Orge (château + lac), Châteauneuf, Uvrier.
3. **P3** : fontaines, chapelles, musées, parcs, lieux-dits.

Avant de construire les éléments marqués « hors Sion ? », **demander à l'auteur** si on garde ou non Conthey/Vétroz/Savièse/Grimisuat/Nendaz/Les Agettes/Vex/Saint-Léonard.

*Sources : © contributeurs OpenStreetMap (ODbL), via API Overpass (miroir maps.mail.ru) ; données non téléchargées dans le projet.*

## 12. Vérification commune officielle + coordonnées LV95 (2026-12-18)
Méthode : pour le premier point de chaque ligne de l'inventaire ayant des coordonnées (131 lignes), conversion WGS84→LV95 (geodesy.geo.admin.ch) et commune actuelle (swissBOUNDARIES3D via api3.geo.admin.ch, consultation en ligne, rien téléchargé). Résultat complet : `INVENTAIRE_LV95_COMMUNES.csv` (colonnes lat, lon, E, N LV95, commune). © swisstopo.

- **106 lignes sur 131 sont bien dans la commune de Sion.**
- **Hors Sion d'après la limite officielle (premier point de la ligne)** : Savièse (Ormône, Diolly, Drône, Château de la Soie, lac de Mouchy, Sionne amont, bisse de Savièse), Conthey (Châteauneuf village, chapelle, gare Châteauneuf-Conthey, routes des Ronquoz/Aviateurs), Nendaz (Aproz, Parc du Foyer), Vétroz (A9 et canal du Levant sur ce point), Grimisuat (Les Fermes), Chamoson (Rhône et Grand Canal sur ce point), Ayent (bisse de Clavau et vignes de Clavau sur ce point), Saint-Léonard (route du Simplon/Italie), Mont-Noble (Erbio, Balcon du Ciel), Vex.
- **Attention** : une ligne peut traverser plusieurs communes (Rhône, A9, bisses, routes) : seul le premier point a été testé. Pour ces lignes, il faut tester plusieurs points ou télécharger la limite (à demander à l'auteur).
- **Piège pour la décision de l'auteur** : Ormône et Diolly, cités au §4 comme quartiers de Sion dans l'usage courant, sont officiellement en Savièse au point testé ; Aproz est en Nendaz ; Châteauneuf en Conthey. À garder ou non selon que le modèle suit la limite officielle ou la ville « vécue ».

### 12 bis. Test sur plusieurs points des lignes multi-communes (2026-12-18)
- Le Rhône : Chamoson puis Sierre aux deux points testés (limites hors Sion : on ne le « modélise » que sur le tronçon qui borde Sion, à tracer plus précisément).
- Grand Canal : Chamoson et Vétroz ; canal du Levant : Vétroz ; bisse de Clavau : Ayent aux deux points ; Erbio : Mont-Noble.
- La Morge : un point à Sion, un à Conthey (limite communale sur la rivière). Chapelle de Châteauneuf : un point Conthey, un Sion.
- Route du Simplon/Italie : un point à Saint-Léonard, deux à Sion. Routes de Nendaz, Chippis/Hérens, Carolins : Sion partout.
- Conclusion : seul le premier test (131 points) et ce complément sont faits ; pour tracer le Rhône, l'A9 et les routes jusqu'à la limite exacte il faut la limite communale en entier (téléchargement : accord de l'auteur requis).
