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

Plan quartier par quartier : images libres listées, accord de l'auteur, téléchargement, fiche du quartier, mise à jour de la carte ; ce qui reste vide va sur la liste du relevé.

En cours : , liste des images libres à télécharger (accord nécessaire), alentours, montagnes, golf et chantiers, vidéos de drone.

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
