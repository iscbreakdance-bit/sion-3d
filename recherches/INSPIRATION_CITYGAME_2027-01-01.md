

Vu aujourd'hui : centre vu en drone, rue du Grand-Pont à pied, entrée de Valère, Cour de Gare. « Chez nous » vient des scripts et du journal : le `.blend` n'a **pas** été ouvert. L'ordre est mon jugement.

## L'idée principale : trois niveaux de détail

| Distance | Ce que le jeu montre | Règle pour nous |
|---|---|---|
| Lointain | montagnes en image de fond, sol photo, bâtiments simples | garder relief + orthophoto, ne rien détailler |
| Quartier (drone) | toits avec pans, petits volumes blancs dessus, fenêtres lisibles, arbres en volume, rues à leur couleur | le minimum pour **toute** la ville |
| Rue (à pied) | reliefs réels : arcades, balcons, marches, volets, vitrines, pavés | seulement les rues et lieux choisis |

## Liste courte, par priorité

| # | Élément | Forme vue dans le jeu | Chez nous | Comment (nos sources) |
|---|---|---|---|---|
| 1 | Toits | pans débordants, cheminées et édicules posés en nombre, lucarnes, deux ou trois teintes d'ardoise et de tuile ; toits plats avec rebord | volumes et couleurs | swissBUILDINGS3D + orthophoto ; petits objets en instances |
| 2 | Façades répétées | fenêtres en creux, volets, cadres, portes cintrées, bandeaux d'étage | génériques hors Grand-Pont | petit kit modulaire (fenêtre, volet, porte, balcon, corniche) ; étages du RegBL |
| 3 | Rez-de-chaussée | vitrines avec un intérieur simple derrière le verre, stores, terrasses, enseignes | partiel | même kit + nos photos ; aucune marque copiée |
| 4 | Balcons | grands plateaux filants avec garde-corps à barreaux (Cour de Gare) : très lisibles | volumes simplifiés | modificateur en série le long de la façade ; photos Cour de Gare |
| 5 | Sol des rues | pavés en arcs, dalles plus claires, trottoirs, marches devant les arcades | en partie | matières CC0 ; OSM `surface=*` ; orthophoto pour les zones |
| 6 | Monuments | arcades à piliers et chapiteaux, fontaine à statue, portail à voussures, escalier en demi-cercles, mur en moellons irréguliers | premiers passages | à la main, un par un, d'après nos photos |
| 7 | Mobilier | lampadaires propres à chaque rue, bacs à fleurs, drapeaux, plaques de rue, armoires, vélos | en partie | un objet par type, placé en instances ; positions OSM et photos |
| 8 | Végétation | plusieurs silhouettes d'arbres, alignements d'avenue, touffes d'herbe au pied des murs, massifs | arbres approximatifs | quatre ou cinq arbres en instances ; `OSM_ARBRES.json` |
| 9 | Relief | rochers sous les châteaux avec leur propre matière, murs de soutènement | terrain seul (à vérifier) | swissALTI3D 0,5 m ; matière rocheuse CC0 sur les fortes pentes |
| 10 | Vie | passants, pigeons, voitures au loin | passants posés, voitures absentes | modèles CC0 ; aucune personne ni plaque réelle |

## Où le jeu est faible (ne pas imiter)
- Taches grises plates au sol du Grand-Pont.
- Grandes surfaces de sol uniformes et floues à la Cour de Gare.
- Façades ordinaires qui se ressemblent.

## Par où commencer
1. Toits (1) sur la vieille ville et le centre : c'est ce qui se voit le plus.
2. Un kit de façade (2 et 3) essayé sur **une** rue avant de l'étendre.
3. Une rue témoin complète (1 à 8) pour juger le coût avant le reste.


## Limites
Pas vus aujourd'hui : intérieurs, stade, Îles, aéroport, villages, nuit et météo (en partie décrits dans les fiches citées).
