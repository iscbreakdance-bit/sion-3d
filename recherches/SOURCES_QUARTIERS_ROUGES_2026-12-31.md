# Sources libres pour les quartiers rouges (31.12.2026)

Recherche seule : aucune photo, tuile ou archive téléchargée ou enregistrée (tailles lues sur les en-têtes des serveurs), sans compte, sans Google.

## Réponse courte

**Aucune source libre consultée n'apporte de vues de rue récentes aux quartiers rouges.** Les seuls gains possibles sont vus du ciel (swisstopo). Pour les façades, il faut photographier sur place.

## 1. Vues de rue (les 20 quartiers rouges)

Panoramax : rectangle d'environ 800 × 800 m autour de chaque point de `carte_releve.py`. KartaView : rayon de 400 m.

| Source | Résultat | Licence | Date |
|---|---|---|---|
| [Panoramax](https://api.panoramax.xyz) | **1 image en tout** (Blancherie, 0,9 Mo, déjà dans le lot A) ; 0 pour les 19 autres | CC BY-SA 4.0 | 19.08.2024 |
| [KartaView](https://kartaview.org) | **0 image dans les 20 quartiers** | CC BY-SA 4.0 (licence générale du service, non revérifiée) | — |
| ScanVan ([Zenodo 4751083](https://zenodo.org/records/4751083)) | ne touche aucun quartier rouge (boucle au nord-ouest de la Planta) | CC BY 4.0 | 24.02.2020 |

- Panoramax sur toute la commune élargie (46.20–46.27 / 7.29–7.43) : 257 images, presque toutes à l'est (longitude 7.40 à 7.43), donc hors des priorités.
- KartaView a des images ailleurs (essai près du point des Îles, à la limite du rayon : photos de 2016), mais aucune dans le rayon retenu.
- Mapillary : non consulté (jeton lié à un compte).

## 2. Jeux ouverts et de recherche

| Source | Contenu pour la zone ouest et sud (46.20–46.245 / 7.30–7.39) | Taille | Licence | Date |
|---|---|---|---|---|
| swisstopo [swissSURFACE3D](https://www.swisstopo.admin.ch/fr/modele-altimetrique-swisssurface3d) (nuage LiDAR, LAS) | 48 tuiles de 1 km : sol, toits, végétation ; utile pour hauteurs et arbres | **14,95 Go** pour les 48 | données libres swisstopo, mention de la source | 2022 |
| swisstopo [SWISSIMAGE 10 cm](https://www.swisstopo.admin.ch/fr/orthophotos-swissimage-10-cm) | 48 tuiles ; sols, marquages, toits | 3,21 Go (résolution 10 cm) | idem | 2023 |
| Zenodo (recherche « Sion » + nuage de points, photogrammétrie, vues de rue) | 3 résultats ; seul ScanVan concerne Sion | — | — | — |
| opendata.swiss (« Sion ») | 5 jeux ; aucun de vues de rue. « Photographs of Valais by Charles Rieder » : non ouvert | non relevé | non relevée | non relevée |

Le projet a déjà un dossier `03_GEODATA/swissimage_2023_10cm` (gelé) et des rasters de surface : vérifier la couverture avant tout nouveau téléchargement. Le nuage LiDAR n'apparaît pas dans `03_GEODATA/SurfaceModel`, qui contient des rasters.

## 3. Wikimedia Commons autour des 7 quartiers prioritaires (rayon 400 m)

| Quartier | Fichiers | Taille totale | Nature | Licence |
|---|---|---|---|---|
| Châteauneuf | 4 | 31,2 Mo | vues aériennes swisstopo anciennes | attribution swisstopo |
| Ronquoz | 3 | 18,9 Mo | idem | idem |
| Turin | 2 | 14,8 Mo | idem | idem |
| La Muraz | 1 | 9,5 Mo | idem | idem |
| Îles | 1 | 0,5 Mo | une photo de 2019, contenu non regardé | CC BY-SA 2.0 |
| Salins | 0 | — | — | — |
| Platta | 0 | — | — | — |

Seuls les fichiers géolocalisés apparaissent dans cette recherche.

## 4. Archives photo

| Source | Constat | Droits |
|---|---|---|
| ETH e-pics / Commons « ETH-BIB » | 529 résultats pour « ETH-BIB Sion » sur Commons (dont des vues aériennes « LBS ») : **des photos anciennes**, pas l'état actuel. Recherche par quartier **non faite** (service saturé) | en général CC BY-SA 4.0 ou domaine public, à lire fiche par fiche |
| [Médiathèque Valais](https://archives.memovs.ch) | fonds en ligne non interrogé par quartier. Une notice vue sur Europeana est « protégée » (InC) | **pas libre par défaut** : autorisation à demander pour réutiliser |

## 5. À faire

1. **Sur place** (seule vraie solution pour les façades) : la carte `07_SUIVI/carte/CARTE_RELEVE.jpg` et `releve_sion.gpx`. Publier ensuite sur Panoramax est possible mais demande un compte : au choix de l'auteur.
2. Si les volumes et la végétation comptent : swissSURFACE3D, seulement les tuiles des quartiers visés, **avec l'accord de l'auteur** (environ 0,3 Go par tuile en moyenne).
3. Droits pour des photos anciennes ou actuelles : Médiathèque Valais (rue de Lausanne 45, Sion) ou Ville de Sion.
