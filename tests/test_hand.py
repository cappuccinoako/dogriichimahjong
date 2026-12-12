from jong.tile import Tile
from jong.hand import Hand
import pytest
from collections import Counter

SAMPLE_TILES = tuple(
    Tile(number, suit)
    for suit in ("m", "p", "s")
    for number in range(1, 10)
)

@pytest.mark.parametrize("existing_tiles, tiles, expected_length", [
    (None, SAMPLE_TILES[:4], 4),
    (SAMPLE_TILES[:4], SAMPLE_TILES[4:8], 8),
    (SAMPLE_TILES[:8], SAMPLE_TILES[8:12], 12),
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
    assert hand._drawn_tile is None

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


@pytest.mark.parametrize("existing_tiles, tile", [
    (None, SAMPLE_TILES[1]),
    (SAMPLE_TILES[:12], SAMPLE_TILES[12]),
    (SAMPLE_TILES[:13], SAMPLE_TILES[13]),
])
def test_draw_valid_tile(existing_tiles, tile):
    hand = Hand()
    if existing_tiles is not None:
        hand.receive_initial_tiles(existing_tiles)
    hand_before_draw = hand._concealed_tiles.copy()
    hand.receive_drawn_tile(tile)
    assert hand._drawn_tile is tile
    assert hand._concealed_tiles == hand_before_draw

@pytest.mark.parametrize("existing_tiles", [
    None,
    SAMPLE_TILES[:4]
])
@pytest.mark.parametrize("tile, expected_exception", [
    (None, TypeError),
    (69, TypeError),
    ('i hate mahjong actually', TypeError),
    (SAMPLE_TILES[4:7], TypeError),
])
def test_draw_invalid_tile(existing_tiles, tile, expected_exception):
    hand = Hand()
    if existing_tiles is not None:
        hand.receive_initial_tiles(existing_tiles)
    hand_before_fail = hand._concealed_tiles.copy()
    with pytest.raises(expected_exception):
        hand.receive_drawn_tile(tile)
    assert hand._concealed_tiles == hand_before_fail
    assert hand._drawn_tile is None

@pytest.mark.parametrize("existing_tiles", [
    None,
    SAMPLE_TILES[:4]
])
def test_cannot_draw_while_self_drawn_tile_is_occupied(existing_tiles):
    hand = Hand()
    if existing_tiles is not None:
        hand.receive_initial_tiles(existing_tiles)
    hand.receive_drawn_tile(SAMPLE_TILES[4])
    hand_before_fail = hand._concealed_tiles.copy()
    hand_drawn_tile_before_fail = hand._drawn_tile
    with pytest.raises(RuntimeError):
        hand.receive_drawn_tile(SAMPLE_TILES[5])
    assert hand._concealed_tiles == hand_before_fail
    assert hand._drawn_tile == hand_drawn_tile_before_fail


@pytest.mark.parametrize("existing_tiles, tile", [
    (None, SAMPLE_TILES[13]),
    (SAMPLE_TILES[:13], SAMPLE_TILES[13]),
])
def test_valid_tsumogiri(existing_tiles, tile):
    hand = Hand()
    if existing_tiles is not None:
        hand.receive_initial_tiles(existing_tiles)
    hand_before_tsumogiri = hand._concealed_tiles.copy()
    hand.receive_drawn_tile(tile)
    discarded_tile = hand.tsumogiri()
    assert hand._concealed_tiles == hand_before_tsumogiri
    assert discarded_tile is tile
    assert hand._drawn_tile is None

def test_identitical_tile_tsumogiri():
    hand = Hand()
    hand_tile = Tile(6, "p")
    drawn_tile = Tile(6, "p")
    hand.receive_initial_tiles([hand_tile])
    hand.receive_drawn_tile(drawn_tile)
    discarded_tile = hand.tsumogiri()
    assert hand._concealed_tiles[0] is hand_tile
    assert discarded_tile is drawn_tile
    assert hand._drawn_tile is None


@pytest.mark.parametrize("existing_tiles", [
    None,
    SAMPLE_TILES[:13],
])
def test_invalid_tsumogiri(existing_tiles):
    hand = Hand()
    if existing_tiles is not None:
        hand.receive_initial_tiles(existing_tiles)
    hand_before_fail = hand._concealed_tiles.copy()
    with pytest.raises(RuntimeError):
        hand.tsumogiri()
    assert hand._concealed_tiles == hand_before_fail
    assert hand._drawn_tile is None

@pytest.mark.parametrize("existing_tiles, drawn_tile, discard, expected_tiles_remain", [
    ([Tile(0, "m"), Tile(5, "m"), Tile(5, "m"), Tile(5, "m")], 
    None, 
    Tile(5, "m"), 
    [Tile(0, "m"), Tile(5, "m"), Tile(5, "m")]),
    ([Tile(0, "m"),
    Tile(5, "m"),
    Tile(5, "m"), Tile(5, "m")],
    Tile(1, "m"), Tile(5, "m"),
    [Tile(0, "m"), Tile(5, "m"), Tile(5, "m"), Tile(1, "m")]),
    (
    [Tile(0, "m"), Tile(5, "m"), Tile(5, "m")],
    Tile(5, "m"),
    Tile(5, "m"),
    [Tile(0, "m"), Tile(5, "m"), Tile(5, "m")],
),
])
def test_valid_tedashi(existing_tiles, drawn_tile, discard, expected_tiles_remain):
    hand = Hand()
    hand.receive_initial_tiles(existing_tiles)
    if drawn_tile is not None:
        hand.receive_drawn_tile(drawn_tile)
    discarded_tile = hand.tedashi(discard)
    assert hand._drawn_tile is None
    assert discarded_tile == discard
    assert Counter(hand._concealed_tiles) == Counter(expected_tiles_remain)


@pytest.mark.parametrize("existing_tiles, discard, expected_tiles_remain", [
    ([Tile(0, "m"), Tile(5, "m"), Tile(5, "m"), Tile(5, "m")], Tile(5, "m"), [Tile(0, "m"), Tile(5, "m"), Tile(5, "m")]),
    ([Tile(0, "m"), Tile(5, "m"), Tile(5, "m"), Tile(5, "m")], Tile(0, "m"), [Tile(5, "m"), Tile(5, "m"), Tile(5, "m")]),
])
def test_aka_tedashi(existing_tiles, discard, expected_tiles_remain):
    hand = Hand()
    hand.receive_initial_tiles(existing_tiles)
    discarded_tile = hand.tedashi(discard)
    assert hand._drawn_tile is None
    assert discarded_tile == discard
    assert Counter(hand._concealed_tiles) == Counter(expected_tiles_remain)

@pytest.mark.parametrize("drawn_tile", [
    None,
    Tile(6,"z"),
])
@pytest.mark.parametrize("discard, expected_exception", [
    (Tile(1, "m"), ValueError),
    (123, TypeError),
    ("Tile(1, 'z')", TypeError),
    (None, TypeError),
    ([Tile(1, "z"), Tile(2, "z")], TypeError),
    ([Tile(1, "z")], TypeError),
    (Tile(6, "z"), ValueError),
])
def test_invalid_tedashi(drawn_tile, discard, expected_exception):
    hand = Hand()
    sample_hand = [Tile(number, "z") for number in range(1, 6)]
    hand.receive_initial_tiles(sample_hand)
    if drawn_tile is not None:
        hand.receive_drawn_tile(drawn_tile)
    drawn_tile_before_fail = hand._drawn_tile
    hand_before_fail = hand._concealed_tiles.copy()
    with pytest.raises(expected_exception):
        hand.tedashi(discard)
    assert hand._drawn_tile is drawn_tile_before_fail
    assert hand._concealed_tiles == hand_before_fail



