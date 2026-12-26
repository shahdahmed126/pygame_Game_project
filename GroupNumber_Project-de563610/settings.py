"""
settings.py
-----------
Every fixed number and colour of the game lives in this one file.

Why a separate file: the rest of the code never contains unexplained numbers,
and the game can be tuned (faster, slower, brighter) by editing only this file.
"""

# ----- Window and timing -------------------------------------------------
WIDTH = 800                 # fixed window width in pixels
HEIGHT = 600                # fixed window height in pixels
TITLE = "Energy Dodge - dodge the blocks, collect the light"

# ----- Play area --------------------------------------------------------
# The ship and the falling objects stay inside this box, which leaves room
# for the score bar at the top and a strip of ground at the bottom.
HUD_HEIGHT = 64
PLAY_LEFT = 14
PLAY_RIGHT = WIDTH - 14
PLAY_TOP = HUD_HEIGHT + 6
PLAY_BOTTOM = HEIGHT - 14

# ----- Colours (Red, Green, Blue) ---------------------------------------
SKY_TOP = (8, 10, 28)           # night sky, top of the window
SKY_BOTTOM = (36, 26, 62)       # night sky, bottom of the window
STAR = (230, 236, 255)
MOON = (246, 240, 205)
MOON_GLOW = (246, 236, 170)

SHIP_BODY = (130, 220, 255)
SHIP_DARK = (56, 132, 186)
SHIP_COCKPIT = (255, 246, 180)
FLAME_OUTER = (255, 150, 70)
FLAME_INNER = (255, 240, 190)

BLOCK_BODY = (232, 92, 112)
BLOCK_DARK = (148, 44, 70)
BLOCK_EDGE = (255, 156, 176)

CELL_CORE = (130, 255, 205)
CELL_RING = (70, 220, 175)

TEXT = (238, 242, 255)
TEXT_DIM = (152, 162, 198)
ACCENT = (255, 202, 110)
DANGER = (255, 112, 122)
GOOD = (130, 255, 200)
PANEL = (18, 20, 44)
FRAME = (88, 108, 170)

# ----- Ship -------------------------------------------------------------
SHIP_WIDTH = 36             # width of the triangle at its base
SHIP_HEIGHT = 28            # height of the triangle
SHIP_Y = HEIGHT - 58        # the ship stays on this row (it does not fly up)
SHIP_MAX_SPEED = 420.0      # pixels per second
SHIP_ACCEL = 2300.0         # pixels per second squared while a key is held
SHIP_FRICTION = 9.0         # how fast the ship slows down when no key is held
SHIP_START_LIVES = 3
SHIP_INVULN_TIME = 1.5      # seconds of blinking safety after a hit

# ----- Falling blocks (the obstacles) -----------------------------------
BLOCK_MIN_SIZE = 22
BLOCK_MAX_SIZE = 44
BLOCK_BASE_SPEED = 145.0    # pixels per second at level 1
BLOCK_SPEED_PER_LEVEL = 42.0
BLOCK_SPAWN_INTERVAL = 0.72  # seconds between two blocks at level 1
MAX_BLOCKS = 14

# ----- Energy cells (the collectibles) ----------------------------------
CELL_SIZE = 18
CELL_VALUE = 10             # points for one cell
CELL_BASE_SPEED = 160.0
CELL_SPAWN_INTERVAL = 1.05
MAX_CELLS = 6

# ----- Score and levels -------------------------------------------------
POINTS_PER_LEVEL = 100      # every 100 points the level goes up by one
LEVEL_SPEED_BONUS = 0.18    # each level adds this share of the base speed

# ----- Sound (every sound is generated in code, see sounds.py) ----------
MUSIC_VOLUME = 0.45         # background music, quieter than the effects

# ----- Game states (used by main.py) ------------------------------------
MENU = "MENU"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
GAME_OVER = "GAME_OVER"
