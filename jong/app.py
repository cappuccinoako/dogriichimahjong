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
        self._tiles = self._generate_tiles(red_fives)
        self._shuffle()

        #TODO: fix magic number galor
        self._live_start = 0
        self._live_end = 122
        self._rinshan_start = 135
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

    def _shuffle(self) -> None:
        tiles_count = len(self._tiles)
        for i in range(tiles_count - 1, 0, -1):
            random_index = random.randint(0, i)
            self._tiles[i], self._tiles[random_index] = self._tiles[random_index], self._tiles[i]

    @property
    def remaining(self) -> int:
        return self._live_end - self._live_start

    def _reveal_new_dora(self):
        if self._revealed_dora_count == 5:
            raise RuntimeError("Cannot reveal more than 5 doras")
        self._revealed_dora_count += 1

    def draw(self) -> Tile:
        if self.remaining <= 0:
            raise RuntimeError("Cannot draw from an exhausted wall")
        result_tile = self._tiles[self._live_start]
        self._live_start += 1
        return result_tile

    def draw_many(self, count: int) -> list[Tile]:
        result_tile = []
        for _ in range(count):
            result_tile.append(self._tiles[self._live_start])
            self._live_start += 1
        return result_tile

    def draw_rinshan(self) -> Tile:
        if self._rinshan_start == self._dora_start:
            raise RuntimeError("Out of rinshan tile")
        result_tile = self._tiles[self._rinshan_start]
        self._rinshan_start -= 1
        self._live_end -= 1
        return result_tile

class Player():
    def __init__(self) -> None:
        self._hand = Hand()
        self._is_riichi: bool = False
        self.discard_pile = []
        pass

    def receive_tile(self, tile: Tile) -> None:
        pass

    def discard(self, tile: Tile) -> Tile:
        return tile

class Hand():
    def __init__(self) -> None:
        self._concealed_tiles: list[Tile] = []
        self._opened_tiles: list[tuple[Tile]] = []
        pass

    @property
    def is_tenpai(self) -> bool:
        return True

class Game():
    def __init__(self) -> None:
        pass


# wall = Wall(red_fives=True)
# print(wall._tiles)
# validator = [[x, wall._tiles.count(x)] for x in wall._tiles]
# print(len(wall._tiles))
# print(validator)