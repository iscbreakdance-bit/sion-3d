# Bâtiments récents ou hauts : ce qui manque vraiment (31.12.2026)

Lecture seule, fichiers locaux uniquement. Blender non lancé, rien téléchargé. Complète `BATIMENTS_RECENTS_2026-12-31.md`.

## Résultat principal
La plupart des bâtiments annoncés « manquants » **sont déjà dans la maquette**, en volumes simples à toit plat ajoutés le 24.12 (`batiments_manquants.py`, `bloc_gare_sud.py`). Ils sont absents des hauteurs officielles locales, pas du modèle.

**Vraiment absents** (d'après la carte du 25.12 et le filtre du script ; à confirmer dans le `.blend`) :
1. **Campus Pôle Santé** (aucune emprise locale).
2. **Extension de l'hôpital** (emprise OSM `construction`, que le script écarte).
3. **Route de Préjeux 29 à 45** (27 est présent).
4. **Rue des Casernes 59a-c et 61a-b**.
5. En chantier : Grand-Champsec 23a, route de Bramois 40 et 44, promenade du Canal 67 et 69.

## Sources et limites
| Donnée | Fichier local | Date |
|---|---|---|
| EGID, adresse, étages, année, surface | `03_GEODATA/2026-12-28_officiel/regbl/regbl_commune_sion.csv` (OFS, RegBL) | 28.12.2026 |
| Emprise | `03_GEODATA/OSM_commune/batiments_tous.json` (© OpenStreetMap) | 18.12.2026 |
| Hauteur mesurée | `SurfaceModel/` moins `Terrain*/` (© swisstopo) | **surface 2021-2022** |
| Hauteur officielle | `07_SUIVI/veille/BATIMENTS_COMMUNE_HAUTEURS.csv` (swissBUILDINGS3D) | millésime non vérifié |
| Présence dans la maquette | `07_SUIVI/carte_progression/batiments.csv` (mesure du `.blend`) | 25.12.2026 |

- Les deux tuiles `swissbuildings3d_3_0_2020_*.gdb.zip` sont de 2020 : **non lues** (antérieures aux bâtiments visés).
- La mensuration officielle locale **ne contient pas la commune de Sion**.
- **Un bâtiment postérieur à 2022 n'a aucune hauteur vérifiable en local.** La maquette utilise étages × 3,1 m + 0,5 m : c'est **estimé**.
- Emprise : « surface OSM / côtés du rectangle englobant (axes est et nord) ». Coordonnées en LV95 (point RegBL).

## 1. Cour de Gare (inaugurée 2025) : présente, forme simplifiée
| Corps | Adresse principale | EGID | OSM | Étages | Emprise | E / N | Hauteur dans la maquette (estimée) |
|---|---|---|---|---|---|---|---|
| T1 | Av. de Tourbillon 2 | 192052668 | 936900522 | 7 | 1 758 m² / 101×49 | 2593936 / 1119640 | 22,2 m |
| T2 | Av. de Tourbillon 12 | 192052676 | 936900524 | 7 | 1 096 m² / 72×33 | 2594030 / 1119670 | 22,2 m |
| Hôtel et salle | Av. de Tourbillon 18 et 24 | 192052881, 192052680 | 936900526 | 9 | 1 597 m² / 51×46 | 2594121 / 1119665 | 28,4 m |
| Sémaphores 6-14 | Rue des Sémaphores 6a | 192052694 | 936900528 | 8 | 1 794 m² / 101×40 | 2594036 / 1119610 | 25,3 m |
| Sémaphores 3-9 | Rue des Odyssées 2a | 192052687 | 936900529 | 8 | 1 580 m² / 89×38 | 2594014 / 1119634 | 25,3 m |
| Gare 4-6 | Place des Foudres 1 | 192052690 | 936900537 | 8 | 689 m² / 35×29 | 2593950 / 1119600 | 25,3 m |

Absente de la surface 2022 et des hauteurs officielles. OSM indique 5 niveaux partout ; la maquette a pris le RegBL (7 à 9), via `07_SUIVI/registre_batiments.json`.

**Immeubles « Tango » en face** (Av. de Tourbillon 11 à 19, EGID 191875868 à 191875872, 7 étages, 2023) : une seule emprise OSM 1151997202 (2 208 m² / 84×51). Surface 2022 : 21,5 m (chantier possible). Hauteur officielle locale 4,9 m : **ancien bâti, fausse ici**. Ajouté à la maquette par `bloc_gare_sud.py`.

## 2. Lycée-Collège Ella Maillart : présent, forme à revoir
| Adresse | EGID | OSM | Étages | Emprise | E / N | Maquette |
|---|---|---|---|---|---|---|
| Rue des Casernes 1 (2026) | 191974955 | 222854905 | 4 (RegBL) | 7 241 m² / 121×121 | 2594843 / 1119661 | bloc plat de 12,9 m |

Aucune hauteur locale. La presse décrit un bâtiment bas à coursives : le bloc unique est sans doute trop simple.

## 3. Route de Préjeux
Attention : le RegBL a aussi des **maisons anciennes** aux « Route de Préjeux 26 à 36 » vers E 2596620 / N 1120850 (EGID 952886, 190202919…). Ne pas les confondre avec les immeubles neufs.

| N° | EGID | Étages, année | Surface RegBL | E / N | Emprise OSM | Maquette |
|---|---|---|---|---|---|---|
| 28 | 191869186 | 8, 2023 | 460 m² | 2595457 / 1120047 | 1570003398 : 557 m² / 29×37 | présent |
| 30 | 191869187 | 7, 2023 | 418 m² | 2595434 / 1120000 | 1570003399 : 547 m² / 35×30 | présent |
| 27 | 191602955 | 5, 2026 | 529 m² | 2595478 / 1120120 | 397284363 : 1 056 m² / 55×45 | présent (15,5 m + base) |
| 29, 31, 33 | 191602956 à 958 | 5, 2025-26 | 459, 278, 278 m² | 2595460-545 / 1120094-151 | aucune | **absents** |
| 35, 37 | 191602960, 961 | 5, 2025 | 278 m² chacun | 2595509 / 1120146 et 2595498 / 1120165 | 236865539 (`construction`) | **absents** |
| 39, 41, 43, 45 | 191602962 à 965 | 5, 5, 5, 4 ; 2025-26 | 351, 351, 439, 260 m² | 2595496-563 / 1120137-195 | aucune à l'adresse | **absents** |
| 26 (autorisé) | 192103626 | 8 prévus | 416 m² | 2595407 / 1120032 | aucune | ne pas construire |

Surface 2022 au 28 et au 30 : 23,6 et 21,3 m (à prendre avec prudence : chantier). Pas de hauteur officielle.

## 4. Hôpital et campus santé
| Objet | EGID | Étages | Emprise | E / N | Hauteur | Maquette |
|---|---|---|---|---|---|---|
| Hôpital (Grand-Champsec 80) | 953099 | 8 | OSM 216530487 : 10 076 m² / 142×104 | 2596031 / 1120359 | 35,3 m (surface 2022) ; 30,6 m (officielle) | présent |
| Extension | non identifié | non vérifié | OSM 996685264 : 135×101 m de rectangle englobant | environ 2595887-6022 / 1120246-347 | non vérifiable (les 14,1 m de 2022 sont l'ancien état du site) | **absente** |
| Campus santé (probable : Grand-Champsec 76, en construction) | 191968053 | 4 | 6 725 m² RegBL, **aucun contour local** | 2595868 / 1120188 | aucune (terrain nu en 2022) | **absent** |

## 5. Energypolis : présent (volumes officiels)
| Adresse | EGID | Étages | Emprise OSM | E / N | Surface 2022 | Officielle |
|---|---|---|---|---|---|---|
| Industrie 17 | 9025665 | 5 | 222854896 : 1 184 m² / 55×34 | 2594035 / 1119499 | 21,2 m | 43,2 m (voisin ou superstructure : à contrôler) |
| Industrie 19 | 191634617 | 8 | 245089409 : 1 485 m² / 80×36 | 2594110 / 1119516 | 27,3 m | 30,6 m |
| Industrie 21 | 191634618 | 9 | 714438062 : 711 m² / 40×27 | 2594187 / 1119544 | 31,6 m | 34,5 m |
| Industrie 23 | 191634620 | 8 | 245089410 : 2 283 m² / 103×46 | 2594266 / 1119554 | 26,3 m | 30,6 m |
| Industrie 23a | 192066755 | 1 (2024) | aucune | 2594251 / 1119570 | aucune | petit volume, absent |

## 6. Autres neufs de Champsec sans volume
| Adresse | EGID | Étages | Surface | E / N | Remarque |
|---|---|---|---|---|---|
| Casernes 61a, 61b (2023) | 191786540, 541 | 5 | 527, 526 m² | 2595710 / 1119593 ; 2595670 / 1119604 | **15,3 et 16,7 m** mesurés en 2022 ; aucun contour |
| Casernes 59a, 59b, 59c | 191786537 à 539 | 5 | 523, 1 375 m² | 2595614 / 1119578 ; 2595683 / 1119555 | 59b fini 2025, les autres en chantier |
| Grand-Champsec 23a | 191960408 | 8 | 302 m² | 2595591 / 1120026 | chantier ; OSM 686472288 (415 m²) |
| Route de Bramois 44 et 40 | 191896632, 191418970 | 9 et 6 | 1 409, 579 m² | 2596941 / 1119598 ; 2596875 / 1119590 | chantier |
| Promenade du Canal 67, 69 | 192099292, 290 | 5 | 104, 152 m² | 2595019 / 1120337 ; 2594998 / 1120350 | chantier |

Grand-Champsec 2 (EGID 191786536, 5 étages) est présent (volume officiel).

## 7. Grands immeubles anciens : présents (volumes officiels)
| Adresse | EGID | Étages | Hauteur officielle | Surface 2022 |
|---|---|---|---|---|
| Maurice-Troillet 95 | 953683 | 14 | 47,5 m | 44,1 m |
| Envol 1 | 954393 | 14 | 45,3 m | 40,8 m |
| Envol 11 | 954400 | 14 | 45,3 m | 42,0 m |
| St-Guérin 28-30 | 954382, 954383 | 12 | 43,3 m | 37,6 m |
| Maurice-Troillet 1 | 954410 | 12 | 41,9 m | 36,8 m |
| Av. de France 69 | 954391 | 10 | 38,1 m | 34,0 m |
| Vissigen 62 | 953850 | 11 | 36,7 m | 32,9 m |
| Maurice-Troillet 127 | 953731 | 11 | 35,7 m | 32,5 m |
| Grand-Champsec 15, 13 | 953089, 953136 | 10 | 34,7 et 34,0 m | 30,2 et 29,6 m |
| Rue du Parc 18 | 953816 | 10 | 32,8 m | 29,1 m |

## Pour la session principale
- Ajouter en priorité, avec les étages du RegBL : Casernes 61a-b (hauteur mesurée disponible), puis Préjeux 29-45, puis campus santé et extension (volumes de chantier).
- Contours manquants : à dessiner d'après l'orthophoto 2023 locale (si le bâtiment y figure, non vérifié), ou rafraîchir OSM (**téléchargement : accord de l'auteur**).
- Vérifier d'abord dans le `.blend` : la présence est déduite de la carte du 25.12.
