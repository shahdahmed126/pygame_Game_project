"""
main.py
-------
The game itself: the loop, the keyboard control, the score and the four game
states (requirements 3, 6, 7 and 8).

How to run:
    pip install pygame
    python main.py

The loop is the standard pygame shape asked for in the brief:
    events -> update -> draw -> clock.tick(60)
Each of those three steps is a separate function so the loop stays short.
"""

import sys

import pygame

import collision
import drawing
import game_objects as go
import hud
import settings as s
import sounds


# ---------------------------------------------------------------------------
# Starting a game
# ---------------------------------------------------------------------------
def new_game_state():
    """Create the dictionary that holds everything the game needs to know.

    One dictionary instead of many global variables: every function below
    receives it as an argument, so it is always clear what it is working on.
    """
    return {
        "state": s.MENU,                    # current state: MENU / PLAYING / PAUSED / GAME_OVER
        "score": 0,
        "best": 0,                          # best score of this session
        "level": 1,
        "lives": s.SHIP_START_LIVES,
        "ship": go.create_ship(),
        "blocks": [],                       # falling blocks (the obstacles)
        "cells": [],                        # falling energy cells (the collectibles)
        "sparks": [],                       # short-lived particles for effects
        "stars": drawing.make_stars(),      # background star field, created once
        "block_timer": 0.0,                 # seconds since the last block was created
        "cell_timer": 0.0,
        "time": 0.0,                        # total running time, used for animations
        "flash": 0.0,                       # red screen flash after a hit
        "new_best": False,
        "sound": {},                        # the sound bank, filled in by main()
        "muted": False,                     # True after the player presses M
    }


def start_playing(game):
    """Reset the score, the lives and the objects, then enter the PLAYING state.

    This is used both for the first game and for a restart, which is why the
    restart resets the score exactly as section 9 of the brief asks.
    """
    game["state"] = s.PLAYING
    game["score"] = 0
    game["level"] = 1
    game["lives"] = s.SHIP_START_LIVES
    game["ship"] = go.create_ship()
    game["blocks"] = []
    game["cells"] = []
    game["sparks"] = []
    game["block_timer"] = 0.0
    game["cell_timer"] = 0.0
    game["flash"] = 0.0
    game["new_best"] = False
    # The music comes back and a short rising chord marks the start of the run.
    sounds.start_music(game["sound"])
    sounds.play(game["sound"], "start")


# ---------------------------------------------------------------------------
# Keyboard control and the state changes (requirements 3 and 7)
# ---------------------------------------------------------------------------
def handle_key_down(game, key):
    """React to one key press. Returns False when the player wants to quit."""
    # --- M works in every state: it turns all the sound off and back on ----
    if key == pygame.K_m:
        game["muted"] = sounds.toggle_mute(game["sound"])
        return True

    # --- MENU: ENTER or SPACE starts the game -----------------------------
    if game["state"] == s.MENU:
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            start_playing(game)
        elif key == pygame.K_ESCAPE:
            return False

    # --- PLAYING: P pauses, ESC returns to the menu -----------------------
    elif game["state"] == s.PLAYING:
        if key == pygame.K_p:
            game["state"] = s.PAUSED
            sounds.play(game["sound"], "pause")
        elif key == pygame.K_ESCAPE:
            game["state"] = s.MENU

    # --- PAUSED: P continues, ESC returns to the menu ---------------------
    elif game["state"] == s.PAUSED:
        if key == pygame.K_p:
            game["state"] = s.PLAYING
            sounds.play(game["sound"], "pause")
        elif key == pygame.K_ESCAPE:
            game["state"] = s.MENU

    # --- GAME OVER: R or ENTER restarts with a fresh score ----------------
    elif game["state"] == s.GAME_OVER:
        if key in (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER):
            start_playing(game)
        elif key == pygame.K_ESCAPE:
            game["state"] = s.MENU

    return True


