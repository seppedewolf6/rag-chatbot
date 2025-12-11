# app/domain/game_names.py

from enum import Enum

class GameName(Enum):
    CHESS = "chess"
    GO = "go"
    CHECKERS = "checkers"
    NIM = "nim"
    TICTACTOE = "tictactoe"
    CONNECTFOUR = "connectfour"
    REVERSI = "reversi"

    @classmethod
    def get_all_keywords(cls) -> list[str]:
        return [game.value for game in cls]