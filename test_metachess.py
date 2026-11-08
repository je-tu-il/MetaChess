import sys
import unittest
sys.stdout.reconfigure(encoding='utf-8')

from stockfish_engine import ChessEngine

class TestMetaChess(unittest.TestCase):
    def setUp(self):
        self.engine = ChessEngine()

    def test_initial_move(self):
        # Position après 1. e4
        fen = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
        uci, french = self.engine.get_best_move(fen)
        print(f"Coup trouvé: {uci} -> {french}")
        self.assertTrue(len(uci) >= 4, "Un coup UCI valide doit comporter au moins 4 caractères")
        self.assertTrue(len(french) > 0, "La prononciation française ne doit pas être vide")

    def test_speech_translation(self):
        import chess
        board = chess.Board()
        move = chess.Move.from_uci("g1f3")
        phrase = self.engine.move_to_french(board, move)
        self.assertIn("Cavalier", phrase)

if __name__ == "__main__":
    unittest.main()
