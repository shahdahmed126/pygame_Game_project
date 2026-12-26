"""
hud.py
------
All the text in the game (requirement 5: display text) and the screens that
show the score and the game states (requirements 6 and 7).

Text is drawn with pygame.font. The font is the one built into pygame, so the
project needs no font file and looks the same on every computer.
"""

import math

import pygame

import drawing
import settings as s

# Fonts are created once and reused: creating a font every frame is slow.
_FONT_CACHE = {}


def get_font(size, bold=False):
    """Return a cached pygame font of the given size."""
    key = (size, bold)
    if key not in _FONT_CACHE:
        font = pygame.font.Font(None, size)
        font.set_bold(bold)
        _FONT_CACHE[key] = font
    return _FONT_CACHE[key]


def draw_text(surface, text, size, colour, center=None, topleft=None, bold=False):
    """Draw one line of text and return the rectangle it covers."""
    font = get_font(size, bold)
    image = font.render(text, True, colour)
    rect = image.get_rect()
    if center is not None:
        rect.center = center
    if topleft is not None:
        rect.topleft = topleft
    surface.blit(image, rect)
    return rect


# ---------------------------------------------------------------------------
# The score bar, drawn while playing
# ---------------------------------------------------------------------------
def draw_hud(surface, score, level, lives, best, muted=False):
    """Draw the top bar: score, level, remaining lives and the best score.

    The last line also shows whether the sound is on, because the player can
    switch it off at any time with the M key.
    """
    bar = pygame.Rect(0, 0, s.WIDTH, s.HUD_HEIGHT)
    pygame.draw.rect(surface, s.PANEL, bar)
    pygame.draw.line(surface, s.FRAME, (0, s.HUD_HEIGHT), (s.WIDTH, s.HUD_HEIGHT), 2)

    draw_text(surface, "SCORE", 20, s.TEXT_DIM, topleft=(22, 10))
    draw_text(surface, str(score), 40, s.TEXT, topleft=(22, 26), bold=True)

    draw_text(surface, "LEVEL", 20, s.TEXT_DIM, topleft=(190, 10))
    draw_text(surface, str(level), 40, s.ACCENT, topleft=(190, 26), bold=True)

    draw_text(surface, "BEST", 20, s.TEXT_DIM, topleft=(300, 10))
    draw_text(surface, str(best), 40, s.TEXT_DIM, topleft=(300, 26), bold=True)

    # Lives: one small ship triangle per life still left.
    draw_text(surface, "LIVES", 20, s.TEXT_DIM, topleft=(s.WIDTH - 168, 10))
    for i in range(lives):
        drawing.draw_life_icon(surface, s.WIDTH - 140 + i * 26, 44)
    if lives == 0:
        draw_text(surface, "none", 26, s.DANGER, topleft=(s.WIDTH - 140, 32))

    # Sound state: M switches it off and on, so the player can always see which
    # state they are in.
    if muted:
        draw_text(surface, "SOUND OFF  (M)", 22, s.DANGER, topleft=(420, 34))
    else:
        draw_text(surface, "SOUND ON  (M)", 22, s.TEXT_DIM, topleft=(420, 34))


# ---------------------------------------------------------------------------
# MENU state
# ---------------------------------------------------------------------------
def draw_menu(surface, best, time_s):
    """Draw the start screen: title, short rules, and the start prompt."""
    panel = pygame.Rect(120, 132, s.WIDTH - 240, 352)
    drawing.draw_panel(surface, panel, 200)

    # The title gently pulses, which shows the animation running even in the menu.
    glow = int(18 + 12 * math.sin(time_s * 3))
    title_colour = (min(255, 235 + glow), min(255, 200 + glow), 120)
    draw_text(surface, "ENERGY DODGE", 76, title_colour, center=(s.WIDTH // 2, 190), bold=True)
    draw_text(surface, "collect the light, dodge the blocks", 26, s.TEXT_DIM, center=(s.WIDTH // 2, 238))

    lines = [
        ("ARROW KEYS or A / D", "move the ship"),
        ("P", "pause / resume"),
        ("ENTER or SPACE", "start the game"),
        ("ENERGY CELL", "+10 points"),
        ("RED BLOCK", "lose one life"),
    ]
    y = 280
    for key, meaning in lines:
        draw_text(surface, key, 24, s.ACCENT, topleft=(200, y))
        draw_text(surface, meaning, 24, s.TEXT, topleft=(430, y))
        y += 32

    draw_text(surface, "BEST SCORE  " + str(best), 24, s.TEXT_DIM, center=(s.WIDTH // 2, 442))
    draw_text(surface, "M   sound on / off", 20, s.TEXT_DIM, center=(s.WIDTH // 2, 468))
    # The prompt blinks so it is obvious that the game is waiting for input.
    if int(time_s * 2) % 2 == 0:
        draw_text(surface, "PRESS ENTER TO START", 32, s.GOOD, center=(s.WIDTH // 2, 506), bold=True)


# ---------------------------------------------------------------------------
# PAUSED state
# ---------------------------------------------------------------------------
def draw_pause(surface, score):
    """Draw the pause overlay on top of the frozen game."""
    shade = pygame.Surface((s.WIDTH, s.HEIGHT), pygame.SRCALPHA)
    shade.fill((5, 6, 18, 170))
    surface.blit(shade, (0, 0))

    panel = pygame.Rect(220, 200, s.WIDTH - 440, 200)
    drawing.draw_panel(surface, panel, 230)
    draw_text(surface, "PAUSED", 64, s.ACCENT, center=(s.WIDTH // 2, 250), bold=True)
    draw_text(surface, "SCORE  " + str(score), 30, s.TEXT, center=(s.WIDTH // 2, 305))
    draw_text(surface, "press P to continue", 26, s.TEXT_DIM, center=(s.WIDTH // 2, 348))
    draw_text(surface, "press ESC to go back to the menu", 22, s.TEXT_DIM, center=(s.WIDTH // 2, 378))


# ---------------------------------------------------------------------------
# GAME OVER state
# ---------------------------------------------------------------------------
def draw_game_over(surface, score, best, new_best, time_s):
    """Draw the game-over screen with the final score and the restart prompt."""
    shade = pygame.Surface((s.WIDTH, s.HEIGHT), pygame.SRCALPHA)
    shade.fill((20, 4, 12, 185))
    surface.blit(shade, (0, 0))

    panel = pygame.Rect(160, 150, s.WIDTH - 320, 320)
    drawing.draw_panel(surface, panel, 235)

    draw_text(surface, "GAME OVER", 72, s.DANGER, center=(s.WIDTH // 2, 205), bold=True)
    draw_text(surface, "FINAL SCORE", 24, s.TEXT_DIM, center=(s.WIDTH // 2, 265))
    draw_text(surface, str(score), 60, s.TEXT, center=(s.WIDTH // 2, 305), bold=True)

    if new_best:
        # Blinking "new best" line, only when this run beat the record.
        if int(time_s * 3) % 2 == 0:
            draw_text(surface, "NEW BEST SCORE!", 28, s.GOOD, center=(s.WIDTH // 2, 348), bold=True)
    else:
        draw_text(surface, "BEST  " + str(best), 26, s.TEXT_DIM, center=(s.WIDTH // 2, 348))

    draw_text(surface, "press R or ENTER to play again", 28, s.ACCENT, center=(s.WIDTH // 2, 400))
    draw_text(surface, "press ESC for the menu", 22, s.TEXT_DIM, center=(s.WIDTH // 2, 435))
