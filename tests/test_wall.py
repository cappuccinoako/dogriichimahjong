import pytest
from jong.wall import Wall
from jong.tile import Tile
from collections import Counter

@pytest.fixture(params=[True, False])
def wall(request):
    return Wall(red_fives=request.param)

def test_generate_wall_have_136(wall):
    assert len(wall._tiles) == 136

def test_generate_wall_live_tiles_have_122(wall):
    assert wall.remaining == 122

def test_initial_dead_wall_count(wall):
    assert (wall._rinshan_start - wall._rinshan_count) + 1 - wall._live_end == 14

def test_honour_tile_distribution(wall):
    expected = {number: 4 for number in range(1, 8)}
    tile_counts = Counter(tile.number for tile in wall._tiles if tile.suit == "z")
    assert expected == tile_counts

def test_logical_tile_distribution(wall):
    expected = {
        (number, suit): 4 
        for number in range(1, 10)
        for suit in ("m", "p", "s")
    }
    expected.update({
        (number, "z"): 4
        for number in range(1, 8)})
    
    tile_counts = Counter((tile.rank, tile.suit) for tile in wall._tiles)
    assert expected == tile_counts

@pytest.mark.parametrize("red_fives, expected_count", [
    (True, 1),
    (False, 0),
])
def test_red_five_distribution(red_fives, expected_count):
    wall = Wall(red_fives)
    for suit in ("m", "p", "s"):
        assert wall._tiles.count(Tile(0, suit)) == expected_count

@pytest.mark.parametrize("red_fives, expected_count", [
    (True, 3),
    (False, 4),
])
def test_normal_five_distribution(red_fives, expected_count):
    wall = Wall(red_fives)
    for suit in ("m", "p", "s"):
        assert wall._tiles.count(Tile(5, suit)) == expected_count

def test_draw_reduces_remaining_tiles():
    wall = Wall(red_fives=True)
    initial_remaining = wall.remaining
    wall.draw()
    assert wall.remaining == initial_remaining - 1

@pytest.mark.parametrize("count, expected_remaining", [
    (1, 121),
    (4, 118),
    (122, 0),
])
def test_after_draw_live_wall_count(count, expected_remaining):
    wall = Wall(red_fives=True)
    drawn_tiles = wall.draw_many(count)
    assert len(drawn_tiles) == count
    assert wall.remaining == expected_remaining

@pytest.mark.parametrize("count, expected_exception", [
    (123, RuntimeError),
    (0, ValueError),
    (-1, ValueError),
    (3.5, TypeError),
    ("4", TypeError),
    (True, TypeError),
    (None, TypeError),
])
def test_draw_many_invalid_count(count, expected_exception):
    wall = Wall(red_fives=True)
    remaining_before_failure = wall.remaining

    with pytest.raises(expected_exception):
        wall.draw_many(count)

    assert wall.remaining == remaining_before_failure

def test_cannot_draw_from_exhausted_wall():
    wall = Wall(red_fives=True)
    wall.draw_many(122)
    live_start_before_fail = wall._live_start
    assert wall.remaining == 0
    with pytest.raises(RuntimeError):
        wall.draw()
    assert live_start_before_fail == wall._live_start

def test_rinshan_draw_updates_wall_state():
    wall = Wall(red_fives=True)
    initial_rinshan_counter = wall._rinshan_count
    initial_live_end = wall._live_end

    # expected_rinshan = wall._tiles[wall._rinshan_start - initial_rinshan_counter]
    # expected_new_dead_tile = wall._tiles[initial_live_end - 1]
    # expected_new_last_tile = wall._tiles[initial_live_end - 2]
    result_rinshan_draw = wall.draw_rinshan()

    assert wall._rinshan_count == initial_rinshan_counter + 1
    assert wall._live_end == initial_live_end - 1

    # assert expected_rinshan == result_rinshan_draw
    # assert expected_new_dead_tile == wall._tiles[wall._live_end]
    # assert expected_new_last_tile == wall._tiles[wall._live_end - 1]

