# Carte de progression — Sion 3D (25.12.2026)

Produite par `06_SCRIPTS/carte_progression.py` (sans Blender). Carte : `carte_progression/carte.svg`. Détail : `carte_progression/batiments.csv` (un bâtiment par ligne) et `secteurs.csv`.

## Comment lire
- Base de comptage : emprises de bâtiments OpenStreetMap **dans la limite communale** (swissBOUNDARIES3D).
- « Volume présent » est **déduit des données source** (tuiles swissBUILDINGS3D locales et liste des immeubles ajoutés), complétées par la mesure dans `SION_3D.blend` (7187 emprises).
- Le quartier est le nom OSM le plus proche : **approximatif**, ce ne sont pas des limites officielles.
- 34 emprises sans rien de construit sur la vue aérienne sont exclues (`controle_aerien.json`).
- Une emprise OSM n'est pas toujours un immeuble (couverts, annexes) : les N0 sont à contrôler avant d'agir.

| Niveau | Sens | Bâtiments | Part |
|---|---|---|---|
| N0 | sans volume dans la maquette (mesuré) | 9 | 0.1 % |
| N1 | volume ajouté : hauteur mesurée (swissSURFACE3D), officielle, OSM ou supposée (approximatif) | 906 | 12.6 % |
| N2 | volume officiel swisstopo, façade unie ou fenêtres génériques hors centre | 4621 | 64.3 % |
| N3 | volume officiel dans le secteur fin (terrain 1 m, photo 10 cm) ; façade inventée ou générique | 1528 | 21.3 % |
| N4 | volume officiel, teintes de façade prises sur des photos de la rue (estimé, pas maison par maison) | 123 | 1.7 % |
| **Total** | | **7187** | |

Sur les 9 N0, **7 font moins de 50 m²** (annexes, couverts) ; 2 font 50 m² ou plus.

Fiabilité : géométrie officielle = « vérifiée » à la source (N2 à N4) ; couleurs de toit d'après photo aérienne = « estimées » ; façades, fenêtres, intérieurs = « estimés » (N4) ou « approximatifs » (N1 à N3).

## Par quartier (approximatif)

| Quartier | Bâtiments | N0 | N1 | N2 | N3 | N4 | Volume présent | Façade d'après photo |
|---|---|---|---|---|---|---|---|---|
| Sion | 1815 | 2 | 113 | 173 | 1407 | 120 | 100 % | 7 % |
| Bramois | 1334 | 6 | 311 | 1017 | 0 | 0 | 100 % | 0 % |
| La Muraz | 464 | 0 | 48 | 413 | 0 | 3 | 100 % | 1 % |
| Uvrier | 440 | 0 | 13 | 427 | 0 | 0 | 100 % | 0 % |
| Pont de la Morge | 412 | 0 | 58 | 354 | 0 | 0 | 100 % | 0 % |
| Turin | 400 | 0 | 53 | 317 | 30 | 0 | 100 % | 0 % |
| Arvillard | 394 | 0 | 74 | 320 | 0 | 0 | 100 % | 0 % |
| Petit Champsec | 360 | 0 | 21 | 255 | 84 | 0 | 100 % | 0 % |
| Îles Bourgeoisiales | 253 | 0 | 38 | 215 | 0 | 0 | 100 % | 0 % |
| Grand Champsec | 227 | 0 | 44 | 176 | 7 | 0 | 100 % | 0 % |
| Les Agettes | 180 | 0 | 14 | 166 | 0 | 0 | 100 % | 0 % |
| Pravidondaz | 174 | 0 | 28 | 146 | 0 | 0 | 100 % | 0 % |
| Salins | 152 | 0 | 27 | 125 | 0 | 0 | 100 % | 0 % |
| Crête-à-l'Oeil | 148 | 0 | 15 | 133 | 0 | 0 | 100 % | 0 % |
| Les Zeffeuges | 105 | 0 | 5 | 100 | 0 | 0 | 100 % | 0 % |
| Préjeux | 100 | 1 | 20 | 79 | 0 | 0 | 99 % | 0 % |
| Les Mayens de Sion | 95 | 0 | 6 | 89 | 0 | 0 | 100 % | 0 % |
| La Vernaz | 91 | 0 | 13 | 78 | 0 | 0 | 100 % | 0 % |
| Molignon | 43 | 0 | 5 | 38 | 0 | 0 | 100 % | 0 % |

## Trous de couverture : les 15 secteurs avec le plus de bâtiments sans volume repéré (à contrôler d'abord)

