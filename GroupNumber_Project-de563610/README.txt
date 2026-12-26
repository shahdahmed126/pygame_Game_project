ENERGY DODGE
============
A small arcade game made with Python 3 and pygame.

HOW TO RUN
  1. Install Python 3 (3.9 or newer is fine).
  2. Open a terminal in this folder and install pygame:
         pip install pygame
     (On some systems:  pip3 install pygame   or   python -m pip install pygame)
  3. Start the game:
         python main.py
     (On some systems:  python3 main.py)

  If you use VS Code or PyCharm, open the folder and run main.py.

CONTROLS
  LEFT / RIGHT arrows  or  A / D   move the ship
  P                                pause and resume
  ENTER or SPACE                   start the game (from the menu)
  R or ENTER                       play again (after game over)
  ESC                              back to the menu / quit from the menu
  M                                mute or unmute all the sound

RULES
  Catch the green energy cells: +10 points each.
  Every 100 points the level goes up and everything falls faster.
  Touching a red block costs one life. You start with three lives.
  No lives left = game over. The best score of the session is shown on screen.

FILES
  main.py           game loop, keyboard, game states, score
  drawing.py        all shapes and colours
  game_objects.py   creating and moving the ship, blocks, cells, sparks
  collision.py      collision detection
  hud.py            text, menu, pause and game over screens
  sounds.py         music loop and sound effects, all generated in code
  settings.py       all numbers and colours in one place
  report.pdf        the written report
  study_sheet.pdf   revision sheet for the discussion
  REQUIREMENTS_MAP.txt   which requirement is implemented where

NOTES
  The game uses no image files, no font files and no sound files.
  Every shape is drawn with pygame.draw and every sound is generated in code.
  Only one external library is needed: pygame.
