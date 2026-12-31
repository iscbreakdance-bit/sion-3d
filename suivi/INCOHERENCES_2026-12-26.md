# Incohérences repérées le 26.12 (rendus du 25 et du 26.12, sans nouveau calcul)

Constat sur 6 vues seulement ; le reste de la ville n'a pas été regardé.

| # | Lieu (vue) | Ce qui cloche | Cause | Correction | État |
|---|---|---|---|---|---|
| 1 | Rue de Lausanne | fenêtres noires sans cadre à côté de fenêtres complètes | `menuiseries.py` s'arrêtait à y = 130, la rue est vers y = 115 | zone étendue à y = 90, relancer `menuiseries.py` | corrigé, vérifié en image le 26.12 ; restent des fenêtres au ras du sol à gauche |
| 2 | Toute la ville | rangées de fenêtres en trop, fenêtres sous le terrain (6 917 vitres) | `facades.py` part de la base du volume, pas de la rue | mesure façade sur rue seulement, puis retrait après contrôle en image | n° 14 corrigé ; 225 maisons sur 664 à vérifier (chiffre indicatif) |
| 3 | Cathédrale | arbres en boules à facettes à côté de plantes détaillées ; grande plante au premier plan | deux styles de végétation mélangés | un seul modèle d'arbre avec tronc ; retirer les grandes feuilles des places | à faire |
| 4 | Planta | sapins en cônes, styles différents des arbres voisins | modèles de forêt réutilisés en ville | même arbre de ville qu'au point 3 | à faire |
| 5 | Grand-Pont | plaques grises, motif ondulé par endroits, rectangle sombre et croix blanche au sol | couches de sol superposées (cause à confirmer) | sonder avec `sonde_secteur.py` | à diagnostiquer |
| 6 | Rue de Conthey | vue très sombre, dalle grise dans le pavé | ruelle étroite à l'ombre ; dalle non identifiée | vérifier la dalle ; ne pas tricher l'éclairage sans accord | à diagnostiquer |
| 7 | Lausanne, Conthey | passants énormes devant la caméra, sans visage | caméra trop proche des passants | déplacer la caméra d'audit ; passants à revoir si vus de près | à faire |

© swisstopo · © OpenStreetMap contributors