| Secteur (coin sud-ouest LV95) | Bâtiments | N0 | N1 | N2 | N3 | N4 | Volume présent | Façade d'après photo |
|---|---|---|---|---|---|---|---|---|
| E2596500_N1120000 | 169 | 2 | 60 | 107 | 0 | 0 | 99 % | 0 % |
| E2597000_N1119500 | 248 | 2 | 44 | 202 | 0 | 0 | 99 % | 0 % |
| E2593000_N1120000 | 181 | 1 | 7 | 0 | 173 | 0 | 99 % | 0 % |
| E2594000_N1120500 | 134 | 1 | 6 | 0 | 127 | 0 | 99 % | 0 % |
| E2597500_N1120000 | 200 | 1 | 48 | 151 | 0 | 0 | 100 % | 0 % |
| E2597000_N1120000 | 451 | 1 | 115 | 335 | 0 | 0 | 100 % | 0 % |
| E2597500_N1119000 | 11 | 1 | 0 | 10 | 0 | 0 | 91 % | 0 % |
| E2593500_N1119500 | 173 | 0 | 11 | 0 | 157 | 5 | 100 % | 3 % |
| E2593500_N1120500 | 130 | 0 | 2 | 0 | 128 | 0 | 100 % | 0 % |
| E2593000_N1120500 | 48 | 0 | 4 | 0 | 44 | 0 | 100 % | 0 % |
| E2593000_N1119500 | 158 | 0 | 12 | 0 | 134 | 12 | 100 % | 8 % |
| E2596000_N1120000 | 10 | 0 | 0 | 10 | 0 | 0 | 100 % | 0 % |
| E2593500_N1120000 | 258 | 0 | 28 | 0 | 165 | 65 | 100 % | 25 % |
| E2593000_N1119000 | 47 | 0 | 3 | 0 | 44 | 0 | 100 % | 0 % |
| E2592500_N1119500 | 117 | 0 | 4 | 109 | 0 | 4 | 100 % | 3 % |

## Secteurs du centre (terrain fin)

| Secteur | Bâtiments | N0 | N1 | N2 | N3 | N4 | Volume présent | Façade d'après photo |
|---|---|---|---|---|---|---|---|---|
| E2593500_N1120000 | 258 | 0 | 28 | 0 | 165 | 65 | 100 % | 25 % |
| E2594000_N1120000 | 183 | 0 | 5 | 0 | 141 | 37 | 100 % | 20 % |
| E2593000_N1120000 | 181 | 1 | 7 | 0 | 173 | 0 | 99 % | 0 % |
| E2593500_N1119500 | 173 | 0 | 11 | 0 | 157 | 5 | 100 % | 3 % |
| E2593000_N1119500 | 158 | 0 | 12 | 0 | 134 | 12 | 100 % | 8 % |
| E2594000_N1120500 | 134 | 1 | 6 | 0 | 127 | 0 | 99 % | 0 % |
| E2593500_N1120500 | 130 | 0 | 2 | 0 | 128 | 0 | 100 % | 0 % |
| E2594000_N1119500 | 119 | 0 | 7 | 0 | 112 | 0 | 100 % | 0 % |
| E2592500_N1119500 | 117 | 0 | 4 | 109 | 0 | 4 | 100 % | 3 % |
| E2594000_N1119000 | 68 | 0 | 9 | 0 | 59 | 0 | 100 % | 0 % |
| E2594500_N1119500 | 65 | 0 | 6 | 0 | 59 | 0 | 100 % | 0 % |
| E2594500_N1119000 | 64 | 0 | 2 | 0 | 62 | 0 | 100 % | 0 % |
| E2593500_N1119000 | 62 | 0 | 7 | 0 | 55 | 0 | 100 % | 0 % |
| E2593000_N1120500 | 48 | 0 | 4 | 0 | 44 | 0 | 100 % | 0 % |
| E2593000_N1119000 | 47 | 0 | 3 | 0 | 44 | 0 | 100 % | 0 % |
| E2594500_N1120000 | 46 | 0 | 0 | 0 | 46 | 0 | 100 % | 0 % |
| E2594500_N1120500 | 25 | 0 | 3 | 0 | 22 | 0 | 100 % | 0 % |

## Monuments et ouvrages (état repris du journal, à confirmer à l'œil)

| Élément | Fiabilité | État |
|---|---|---|
| Valère | estimé (photos) | pierre, toits, 189 ouvertures ; créneaux sur trop de murs |
| Tourbillon | estimé | habillage fait ; ancien modèle superposé à trier |
| Majorie, Tour des Sorciers, Hôtel de Ville | estimé (photos) | fait, détails approximatifs |
| Cathédrale, Saint-Théodule, Palais du Gouvernement | estimé, cotes supposées | complétés le 23.12 |
| Église des Théâtres | approximatif | façade refaite ; clocher et fenêtres latérales manquants |
| Planta, Grand-Pont (pavage, lampadaires, arcades 4) | estimé | partiel ; arcades du Grand-Pont à faire |
| La Grenette (Grand-Pont) | estimé (cotes tirées d'une photo) | façade faite le 23.12 ; sol sous l'arcade et escalier à finir |
| Stade de Tourbillon, tour de contrôle de l'aéroport | approximatif | fait le 23.12 |
| Gare et quais, piscine/patinoire, hôpital | — | à faire (photos à prendre) |

© swisstopo · © OpenStreetMap contributors
