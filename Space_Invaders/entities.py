# entities.py
import math
import random
import pygame
from settings import (
    ARENA_LEFT, ARENA_RIGHT, ARENA_WIDTH, GAME_HEIGHT, PLAY_LEFT, PLAY_RIGHT,
    INVADER_ROWS, INVADER_COLS, INVADER_SPACING_X, INVADER_SPACING_Y,
    INVADER_START_Y, BUNKER_Y, UFO_Y, UFO_SPEED, UFO_SCORES,
    NEON_MAGENTA, NEON_CYAN, NEON_GREEN, NEON_RED, NEON_YELLOW,
    NEON_ORANGE, WHITE, SHIELD_COLOR, SECTORS
)

# Klasyczne 2-klatkowe matryce pixel-art najeźdźców
SQUID_FRAMES = [
    [
        "...XX...",
        "..XXXX..",
        ".XXXXXX.",
        "XX.XX.XX",
        "XXXXXXXX",
        "..X..X..",
        ".X.XX.X.",
        "X.X..X.X",
    ],
    [
        "...XX...",
        "..XXXX..",
        ".XXXXXX.",
        "XX.XX.XX",
        "XXXXXXXX",
        ".X.XX.X.",
        "X......X",
        ".X....X.",
    ],
]

CRAB_FRAMES = [
    [
        "..X.....X..",
        "...X...X...",
        "..XXXXXXX..",
        ".XX.XXX.XX.",
        "XXXXXXXXXXX",
        "X.XXXXXXX.X",
        "X.X.....X.X",
        "...XX.XX...",
    ],
    [
        "..X.....X..",
        "X..X...X..X",
        "X.XXXXXXX.X",
        "XXX.XXX.XXX",
        "XXXXXXXXXXX",
        ".XXXXXXXXX.",
        "..X.....X..",
        ".X.......X.",
    ],
]

OCTOPUS_FRAMES = [
    [
        "....XXXX....",
        ".XXXXXXXXXX.",
        "XXXXXXXXXXXX",
        "XXX..XX..XXX",
        "XXXXXXXXXXXX",
        "...XX..XX...",
        "..XX.XX.XX..",
        "XX........XX",
    ],
    [
        "....XXXX....",
        ".XXXXXXXXXX.",
        "XXXXXXXXXXXX",
        "XXX..XX..XXX",
        "XXXXXXXXXXXX",
        "..XXX..XXX..",
        ".XX..XX..XX.",
        "..XX....XX..",
    ],
]

UFO_PATTERN = [
    ".....XXXXXX.....",
    "...XXXXXXXXXX...",
    "..XXXXXXXXXXXX..",
    ".XX.XX.XX.XX.XX.",
    "XXXXXXXXXXXXXXXX",
    "..XXX..XX..XXX..",
    "...X........X...",
]

PLAYER_PATTERN = [
    ".....X.....",
    "....XXX....",
    "....XXX....",
    ".XXXXXXXXX.",
    "XXXXXXXXXXX",
    "XXXXXXXXXXX",
    "XXXXXXXXXXX",
]

BUNKER_TEMPLATE = [
    "...XXXXXXXXXX...",
    "..XXXXXXXXXXXX..",
    ".XXXXXXXXXXXXXX.",
    "XXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXX",
    "XXXXXX....XXXXXX",
    "XXXXX......XXXXX",
    "XXXX........XXXX",
    "XXXX........XXXX",
]


def get_sector(wave):
    return SECTORS[(wave - 1) % len(SECTORS)]


def build_sprite(pattern, color, scale=3, accent_color=None):
    rows = len(pattern)
    cols = len(pattern[0])
    surf = pygame.Surface((cols * scale, rows * scale), pygame.SRCALPHA)
    for r, row in enumerate(pattern):
        for c, ch in enumerate(row):
            if ch == "X":
                pygame.draw.rect(surf, color, (c * scale, r * scale, scale, scale))
            elif ch == "O" and accent_color:
                pygame.draw.rect(surf, accent_color, (c * scale, r * scale, scale, scale))
    return surf


