from collections.abc import Sequence
from .tile import Tile

class Hand():
    def __init__(self) -> None:
        self._concealed_tiles: list[Tile] = []
        self._melds: list[list[Tile]] = []

    def receive_initial_tiles(self, tiles: Sequence[Tile]) -> None:
        if not isinstance(tiles, Sequence):
            raise TypeError("Must be sequence of Tiles")
        if not tiles:
            raise ValueError("Must receive at least one tile")
        if not all(isinstance(tile, Tile) for tile in tiles):
            raise TypeError("All contents must be Tile object")
        if len(self._concealed_tiles) + len(tiles) > 13:
            raise RuntimeError("Haipai cannot contain more than 13 tiles")
        self._concealed_tiles.extend(tiles)

    def discard(self, tile: Tile) -> Tile:
        raise NotImplementedError
    
    @property
    def is_tenpai(self) -> bool:
        raise NotImplementedError