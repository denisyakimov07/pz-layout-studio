"""Isometric projection of the B42 2x tile grid (IsoUtils.XToScreen / YToScreen with TileScale = 2).

World axes: +x goes to the screen's lower right, +y to the lower left, +z up. A square (x, y) is the diamond whose
TOP vertex is the world point (x, y); its edges:
    north edge = (x, y) -> (x+1, y)  (upper right side of the diamond)   WallN sprites stand here
    west  edge = (x, y) -> (x, y+1)  (upper left side)                    WallW sprites stand here
Screen units are 2x pixels: a diamond is 128 x 64 px, a storey is 192 px tall, a tile frame is 128 x 256 px whose
bottom 64 px are the diamond.
"""

TILE_W = 128
TILE_H = 64
HALF_W = TILE_W // 2      # 64
HALF_H = TILE_H // 2      # 32
LEVEL_H = 192             # screen height of one storey (96 * TileScale)
FRAME_W = 128
FRAME_H = 256


def to_screen(x, y, z=0):
    """Screen position of the world point (x, y, z) - for a square, its diamond's top vertex."""
    return (x - y) * HALF_W, (x + y) * HALF_H - z * LEVEL_H


def to_world(sx, sy, z=0):
    """Inverse of to_screen on level z: (x, y) floats. floor() them to get the square under a pixel."""
    sy = sy + z * LEVEL_H
    a = sx / HALF_W      # x - y
    b = sy / HALF_H      # x + y
    return (a + b) / 2, (b - a) / 2


def frame_origin(x, y, z=0, fw=FRAME_W, fh=FRAME_H):
    """Top-left screen corner of a sprite frame drawn on square (x, y, z).

    The frame's bottom-centre sits on the diamond's bottom vertex (x+1, y+1): for a 128x256 frame that is
    (sx - 64, sy - 192), the game's IsoObject offsetX = 32 * TileScale, offsetY = 96 * TileScale. Larger frames
    (384x512 jumbo trees) are anchored the same way (bottom-centre), which is UNVERIFIED against the game code.
    """
    sx, sy = to_screen(x, y, z)
    return sx - fw // 2, sy + TILE_H - fh


def diamond(x, y, z=0, w=1, h=1):
    """Screen polygon (4 points) of the rectangle of squares [x, x+w) x [y, y+h) on level z."""
    return [to_screen(x, y, z), to_screen(x + w, y, z), to_screen(x + w, y + h, z), to_screen(x, y + h, z)]


def screen_bounds(x1, y1, x2, y2, zmax=0, head=FRAME_H - TILE_H):
    """Screen rectangle (left, top, right, bottom) covering squares x1..x2, y1..y2 (inclusive) on levels 0..zmax,
    with `head` px of room above the top storey for tall sprites."""
    left = to_screen(x1, y2 + 1)[0]
    right = to_screen(x2 + 1, y1)[0]
    top = to_screen(x1, y1, zmax)[1] - head
    bottom = to_screen(x2 + 1, y2 + 1)[1]
    return left, top, right, bottom


def draw_key(x, y, z, layer_rank, order):
    """Sort key of the painter's algorithm: level, then pass (floors before everything else of the level), then
    back-to-front by diagonal (x + y), then x, then layer inside the square, then the order listed."""
    pass_ = 0 if layer_rank < 2 else 1
    return (z, pass_, x + y, x, layer_rank, order)


LAYER_RANK = {"floor": 0, "overlay": 1, "wall": 2, "object": 3}
