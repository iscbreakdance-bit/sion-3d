# Sion dans Unreal Engine 5.9 : plan de travail (23.12.2026)

Remplace `PLAN_UNITY.md` (l'auteur a choisi Unreal). Établi à partir de la documentation 5.9 et des fichiers de
l'installation (`~/Epic Games/UE_5.9`, version 5.9.0). **Unreal n'a pas été ouvert, rien n'a été importé ni
exporté**. Le 24.12, l'auteur a autorisé un export d'essai de la zone pilote. Tout ce qui suit est donc à essayer avant d'être sûr.

## L'essentiel
- La maquette (145 347 objets, 14,4 millions de faces au dernier comptage noté) se découpe et se simplifie avant import.
- Sur ce Mac (M2 Max, 64 Go), le plus beau d'Unreal fonctionne mais en partie **en version d'essai**.
- On peint l'herbe et les cailloux **directement dans Unreal** ; les Geometry Nodes de Blender ne passent pas.

## Ce que le Mac permet

| Fonction | État sur Mac Apple Silicon (documentation 5.9) |
|---|---|
| Nanite (détail automatique) | **bêta**, M2 ou plus |
| Virtual Shadow Maps (ombres) | **bêta**, M2 ou plus |
| Lumen logiciel (lumière indirecte) | disponible, M1 ou plus |
| Lumen matériel, MegaLights | **expérimental**, M2 ou plus |
| Datasmith (import) | Windows seulement |
| Sortie PSD du Movie Render Graph | Windows seulement |

La page « macOS Development Requirements » annonce Nanite en bêta sur M2+, mais la page Nanite ne cite pas le Mac.
À vérifier par un essai réel. macOS minimum : Sonoma 14.5 selon cette page (14.0 selon les notes de version) ;
Xcode 26.1.1 conseillé.

**Choix conseillé :** Lumen logiciel, Nanite activé sur les bâtiments après essai, et un réglage de repli (LOD classiques,
ombres simples) si les images par seconde sont trop basses.

## Limites à connaître
- **Nanite** : matériaux opaques ou découpés seulement (pas de transparence : l'eau et le verre restent à part).
- **Lumen logiciel** : ne voit que les meshes fixes, les instances et le Landscape ; il ignore les matériaux qui bougent
  (vent) ; portée de 200 m par défaut, 800 m au maximum ; activer « Generate Mesh Distance Fields ».
- **Nanite Foliage** (végétation détaillée) et **Dynamic Wind** : expérimentaux. Ne pas bâtir le projet dessus.

## World Partition (la ville chargée par morceaux)
- Créer une carte « Open World » : World Partition, un fichier par objet, Data Layers et HLOD y sont actifs.
- Réglages par défaut : cellules de 128 m, chargées à 256 m. Grille du feuillage : 256 m.
- Data Layers utiles : « aujourd'hui », « 1950 », « intérieurs ».
- HLOD : versions simplifiées automatiques pour le lointain (Valère et Tourbillon doivent rester visibles : à part).
- Garder le centre-ville près de l'origine (0,0,0).

## Terrain (Landscape) et peinture
- Hauteurs : image **16 bits en gris**. Couches de peinture : une image **8 bits en gris par matière**.
  La taille par défaut est 505 × 505 points.
- Notre `carte_peinture_RGBA.png` devra être séparée en 4 images grises (herbe, jardin, cailloux, eau). Pas encore fait.
- Matières du sol : herbe, terre, gravier, pavé, goudron, roche, vigne, sable.

## Végétation et cailloux : deux pinceaux
1. **Foliage Mode** (Maj+3), le choix sûr : on choisit un modèle et on peint ; Maj + peinture efface. Les objets sont
   des instances (un modèle, des milliers de copies). Sur les modèles Nanite, la distance de disparition ne s'applique
   pas : limiter la densité (`foliage.DensityScale`).
2. **PCG** (actif par défaut) : des règles automatiques (« herbe sur la couche herbe, pas sur les routes »).
   Son **mode éditeur au pinceau** (Draw Spline, Draw Spline Surface, Paint, Volume) est **expérimental**.

## Eau
- Le plugin **Water** existe mais il est **expérimental** (version 0.1, désactivé par défaut).
- Essai à faire sur une copie de projet : rivière pour le Rhône et la Sionne. Repli sûr : une surface suivant le lit,
  avec un matériau transparent animé écrit par nous.
- Fontaines : petit matériau d'eau et particules.

## Soleil, ciel, heure
- Activer **Sun Position Calculator** : l'acteur « Sun and Sky » réunit soleil, ciel, atmosphère et nuages.
- Entrer la position de Sion (environ 46,23° N, 7,36° E, fuseau +1), la date et l'heure. Lumière « Movable » pour
  changer l'heure pendant le jeu.
- Activer « Extend default luminance range » dans les réglages d'exposition automatique.

## Vent et arbres qui bougent
- Choix sûr : mouvement des sommets dans le matériau des feuilles et de l'herbe, sur une distance courte.
  Il coûte plus cher avec Nanite et Lumen logiciel ne le prend pas en compte.
- Dynamic Wind avec Nanite Foliage : plus riche, mais expérimental et non vérifié sur Mac.

## Collisions et navigation
- Collisions simples (boîtes, formes basses) pour les bâtiments ; le Landscape a la sienne.
- Navigation : NavMesh, génération « Static ». La version découpée pour World Partition est **expérimentale** :
  commencer avec un NavMesh ordinaire sur la tuile pilote.
- Vie : quelques piétons et véhicules au début ; les extensions MassAI et MassCrowd existent (non étudiées).
- Bibot : modèle et squelette en FBX, animations retouchées dans Unreal.

## Vidéo
- **Sequencer** pour les caméras et l'animation, **Movie Render Queue** pour le rendu.
- Movie Render Graph : bêta. Sa sortie PSD est réservée à Windows.

## Import depuis Blender

| Format | Avis |
|---|---|
| **FBX** | choix principal pour bâtiments, petits modèles et personnages (Unreal attend FBX 2020.2 ; des écarts de version peuvent poser problème) |
| **glTF / GLB** | pris en charge par Interchange (actif par défaut) ; à comparer au FBX |
| **USD** | bêta ; intéressant plus tard pour garder la hiérarchie |
| **Datasmith** | importateurs Windows seulement, et Blender n'est pas dans la liste : **écarté** |

Unités et axes : Blender en mètres, Unreal en centimètres. Conversion attendue pour les positions :
`X = x × 100`, `Y = −y × 100`, `Z = z × 100`, rotation autour de la verticale inversée. **À confirmer avec un cube de
1 m et une flèche** avant tout import. (`positions.csv` du prototype applique déjà cette conversion.)

Les matériaux à nodes ne passent pas : cuire les images ou refaire les matériaux dans Unreal (bibliothèque commune :
crépi, pierre, tuile, ardoise, pavé, bois).

## Budgets de départ (propositions, à mesurer — ce ne sont pas des chiffres d'Epic)

| Mesure | Budget sur M2 Max |
|---|---|
| Images par seconde | 30 à 60 en 1440p |
| Mémoire du jeu | moins de 16 Go |
| Textures | moins de 6 Go |
| Tuile de 500 m sans Nanite | moins de 2 millions de triangles affichés |
| Herbe | visible jusqu'à 40–60 m |

Ne pas faire tourner Unreal et un rendu Blender (environ 22 Go) en même temps.

## Ordre de travail
1. **l'auteur demande de reprendre Unreal** (rien ne s'ouvre avant).
2. Essai technique vide : projet Open World, Nanite, Lumen, Sun and Sky, mesurer les images par seconde.
3. Essai d'échelle et d'axes (cube, flèche).
4. **Tuile pilote** 500 × 500 m (Planta ou Grand-Pont) : terrain, bâtiments, feuillage, eau, soleil, vent, navigation.
5. Corriger les budgets, puis écrire les scripts d'export par tuile (lecture seule sur la maquette).
6. Étendre, puis animations, jeu et vidéos.

## Décisions à prendre par l'auteur
- Quand reprendre Unreal.
- Jeu sur ce Mac seulement, ou aussi Windows (plus de fonctions stables) ?

## Crédits obligatoires
swisstopo, « © OpenStreetMap contributors » (ODbL), auteurs des photos Wikimedia Commons utilisées.

## Sources
Documentation 5.9, base `https://dev.epicgames.com/documentation/en-us/unreal-engine/` :
`macos-development-requirements-for-unreal-engine`, `unreal-engine-5-9-release-notes` (lues en partie),
`nanite-virtualized-geometry-in-unreal-engine`, `lumen-technical-details-in-unreal-engine`, `nanite-foliage`,
`world-partition-in-unreal-engine`, `creating-and-using-custom-heightmaps-and-layers-in-unreal-engine`,
`foliage-mode-in-unreal-engine`, `pcg-editor-mode-in-unreal-engine`, `water-system-in-unreal-engine`,
`sun-and-sky-actor-in-unreal-engine`, `geographically-accurate-sun-positioning-tool-in-unreal-engine`,
`navigation-system-in-unreal-engine`, `world-partitioned-navigation-mesh`, `movie-render-pipeline-in-unreal-engine`,
`universal-scene-description-usd-in-unreal-engine`, `importing-static-meshes-using-fbx-in-unreal-engine`,
`importing-gltf-files-into-unreal-engine`, `datasmith-supported-software-and-file-types`.
Statuts « expérimental / bêta » des extensions : fichiers `.uplugin` de l'installation.

**Non vérifié dans la documentation** (pages vides à la lecture ou non lues) : réglages du vent, détail du plugin Water,
Movie Render Graph, Sequencer.