class Star:
    def __init__(self):
        self.x = random.uniform(ARENA_LEFT, ARENA_RIGHT)
        self.y = random.uniform(0, GAME_HEIGHT)
        self.speed = random.uniform(0.15, 0.75)
        self.size = 1 if self.speed < 0.45 else 2
        self.phase = random.uniform(0, math.tau)
        self.base_brightness = random.randint(90, 210)

    def update(self):
        self.y += self.speed
        self.phase += 0.05
        if self.y > GAME_HEIGHT:
            self.y = 0
            self.x = random.uniform(ARENA_LEFT, ARENA_RIGHT)

    def draw(self, surface):
        twinkle = int(35 * math.sin(self.phase))
        b = max(40, min(255, self.base_brightness + twinkle))
        color = (b, b, min(255, b + 20))
        pygame.draw.rect(surface, color, (int(self.x), int(self.y), self.size, self.size))


class Particle:
    def __init__(self, x, y, color, speed_scale=1.0):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(1.0, 4.2) * speed_scale
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(math.cos(angle) * speed, math.sin(angle) * speed)
        self.size = random.randint(3, 6)
        self.color = color
        self.life = random.randint(18, 36)
        self.max_life = self.life

    def update(self):
        self.pos += self.vel
        self.vel *= 0.95
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        ratio = self.life / self.max_life
        sz = max(1, int(self.size * ratio + 0.5))
        pygame.draw.rect(surface, self.color, (int(self.pos.x), int(self.pos.y), sz, sz))