def handle_events(game):
    """Read the event queue (keyboard and window events). Returns False to quit."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if not handle_key_down(game, event.key):
                return False
    return True


# ---------------------------------------------------------------------------
# Updating the world (requirement 2: movement, requirement 4: collisions)
# ---------------------------------------------------------------------------
def spawn_objects(game, dt):
    """Create new blocks and cells when their timers run out."""
    game["block_timer"] += dt
    game["cell_timer"] += dt

    if (game["block_timer"] >= go.block_spawn_delay(game["level"])
            and len(game["blocks"]) < go.max_blocks_for_level(game["level"])):
        game["blocks"].append(go.create_block(game["level"]))
        game["block_timer"] = 0.0

    if (game["cell_timer"] >= go.cell_spawn_delay(game["level"])
            and len(game["cells"]) < s.MAX_CELLS):
        game["cells"].append(go.create_cell())
        game["cell_timer"] = 0.0


def lose_life(game, block, sound_bank):
    """The ship was hit: remove a life, flash the screen and make it safe briefly."""
    game["lives"] -= 1
    game["ship"]["invuln"] = s.SHIP_INVULN_TIME
    game["flash"] = 1.0
    # The block that hit the ship is removed, so it cannot hit twice.
    if block in game["blocks"]:
        game["blocks"].remove(block)
    go.spawn_sparks(game["sparks"], game["ship"]["x"], game["ship"]["y"], s.DANGER, 16)
    sounds.play(sound_bank, "hit")
    if game["lives"] == 1:
        # Only one life left: a double warning beep, so the player notices.
        sounds.play(sound_bank, "warning")


def check_collisions(game, sound_bank):
    """Test the ship against blocks (danger) and cells (points)."""
    # 1) Blocks: touching one costs a life, unless the ship is still safe.
    hit_block = collision.ship_hits_block(game["ship"], game["blocks"])
    if hit_block is not None and game["ship"]["invuln"] <= 0:
        lose_life(game, hit_block, sound_bank)

    # 2) Energy cells: every cell that touches the ship is collected.
    collected = collision.collect_cells(game["ship"], game["cells"])
    for cell in collected:
        game["score"] += s.CELL_VALUE
        go.spawn_sparks(game["sparks"], cell["x"], cell["y"], s.CELL_CORE, 8)
    if collected:
        sounds.play(sound_bank, "collect")

    # 3) A new level every 100 points makes the game faster.
    new_level = go.level_from_score(game["score"])
    if new_level > game["level"]:
        game["level"] = new_level
        sounds.play(sound_bank, "level")


def update(game, dt, keys, sound_bank):
    """Advance the game by dt seconds. This is the 'update' step of the loop."""
    game["time"] += dt

    # The red flash fades away even when the game is paused.
    if game["flash"] > 0:
        game["flash"] = max(0.0, game["flash"] - dt * 2.0)

    # Nothing moves unless we are actually playing.
    if game["state"] != s.PLAYING:
        return

    go.update_ship(game["ship"], keys, dt)
    game["blocks"] = go.update_blocks(game["blocks"], dt)
    game["cells"] = go.update_cells(game["cells"], dt)
    game["sparks"] = go.update_sparks(game["sparks"], dt)

    spawn_objects(game, dt)
    check_collisions(game, sound_bank)

    # No lives left: the game is over (section 9 of the brief).
    if game["lives"] <= 0:
        game["state"] = s.GAME_OVER
        game["new_best"] = game["score"] > game["best"]
        if game["new_best"]:
            game["best"] = game["score"]
        sounds.stop_music(game["sound"])
        sounds.play(sound_bank, "over")


# ---------------------------------------------------------------------------
# Drawing one frame (requirement 1 is inside drawing.py)
# ---------------------------------------------------------------------------
def draw(screen, game):
    """Draw the whole frame: background, objects, score bar, then any overlay."""
    drawing.draw_background(screen, game["stars"], game["time"])
    drawing.draw_play_frame(screen)

    for block in game["blocks"]:
        drawing.draw_block(screen, block)
    for cell in game["cells"]:
        drawing.draw_cell(screen, cell, game["time"])
    for spark in game["sparks"]:
        drawing.draw_spark(screen, spark)

    drawing.draw_ship(screen, game["ship"], game["time"])

    hud.draw_hud(screen, game["score"], game["level"], game["lives"], game["best"],
                 game["muted"])

    # The overlay depends on the state, so each screen is its own function.
    if game["state"] == s.MENU:
        hud.draw_menu(screen, game["best"], game["time"])
    elif game["state"] == s.PAUSED:
        hud.draw_pause(screen, game["score"])
    elif game["state"] == s.GAME_OVER:
        hud.draw_game_over(screen, game["score"], game["best"],
                           game["new_best"], game["time"])

    drawing.draw_vignette(screen, int(game["flash"] * 120))


# ---------------------------------------------------------------------------
# The game loop (requirements 7 and 8)
# ---------------------------------------------------------------------------
def main():
    """Open the window and run the game loop until the player quits."""
    pygame.init()
    screen = pygame.display.set_mode((s.WIDTH, s.HEIGHT))
    pygame.display.set_caption(s.TITLE)          # window title, as the brief asks
    clock = pygame.time.Clock()

    sound_bank = sounds.init_sounds()
    game = new_game_state()
    game["sound"] = sound_bank       # from here on, any function can play sound
    sounds.start_music(sound_bank)   # the music starts on the menu screen

    running = True
    while running:
        # clock.tick(60) caps the frame rate at 60 frames per second and
        # returns the time since the last frame, in milliseconds.
        dt = clock.tick(60) / 1000.0
        # If the window was dragged or the computer stalled, dt can be huge.
        # Capping it stops objects from jumping across the screen.
        dt = min(dt, 0.05)

        running = handle_events(game)               # 1) events
        update(game, dt, pygame.key.get_pressed(), sound_bank)  # 2) update
        draw(screen, game)                          # 3) draw
        pygame.display.flip()                       # show the new frame

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
