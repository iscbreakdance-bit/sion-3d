# Intégration des données locales : bilan du 31.12.2026

Bilan en lecture seule : rien supprimé, rien déplacé, Blender non lancé. Tailles en Go (1 Go = 1 milliard d'octets). Détail : `INTEGRATION_DONNEES_2026-12-31.csv`.

## Les intégrations les plus utiles (classées par gain visible, estimation)

1. **Sol au 10 cm** (`swissimage_2023_10cm`). Hors du secteur fin, le sol vient d'une image à 2 m par pixel. Proposition : une texture à 0,5 m par tuile de 1 km, essayer 1 tuile, mesurer la mémoire, puis continuer.
2. **Toits d'après la photo, plus loin** (mêmes tuiles). Étendre `toits_echantillonner.py` au-delà de ±1 km ; ensuite les marquages jaunes et blancs avec `marquages_ortho_extraire.py`.
3. **Arbres et toits avec swissSURFACE3D** (`SurfaceModel`). Surface moins terrain = position et hauteur des arbres ; forme des toits des 515 bâtiments ajoutés. Vérifier aussi la tour de Tourbillon.
4. **Nuage ScanVan** (`dense_extrait`). Le long du trajet seulement (avenue Ritz, cathédrale, avenue de la Gare) : façades, murs, lampadaires, signaux aux vraies places et hauteurs. Découper par tronçon : 3,6 Go ne s'ouvrent pas d'un bloc sans risque pour la mémoire.
5. **swissBUILDINGS3D 3.0** (2 fichiers, 44 Mo). Toits détaillés et débords. Essayer d'abord sur le centre.

Ensuite : images ScanVan pour les textures de façades ; époque de construction du RegBL pour le style des façades.

## Place récupérable

| Quand | Quoi | Go |
|---|---|---|
| Maintenant (doublon) | `scanvan.zip` | 17,51 |
| Après étapes | nuage dense 3,60 ; images ScanVan 2,51 ; orthophotos 10 cm 2,17 ; SurfaceModel 0,59 ; tif du secteur fin 0,31 ; officiel 0,15 ; Terrain_commune 0,13 ; bâtiments 3D 0,08 ; swissBUILDINGS 3.0 0,04 ; Terrain 0,04 | 9,60 |
| **Total possible** | | **27,11** |

La place n'est rendue qu'après vidage de la Corbeille. D'après le journal du 30.12, 1,72 Go de ce projet y sont déjà (non revérifié).

## Avant de supprimer le zip

- Les 707 fichiers extraits (699 images, géodésie, nuage dense géoréférencé, nuage clairsemé, etc.) ont le même CRC que dans le zip.
- Non extraits : les calculs intermédiaires `omvg` (12,9 Go décompressés) et les nuages sans géoréférence. Ils se retéléchargent : https://zenodo.org/records/4751083.
- Une autre session a extrait le nuage à 17 h 11 : vérifier qu'elle a terminé.

## À ne pas supprimer

- `Secteur_fin/textures` (0,16 Go) et `Orthophotos_actuelles/Sion_commune_actuelle_3072.png` : **lus par `SION_3D.blend`**.
- `05_BLENDER/assets_vegetation` : textures lues par le `.blend`.
- `scanvan_sion_2020/contenu/*/geodesy` : lu par `carte_releve.py` et `bilan_releve.py`.
- Les photos de référence et leurs fichiers de crédits.

## Dossier par dossier

| Dossier | Go | Déjà intégré | État |
|---|---|---|---|
| `01_REFERENCES/scanvan_sion_2020/scanvan.zip` | 17,51 | archive d’origine | supprimable maintenant (doublon) |
| `01_REFERENCES/scanvan_sion_2020/dense_extrait` | 3,60 | rien dans la maquette | supprimable après une étape |
| `01_REFERENCES/scanvan_sion_2020/contenu` | 2,53 | trace du trajet dans les cartes ; 90 vues dérivées | gardé : un script ou le .blend le lit |
| `03_GEODATA/swissimage_2023_10cm` | 2,17 | vues aériennes des 31 fiches ; pas la maquette | supprimable après une étape |
| `03_GEODATA/SurfaceModel` | 0,59 | hauteurs de 515 bâtiments ajoutés, gare et stade | supprimable après une étape |
| `03_GEODATA/Secteur_fin/textures` | 0,16 | texture du sol du secteur fin | gardé : un script ou le .blend le lit |
| `03_GEODATA/Secteur_fin (8 tif)` | 0,31 | terrain fin, couleurs des toits, marquages jaunes et blancs, vignes | supprimable après une étape |
| `03_GEODATA/Terrain_commune` | 0,13 | terrain de toute la commune | supprimable après une étape |
| `03_GEODATA/Terrain` | 0,04 | premier secteur | supprimable après une étape |
| `03_GEODATA/2026-12-28_officiel` | 0,15 | étages RegBL ; murs et couverts | supprimable après une étape |
| `03_GEODATA/Batiments_3D` | 0,08 | tous les bâtiments officiels | supprimable après une étape |
| `03_GEODATA/swissbuildings3d_3_0_2020` | 0,04 | rien | supprimable après une étape |
| `03_GEODATA/Details_modernes` | 0,05 | rues, détails urbains, repères des châteaux | gardé : un script ou le .blend le lit |
| `03_GEODATA/OSM_commune + Routes_fusion + Limites_communales` | 0,06 | routes, mobilier, murs, pavage, vignes, toponymes | gardé : un script ou le .blend le lit |
| `03_GEODATA/Orthophotos_actuelles` | 0,04 | sol de la commune | gardé : un script ou le .blend le lit |
| `03_GEODATA/Orthophotos_historiques` | 0,04 | abandonné (ville actuelle depuis le 28.12) | gardé : un script ou le .blend le lit |
| `03_GEODATA/Batiments + Orthophotos` | 0,00 | - | gardé : un script ou le .blend le lit |
| `01_REFERENCES/photos_libres_lotA_2026-12-31` | 1,04 | références regardées | gardé : un script ou le .blend le lit |
| `01_REFERENCES/autres photos et références` | 1,04 | façades, Grand-Pont, stade, gare | gardé : un script ou le .blend le lit |

## Limites

- Les chemins du `.blend` ont été lus dans le fichier sans l'ouvrir ; les images incluses dans le fichier n'apparaissent pas comme une dépendance.
- « Lu par un script » veut dire que relancer ce script a besoin du dossier.
- Les liens marqués « non vérifié » n'ont pas été testés.