@pytest.mark.parametrize("previous_draws, draw_count", [
    (0, 5),
    (3, 5),
    (10, 4),
    (120, 2),
])
def test_draw_many_draw_correct_tiles(previous_draws, draw_count):
    wall = Wall(red_fives=True)
    if previous_draws > 0:
        wall.draw_many(previous_draws)
    expected_tiles = wall._tiles[wall._live_start:wall._live_start + draw_count]
    drawn_tile = wall.draw_many(draw_count)
    assert list(expected_tiles) == drawn_tile
    assert wall.remaining == 122 - previous_draws - draw_count

def test_dead_wall_size_remain_constants_after_rinshan():
    wall = Wall(red_fives=True)
    for _ in range(4):
        wall.draw_rinshan()
        assert (wall._rinshan_start - wall._rinshan_count) + 1 - wall._live_end == 14

def test_out_of_rinshan_draw():
    wall = Wall(red_fives=True)
    #TODO: will change it to include sanma (has 8 rinshan tiles later)
    for _ in range(4):
        wall.draw_rinshan()
    rinshan_count_before_fail = wall._rinshan_count
    live_end_before_fail = wall._live_end
    with pytest.raises(RuntimeError):
        wall.draw_rinshan()
    assert wall._rinshan_count == rinshan_count_before_fail
    assert wall._live_end == live_end_before_fail

def test_out_of_live_wall_when_rinshan():
    wall = Wall(red_fives=True)
    wall.draw_many(122)
    rinshan_count_before_fail = wall._rinshan_count
    live_end_before_fail = wall._live_end
    with pytest.raises(RuntimeError):
        wall.draw_rinshan()
    assert wall.remaining == 0
    assert wall._rinshan_count == rinshan_count_before_fail
    assert wall._live_end == live_end_before_fail

def test_reveal_dora_increases_counter():
    wall = Wall(red_fives=True)
    initial_dora_counter = wall._revealed_dora_count
    wall.reveal_new_dora()
    assert wall._revealed_dora_count == initial_dora_counter + 1

def test_dora_and_ura_dora_indicator_positions():
    wall = Wall(red_fives=True)
    expected_dora_indices = (131, 129, 127, 125, 123)
    expected_ura_dora_indices = (130, 128, 126, 124, 122)
    for i in range(1, 6):
        dora_checker = [
            wall._tiles[index]
            for index in expected_dora_indices[:i]
        ]
        assert dora_checker == wall.dora_indicators
        ura_dora_checker = [
            wall._tiles[index]
            for index in expected_ura_dora_indices[:i]
        ]
        assert ura_dora_checker == wall.ura_dora_indicators
        if i == 5:
            break
        wall.reveal_new_dora()

def test_cannot_reveal_sixth_dora_indicator():
    wall = Wall(red_fives=True)
    for _ in range(4):
        wall.reveal_new_dora()
    dora_before_fail = tuple(wall.dora_indicators)
    ura_dora_before_fail = tuple(wall.ura_dora_indicators)
    assert len(wall.dora_indicators) == 5
    with pytest.raises(RuntimeError):
        wall.reveal_new_dora()
    assert tuple(wall.dora_indicators) == dora_before_fail
    assert tuple(wall.ura_dora_indicators) == ura_dora_before_fail

def test_gameplay_preserves_original_wall():
    wall = Wall(red_fives=True)
    original_wall = tuple(wall._tiles)
    wall.draw_many(7)
    for _ in range(13):
        wall.draw()
    for _ in range(4):
        wall.draw_rinshan()
        wall.reveal_new_dora()
    with pytest.raises(RuntimeError):
        wall.reveal_new_dora()
    with pytest.raises(RuntimeError):
        wall.draw_rinshan()
    assert tuple(wall._tiles) == original_wall