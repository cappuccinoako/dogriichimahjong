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