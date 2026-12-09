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
- The playable board is 17 x 15 tiles, with 40 x 40 pixel tiles, a textured green
  checkerboard, one-tile-thick green walls (`#7AAB07`) and a black background.
- The snake moves smoothly at 8 tiles per second and turns at tile
  intersections. A 60 ms late-turn grace window allows slightly late inputs.
- Wall contact has a separate 60 ms grace window to allow a turn away from
  the wall. Self-collision behavior is unchanged.
- Each fruit adds 10 points and grows the snake. Hitting a wall (after the
  grace period) or the snake's own body ends the round.
- The snake uses static pixel-art head and body PNG sprites. Turning,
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

| Arcade control | Keyboard equivalent | Action                                                        |
|----------------|---------------------|---------------------------------------------------------------|
| Joystick up    | W / Up arrow        | Move up / next letter                                         |
| Joystick down  | S / Down arrow      | Move down / previous letter                                   |
| Joystick left  | A / Left arrow      | Move left / select menu option or letter slot                 |
| Joystick right | D / Right arrow     | Move right / select menu option or letter slot                |
| Blue button    | SPACE               | Confirm a menu choice, save initials or play again            |
| Red button     | RETURN              | Open the quit dialog / quit directly on the final leaderboard |

Arrow keys and WASD work during desktop testing. ESC also opens the quit
confirmation dialog (or exits directly on the final leaderboard). The remaining
arcade buttons have no assigned action.

## Arcade credits and lives

Set `"creditMode": "arcade"` inside `GameSettings` in
`GamingPiLauncher/gameSettings.json`. The launcher supplies
`GPI_LAUNCHER_CREDIT_MODE=arcade` and may override the default API address
(`http://127.0.0.1:5055/api/v1`) through `GPI_LAUNCHER_ARCADE_API_URL`.

Each round consumes exactly one credit via `POST /credits/spend` with
`{"amount": 1}`, before gameplay starts (even before the first joystick input).
A collision or a confirmed quit ends the one-life attempt. Death, saving a score,
and exiting afterward never deduct another credit. Snake does not request refunds
or additional tokens. Unused credits are handled by the launcher.

After saving or declining a score, the game reads the remaining session credits
via `GET /credits`. If at least one credit remains, the blue button starts
another round for one credit. Each new round starts with a fresh snake and score.
If no credits remain, only the red button can exit. The balance is refreshed
while the final leaderboard is displayed. The spend response is authoritative:
if the credit request is rejected or cannot be verified, no new round starts.
The player can return to the launcher. Payment requests are not retried
automatically because a timeout could occur after a credit was deducted.

When run directly on a desktop without the arcade-mode environment variable,
no API requests are made and replay is available for free.

## Quit confirmation

Press the red button / RETURN (or ESC on a keyboard) to open the quit dialog
during gameplay, on the game-over screen, or while saving a score or entering
initials. On the final leaderboard, the red button exits directly.

- The current screen stays visible behind the dialog; gameplay and the
  game-over countdown pause while it is open.
- NO is selected by default. LEFT selects YES and RIGHT selects NO.
- Press the blue button / SPACE to confirm the selected option.
- YES exits the game. NO closes the dialog and restores the previous state.
- Press the red button / RETURN or ESC again to cancel the dialog.

Closing the application through the operating system still exits directly.

## Leaderboard

The game stores the local top ten in `leaderboard.json` in the project directory.
After a round ends, it displays the result for about two seconds, then shows the
leaderboard and asks whether to save the score. LEFT/RIGHT toggles YES/NO and
the blue button confirms. If the score qualifies for the top ten, enter three initials:
UP/DOWN changes the selected letter (A-Z), LEFT/RIGHT selects a letter slot,
and the blue button saves. Once the leaderboard is full, a score must exceed the lowest
stored score to qualify.

The final leaderboard remains visible after saving or declining. It shows the
remaining credits and offers the blue button to play again if another credit is
available. The red button returns directly to the launcher without confirmation.

The leaderboard file is created automatically the first time a score is saved.
It is local to each installation and should be excluded from Git along with
its temporary files.

## Assets

- Gameplay images: `assets/images/`
- Apple: `assets/images/Japko.png`
- Checkerboard: `assets/images/Tile2.png` (top-left) and `assets/images/Tile.png`
- Snake: `assets/images/Snakhead.png` (or `Snakehead.png`) and `assets/images/Snakeskin.png`
- Font: `assets/fonts/PressStart2P-Regular.ttf` (used for all game text)
- Sound effects: `assets/sounds/*.wav`
- Launcher thumbnail: `GamingPiLauncher/imgs/logo.png`
- Launcher dashboard image: `GamingPiLauncher/imgs/gameDashboardImg.png`

The game loads static PNG sprites, caches them and uses nearest-neighbor
scaling if needed. If an image is missing from `assets/images/`, it also looks
in the shared repository's `grafiki/` folder and then in `Snake/grafiki/`.
Both `Snakehead.png` and `Snakhead.png` are supported. Set
`HEAD_SOURCE_DIRECTION` in `sprites.py` to the direction the original head
artwork faces. No extra image-processing dependency is required.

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
├── sprites.py                        # Image loading and snake sprite rendering
├── board.py                          # Checkerboard and walls
├── food.py                           # Fruit spawning and drawing
├── ui.py                             # Score, leaderboard and quit dialog
├── fonts.py                          # Shared arcade font loader
├── sounds.py                         # Sound effect loading and playback
├── arcade_api.py                     # One-credit rounds and remaining balance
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
    │   ├── Japko.png                 # Apple sprite
    │   ├── Tile.png                  # Alternate board tile
    │   ├── Tile2.png                 # Top-left board tile
    │   ├── Snakhead.png              # Or Snakehead.png; grafiki/ fallback supported
    │   └── Snakeskin.png             # Body sprite; grafiki/ fallback supported
    ├── fonts/
    │   └── PressStart2P-Regular.ttf
    └── sounds/
        ├── turn.wav
        ├── eat_fruit.wav
        └── game_over.wav
```
