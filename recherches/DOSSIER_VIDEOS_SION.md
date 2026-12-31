# DOSSIER_VIDEOS_SION — vidéos et pages sur Sion (YouTube, Instagram, Facebook, web)

Écrit le 2026-12-18. Tableau complet : [DOSSIER_VIDEOS_SION.csv](DOSSIER_VIDEOS_SION.csv) (27 lignes). Détails déjà acquis sur les vidéos A–H : voir [REFERENCES_VIDEOS.md](REFERENCES_VIDEOS.md) (non refaits ici).

**Règles tenues** : aucune vidéo, image ni code téléchargé ; aucune image temporaire créée (le dossier `_temp_images/` n'existe donc pas, rien à supprimer) ; Instagram et Facebook en lecture seule, aucune connexion ; Blender non lancé.

## Nombre de sources par plateforme

| Plateforme | Sources | Dont visionnées |
|---|---|---|
| YouTube | 16 (A–H + 7 nouvelles + chaîne Sion Tourisme) | 8 en partie (A–H) ; 7 nouvelles seulement repérées par recherche, non ouvertes |
| RTS (web) | 2 | 0 |
| Instagram | 2 (@visitsion + Linktree) | 0 : sans compte, Instagram n'affiche presque rien |
| Facebook | 2 (Ville de Sion, Visitsion) | 0 : page demande une connexion |
| Web (plans, Time Machine, 360°, bisse) | 4 | 0 ouvertes |
| Stock payant | 1 (référence seulement) | 0 |

## Ce qui sert le plus au modèle 3D

1. **Vidéos A, E, F, G** (promenades de la vieille ville) : déjà exploitées, voir REFERENCES_VIDEOS.md. Ce sont les meilleures sources de façades.
2. **[Remparts 3D — Valais-Wallis Time Machine](https://www.timemachinevs.ch/les-remparts-3d)** : reconstitution des remparts de Sion. Comble une lacune de l'inventaire (tracé des remparts introuvable). À ouvrir et lire avant de modéliser les murs.
3. **[Plan de ville dessiné, Sion Tourisme (PDF)](https://siontourisme.ch/images/commande_brochures/plan_ville_sion_dessine_fr.pdf)** : noms de rues et monuments. Indique la maison Ambuel (n° 29, façade peinte, oriels XVIIe) et la Grenette (n° 22, marché couvert XIXe), rue du Grand-Pont.
4. **[RTS « Couleurs locales » : rue du Grand-Pont](https://www.rts.ch/play/tv/couleurs-locales/video/sion-vs-visite-de-la-rue-du-grand-pont-coeur-de-la-vieille-ville-de-sion?urn=urn%3Arts%3Avideo%3A817431)** : rue déjà faite, mais utile pour comparer. Date d'origine à vérifier (peut être ancienne).
5. **[Visite virtuelle 360° Pictorial Guides](http://www.pictorialguides.com/hilites360map-vssion-en.html)** : 383 panoramas annoncés (« en cours de réalisation »). Pourrait donner des points de vue de rues et cours que les vidéos ne montrent pas. À ouvrir.
6. **Vignes** : [Bisse de Clavau (YouTube, promenade)](https://www.youtube.com/watch?v=C4-73tNCpEk), [Les Bisses du Valais](https://www.les-bisses-du-valais.ch/fr/Bisse/Bisse-de-Clavau/), [24 heures : « Clavau, vignes héroïques »](https://www.24heures.ch/clavau-dans-les-vignes-heroiques-qui-dominent-sion-301421238839) (pente moyenne annoncée de 60 %, bisse du milieu du XVe siècle). Utile pour l'inclinaison des terrasses : à placer vers 46.2625, 7.4055 (point OSM du pont du bisse).
7. **Vues aériennes de Valère/Tourbillon** ([4K aérien YouTube](https://www.youtube.com/watch?v=eaS7-3G_CLE), environ 4 ans selon la recherche) : volumes des deux collines et lien avec la ville. Non visionnée.
8. **Passages couverts, cours, galeries** : aucune source trouvée qui les montre nommément. Seule piste : les galeries en bois (E, 9:00) et les arcades en pierre (A, 42:00–43:30) déjà notées, toujours « à vérifier ». Photos de l'auteur = la vraie réponse (voir GUIDE_TERRAIN.md).

## Lacunes

- **Instagram / Facebook** : sans connexion, rien d'exploitable (Instagram affiche quelques vignettes puis exige un compte ; Facebook idem). Je n'ai donc pas pu lister de posts, de dates ni de lieux. Les liens officiels sont donnés. Si l'auteur veut que j'aille plus loin, il doit regarder lui-même ou fournir des captures.
- **Dates et auteurs (vérifiés le 2026-12-18 en ouvrant chaque page YouTube, sans lecture ni téléchargement)** :

| id | auteur | date de mise en ligne | durée | remarque |
|---|---|---|---|---|
| YT-I | A-TravelVideo | 2025-11-09 | 5:24 | récente |
| YT-J | Voyages découverte | 2024-09-06 | 1:41 | bisse de Clavau |
| YT-K | Raphy Favre | 2022-09-11 | 2:08 | aérien 4K, le plus utile des sept |
| YT-L | K Production | 2017-04-22 | 1:51 | musique CC-BY 3.0 |
| YT-M | Les Merveilles du Valais | 2017-01-09 | 1:51 | même contenu que YT-L : doublon |
| YT-N | Let's Share Europe | 2023-06-02 | 5:54 | historique, peu de géométrie |
| YT-O | C'est quoi ? La réponse en chanson | 2025-01-24 | 3:13 | chanson, quasi inutile |

  Seules les métadonnées ont été lues : le contenu des images n'a pas été regardé, donc « ce qu'on y voit » reste une indication à confirmer. Droits : licence YouTube standard partout, sauf la musique de YT-L/YT-M (CC-BY, qui ne couvre pas la vidéo).
- **Droits** : tout est « standard » (tous droits réservés) sauf mention. À titre de référence visuelle consultée en ligne, c'est toléré ; **pas de téléchargement, pas de réutilisation de textures ou de plans extraits** sans demande à l'auteur. La vidéo C annonce peut-être du Creative Commons : à confirmer sur la page.
- **Coordonnées LV95** : je ne donne que du WGS84 approximatif (colonne `coord_approx_WGS84`, forme « lat lon »), dérivé des lieux de REFERENCES_VIDEOS.md et d'OSM. Conversion en LV95 faisable avec geodesy.geo.admin.ch (reframe) si besoin ; pas faite.
- Peu de vues « cour intérieure », « passage couvert », « façade nord » : aucune source n'en montre explicitement.

## Fichiers images temporaires supprimés

Aucun : je n'ai créé aucun fichier image dans ce dossier (consultation en ligne seulement). Dossier `_temp_images/` non créé.

## Vérification WEB-1 (Time Machine, remparts 3D), 2026-12-18
Page ouverte et lue. Contenu confirmé : enceinte érigée entre fin XIIIe et début XIVe siècle ; il reste aujourd'hui la Tour des Sorciers, une tour de guet sous Valère et un bout de mur rue des Tonneliers ; le tracé est marqué par des pavés au sol. La restitution montre l'état probable vers 1780 (avant l'incendie de 1788), avec les portes de Loèche, de Savièse et de Conthey, les tours, le fossé et le chemin de ronde. Sources citées : Archives de l'État du Valais (vue de 1780, plan de la ville, plan de la Porte de Savièse), ETH Zurich (vue XIXe). Partenaires : Ville de Sion, Musées cantonaux, InSitu Archéologie, RGB.SWISS. Droits des images : non précisés, à demander avant tout usage ; ici consultation seulement. Rien téléchargé.

## Vérification WEB-3 (Pictorial Guides, visite 360°), 2026-12-18
Impossible à ouvrir : le navigateur refuse la page car le certificat de sécurité du site ne correspond pas à son adresse (ERR_CERT_COMMON_NAME_INVALID). Je n'ai pas contourné la protection. Le contenu (383 panoramas) reste donc non vérifié. À retenter plus tard ou à signaler au propriétaire du site.

## Vérification WEB-2 (Sion Tourisme, plan de ville PDF), 2026-12-18
Ouvert et regardé dans le navigateur (aucun téléchargement). 2 pages. Page 1 : plan en couleurs, quadrillé en lettres A–H et chiffres 1–10, avec les bâtiments publics, la gare, l'aéroport, le Rhône, la voie ferrée et les vignes ; en dessous, un index des monuments historiques avec leur case (ex. Valère, Tourbillon, Tour des Sorciers, église Saint-Théodule, cathédrale Notre-Dame du Glarier), des musées, hôtels et restaurants. Page 2 : plan dessiné en perspective, « balade découverte » de 2,5 km (1h15) avec panneaux d'information numérotés (Place de la Planta, Maison Supersaxo, église Saint-Théodule...). Utile pour : ordre des rues, position relative des monuments et bâtiments publics. Limites : pas d'échelle de hauteur, texte trop petit à lire à cet écran pour recopier l'index complet, droits d'auteur de Sion Tourisme (consultation seulement). Pour plus de précision il faudrait un zoom page par page.

### Repères utiles au modèle tirés du plan PDF (WEB-2)
- Rue du Grand-Pont : Maison Ambuel n°29 et Grenette n°22 (repères notés lors de la recherche initiale ; je n'ai pas pu les relire sur le PDF à l'écran, texte trop petit : à confirmer par zoom).
- Visible sur le plan dessiné (page 2) : balade Place de la Planta, Maison Supersaxo, église Saint-Théodule (numérotation des panneaux).
- Lecture seule : PDF vu dans le navigateur, rien enregistré sur le disque.

Mise à jour 2026-12-18 : colonne coord_LV95 ajoutée au CSV (conversion officielle swisstopo des coordonnées approximatives ; précision = celle des coordonnées d'origine, quelques dizaines de mètres).

---
## Nouvelle recherche YouTube + Instagram (2026-12-18, lecture seule)
Méthode : recherche YouTube sans connexion (liste des résultats lue), pages Instagram publiques ouvertes sans connexion ni action. Rien téléchargé. Dates « il y a X » = approximatives, à confirmer à l'ouverture de chaque vidéo. Droits d'utilisation non vérifiés.

### Comptes Instagram (nombre d'abonnés lu le jour même)
| Compte | Contenu | Abonnés | Utilité pour le modèle |
|---|---|---|---|
| [@visitsion](https://www.instagram.com/visitsion/) | Sion Tourisme officiel : visites, marchés, saisons | 10,3 K | vues actuelles des rues, façades, ambiance |
| [@sionmaville](https://www.instagram.com/sionmaville/) | adresses, commerces, vues de la ville | 20,6 K | enseignes, rues, détails du quotidien |
| [@archives_sion](https://www.instagram.com/archives_sion/) | Archives de la Ville de Sion (« Mémoires vivantes du passé sédunois », rubrique FLASH BACK, film, piscine) ; contact archives@sion.ch ; renvoie à sa chaîne YouTube @archives_sion | 2,79 K | **le plus utile pour 1950** : images anciennes |
| [@histoire_de_sion_valais](https://www.instagram.com/histoire_de_sion_valais/) | « Redécouvrons l'histoire de Sion » | 1,06 K | anciennes vues, à trier |
| @astrid_parchet, @louisdasselborne | photographes basés à Sion (vus dans les résultats, page non ouverte) | – | photos actuelles possibles |
Aussi : handle @siontourisme n'existe pas sur Instagram (profil indisponible) ; le bon est @visitsion.

### Chaînes YouTube
| Chaîne | Intérêt |
|---|---|
| [Archives de la Ville de Sion](https://www.youtube.com/@archives_sion) | vidéos d'archives (ex. « Le cinématographe » f3e6uSD_QF4, « Casse-croûte » zsfB1t1l1Nw) |
| [Médiathèque Valais](https://www.youtube.com/@mediathequevalaismediathek) | films anciens : **« Sion vers 1940 »** (-n3WG5WCcRs, 1:50), « Hiver en famille, Sion 1934 » (06FSw1RGfs0), bénédiction du cimetière 1978 |
| [Canal9](https://www.youtube.com/@canal9-1984) | « Le Grand-Pont autrefois » avec l'ancien archiviste P. Tschopp (guFqgp5DF2E, 3:12) ; « Valère, bourg médiéval » (4-A1oyBWd88) |
| [Valais-Wallis Time Machine](https://www.youtube.com/@timemachinevs) | « Sion Time Machine » (gygo6kJDrqY, 7:31) |
| [Office du Tourisme de Sion](https://www.youtube.com/@siontourisme) | « Vieille ville de Sion » (MBlXUnuwnXk, 2:30), « Visite guidée » (uZubgrpcqfM), « Sion vue du ciel » (9BsAvVT5x0g, IJUUnadPY5Y) |
| [Shelduck Production](https://www.youtube.com/@shelduckproduction) | drone Sion (4912N7eAz3Y 1:27 ; jgTpCAIRnxo 2:52 ; tvU618r7YA0) |
| LK Marketing | « Château de Tourbillon (drone 4K) » 6lVShQWNqys |
| MySkyView | « Sion 4K Drone » vc7js3iOaZA |
| Fondation The Ark | « Le Valais vu du ciel – Sion et région » Q30GGo3iyTQ |
| Lecentor, wizard bonvin, John Moullet | drone colline/château (foBLBuLjlQs, miAMfR3iNIY, RlzMF61p-hI) |
| My Wandering Soul | marche centre-ville + vieille ville, 22:50 (bA3at6oQKL4) : **la plus longue marche à pied** |
| Switzerland Walking Tour | marche Sion/vignes 1:07:45 (A-yuCZb5QQM) |
| Autres marches/visites | KLbRL-sSrU0, xJVYpN-XTVw (9:23), UMFebqc-M0E (9:25), uiGi9dStsFI (11:31), Aksg… AksGOm_U2DI (11:00), enZ0JpqNwiA, av27Hj9RCYM |
| Canal9 vélo | vignoble sédunois IofcPRspyzU |
| Fardey Production | reportages Sion Tourisme (VNqWai300TI, 9OVVw3djl28) |

### Les 6 à regarder en premier
1. « Sion vers 1940 » (Médiathèque Valais) – seule vue ancienne animée de la ville.
2. « Le Grand-Pont autrefois » (Canal9) – rue du Grand-Pont d'avant.
3. « Sion Time Machine » (7:31).
4. Marche de My Wandering Soul (22:50) – rues à hauteur d'yeux.
5. Drone Shelduck 2:52 et LK Marketing (Tourbillon) – volumes, toits, collines.
6. Archives de Sion (Instagram + YouTube) – à fouiller pour les années 1940-1960.

### Limites
Contenus non regardés en entier ; dates « il y a » à confirmer ; droits non vérifiés (réutiliser en référence seulement, ni copie ni téléchargement sans accord de l'auteur). Instagram : on ne voit que le haut des profils sans connexion.

---

## Mise à jour 2026-12-18 : vidéos réellement regardées (images fixes, lecture seule)

Détails, horodatages et certitudes : voir DETAILS_SION.md §9 et §10. Rien téléchargé.

| Vidéo | Lien | Regardée ? | Ce qu'elle apporte |
|---|---|---|---|
| Sion vers 1940 (Médiathèque Valais, 1:49, N&B) | https://www.youtube.com/watch?v=-n3WG5WCcRs | oui (5 instants) | bétail, charrettes, vélos, ruelle étroite voûtée en pente (1:25) |
| Le Grand-Pont autrefois (Canal9, 3:11) | https://www.youtube.com/watch?v=guFqgp5DF2E | oui (4 instants) | fontaine du Grand-Pont, arcades, dalles gris-rose (état actuel) |
| Sion Time Machine (7:30) | https://www.youtube.com/watch?v=gygo6kJDrqY | oui (4 instants) | maquette 3D en blocs seulement, pas de détail de rue |
| Marche My Wandering Soul (22:49) | https://www.youtube.com/watch?v=bA3at6oQKL4 | oui (6 instants) | rues piétonnes pavées, Grand-Pont, façades crème/jaune/rose |
| Drone Shelduck (1:26, nuit) | https://www.youtube.com/watch?v=4912N7eAz3Y | oui (5 instants) | volumes de Valère, Tourbillon, tour de la cathédrale, rue vue de haut |
| Drone LK Marketing Tourbillon (1:13) | https://www.youtube.com/watch?v=6lVShQWNqys | oui (4 instants) | pierre beige-brun, créneaux, annexe à toit sombre |
| Archives de Sion, #9 La Grenette et #FLASHBACK Planta | https://www.youtube.com/@archives_sion/videos | oui (3 + 3 instants) | décor de studio et interview : rien d'exploitable |
| Instagram @archives_sion | https://www.instagram.com/archives_sion/ | non (profil seulement) | à fouiller si l'auteur l'accepte |

Chaîne Archives de Sion : 98 vidéos, séries #FLASHBACK et Chroniques de Ferdinand ; site flash-sion.ch.
