# settings.py

SIDEBAR_WIDTH = 220
ARENA_WIDTH = 680
GAME_WIDTH = SIDEBAR_WIDTH + ARENA_WIDTH
GAME_HEIGHT = 800

ARENA_LEFT = SIDEBAR_WIDTH
ARENA_RIGHT = GAME_WIDTH
PLAY_MARGIN = 24
PLAY_LEFT = ARENA_LEFT + PLAY_MARGIN
PLAY_RIGHT = ARENA_RIGHT - PLAY_MARGIN

GROUND_Y = GAME_HEIGHT - 46
PLAYER_Y = GAME_HEIGHT - 84
BUNKER_Y = GAME_HEIGHT - 175
UFO_Y = 66

FPS = 60

# Gracz
PLAYER_WIDTH = 44
PLAYER_HEIGHT = 28
PLAYER_SPEED = 5.5
PLAYER_SHOOT_COOLDOWN = 16
MAX_PLAYER_BULLETS = 2
PLAYER_BULLET_SPEED = 10.5
STARTING_LIVES = 3
EXTRA_LIFE_SCORE = 1500

# Formacja najeźdźców
INVADER_ROWS = 5
INVADER_COLS = 11
INVADER_SPACING_X = 50
INVADER_SPACING_Y = 44
INVADER_START_Y = 120
INVADER_DROP_DISTANCE = 20
INVADER_STEP_X = 12
ENEMY_BULLET_SPEED_BASE = 4.2

# UFO
UFO_SPEED = 2.6
UFO_MIN_INTERVAL = 14 * FPS
UFO_MAX_INTERVAL = 24 * FPS
UFO_SCORES = [50, 100, 150, 200, 300]

# Kolory
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
NEON_GREEN = (75, 255, 115)
NEON_CYAN = (70, 225, 255)
NEON_MAGENTA = (255, 75, 210)
NEON_YELLOW = (255, 220, 60)
NEON_RED = (255, 75, 85)
NEON_ORANGE = (255, 145, 50)
SHIELD_COLOR = (70, 235, 110)

# Motywy kolejnych fal (jak strefy w Icy Tower)
SECTORS = [
    {
        "name": "ORBITA",
        "bg": (10, 12, 24),
        "border": (65, 95, 165),
        "accent": (80, 220, 255),
    },
    {
        "name": "MGŁAWICA",
        "bg": (20, 10, 28),
        "border": (145, 70, 175),
        "accent": (255, 110, 220),
    },
    {
        "name": "ASTEROIDY",
        "bg": (22, 16, 12),
        "border": (175, 115, 55),
        "accent": (255, 195, 75),
    },
    {
        "name": "NADPRZESTRZEŃ",
        "bg": (8, 22, 26),
        "border": (50, 165, 155),
        "accent": (90, 255, 210),
    },
    {
        "name": "CZARNA DZIURA",
        "bg": (24, 8, 14),
        "border": (185, 55, 75),
        "accent": (255, 95, 105),
    },
]
