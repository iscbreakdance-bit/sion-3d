# Guide terrain — comment l'auteur peut aider

## En bref
**Des photos prises avec ton téléphone, position GPS activée.** C'est le plus utile. Pas besoin de cartographier toute la ville : environ 1 heure 30 à pied suffit pour combler les trous.

## 1. Réglages avant de partir (iPhone)
1. Réglages > Confidentialité et sécurité > Service de localisation > Appareil photo : « Lorsque l'app est active » et **Position exacte** activée.
2. Objectif **1×** (pas l'ultra grand-angle, qui déforme). Vidéo en 4K si tu filmes.
3. Temps couvert de préférence (pas d'ombres dures), tôt le matin (moins de monde, pas de terrasses qui cachent).

## 2. Trois façons de prendre les images
| Besoin | Comment | Quantité |
|---|---|---|
| **Façade** | Depuis le trottoir d'en face, téléphone droit, façade entière (sol et toit). Si elle est large, avancer par pas en se recouvrant à moitié | 2 à 5 photos par façade |
| **Ruelle ou place** | Marcher lentement en filmant, puis une photo à chaque angle et à chaque entrée | 1 vidéo + 8 à 15 photos |
| **Matière (texture)** | De face, à 1 m, sans ombre : pavés, crépi, pierre, bois de porte, tuiles ou ardoise. Poser une règle ou une feuille A4 une fois pour l'échelle | 1 à 2 photos par matière |
| **Objet à copier en 3D** (fontaine, statue, porte, porche) | Tourner autour lentement, 3 hauteurs (bas, yeux, bras levés), chaque photo recouvrant la précédente | 60 à 150 photos |

**Couleurs :** une photo de la même façade avec une feuille blanche visible aide à retrouver la vraie teinte.

**Scan LiDAR** (seulement si ton iPhone est un modèle Pro) : utile pour un porche, un passage ou une cour, pas pour une rue entière. Il faut une application de scan : rien à installer avant qu'on en choisisse une ensemble.

## 3. La position GPS
- Chaque photo enregistre la position et la direction visée. Je peux les lire et placer l'image au bon endroit.
- Dans les ruelles étroites, le GPS se trompe de 5 à 20 m : photographie aussi **la plaque du nom de rue** en entrant.
- Tu n'as rien à mesurer. Une seule mesure aide : la largeur d'une porte ou la hauteur d'une marche par lieu.

## 4. Me les transmettre
AirDrop vers le Mac, en touchant **« Options » en haut et en activant « Position »** (sinon le GPS est retiré). Puis les poser dans :

`SION_1950/01_REFERENCES/PHOTOS_TERRAIN/` avec un dossier par lieu (ex. `01_tanneries`).

## 5. Parcours proposé (priorité)
| # | Lieu | Repère GPS | À prendre |
|---|---|---|---|
| 1 | Place des Tanneries et la Sionne | 46.2327, 7.3613 | ruelle/place + garde-corps, galeries en bois |
| 2 | Rue des Châteaux (porche, lierre) | 46.2346, 7.3625 | porche sous tous les angles (objet) |
| 3 | Rue du Tunnel et fontaine Saint-Théodule | 46.2345, 7.3619 | statue et bassin en « objet » + vidéo du tunnel |
| 4 | Les 2 cours à galeries (bois ; arcades) | vers 46.2337, 7.3612 et 46.2332, 7.3600 | photo de l'entrée, du numéro et de la cour |
| 5 | Ruelles à escaliers | à trouver | **plaques de nom** + vidéo |
| 6 | Place des Théâtres | 46.2339, 7.3620 | 3 façades, fontaine, porche |
| 7 | Rue de Lausanne 21-23 | 46.2325, 7.3590 | façades, arcades, balcons |
| 8 | Rues Saint-Théodule et de l'Église | 46.2332, 7.3596 | oriel, passage voûté |
| 9 | Lettres rouges « SION » | 46.2352, 7.3647 (à confirmer) | de face + photo avec une personne pour l'échelle |
| 10 | Matières | partout | pavés, crépi, pierre, tuiles, ardoise |

## 6. Drone : attention
Sur la vieille ville, la carte officielle de l'Office fédéral de l'aviation civile (OFAC) montre deux zones liées à l'aéroport de Sion : **drone de plus de 250 g interdit** sans autorisation spéciale de Skyguide (demande 10 jours avant). Avant tout vol, même léger, vérifie la [carte des drones](https://map.geo.admin.ch/?layers=ch.bazl.einschraenkungen-drohnen) et les règles sur les personnes et la vie privée. Les photos à pied suffisent.

## 7. Respect des gens
Évite de cadrer des visages, des plaques d'immatriculation et l'intérieur des logements. Dans les cours privées, demande avant d'entrer.

## 6. Si tu filmes plutôt que de prendre des photos (ajout du 18.12)
- **Format :** 4K, 30 images/s, téléphone à l'horizontale, objectif 1×, stabilisation activée.
- **Façades :** marche lentement le long de la rue, en visant la façade d'en face, du sol au toit. Un passage par côté de rue. Environ 30 s par 50 m de rue.
- **Position :** une vidéo n'enregistre le GPS qu'au départ. Au début de chaque rue, filme 3 s la plaque du nom de rue, puis dis à voix haute le nom de la rue et le numéro des maisons que tu passes.
- **Cours et passages :** entre, tourne sur toi-même lentement (10 s), filme le sol, le plafond ou les poutres, puis ressors.
- **Découpage :** une vidéo par lieu ou par rue, nommée comme dans la section 5 (ex. `01_tanneries.mov`).
- **Où les poser :** `SION_1950/01_REFERENCES/VIDEOS_TERRAIN/`. J'en tire des images fixes avec ffmpeg (déjà installé), je les place sur la maquette et je mesure les hauteurs et les ouvertures.
- **Priorité pour la maquette :** (1) les 2 cours à galeries, (2) les passages couverts à poutres, (3) les rues qui passent sous des maisons, (4) les façades de la rue de Lausanne, de la rue du Grand-Pont et de la rue de Conthey, (5) la gare et son parvis, (6) l'entrée de l'hôpital et du stade de Tourbillon.
