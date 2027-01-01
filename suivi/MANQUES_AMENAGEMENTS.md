# Aménagements : ce qui est dans les données et pas encore modélisé (01.01.2027)

Lecture seule : Blender non lancé, rien téléchargé. Sources : `03_GEODATA/OSM_commune`, scripts de `06_SCRIPTS`, `AVANCEMENT.md`.

**Niveau de preuve :** les collections citées existent bien dans `SION_3D.blend` (noms lus dans le fichier). Les nombres posés viennent du journal `AVANCEMENT.md` (18 et 19.12). Aucun objet n'a été contrôlé à l'image pour ce rapport.

Les nombres sont ceux des données, sur leur rectangle, qui déborde sur les communes voisines. « Centre » = carré de ±1 km ; les autres zones portent le nom du lieu le plus proche.

## 1. Manquant : les données sont là, rien n'est posé

| Élément | Nombre | Zones principales | Remarque |
|---|---|---|---|
| Panneaux « cédez le passage » | 120 | centre 88, Turin 12, Champlan 7 | `details_rue`, centre ±1,3 km seulement |
| Panneaux « stop » | 33 | centre 18, Turin 10, Grand Champsec 3 | idem |
| Boîtes à livres | 7 | centre 7 | |
| Caméras | 4 | centre 4 | mineur |
| Blocs de barrage | 2 | Petit Champsec et environs | mineur |
| Bordures abaissées (points `kerb`) | 74 | centre 70 | des points, pas des lignes de trottoir |
| Talus (`embankment`) | 13 | Baar (Nendaz) 7, Saint-Léonard 3 | le relief les montre en partie |
| Clôtures | 2 | Plan-Conthey 1, centre 1 | |
| Héliports (marquage au sol) | 24 | Turin 11, Arvillard 4, La Muraz 4 | plats, visibles sur la photo |
| Cabine téléphonique, puits, gibet, site archéologique | 1, 1, 1, 2 | centre, Saint-Léonard, La Muraz | mineur |

## 2. Partiel : une partie des éléments n'est pas posée

| Élément | Données | Posés | Pourquoi |
|---|---|---|---|
| Commerces (vitrines) | environ 530 | 423 | 104 sans façade à moins de 10 m ; requête limitée au centre ±1,3 km |
| Toilettes | 35 | 20 | objets sous un bâtiment ou sans terrain ignorés |
| Boîtes aux lettres | 46 | 30 | idem |
| Panneaux d'information et points de vue | 148 | 137 | idem |
| Bornes et distributeurs | 75 | 69 | idem |
| Arrêts de bus (hors points d'arrêt sur la voie) | 414 | 400 | idem |
| Bancs | 256 | 250 | idem |
| Murs simples | 65 | 21 par `murs_osm.py` | 42 sont au centre, exclus comme « déjà traités » : **à vérifier** |
| Remparts | 14 | 0 par `murs_osm.py` | tous au centre, même exclusion : **à vérifier** |
| Parcs et jardins | 30 et 78 | herbes et plantes au centre seulement | ailleurs, la photo au sol seule |

Les passages piétons (734) ne manquent pas en apparence : 490 posés hors du secteur fin, et le centre vient des marquages relevés sur la photo.

## 3. Déjà modélisé (rien à faire)

Places de jeux (41, collections `59_SOLS_VILLAGES` et `57_PLANTA`), piscines (283), terrains de sport (142, `79_TERRAINS_SPORT`), fontaines (38), bornes d'eau, poubelles, recyclage, parkings vélos, abris, mâts, croix et monuments, potelets (28), bornes d'incendie (14), champs, gazons et cimetières hors centre, vignes, vergers, forêts, arbres, eau, rail, ponts, murs de soutènement.

Les 88 lampadaires OSM ne sont pas posés volontairement : d'autres collections de lampadaires existent (19, 37, 78).

## 4. Absent des données locales (il faudrait une requête OpenStreetMap, avec l'accord de l'auteur)

- **Parkings** (surfaces `amenity=parking`) : jamais demandés. Indices locaux : 980 allées de parking dans `Routes_fusion/osm_highway.json` (centre 232, Châteauneuf 103, Turin 102, Plan-Conthey 92) et 271 garages ou parkings couverts dans `batiments_tous.json`.
- **Haies** (`barrier=hedge`) : jamais demandées.
- **Clôtures et portails** : les requêtes ne les demandaient pas (les 2 clôtures présentes sont là par hasard).

## Priorités

1. **Panneaux stop et cédez le passage** (153) : données prêtes, petit script, visible à hauteur de piéton.
2. **Parkings** : grand effet sur les vues aériennes. Demander à l'auteur la petite requête OSM ; sans elle, on ne peut que marquer les allées déjà connues.
3. **Murs et remparts du centre** (56) : vérifier à l'image qu'ils sont vraiment représentés.
4. **Haies et clôtures** : même requête que les parkings.
5. **Petits objets sous bâtiment** (toilettes, boîtes aux lettres) : les poser contre la façade.

© OpenStreetMap contributors (ODbL), © swisstopo.
