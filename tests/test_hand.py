from jong.tile import Tile
from jong.hand import Hand
import pytest

SAMPLE_TILES = tuple(
    Tile(number, suit)
    for suit in ("m", "p", "s")
    for number in range(1, 10)
)

@pytest.mark.parametrize("existing_tiles, tiles, expected_length", [
    (None, SAMPLE_TILES[:4], 4),
    (SAMPLE_TILES[:4], SAMPLE_TILES[4:8], 8),
    (SAMPLE_TILES[:12], SAMPLE_TILES[12:13], 13),
    (None, SAMPLE_TILES[:13], 13),
])
def test_verify_adding_tiles(existing_tiles, tiles, expected_length):
    hand = Hand()
    if existing_tiles is not None:
        hand.receive_initial_tiles(existing_tiles)
    hand_before_receiving_tiles = hand._concealed_tiles.copy()
    hand.receive_initial_tiles(tiles)
    assert hand._concealed_tiles == hand_before_receiving_tiles + list(tiles)
    assert len(hand._concealed_tiles) == expected_length

@pytest.mark.parametrize("existing_tiles, tiles, expected_exception", [
    (None, [], ValueError),
    (None, (), ValueError),
    (None, None, TypeError),
    (None, 123, TypeError),
    (None, "tiles_real", TypeError),
    (None, [Tile(1, "m"), 5], TypeError),
    (None, SAMPLE_TILES[:14], RuntimeError),
    (SAMPLE_TILES[:12], SAMPLE_TILES[12:14], RuntimeError),
    (SAMPLE_TILES[:13], SAMPLE_TILES[13:14], RuntimeError),
    (SAMPLE_TILES[:4], [Tile(1, "z"), Tile(1, "z"), Tile(1, "z"), "Tile"], TypeError),
    (SAMPLE_TILES[:4], [], ValueError),
    (SAMPLE_TILES[:4], (), ValueError),
    (SAMPLE_TILES[:4], None, TypeError),
    (SAMPLE_TILES[:4], 123, TypeError),
    (SAMPLE_TILES[:4], "tiles_real", TypeError),
])
def test_receive_initial_tiles_invalid(existing_tiles, tiles, expected_exception):
    hand = Hand()
    if existing_tiles is not None:
        hand.receive_initial_tiles(existing_tiles)
    hand_before_failure = hand._concealed_tiles.copy()

    with pytest.raises(expected_exception):
        hand.receive_initial_tiles(tiles)

    assert hand._concealed_tiles == hand_before_failure