from .tile import Tile
from .hand import Hand
from .discard import Discard

class Player():
    def __init__(self) -> None:
        self._hand = Hand()
        self._is_riichi: bool = False
        self.discard_pile = Discard()

    def receive_initial_tiles(self, tiles: list[Tile]) -> None:
        self._hand.receive_initial_tiles(tiles)