from collections.abc import Sequence
from .tile import Tile

class Hand():
    def __init__(self) -> None:
        self._concealed_tiles: list[Tile] = []
        self._drawn_tile: Tile | None = None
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

    def receive_drawn_tile(self, tile: Tile) -> None:
        if self._drawn_tile is not None:
            raise RuntimeError("Cannot receive drawn tile while self._drawn_tile is occupied")
        if not isinstance(tile, Tile):
            raise TypeError("Must be Tile object")
        self._drawn_tile = tile

    def tsumogiri(self) -> Tile:
        if self._drawn_tile is None:
            raise RuntimeError("Cannot tsumogiri without drawn tile")
        discarded_tile = self._drawn_tile
        self._drawn_tile = None
        return discarded_tile

    def tedashi(self, tile: Tile) -> Tile:
        if not isinstance(tile, Tile):
            raise TypeError("Must discard Tile object")
        if tile not in self._concealed_tiles:
            raise ValueError("Cannot discard tile not in hand")
        discarded_tile_pos = self._concealed_tiles.index(tile)
        discarded_tile = self._concealed_tiles.pop(discarded_tile_pos)
        if self._drawn_tile is not None:
            self._concealed_tiles.append(self._drawn_tile)
            self._drawn_tile = None
        return discarded_tile
    
    @property
    def is_tenpai(self) -> bool:
        raise NotImplementedError