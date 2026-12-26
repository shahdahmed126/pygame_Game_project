"""
collision.py
------------
Hit boxes and collision detection (requirement 4: obstacles and collision
detection).

pygame.Rect is used because every object here can be described by a rectangle:
the ship by the box around its triangle, a block by its square, a cell by its
small square. Rect.colliderect() does the actual overlap test.
"""

import pygame

import settings as s


def ship_rect(ship):
    """The rectangle around the ship.

    It is a little smaller than the drawn triangle (about 80% width, 70%
    height) so the player is not punished for touching a block with a corner
    that is almost empty space.
    """
    width = s.SHIP_WIDTH * 0.8
    height = s.SHIP_HEIGHT * 0.7
    return pygame.Rect(int(ship["x"] - width / 2),
                       int(ship["y"] - height / 2),
                       int(width), int(height))


def block_rect(block):
    """The square rectangle of one falling block."""
    return pygame.Rect(int(block["x"]), int(block["y"]),
                       block["size"], block["size"])


def cell_rect(cell):
    """The small rectangle around one energy cell."""
    return pygame.Rect(int(cell["x"] - s.CELL_SIZE / 2),
                       int(cell["y"] - s.CELL_SIZE / 2),
                       s.CELL_SIZE, s.CELL_SIZE)


def rects_overlap(rect_a, rect_b):
    """True when two rectangles overlap. Used by the two checks below."""
    return rect_a.colliderect(rect_b)


def ship_hits_block(ship, blocks):
    """Return the first block that touches the ship, or None if the ship is safe."""
    ship_box = ship_rect(ship)
    for block in blocks:
        if rects_overlap(ship_box, block_rect(block)):
            return block
    return None


def collect_cells(ship, cells):
    """Return the list of cells the ship is touching, and remove them from the list.

    The ship's box is made slightly wider here (10 pixels on each side) so
    picking up a cell feels generous rather than fussy.
    """
    ship_box = ship_rect(ship).inflate(20, 20)
    collected = []
    remaining = []
    for cell in cells:
        if rects_overlap(ship_box, cell_rect(cell)):
            collected.append(cell)
        else:
            remaining.append(cell)
    cells[:] = remaining          # change the caller's list in place
    return collected
