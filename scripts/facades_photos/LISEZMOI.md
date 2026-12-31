# Photos des façades : comment faire

## Avant de sortir (iPhone)

1. Réglages > Confidentialité et sécurité > Service de localisation : activé.
2. Au même endroit, « Appareil photo » : « Lorsque l'app est active », avec « Position exacte » activée.
3. Ouvrir l'app Boussole une fois pour vérifier qu'elle répond.

## Sur place

- Une façade par photo, en se plaçant **bien en face** (pas en biais).
- Toute la façade dans l'image, du sol au toit, avec un peu de marge sur les côtés.
- Objectif normal (1x). Éviter 0,5x, qui déforme. Ne pas recadrer ensuite.
- Attendre deux ou trois secondes après avoir sorti le téléphone, pour que le GPS se stabilise.
- Rue étroite : prendre plusieurs photos de gauche à droite, chacune face au mur, en se recouvrant d'un tiers.
- Ajouter des gros plans si on veut (fenêtre, porte, enseigne), juste après la photo d'ensemble.

## Déposer les photos

Dossier : `01_REFERENCES/PHOTOS_TERRAIN/` (les sous-dossiers sont permis).

- Par AirDrop : avant d'envoyer, toucher « Options » et activer « Position » et « Toutes les données photo ».
- Ou par câble avec l'app « Transfert d'images » du Mac.
- Ne pas passer par WhatsApp ou Messages : la position peut disparaître.

## Lancer le classement

Dans le Terminal, depuis le dossier `SION_1950` :

    ~/.venvs/blender-skills/bin/python 06_SCRIPTS/facades_photos/indexer_photos.py

Résultats dans `06_SCRIPTS/facades_photos/sortie/` (refaits à chaque lancement) :

- `RAPPORT_PHOTOS.md` : à lire, photo par photo, puis la meilleure photo de chaque façade.
- `index_photos.csv` : la même chose en tableau.

Les photos ne sont jamais modifiées, et rien n'est envoyé sur internet.

## Lire la qualité

- **bonne** : de face, façade presque entière, assez de détails.
- **moyenne** : utilisable, mais un peu en biais, coupée ou peu détaillée.
- **faible** : très en biais ou trop loin. À refaire si possible.
- **à vérifier** : le choix du bâtiment est incertain. Regarder la photo avant de l'utiliser.

Le GPS d'un téléphone peut se tromper de plusieurs mètres, surtout dans les ruelles. Même un résultat « bonne » mérite un coup d'œil.

## Si une photo n'a pas de position ou de direction

Créer un fichier `corrections.csv` dans `PHOTOS_TERRAIN/` :

    fichier;lat;lon;direction
    IMG_0012.HEIC;46.23350;7.36000;270

`direction` : où regarde l'appareil (0 = nord, 90 = est, 180 = sud, 270 = ouest). Laisser vide ce qui est déjà correct. La latitude et la longitude se lisent en touchant longuement un point dans l'app Plans.
