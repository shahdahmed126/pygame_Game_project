"""
drawing.py
----------
Every shape in the game is drawn here with pygame.draw, pygame.Surface and
pygame.transform (requirement 1: drawing shapes and colours).

There are no image files anywhere in this project: the sky, the stars, the
moon, the ship, the falling blocks, the energy cells and the sparks are all
built from circles, polygons, rectangles and lines in this module.
"""

import math
import random

import pygame

import settings as s


# ---------------------------------------------------------------------------
# Background
# ---------------------------------------------------------------------------
def make_stars(count=90):
    """Create the star field once at start-up.

    Each star is a small dictionary with its position, size, base brightness
    and a random speed used to make it twinkle.
    """
    stars = []
    for _ in range(count):
        stars.append({
            "x": random.randint(0, s.WIDTH),
            "y": random.randint(0, s.HEIGHT),
            "size": random.choice([1, 1, 2, 2, 3]),
            "phase": random.uniform(0, math.tau),
            "speed": random.uniform(1.2, 3.4),
        })
    return stars


def draw_background(surface, stars, time_s):
    """Paint the night sky: a vertical gradient, the moon and the stars."""
    # A gradient is made by drawing one thin horizontal line per row and
    # blending the two sky colours by how far down the line is.
    for y in range(s.HEIGHT):
        t = y / (s.HEIGHT - 1)
        colour = (
            int(s.SKY_TOP[0] + (s.SKY_BOTTOM[0] - s.SKY_TOP[0]) * t),
            int(s.SKY_TOP[1] + (s.SKY_BOTTOM[1] - s.SKY_TOP[1]) * t),
            int(s.SKY_TOP[2] + (s.SKY_BOTTOM[2] - s.SKY_TOP[2]) * t),
        )
        pygame.draw.line(surface, colour, (0, y), (s.WIDTH, y))

    draw_moon(surface)
    draw_stars(surface, stars, time_s)


def draw_stars(surface, stars, time_s):
    """Draw the stars and make them twinkle by varying their brightness."""
    for star in stars:
        # sin() turns the running time into a smooth 0..1 brightness change
        twinkle = 0.55 + 0.45 * math.sin(time_s * star["speed"] + star["phase"])
        brightness = int(120 + 135 * twinkle)
        colour = (brightness, brightness, min(255, brightness + 20))
        pygame.draw.circle(surface, colour, (int(star["x"]), int(star["y"])), star["size"])


def draw_moon(surface):
    """Draw a soft moon with a few halo rings around it."""
    cx, cy = s.WIDTH - 92, 104
    # Outer halos first, so they sit behind the moon itself.
    for radius, alpha in ((54, 26), (44, 34), (36, 44)):
        halo = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*s.MOON_GLOW, alpha), (radius, radius), radius)
        surface.blit(halo, (cx - radius, cy - radius))
    pygame.draw.circle(surface, s.MOON, (cx, cy), 28)
    # Two craters, drawn slightly darker than the moon.
    pygame.draw.circle(surface, (228, 220, 182), (cx - 9, cy - 6), 6)
    pygame.draw.circle(surface, (228, 220, 182), (cx + 8, cy + 9), 4)


def draw_play_frame(surface):
    """Draw the thin border that marks the play area."""
    rect = pygame.Rect(s.PLAY_LEFT, s.PLAY_TOP,
                       s.PLAY_RIGHT - s.PLAY_LEFT,
                       s.PLAY_BOTTOM - s.PLAY_TOP)
    pygame.draw.rect(surface, s.FRAME, rect, 2, border_radius=10)
    # A brighter line on the floor shows where the ship lives.
    pygame.draw.line(surface, s.FRAME,
                     (s.PLAY_LEFT + 8, s.PLAY_BOTTOM),
                     (s.PLAY_RIGHT - 8, s.PLAY_BOTTOM), 2)


