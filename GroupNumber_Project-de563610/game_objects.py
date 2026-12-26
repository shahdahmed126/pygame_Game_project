"""
game_objects.py
---------------
Creating and moving the things in the game (requirement 2: object movement
and animation).

Every object is a plain dictionary instead of a class, because a dictionary is
easy to read and easy to explain: a block is {"x": ..., "y": ..., "size": ...}.
The functions below only change numbers; the drawing functions in drawing.py
turn those numbers into shapes.
"""

import math
import random

import pygame

import settings as s


# ---------------------------------------------------------------------------
# Creating objects
# ---------------------------------------------------------------------------
def create_ship():
    """The player's ship, parked in the middle of the bottom row."""
    return {
        "x": s.WIDTH / 2,      # horizontal centre
        "y": s.SHIP_Y,         # fixed height (the ship never moves up or down)
        "vx": 0.0,             # horizontal speed in pixels per second
        "invuln": 0.0,         # seconds of blinking safety left after a hit
    }


def create_block(level):
    """Create one falling block. Higher levels fall faster."""
    size = random.randint(s.BLOCK_MIN_SIZE, s.BLOCK_MAX_SIZE)
    # Base speed grows with the level, and a little randomness stops all the
    # blocks from moving as one wall.
    speed = s.BLOCK_BASE_SPEED + (level - 1) * s.BLOCK_SPEED_PER_LEVEL
    speed *= random.uniform(0.85, 1.25)
    x = random.randint(s.PLAY_LEFT, s.PLAY_RIGHT - size)
    return {
        "x": float(x),
        "y": float(s.PLAY_TOP - size),   # starts just above the play area
        "size": size,
        "speed": speed,
    }


def create_cell():
    """Create one energy cell that falls from the top of the play area."""
    x = random.randint(s.PLAY_LEFT + s.CELL_SIZE, s.PLAY_RIGHT - s.CELL_SIZE)
    return {
        "x": float(x),
        "y": float(s.PLAY_TOP - s.CELL_SIZE),
        "speed": s.CELL_BASE_SPEED * random.uniform(0.85, 1.15),
        "phase": random.uniform(0, math.tau),   # offset so cells pulse differently
    }


def spawn_sparks(sparks, x, y, colour, count=10):
    """Add a burst of small particles at (x, y), used when a cell is collected.

    Particles are simple dictionaries with a position, a speed, a life timer
    and a colour. They are drawn in drawing.draw_spark.
    """
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(40, 170)
        sparks.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": 0.5,
            "max_life": 0.5,
            "size": random.uniform(2, 4),
            "colour": colour,
        })


# ---------------------------------------------------------------------------
# Moving objects
# ---------------------------------------------------------------------------
def update_ship(ship, keys, dt):
    """Move the ship left or right according to the keyboard (requirement 3).

    Holding a key adds speed (acceleration); letting go slows the ship down
    again (friction). Both happen per second (dt = seconds since last frame),
    so the ship moves at the same real speed on a fast or a slow computer.
    """
    direction = 0
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        direction -= 1
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        direction += 1

    if direction != 0:
        ship["vx"] += direction * s.SHIP_ACCEL * dt
    else:
        # Friction: move the speed towards zero without jumping past it.
        slowdown = s.SHIP_FRICTION * dt * s.SHIP_MAX_SPEED
        if abs(ship["vx"]) <= slowdown:
            ship["vx"] = 0.0
        else:
            ship["vx"] -= math.copysign(slowdown, ship["vx"])

    # Never go faster than the maximum speed.
    ship["vx"] = max(-s.SHIP_MAX_SPEED, min(s.SHIP_MAX_SPEED, ship["vx"]))
    ship["x"] += ship["vx"] * dt

    # Stop the ship from leaving the play area. The half width is used
    # because "x" is the centre of the triangle, not its left edge.
    half_w = s.SHIP_WIDTH / 2
    if ship["x"] < s.PLAY_LEFT + half_w:
        ship["x"] = s.PLAY_LEFT + half_w
        ship["vx"] = 0.0
    if ship["x"] > s.PLAY_RIGHT - half_w:
        ship["x"] = s.PLAY_RIGHT - half_w
        ship["vx"] = 0.0

    # Count down the invulnerability timer (it is never negative).
    if ship["invuln"] > 0:
        ship["invuln"] = max(0.0, ship["invuln"] - dt)


def update_blocks(blocks, dt):
    """Move every block downwards and throw away the ones below the screen."""
    alive = []
    for block in blocks:
        block["y"] += block["speed"] * dt
        if block["y"] < s.PLAY_BOTTOM:
            alive.append(block)
    return alive


def update_cells(cells, dt):
    """Move every energy cell downwards and throw away the ones that are gone."""
    alive = []
    for cell in cells:
        cell["y"] += cell["speed"] * dt
        if cell["y"] < s.PLAY_BOTTOM:
            alive.append(cell)
    return alive


def update_sparks(sparks, dt):
    """Move the spark particles and remove the ones whose life has run out."""
    alive = []
    for spark in sparks:
        spark["life"] -= dt
        if spark["life"] > 0:
            spark["x"] += spark["vx"] * dt
            spark["y"] += spark["vy"] * dt
            # A little gravity pulls the sparks down, which looks natural.
            spark["vy"] += 220 * dt
            alive.append(spark)
    return alive


# ---------------------------------------------------------------------------
# Difficulty helpers
# ---------------------------------------------------------------------------
def level_from_score(score):
    """The level is simply the score divided into blocks of 100 points."""
    return 1 + score // s.POINTS_PER_LEVEL


def block_spawn_delay(level):
    """Blocks appear more often as the level goes up (but never faster than 0.25s)."""
    delay = s.BLOCK_SPAWN_INTERVAL - (level - 1) * 0.05
    return max(0.25, delay)


def cell_spawn_delay(level):
    """Cells keep appearing a little more often as the level goes up."""
    delay = s.CELL_SPAWN_INTERVAL - (level - 1) * 0.04
    return max(0.55, delay)


def max_blocks_for_level(level):
    """Higher levels are allowed to have more blocks on screen at once."""
    return min(s.MAX_BLOCKS, 6 + level * 2)
