# Snake Arcade

A modular Pygame Snake game designed for the GamingPiLauncher arcade cabinet.

## Requirements

- Python 3.10+
- Pygame Community Edition (`pygame-ce`)

Install Pygame Community Edition with pip:

```bash
python3 -m pip install pygame-ce
```

## Run

```bash
python3 main.py
```

On the arcade cabinet, GamingPiLauncher launches `main.py` using `python3`.
The game's launcher configuration is stored in
`GamingPiLauncher/gameSettings.json`. Register the game's root directory in
the launcher's `configs/gameList.json` when installing the game on the cabinet.

## Gameplay

- The snake waits for the first valid direction input before moving.
- The playable board is 17 x 15 tiles, with 40 x 40 pixel tiles, a gray
  checkerboard, one-tile-thick walls and a black background.
- The snake moves smoothly at 8 tiles per second and turns at tile
  intersections. A 60 ms late-turn grace window allows slightly late inputs.
- Wall contact has a separate 60 ms grace window to allow a turn away from
  the wall. Self-collision behavior is unchanged.
- Each fruit adds 10 points and grows the snake. Hitting a wall (after the
  grace period) or the snake's own body ends the round.
- The snake uses animated rainbow pixel-art head and body sprites. Turning,
  eating fruit and losing a round have sound effects.

Board dimensions, movement speed, grace windows and colors are configurable
in `settings.py`.

## Display

The game runs fullscreen at the monitor's native resolution. All gameplay and
UI are rendered to a fixed 1280 x 720 logical canvas, then scaled and centered
with nearest-neighbor scaling. The 16:9 aspect ratio is preserved; displays
with a different aspect ratio use black bars instead of stretching the game.
The score is displayed in the top-left corner of the logical canvas, and the
mouse cursor is hidden while the game is running.

## Arcade controls

| Arcade control | Keyboard equivalent | Action |
| --- | --- | --- |
| Joystick up | W / Up arrow | Move up / next letter |
| Joystick down | S / Down arrow | Move down / previous letter |
| Joystick left | A / Left arrow | Move left / select menu option or letter slot |
| Joystick right | D / Right arrow | Move right / select menu option or letter slot |
| Blue button | SPACE | Confirm a menu choice or save initials |
| Red button | RETURN | Open the quit confirmation dialog |

Arrow keys and WASD work during desktop testing. ESC also opens the quit
confirmation dialog. The remaining arcade buttons have no assigned action.

## Quit confirmation

Press the Red button / RETURN (or ESC on a keyboard) to open the quit dialog.
The dialog is available during gameplay, on the game-over screen, during
score-saving and initials entry, and on the final leaderboard.

- The current screen stays visible behind the dialog; gameplay and the
  game-over countdown pause while it is open.
- NO is selected by default. LEFT selects YES and RIGHT selects NO.
- Press the Blue button / SPACE to confirm the selected option.
- YES exits the game. NO closes the dialog and restores the previous state.
- Press RETURN or ESC again to cancel the dialog without quitting.

Closing the application through the operating system still exits directly.

## Leaderboard

The game stores the local top ten in `leaderboard.json` in the project directory.
After a round ends, it displays the result for about two seconds, then shows the
leaderboard and asks whether to save the score. LEFT/RIGHT toggles YES/NO and
SPACE confirms. If the score qualifies for the top ten, enter three initials:
UP/DOWN changes the selected letter (A-Z), LEFT/RIGHT selects a letter slot,
and SPACE saves. Once the leaderboard is full, a score must exceed the lowest
stored score to qualify.

The final leaderboard remains visible after saving or declining. The only
available action is to quit through the confirmation dialog; there is no
play-again option. Start a new session from the arcade launcher.

The leaderboard file is created automatically the first time a score is saved.
It is local to each installation and should be excluded from Git along with
its temporary files.

## Assets

- Gameplay images: `assets/images/`
- Snake sprite sheet: `assets/images/snake_sprites.png` (six 40 x 40 frames
  per row, head on the first row and body on the second)
- Source snake graphics: `snakehead.gif`, `snake.gif`, `snakehead_mini.gif`
  and `snake_mini.gif` in `assets/images/`
- Font: `assets/fonts/PressStart2P-Regular.ttf` (used for all game text)
- Sound effects: `assets/sounds/*.wav`
- Launcher thumbnail: `GamingPiLauncher/imgs/logo.png`
- Launcher dashboard image: `GamingPiLauncher/imgs/gameDashboardImg.png`

The game loads the PNG sprite sheet rather than the GIFs directly; the GIFs
are source artwork. All six animation frames are played at 250 ms intervals.
No extra image-processing dependency is required to run the game.

Keep gameplay graphics in `assets/images/`. The images inside
`GamingPiLauncher/imgs/` are used by the launcher interface and are separate
from the graphics rendered during gameplay. Keep asset paths and filenames
intact when installing the game on the cabinet.

## Project layout

```text
Snake/
├── main.py                           # Game loop, menus and fullscreen scaling
├── settings.py                       # Shared configuration and controls
├── snake.py                          # Movement, turns and collisions
├── sprites.py                        # Animated snake sprite rendering
├── board.py                          # Checkerboard and walls
├── food.py                           # Fruit spawning and drawing
├── ui.py                             # Score, leaderboard and quit dialog
├── fonts.py                          # Shared arcade font loader
├── sounds.py                         # Sound effect loading and playback
├── leaderboard.py                    # Persistent top-ten scores
├── leaderboard.json                 # Created locally when scores are saved
├── .gitignore
├── README.md
├── GamingPiLauncher/
│   ├── gameSettings.json
│   └── imgs/
│       ├── logo.png
│       └── gameDashboardImg.png
└── assets/
    ├── images/                      # In-game graphics
    │   ├── snakehead.gif             # Source artwork
    │   ├── snakehead_mini.gif        # 40 x 40 source animation
    │   ├── snake.gif                 # Source artwork
    │   ├── snake_mini.gif            # 40 x 40 source animation
    │   └── snake_sprites.png         # Sprite sheet used during gameplay
    ├── fonts/
    │   └── PressStart2P-Regular.ttf
    └── sounds/
        ├── turn.wav
        ├── eat_fruit.wav
        └── game_over.wav
```
