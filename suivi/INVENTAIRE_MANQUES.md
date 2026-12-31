# Ce qui manque à la maquette (22.12)

Recherche par un sous-agent (pages lues, rien téléchargé). Seuls les défauts des lots 1 ont été revus à l'image par la session principale ; les autres lignes ne sont pas vérifiées dans le .blend.

## Lot 1 — défauts visibles (en cours, sans téléchargement)
- Rubans gris des falaises sur Valère et Tourbillon (`murs_osm.py`).
- Grand-Pont en asphalte avec des lignes de route au lieu du pavé (`pavage_osm.py`).
- Damier rouge sur l'enceinte ouest de Tourbillon (à examiner).

## Lot 2 — faisable avec les données déjà là
- Vignes : rangs et murets au lieu d'aplats kaki (531 polygones OSM).
- Immeubles absents (41 empreintes ≥ 700 m² sans volume) : Cour de Gare (îlots Tourbillon 1/2, Rail 2, Centre 2), Mayennets 1 et 2, Centre Étoile, une école, une clinique. Extrusion des empreintes OSM avec leurs niveaux.
- Arcades du Grand-Pont.
- Gare CFF et marquises, gare routière couverte.
- Stade de Tourbillon (tribunes), patinoire et piscine (toitures), aéroport (tour, hangars).

## Lot 3 — monuments un par un (photos libres sur Commons)
La Grenette, Casino, Palais épiscopal, pharmacie Uffembort (fresques), Maison Supersaxo, Maison de la Cible, Maison du Diable,
chapelle de Tous-les-Saints, Tour du Guet, église du Sacré-Cœur, église Saint-Guérin, Château de Montorge, Les Arsenaux,
ancien pénitencier, centrale de Chandoline et conduite forcée, pont de Chandoline, passerelles de Vissigen et de Bramois,
hôpital, campus Energypolis, tours de Saint-Guérin et de l'Ouest, place de la Planta (pavage à bandes).
Deux hauteurs suspectes à contrôler : objet de 199 m (46.22036, 7.36804) et de 104 m (46.2334, 7.3615).

## Données à télécharger (accord nécessaire, source « © swisstopo »)
| Donnée | Taille | Sert à |
|---|---|---|
| swissSURFACE3D Raster 0,5 m (2022) | 12–14 Mo/km² | arbres, toits récents, murets |
| swissALTI3D 0,5 m (2024), coteaux | 16–17 Mo/km² | terrasses et falaises réelles |
| SWISSIMAGE 10 cm (2023), hors secteur déjà présent | 55–64 Mo/km² | sol net, rangs de vigne |
| swissBUILDINGS3D 3.0 national (2026) | 13 960 Mo | volumes neufs (Cour de Gare non vérifiée) |
| Mensuration officielle Valais, bâtiments | non vérifiée | empreintes exactes ; conditions d'usage à lire |
