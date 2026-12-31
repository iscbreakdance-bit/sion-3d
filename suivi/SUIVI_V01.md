# SION 1950 — Suivi V01

## Réalisé

- Scène créée et rouverte avec Blender 4.5.0 : `05_BLENDER/SION_1950_V01_TERRAIN.blend`.
- Aperçu produit : `05_BLENDER/SION_1950_V01_TERRAIN.png`.
- Contrôle technique réussi : `07_SUIVI/controle_v01_corrige.json`.
- 640 000 sommets, grille de 3 995 × 3 995 m dans une zone de 4 × 4 km, pas de 5 m.
- Géoréférencement EPSG:2056 ; origine locale E 2594000, N 1120000 ; 1 unité = 1 m.
- Quatre repères positionnés par projection verticale sur le terrain : Tourbillon 655,24 m ; Valère 612,08 m ; Majorie 546,78 m ; Tour des Sorciers 523,49 m.

## Sources et limites

- Terrain : swisstopo swissALTI3D 2024, 33 tuiles de 2 m, rééchantillonné à 5 m. C'est un **proxy moderne**, pas un relevé de 1950.
- Repères : positions indiquées dans `02_CARTES/reperes.csv`. Ce sont des **repères**, pas des modèles de monuments.
- Aucun bâtiment, aucune route et aucun tracé historique du Rhône n'est encore reconstitué.
- Les orthophotos `Sion_1950_4000.png` à `Sion_1955_4000.png` sont strictement identiques : leur date locale n'est pas validée. Elles ne comptent pas comme six preuves historiques distinctes.
- Photo 990 de 1946 non téléchargée après une réponse HTTP 429 ; aucune nouvelle tentative automatique.

## Erreur de contrôle conservée

Le premier contrôle attendait 4 000 m entre les sommets extrêmes. La valeur correcte est 3 995 m pour 800 points espacés de 5 m. Le résultat initial reste dans `controle_v01.json` ; le terrain n'a pas été modifié.

## Prochaine étape

Préparer des aperçus allégés des photos aériennes de 1946 et vérifier les métadonnées des orthophotos avant toute extraction de contours.
