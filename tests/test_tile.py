from jong.tile import Tile

def test_regular_rank():
    tile = Tile(3, "m")
    assert tile.rank == 3

def test_red_five_rank():
    tile = Tile(0, "m")
    assert tile.rank == 5

def test_honour():
    tile = Tile(3, "z")
    assert tile.is_honour() == True

def test_not_honour():
    tile = Tile(3, "s")
    assert tile.is_honour() == False

def test_upper_terminal():
    tile = Tile(9, "s")
    assert tile.is_terminal() == True

def test_lower_terminal():
    tile = Tile(1, "p")
    assert tile.is_terminal() == True

def test_non_terminal():
    tile = Tile(5, "p")
    assert tile.is_terminal() == False

def test_redfive_terminal():
    tile = Tile(0, "p")
    assert tile.is_terminal() == False

def test_honour_terminal():
    tile = Tile(1, "z")
    assert tile.is_terminal() == False
