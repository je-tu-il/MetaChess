"""
Module Vision pour MetaChess.
Détecte l'échiquier, identifie les pièces, détermine le côté du joueur (Blancs ou Noirs)
et extrait la notation FEN correspondante.
"""

import os
import json
import base64

class ChessVision:
    def __init__(self, provider: str = "gemini", api_key: str = None):
        """
        provider: 'gemini' ou 'openai'
        """
        self.provider = provider
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")

    def _encode_image(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    def analyze_board(self, image_path: str) -> dict:
        """
        Analyse une photo prise depuis les lunettes Ray-Ban Meta.
        Retourne :
        {
            "chessboard_detected": bool,
            "player_side": "white" | "black",
            "fen": str,
            "turn": "w" | "b",
            "confidence": float,
            "description": str
        }
        """
        if not os.path.isfile(image_path):
            raise FileNotFoundError(f"Image introuvable : {image_path}")

        prompt = (
            "Tu es un expert vision en jeu d'échecs. Tu reçois une photo prise à la première personne "
            "(vue POV depuis des lunettes connectées) orientée vers un échiquier.\n\n"
            "TÂCHES :\n"
            "1. Détecte si un jeu d'échecs est présent.\n"
            "2. Détermine de quel côté se trouve le porteur des lunettes : "
            "regarde les pièces les plus proches du bas de l'image (au premier plan). "
            "Si ce sont les pièces blanches, player_side = 'white'. "
            "Si ce sont les pièces noires, player_side = 'black'.\n"
            "3. Identifie la position exacte de chaque pièce sur chaque case (de a1 à h8).\n"
            "4. Génère la chaîne FEN standard valide représentant la position actuelle.\n"
            "Si c'est au porteur de jouer, le tour dans le FEN doit correspondre à sa couleur ('w' ou 'b').\n\n"
            "RÉPONDS UNIQUEMENT AU FORMAT JSON STRICT avec cette structure :\n"
            "{\n"
            '  "chessboard_detected": true,\n'
            '  "player_side": "white",\n'
            '  "turn": "w",\n'
            '  "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",\n'
            '  "confidence": 0.95,\n'
            '  "description": "Courte description de la situation"\n'
            "}"
        )

        if self.provider == "gemini" and self.api_key:
            return self._call_gemini(image_path, prompt)
        elif self.provider == "openai" and self.api_key:
            return self._call_openai(image_path, prompt)
        else:
            print("[Vision] Clé API non configurée. Utilisation du mode simulation.")
            return self._mock_analysis()

    def _call_gemini(self, image_path: str, prompt: str) -> dict:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=self.api_key)
            with open(image_path, "rb") as f:
                img_bytes = f.read()

            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[
                    types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                    prompt,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                ),
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"[Vision] Erreur appel Gemini : {e}")
            return self._mock_analysis()

    def _call_openai(self, image_path: str, prompt: str) -> dict:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            b64_img = self._encode_image(image_path)

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                response_format={"type": "json_object"},
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"},
                            },
                        ],
                    }
                ],
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"[Vision] Erreur appel OpenAI : {e}")
            return self._mock_analysis()

    def _mock_analysis(self) -> dict:
        """Position exemple de début de partie (e4 joué)."""
        return {
            "chessboard_detected": True,
            "player_side": "white",
            "turn": "w",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 1 2",
            "confidence": 0.9,
            "description": "Simulation : Vous jouez les Blancs. Position après 1.e4 e5 2.Cf3."
        }
