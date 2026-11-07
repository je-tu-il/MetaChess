# Architecture Professionnelle — MetaChess & Ray-Ban Meta

## 1. Pipeline de Vision Échiquéenne
1. Capture de la frame caméra POV des lunettes.
2. Détection des 4 coins de l'échiquier et redressement de perspective (OpenCV warpPerspective).
3. Découpage en grille 8x8 et identification des pièces (couleur, saturation, contours).
4. Génération de la chaîne FEN et transmission au moteur d'évaluation Stockfish.
5. Synthèse vocale chuchotée via les transducteurs audio intégrés aux branches.
