"""
Module Stockfish Engine pour MetaChess.
Calcule le meilleur coup à partir d'une position FEN et génère la prononciation vocale en français.
"""

import os
import shutil
import requests

PIECE_NAMES_FR = {
    'P': 'Pion',
    'N': 'Cavalier',
    'B': 'Fou',
    'R': 'Tour',
    'Q': 'Dame',
    'K': 'Roi',
    'p': 'pion',
    'n': 'cavalier',
    'b': 'fou',
    'r': 'tour',
    'q': 'dame',
    'k': 'roi',
}

class ChessEngine:
    def __init__(self, stockfish_path=None):
        self.stockfish_path = stockfish_path or self._find_stockfish()
        self.engine = None
        self._init_engine()

    def _find_stockfish(self):
        # 1. Vérifie si stockfish est dans le dossier local
        local_candidates = [
            "stockfish.exe",
            "stockfish_windows.exe",
            "stockfish",
            os.path.join(os.path.dirname(__file__), "stockfish.exe"),
            os.path.join(os.path.dirname(__file__), "stockfish")
        ]
        for candidate in local_candidates:
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
        # 2. Cherche dans le PATH
        which_path = shutil.which("stockfish")
        if which_path:
            return which_path
        return None

    def _init_engine(self):
        if self.stockfish_path:
            try:
                import chess.engine
                self.engine = chess.engine.SimpleEngine.popen_uci(self.stockfish_path)
                print(f"[Engine] Stockfish local initialisé : {self.stockfish_path}")
            except Exception as e:
                print(f"[Engine] Erreur initialisation Stockfish local ({e}). Fallback API en ligne activé.")
                self.engine = None
        else:
            print("[Engine] Stockfish local non détecté. Utilisation du fallback API Lichess/Stockfish en ligne.")

    def get_best_move(self, fen: str, movetime_ms: int = 1000) -> tuple[str, str]:
        """
        Calcule le meilleur coup pour le FEN donné.
        Retourne un tuple : (uci_move, french_phrase)
        Ex: ('g1f3', 'Cavalier en f3')
        """
        import chess
        board = chess.Board(fen)

        uci_move = None
        if self.engine:
            try:
                import chess.engine
                result = self.engine.play(board, chess.engine.Limit(time=movetime_ms / 1000.0))
                if result.move:
                    uci_move = result.move.uci()
            except Exception as e:
                print(f"[Engine] Erreur calcul local : {e}, bascule sur API.")

        # Fallback en ligne (API Lichess / Stockfish Cloud)
        if not uci_move:
            uci_move = self._get_best_move_online(fen)

        if not uci_move:
            return ("", "Impossible de déterminer un coup.")

        move = chess.Move.from_uci(uci_move)
        french_speech = self.move_to_french(board, move)
        return (uci_move, french_speech)

    def _get_best_move_online(self, fen: str) -> str:
        """Appel d'API externe Lichess cloud eval ou Stockfish online."""
        try:
            # API Lichess Cloud Evaluation
            url = f"https://lichess.org/api/cloud-eval?fen={fen}&multiPv=1"
            res = requests.get(url, timeout=4)
            if res.status_code == 200:
                data = res.json()
                pvs = data.get("pvs", [])
                if pvs and "moves" in pvs[0]:
                    best_uci = pvs[0]["moves"].split()[0]
                    return best_uci
        except Exception:
            pass

        # Deuxième fallback API publique Stockfish
        try:
            url = f"https://stockfish.online/api/s/v2.php?fen={fen}&depth=12"
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                data = res.json()
                if data.get("success"):
                    # Réponse type "bestmove e2e4 ponder e7e5"
                    raw = data.get("bestmove", "")
                    parts = raw.split()
                    if len(parts) >= 2 and parts[0] == "bestmove":
                        return parts[1]
        except Exception as e:
            print(f"[Engine] Erreur API en ligne : {e}")

        return ""

    def move_to_french(self, board, move) -> str:
        """
        Traduit un coup d'échec en instruction vocale claire et naturelle en français.
        Exemples :
        - e2e4 -> 'Pion en e4'
        - g1f3 -> 'Cavalier en f3'
        - f3d4 (prise) -> 'Cavalier prend en d4'
        - e1g1 -> 'Petit roque'
        - e1c1 -> 'Grand roque'
        - avec échec -> 'Tour en e1, échec'
        """
        import chess

        # Roques
        if board.is_castling(move):
            if board.is_kingside_castling(move):
                speech = "Petit roque"
            else:
                speech = "Grand roque"
        else:
            moving_piece = board.piece_at(move.from_square)
            target_piece = board.piece_at(move.to_square)
            is_capture = board.is_capture(move)
            to_square_name = chess.square_name(move.to_square)

            piece_label = "Pion"
            if moving_piece:
                piece_label = PIECE_NAMES_FR.get(moving_piece.symbol().upper(), "Pièce")

            if is_capture:
                speech = f"{piece_label} prend en {to_square_name}"
            else:
                speech = f"{piece_label} en {to_square_name}"

            # Promotion éventuelle
            if move.promotion:
                promo_piece = chess.PIECE_NAMES[move.promotion].upper()
                promo_fr = PIECE_NAMES_FR.get(promo_piece[0], "Dame")
                speech += f", promotion {promo_fr}"

        # Vérifier si le coup donne échec ou mat
        board.push(move)
        if board.is_checkmate():
            speech += ", échec et mat !"
        elif board.is_check():
            speech += ", échec !"
        board.pop()

        return speech

    def close(self):
        if self.engine:
            self.engine.quit()
