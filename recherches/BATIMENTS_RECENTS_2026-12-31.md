# Sion : bâtiments récents et chantiers (31.12.2026)

Recherche en lecture seule. Complète `VILLE_QUARTIERS_2026-12-31.md`.

**Comment lire**
- **Niveaux, adresses, année, état** : RegBL (registre fédéral des bâtiments), interrogé le 31.12.2026 sur [api3.geo.admin.ch](https://api3.geo.admin.ch/rest/services/ech/MapServer/find?layer=ch.bfs.gebaeude_wohnungs_register&searchField=strname_deinr&searchText=Avenue%20de%20Tourbillon%2022&returnGeometry=false) (exemple d'adresse ; « Sion » à filtrer). L'état peut être en retard sur le terrain.
- **Hauteurs** : `BATIMENTS_COMMUNE_HAUTEURS.csv` (swissBUILDINGS3D, © swisstopo), rapprochement par position. « absente » = aucun point à moins de 30 m.
- **[r]** = lu seulement dans un résumé du moteur de recherche (page non relue).
- **non trouvé** = pas d'information ; rien n'est estimé.

## À retenir d'abord
- **Absents du fichier de hauteurs** : Cour de Gare, Lycée-Collège Ella Maillart, campus santé (probable), Préjeux 28 et 30. Ils manquent sans doute aux données 3D : à vérifier dans le modèle, puis à construire.
- Ne pas modéliser comme construits les projets seulement « autorisés » (dernière section).

## 1. Cour de Gare (construit, inauguré le 22.05.2025)
Sources : [RTS](https://www.rts.ch/info/regions/valais/2025/article/sion-le-nouveau-quartier-cour-de-gare-inaugure-300-logements-et-un-hotel-28892778.html) [r], niveaux et adresses RegBL (tous de 2024).

| Corps (nom RegBL) | Adresses | Niveaux | Usage |
|---|---|---|---|
| T1 | Av. de Tourbillon 2 à 10, rue des Odyssées 1 à 9 | 7 | logements |
| T2 | Av. de Tourbillon 12 à 16, rue des Odyssées 11 à 15 | 7 | logements |
| C2 | rue des Sémaphores 3 à 9, Odyssées 2 à 8 | 8 | logements |
| R2 | rue des Sémaphores 6 à 14 | 8 | logements |
| C1 + R1 | Place de la Gare 4 et 6, Sémaphores 2 et 4 | 8 | bureaux et logements |
| M1 + M2 | Av. de Tourbillon 18 à 24, place de l'Aubade 3 | 9 | hôtel et salle |

- **Hauteurs en mètres** : non trouvées. Limitées par le couloir aérien de l'aéroport ([Batimag](https://www.batimag.ch/projets/le-quartier-cour-de-gare-redessine-le-centre-de-sion-7071)).
- **Socle** : 2 niveaux de parking sous une base commune ([maa](https://maa.ch/fr/maawork/quartier-de-logements-et-commerces)). Commerces au rez.
- **Logements** : tôle ondulée **bronze**, bords de dalle en **béton préfabriqué blanc** ([Chantiers Magazine](https://www.chantiersmagazine.ch/reportages/cour-de-gare-sion-et-sion-devient-urbaine/)). Balcons et garde-corps continus, serrurerie bronze clair, nuance un peu différente d'un immeuble à l'autre ([maa](https://maa.ch/fr/maawork/quartier-de-logements-et-commerces)).
- **Hôtel et salle** : tôle d'aluminium éloxée bronze. **Bureaux** : grille de couvertines en béton blanc ([Chantiers Magazine](https://www.chantiersmagazine.ch/reportages/cour-de-gare-sion-et-sion-devient-urbaine/)).
- **Vu sur photo** ([fiche IGP](https://igp-powder.com/en/59582/reference-print), © Adrien Barakat, ne pas réutiliser l'image) : longues dalles blanches à chaque étage, barreaux verticaux doré-bronze, stores en toile gris-beige, rez vitré, fine avancée de toit blanche, allée minérale avec bande plantée. Une autre vue montre des panneaux beige clair percés de petits carrés, fenêtres à cadre bronze (bâtiment non précisé).
- **Toit** : végétalisé ([Espazium](https://www.espazium.ch/fr/actualites/plus-dense-pres-de-la-gare)), en partie photovoltaïque ([Batimag](https://www.batimag.ch/projets/le-quartier-cour-de-gare-redessine-le-centre-de-sion-7071)).
- **Architectes** : meier + associés (bâtiments), Bonnard Woeffray (plan de quartier), groupement CDG ([maa](https://maa.ch/fr/maawork/quartier-de-logements-et-commerces), [HRS](https://www.hrs.ch/fr/projets/cour-de-gare)). Les sources se contredisent un peu.
- **En face, immeubles « Tango »** : av. de Tourbillon 11 à 19, 7 niveaux, 2023 (RegBL). Façade et architecte non trouvés.

## 2. Sud de la gare : Energypolis (construit)
| Adresse | Niveaux | Hauteur | Année |
|---|---|---|---|
| Rue de l'Industrie 19 | 8 | 30,6 m | 2022 |
| Rue de l'Industrie 21 | 9 | 34,5 m | 2022 |
| Rue de l'Industrie 23 | 8 | 30,6 m | 2022 |

- Façades vitrées en modules (pleins 44 cm, vitrés 88 cm), teintes différentes par bâtiment ([Chantiers Magazine](https://www.chantiersmagazine.ch/energypolis-sion-linnovation/)). Photovoltaïque sur une grande partie des toits.
- N° 19 presque **noir**, un autre **bronze** (lequel : non trouvé) ([plaquette HES-SO](https://www.hevs.ch/media/document/4/campus_energypolis_tabloid-1.pdf) [r]).
- Architectes : Evéquoz Ferreira ([EPFL](https://actu.epfl.ch/news/quatre-batiments-de-lumiere-pour-le-campus-de-si-2/)).

## 3. Hôpital (Av. du Grand-Champsec 80) : extension en chantier
- En L au sud et à l'ouest ([Hôpital du Valais](https://infrastructures.hopitalvs.ch/extension-et-transformation-de-lhopital-de-sion-1er-prix-du-concours-darchitecture-au-projet-campusante/)). Déménagement des services au printemps 2027 ([Batimag 2025](https://www.batimag.ch/projets/sion-prepare-un-ecrin-a-toute-epreuve-pour-les-soins-aigus-8334)).
- **Façades** : environ 5 600 m² vitrés, **panneaux d'aluminium perforé dans les tons verts** ([Batimag 2025](https://www.batimag.ch/projets/sion-prepare-un-ecrin-a-toute-epreuve-pour-les-soins-aigus-8334)). Aussi : cadres préfabriqués, poteaux acier et alu, bardage à lames ([Batimag 2023](https://www.batimag.ch/technique/lextension-de-lhopital-de-sion-revele-ses-styles-de-construction-6560)).
- **Toit** : deux héliports, 5 patios intérieurs, charpente métallique (Batimag 2025).
- **Niveaux** : RegBL donne 8 pour l'adresse ; nombre propre à l'extension non trouvé. Hauteur : 30,6 m au plus près (l'inventaire note un corps à 41,9 m).
- Architectes : Ferrari (concours gagné avec gmp).
- **Autour** : parking de l'hôpital (Grand-Champsec 61, 6 niveaux, 22,6 m, 2019) ; clinique Suva (n° 90, 5 niveaux, 2000 ; n° 92, 4 niveaux, 2015 ; 27,3 m). Façades : non trouvées.

## 4. Campus Pôle Santé (en chantier)
- **Adresse probable** : Av. du Grand-Champsec 76 (RegBL : en construction, 4 niveaux, emprise 6 725 m² ; le RegBL ne le nomme pas).
- Gros œuvre fini, remise prévue en juin 2027, étudiants à la rentrée 2027 ([LFM](https://www.lfm.ch/actualite/suisse/romandie/un-credit-complementaire-accorde-pour-le-campus-pole-sante/) [r]).
- Long, bas et compact, **toit en sheds** (dents de scie), patios, accès sur les quatre côtés, grand rez ouvert ([architectes](https://www.atelierjordan.com/project/sioncampus-sante), [second bureau](https://www.jordanmoeller.ch/fr/projects/campus-du-pole-sante-sion-hochschule-fur-gesundheit-und-sozialarbeit-2019-2026/)).
- Deux niveaux principaux, plus mezzanine et sous-sol ([EPFL](https://actu.epfl.ch/news/la-silhouette-du-campus-pole-sante-de-sion-se-dess/)).
- Mur végétalisé d'environ 550 m² [r]. **Matériaux, couleurs, hauteur : non trouvés.**
- Architectes : Atelier Jordan et Comamala Ismail.

## 5. Lycée-Collège Ella Maillart (construit, inauguré le 01.09.2026)
- Rue des Casernes 1 ; RegBL : 4 niveaux, emprise 6 746 m², 2026. Bâtiment décrit comme bas, à deux niveaux principaux.
- **Bois et béton**, grandes ouvertures ([canton](https://www.vs.ch/web/magazine/w/ella-maillart-un-coll%C3%A8ge-pens%C3%A9-pour-apprendre)). Coursives (galeries extérieures) qui ombragent les façades, toit entièrement photovoltaïque ([Swissinfo](https://www.swissinfo.ch/fre/le-lyc%C3%A9e-coll%C3%A8ge-ella-maillart-officiellement-inaugur%C3%A9-%C3%A0-sion/91989006)).
- Architectes : Graeme Mann & Patricia Capua Mann ([Batimag](https://www.batimag.ch/projets/un-lycee-college-agrandi-a-sion-incarne-ella-maillard-9315)). Couleurs et hauteur : non trouvées.
- **Centre RLC** voisin (prévu ou en cours) : pavillon transparent d'un seul niveau, bureau R2A ([Rhône FM](https://www.rhonefm.ch/valais/sion--le-futur-visage-du-centre-de-loisirs-rlc-est-connu-410433) [r]).

## 6. Logements neufs à Champsec et Vissigen (RegBL)
Façades et couleurs : **non trouvées** pour tous.

| Adresse | Niveaux | État, année | Hauteur |
|---|---|---|---|
| Route de Préjeux 28 (bât. A) | 8 | construit 2023 | absente |
| Route de Préjeux 30 (bât. B) | 7 | construit 2023 | absente |
| Route de Préjeux 26 (bât. C) | 8 | autorisé | absente |
| Route de Préjeux 27 (bât. D) | 5 | construit 2026 | non retenue (points voisins) |
| Route de Préjeux 29 à 45 (impairs) | 4 à 5 | construit 2025-2026 | non vérifiée |
| Rue des Casernes 61a, 61b ; Grand-Champsec 2 | 5 | construit 2023 | non vérifiée |
| Rue des Casernes 59a à 59c (« Les Perles ») | 5 | 59b fini 2025, autres en chantier | non trouvée |
| Grand-Champsec 23a | 8 | en chantier | non trouvée |
| Promenade du Canal 67 et 69 | 5 | en chantier | non trouvée |
| Route de Vissigen 18 | 8 | construit 2022 | non retenue |
| Route de Vissigen 100 | 7 | construit 2016 | 26,7 m |
| Route de Vissigen 112 | 10 | construit 2013 | 35,6 m (point à 18 m) |

- **Greenparc** (Préjeux) : écoquartier de 8 immeubles, 191 logements, balcons séparés par des plantes, parkings enterrés, jardins au sol, panneaux solaires ([CSDK](https://csdk.ch/2025/10/greenparc-a-new-residential-district-in-sion/?lang=en), [site de vente](https://www.greenparc.immo/)). Le lien de chaque numéro avec le projet est probable, pas prouvé.

## 7. Grands immeubles de l'ouest (anciens)
Niveaux confirmés par RegBL : Maurice-Troillet 95 (14), Maurice-Troillet 1 (12), Envol 1 et 11 (14), St-Guérin 28 (12), av. de France 61 (9) ; à l'est, Vissigen 62 (11), Vissigen 2 (9), Grand-Champsec 13 et 15 (10). Av. de France 71 et rue des Cèdres 3 : niveaux non renseignés. Couleurs, balcons, rénovations : **non trouvés**.

## 8. Ronquoz 21
- Premières constructions conformes au nouveau plan à partir de 2028 environ ([Ville](https://www.sion.ch/ronquoz21/71284) [r]).
- Nouvelle sous-station Oiken : façades **entièrement végétalisées** (Patrick Blanc) ([Oiken](https://oiken.ch/mur-vegetal) [r]). Adresse et hauteur non trouvées.
- Siège Oiken (projet « Insula », Memento) : prévu après la sous-station ([Oiken](https://oiken.ch/medias/oiken-revele-le-projet-architectural-qui-accueillera-son-nouveau-siege-administratif-dans-le-quartier-ronquoz-21/) [r]).

## 9. Autorisés mais pas construits (RegBL, à vérifier sur place)
6 niveaux : St-Guérin 17 et 19 (« Sakara »), Condémines 20, Erables 6, Vieux-Canal 3 et 5, av. de France 42 et 44. Aussi Erables 12 (5) et Platanes 12 (4).

## Manques et méthode
- Pages refusées (erreur 403), non contournées : hevs.ch, rhonefm.ch, lenouvelliste.ch, oiken.ch.
- À photographier en priorité : Cour de Gare, campus santé, extension de l'hôpital (sud et ouest), collège, Préjeux. Sans visages ni plaques, depuis l'espace public.