class FloatingText:
    def __init__(self, x, y, text, color=NEON_YELLOW, duration=55):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.life = duration

    def update(self):
        self.y -= 0.7
        self.life -= 1

    def draw(self, surface, font):
        if self.life <= 0:
            return
        surf = font.render(self.text, True, self.color)
        surface.blit(surf, (int(self.x - surf.get_width() // 2), int(self.y)))


class Bullet:
    def __init__(self, x, y, dy, is_player=True, style="laser"):
        self.is_player = is_player
        self.style = style
        self.dy = dy
        self.anim_timer = 0

        if is_player:
            self.rect = pygame.Rect(int(x) - 2, int(y) - 14, 4, 14)
        else:
            self.rect = pygame.Rect(int(x) - 3, int(y), 6, 14)

    def update(self):
        self.rect.y += self.dy
        self.anim_timer += 1

    def draw(self, surface):
        if self.is_player:
            pygame.draw.rect(surface, NEON_CYAN, self.rect.inflate(2, 0), border_radius=2)
            pygame.draw.rect(surface, WHITE, self.rect)
        else:
            cx = self.rect.centerx
            top = self.rect.top
            if self.style == "zigzag":
                shift = 3 if (self.anim_timer // 4) % 2 == 0 else -3
                pts = [
                    (cx - shift, top),
                    (cx + shift, top + 5),
                    (cx - shift, top + 10),
                    (cx + shift, top + 14),
                ]
                pygame.draw.lines(surface, NEON_YELLOW, False, pts, 3)
            elif self.style == "plunger":
                pygame.draw.line(surface, NEON_ORANGE, (cx, top), (cx, top + 13), 3)
                bar_y = top + 3 + (self.anim_timer % 8)
                pygame.draw.line(surface, WHITE, (cx - 4, bar_y), (cx + 4, bar_y), 2)
            else:
                color = NEON_MAGENTA if (self.anim_timer // 3) % 2 == 0 else WHITE
                pygame.draw.rect(surface, color, self.rect, border_radius=2)
                pygame.draw.line(surface, NEON_YELLOW, (cx - 3, top + 6), (cx + 3, top + 6), 2)


class Invader:
    SPRITE_CACHE = {}

    def __init__(self, row, col, x, y):
        self.row = row
        self.col = col

        if row == 0:
            self.kind = "squid"
            self.points = 30
            self.color = NEON_MAGENTA
            patterns = SQUID_FRAMES
            scale = 3
        elif row in (1, 2):
            self.kind = "crab"
            self.points = 20
            self.color = NEON_CYAN
            patterns = CRAB_FRAMES
            scale = 3
        else:
            self.kind = "octopus"
            self.points = 10
            self.color = NEON_GREEN
            patterns = OCTOPUS_FRAMES
            scale = 3

        if self.kind not in Invader.SPRITE_CACHE:
            Invader.SPRITE_CACHE[self.kind] = [
                build_sprite(patterns[0], self.color, scale),
                build_sprite(patterns[1], self.color, scale),
            ]

        self.frames = Invader.SPRITE_CACHE[self.kind]
        w, h = self.frames[0].get_size()
        self.rect = pygame.Rect(0, 0, w, h)
        self.rect.center = (int(x), int(y))

    def draw(self, surface, anim_frame):
        surface.blit(self.frames[anim_frame % 2], self.rect.topleft)


class UFO:
    SPRITE = None

    def __init__(self, direction=1):
        if UFO.SPRITE is None:
            UFO.SPRITE = build_sprite(UFO_PATTERN, NEON_RED, scale=3)

        self.direction = direction
        w, h = UFO.SPRITE.get_size()
        start_x = ARENA_LEFT - w if direction > 0 else ARENA_RIGHT
        self.rect = pygame.Rect(start_x, UFO_Y, w, h)
        self.speed = UFO_SPEED * direction
        self.points = random.choice(UFO_SCORES)
        self.ping_timer = 0

    def update(self):
        self.rect.x += self.speed
        self.ping_timer += 1

    def is_offscreen(self):
        if self.direction > 0:
            return self.rect.left > ARENA_RIGHT + 10
        return self.rect.right < ARENA_LEFT - 10

    def draw(self, surface):
        surface.blit(UFO.SPRITE, self.rect.topleft)
        # Migające światełka na statku UFO
        blink = (self.ping_timer // 6) % 2 == 0
        light_color = NEON_YELLOW if blink else WHITE
        for offset in (10, 22, 34):
            pygame.draw.rect(surface, light_color, (self.rect.x + offset, self.rect.y + 9, 4, 3))


class Bunker:
    BLOCK_SIZE = 4

    def __init__(self, center_x, top_y):
        self.blocks = []
        rows = len(BUNKER_TEMPLATE)
        cols = len(BUNKER_TEMPLATE[0])
        total_w = cols * self.BLOCK_SIZE
        start_x = int(center_x - total_w // 2)

        for r, row in enumerate(BUNKER_TEMPLATE):
            for c, ch in enumerate(row):
                if ch == "X":
                    rect = pygame.Rect(
                        start_x + c * self.BLOCK_SIZE,
                        int(top_y) + r * self.BLOCK_SIZE,
                        self.BLOCK_SIZE,
                        self.BLOCK_SIZE,
                    )
                    self.blocks.append(rect)

    def hit_by_bullet(self, bullet_rect, particles):
        hit_idx = bullet_rect.collidelist(self.blocks)
        if hit_idx == -1:
            return False

        impact_x, impact_y = self.blocks[hit_idx].center
        blast_radius = 11
        remaining = []
        for blk in self.blocks:
            dx = blk.centerx - impact_x
            dy = blk.centery - impact_y
            dist = math.hypot(dx, dy)
            if dist <= blast_radius and (dist <= 6 or random.random() < 0.72):
                if random.random() < 0.45:
                    particles.append(Particle(blk.centerx, blk.centery, SHIELD_COLOR, speed_scale=0.65))
            else:
                remaining.append(blk)

        self.blocks = remaining
        return True

    def erode_by_rect(self, invader_rect):
        if not self.blocks:
            return
        self.blocks = [blk for blk in self.blocks if not invader_rect.colliderect(blk)]

    def draw(self, surface):
        for blk in self.blocks:
            pygame.draw.rect(surface, SHIELD_COLOR, blk)


def spawn_invader_wave(wave):
    invaders = []
    formation_w = (INVADER_COLS - 1) * INVADER_SPACING_X
    start_x = ARENA_LEFT + (ARENA_WIDTH - formation_w) // 2
    start_y = min(INVADER_START_Y + (wave - 1) * 18, 230)

    for row in range(INVADER_ROWS):
        for col in range(INVADER_COLS):
            x = start_x + col * INVADER_SPACING_X
            y = start_y + row * INVADER_SPACING_Y
            invaders.append(Invader(row, col, x, y))
    return invaders


def spawn_bunkers():
    bunkers = []
    count = 4
    span = PLAY_RIGHT - PLAY_LEFT
    for i in range(count):
        cx = PLAY_LEFT + int(span * (i + 0.5) / count)
        bunkers.append(Bunker(cx, BUNKER_Y))
    return bunkers


def spawn_explosion(particles, x, y, color, count=14, speed_scale=1.0):
    for _ in range(count):
        particles.append(Particle(x, y, color, speed_scale=speed_scale))