# ---------------------------------------------------------------------------
# The ship
# ---------------------------------------------------------------------------
def draw_ship(surface, ship, time_s):
    """Draw the triangular ship, its cockpit, and its flickering flame.

    When the ship is invulnerable after a hit it blinks, so the player can see
    that it cannot be hurt for a moment.
    """
    if ship["invuln"] > 0 and int(ship["invuln"] * 12) % 2 == 0:
        return  # blink: skip this frame on purpose

    x, y = ship["x"], ship["y"]
    half_w = s.SHIP_WIDTH / 2

    # Three corners of the triangle: bottom-left, bottom-right and the nose.
    points = [
        (x - half_w, y + s.SHIP_HEIGHT / 2),
        (x + half_w, y + s.SHIP_HEIGHT / 2),
        (x, y - s.SHIP_HEIGHT / 2),
    ]
    pygame.draw.polygon(surface, s.SHIP_BODY, points)
    pygame.draw.polygon(surface, s.SHIP_DARK, points, 3)

    # A smaller triangle inside gives the ship a second colour layer.
    inner = [
        (x - half_w * 0.45, y + s.SHIP_HEIGHT / 2 - 4),
        (x + half_w * 0.45, y + s.SHIP_HEIGHT / 2 - 4),
        (x, y - s.SHIP_HEIGHT / 2 + 6),
    ]
    pygame.draw.polygon(surface, s.SHIP_DARK, inner)

    # Cockpit: a small glowing circle near the nose.
    pygame.draw.circle(surface, s.SHIP_COCKPIT, (int(x), int(y) - 3), 4)

    # Engine flame: its length changes with time, which animates the ship.
    flame_len = 9 + 5 * math.sin(time_s * 26)
    flame = [
        (x - 7, y + s.SHIP_HEIGHT / 2),
        (x + 7, y + s.SHIP_HEIGHT / 2),
        (x, y + s.SHIP_HEIGHT / 2 + flame_len),
    ]
    pygame.draw.polygon(surface, s.FLAME_OUTER, flame)
    flame_inner = [
        (x - 3, y + s.SHIP_HEIGHT / 2),
        (x + 3, y + s.SHIP_HEIGHT / 2),
        (x, y + s.SHIP_HEIGHT / 2 + flame_len * 0.55),
    ]
    pygame.draw.polygon(surface, s.FLAME_INNER, flame_inner)


def draw_life_icon(surface, x, y):
    """Draw one small ship triangle, used to show the remaining lives."""
    points = [(x - 8, y + 7), (x + 8, y + 7), (x, y - 8)]
    pygame.draw.polygon(surface, s.SHIP_BODY, points)
    pygame.draw.polygon(surface, s.SHIP_DARK, points, 2)


# ---------------------------------------------------------------------------
# Obstacles and collectibles
# ---------------------------------------------------------------------------
def draw_block(surface, block):
    """Draw one falling block: a square with a dark border and a highlight."""
    rect = pygame.Rect(int(block["x"]), int(block["y"]), block["size"], block["size"])
    pygame.draw.rect(surface, s.BLOCK_BODY, rect, border_radius=4)
    pygame.draw.rect(surface, s.BLOCK_DARK, rect, 3, border_radius=4)
    # A short line in the top-left corner works as a light reflection.
    pygame.draw.line(surface, s.BLOCK_EDGE,
                     (rect.left + 4, rect.top + 4),
                     (rect.left + block["size"] - 6, rect.top + 4), 2)


def draw_cell(surface, cell, time_s):
    """Draw an energy cell: a glowing diamond with a pulsing halo."""
    x, y = cell["x"], cell["y"]
    half = s.CELL_SIZE / 2
    pulse = 1.0 + 0.25 * math.sin(time_s * 6 + cell["phase"])

    # Halo drawn on a transparent surface so it blends with the sky.
    radius = int(s.CELL_SIZE * pulse)
    halo = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(halo, (*s.CELL_RING, 60), (radius, radius), radius)
    surface.blit(halo, (x - radius, y - radius))

    # Diamond: four points rotated 45 degrees from a square.
    points = [(x, y - half * pulse), (x + half * pulse, y),
              (x, y + half * pulse), (x - half * pulse, y)]
    pygame.draw.polygon(surface, s.CELL_CORE, points)
    pygame.draw.polygon(surface, s.CELL_RING, points, 2)


def draw_spark(surface, spark):
    """Draw one spark particle. Its size shrinks as it ages."""
    size = max(1, int(spark["size"] * spark["life"] / spark["max_life"]))
    pygame.draw.circle(surface, spark["colour"], (int(spark["x"]), int(spark["y"])), size)


# ---------------------------------------------------------------------------
# Small helpers shared by the other modules
# ---------------------------------------------------------------------------
def draw_panel(surface, rect, alpha=215):
    """Draw a translucent dark panel, used behind menus and messages."""
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    panel.fill((*s.PANEL, alpha))
    surface.blit(panel, (rect.left, rect.top))
    pygame.draw.rect(surface, s.FRAME, rect, 2, border_radius=12)


def draw_vignette(surface, strength=0):
    """Draw a translucent red overlay, used as the flash when the ship is hit.

    'strength' is 0-255: 0 draws nothing at all, higher values make the flash
    stronger. main.py fades it back to 0 over about half a second.
    """
    if strength <= 0:
        return
    overlay = pygame.Surface((s.WIDTH, s.HEIGHT), pygame.SRCALPHA)
    overlay.fill((255, 40, 60, min(120, strength)))
    surface.blit(overlay, (0, 0))
