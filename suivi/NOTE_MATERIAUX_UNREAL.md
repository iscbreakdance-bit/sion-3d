# Matériaux SION_3D.blend → Unreal (lu dans les scripts, .blend non ouvert ; à confirmer sur l'export FBX)
- M_Sion_Crepi : « Mur 0…n », « Monument enduit », « Detail enduit blanc / ocre / crepi sorciers », « NEUF mur clair ».
- M_Sion_Pierre : « Monument pierre claire / tuf eglise », « Monument2 pierre tour », « Monuments — calcaire de Sion », « Valère — pierre claire », « Tourbillon — pierre ancienne », « Valere pierre », « Detail pierre taille / pierre grise / moellon », « OSM mur / mur soutènement / rempart / tour », « Vigne muret pierre », « Escalier pierre », « BORDURE_GRANIT », « Sionne quai ».
- M_Sion_Tuile : « Toit tuile 0…n », « Monument tuile », « Toits — tuiles brunes / terre cuite », « Bourg — tuiles brunes ».
- M_Sion_Ardoise : « Toit ardoise », « Monument ardoise », « Monuments — ardoise », « Toits — ardoise grise », « Valere toit ardoise ».
- M_Sion_Pave : « Pavé brun-rouge Sion », « Chemin paves vieille ville », « ROUTE_FUSION_PAVE » (le motif en arcs du Grand-Pont reste à faire).
- M_Sion_Bois : « Porte bois », « Detail bois porte / bardeaux », « INT_PLANCHER_BOIS », « INT_PORTE », « Mobilier bois ».
- M_Sion_Asphalte : « ROUTE_FUSION_ASPHALTE », « OSM asphalte », « Chemin asphalte », « Routes — revetement gris ».
- Teinte : un paramètre « Couleur » par instance reprend la couleur Blender (crépi, tuile) ; UV en coordonnées monde (les scripts ne déplient pas).
- Réglages Unreal : normales = nor_dx ; arm = R occlusion, V rugosité, B métal (sRGB décoché). Hors liste : verre, métal, eau, végétation, peintures, orthophotos.
