import random
from dataclasses import dataclass

SUIT_TILE_NUMBERS = {
    "m": range(1,10),
    "p": range(1,10),
    "s": range(1,10),
    "z": range(1,8)
}

@dataclass(frozen=True, slots=True)
class Tile():
    number: int
    suit: str

    @property
    def rank(self) -> int:
        return 5 if self.number == 0 else self.number

    def is_honour(self) -> bool:
        return self.suit == "z"

    def is_terminal(self) -> bool:
        return not self.is_honour() and self.rank in (1, 9)

class Wall():
    def __init__(self, red_fives: bool) -> None:
        tiles = self._generate_tiles(red_fives)
        self._shuffle(tiles)
        self._tiles: tuple[Tile, ...] = tuple(tiles)

        #TODO: fix magic number galore
        #probably shit like
        #YONMA = {DEAD_WALL_SIZE = 14
        #RINSHAN_TILE_COUNT = 4
        #MAX_DORA_INDICATORS = 5}
        self._live_start = 0
        self._live_end = 122
        self._rinshan_start = 135
        self._rinshan_count = 0
        self._revealed_dora_count = 1
        self._dora_start = 131

    #TODO: add generate for sanma
    @staticmethod
    def _generate_tiles(red_fives: bool) -> list[Tile]:
        tiles = []
        for suit in SUIT_TILE_NUMBERS.keys():
            for number in SUIT_TILE_NUMBERS[suit]:
                for copy_index in range(4):
                    if number == 5 and red_fives and copy_index == 3 and suit != "z":
                        tiles.append(Tile(number=0, suit=suit))
                    else:
                        tiles.append(Tile(number=number, suit=suit))
        return tiles
    
    @property
    def remaining(self) -> int:
        return self._live_end - self._live_start

    @property
    def dora_indicators(self) -> list[Tile]:
        start = self._dora_start
        stop = self._dora_start - (self._revealed_dora_count * 2)
        return list(self._tiles[start:stop:-2])

    @property
    def ura_dora_indicators(self) -> list[Tile]:
        start = self._dora_start - 1
        stop = self._dora_start - (self._revealed_dora_count * 2) - 1
        return list(self._tiles[start:stop:-2])

    def _shuffle(self, tile) -> None:
        tiles_count = len(tile)
        for i in range(tiles_count - 1, 0, -1):
            random_index = random.randint(0, i)
            tile[i], tile[random_index] = tile[random_index], tile[i]

    def reveal_new_dora(self) -> None:
        if self._revealed_dora_count >= 5:
            raise RuntimeError("Cannot reveal more than 5 doras")
        self._revealed_dora_count += 1

    def draw(self) -> Tile:
        if self.remaining <= 0:
            raise RuntimeError("Cannot draw from an exhausted wall")
        result_tile = self._tiles[self._live_start]
        self._live_start += 1
        return result_tile

    def draw_many(self, count: int) -> list[Tile]:
        if type(count) is not int:
            raise TypeError("Tile count must be an integer")
        if count <= 0:
            raise ValueError("Tile count must be positive")
        if count > self.remaining:
            raise RuntimeError("Cannot draw more than remaining live wall")
        result_tile = self._tiles[self._live_start:(self._live_start + count)]
        self._live_start += count
        return list(result_tile)

    def draw_rinshan(self) -> Tile:
        #TODO: fix magic_number (should be implemented with yonma, sanma)
        if self._rinshan_count >= 4:
            raise RuntimeError("No more rinshan tile to draw")
        if self.remaining <= 0:
            raise RuntimeError("No live wall remaining")
        result_tile = self._tiles[self._rinshan_start - self._rinshan_count]
        self._live_end -= 1
        self._rinshan_count += 1
        return result_tile

class Player():
    def __init__(self) -> None:
        self._hand = Hand()
        self._is_riichi: bool = False
        self.discard_pile = Discard()
        pass

    def receive_initial_tiles(self, tiles: list[Tile]) -> None:
        self._hand.receive_tiles(tiles)

    

class Hand():
    def __init__(self) -> None:
        self._concealed_tiles: list[Tile] = []
        self._melds: list[list[Tile]] = []
        pass

    def receive_tiles(self, tile: list[Tile]) -> None:
        self._concealed_tiles.extend(tile)

    def discard(self, tile: Tile) -> Tile:
        raise NotImplementedError
    
    @property
    def is_tenpai(self) -> bool:
        raise NotImplementedError
    

class Discard():
    def __init__(self) -> None:
        pass

class Game():
    def __init__(self) -> None:
        pass


# wall = Wall(red_fives=True)
# print(wall._tiles)
# validator = [[x, wall._tiles.count(x)] for x in wall._tiles]
# print(len(wall._tiles))
# print(validator)