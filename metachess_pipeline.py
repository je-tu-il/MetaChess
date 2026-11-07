"""
Pipeline principal MetaChess :
1. Réception de l'image (lunettes Ray-Ban Meta)
2. Détection de l'échiquier et côté joueur (Blancs/Noirs)
3. Calcul du coup optimal avec Stockfish
4. Émission vocale du coup dans les lunettes
"""

import os
import sys
import time
import pyttsx3

from chess_vision import ChessVision
from stockfish_engine import ChessEngine

class MetaChessPipeline:
    def __init__(self, stockfish_path=None, vision_provider="gemini"):
        self.vision = ChessVision(provider=vision_provider)
        self.engine = ChessEngine(stockfish_path=stockfish_path)
        self._init_tts()

    def _init_tts(self):
        try:
            self.tts = pyttsx3.init()
            self.tts.setProperty('rate', 160)  # Vitesse d'élocution claire
            # Tentative de sélection d'une voix française
            voices = self.tts.getProperty('voices')
            for v in voices:
                if "french" in v.name.lower() or "fr" in v.id.lower():
                    self.tts.setProperty('voice', v.id)
                    break
        except Exception as e:
            print(f"[TTS] Attention: TTS initialisé avec erreur ({e})")
            self.tts = None

    def speak(self, text: str):
        """Lit le texte à voix haute (orienté vers les haut-parleurs Bluetooth des lunettes)."""
        print(f"[Audio Lunettes] >> \"{text}\"")
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except Exception as e:
                print(f"[TTS] Erreur lecture : {e}")

    def process_frame(self, image_path: str):
        print(f"\n==========================================")
        print(f"[MetaChess] Analyse de l'image : {image_path}")
        print(f"==========================================")

        # 1. Analyse Vision
        analysis = self.vision.analyze_board(image_path)
        if not analysis.get("chessboard_detected"):
            self.speak("Aucun échiquier détecté dans le champ de vision.")
            return None

        player_side = analysis.get("player_side", "white")
        side_fr = "les Blancs" if player_side == "white" else "les Noirs"
        fen = analysis.get("fen", "")

        print(f"[Vision] Échiquier trouvé ! Côté détecté : {side_fr}")
        print(f"[Vision] FEN extrait : {fen}")

        # 2. Moteur Stockfish
        print(f"[Stockfish] Recherche du meilleur coup...")
        uci_move, speech_fr = self.engine.get_best_move(fen, movetime_ms=1200)

        # 3. Synthèse vocale dans les lunettes
        result_message = f"Vous jouez {side_fr}. Meilleur coup : {speech_fr}"
        self.speak(result_message)

        return {
            "player_side": player_side,
            "fen": fen,
            "uci_move": uci_move,
            "speech": speech_fr
        }

    def close(self):
        self.engine.close()

if __name__ == "__main__":
    pipeline = MetaChessPipeline()
    # Test avec image fictive ou de test
    test_image = "test_board.jpg"
    if not os.path.exists(test_image):
        # Création d'une image factice de test si absente
        import numpy as np
        import cv2
        dummy = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(dummy, "MetaChess Test Frame", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.imwrite(test_image, dummy)

    pipeline.process_frame(test_image)
    pipeline.close()
