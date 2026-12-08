import pygame
import random
from settings import TOWER_LEFT, TOWER_RIGHT, TOWER_WIDTH, WALL_WIDTH
# [TEXTURES] Odkomentuj poniższą linię po odkomentowaniu pliku textures.py:
# from textures import draw_tiled_platform

THEMES = [
    {   # 0 - 99: Kamienny loch
        "name": "KAMIEŃ",
        "plat": (120, 140, 170), "border": (80, 95, 120),
        "wall": (55, 55, 75), "bg": (25, 25, 38)
    },
    {   # 100 - 199: Lodowa wieża
        "name": "LÓD",
        "plat": (110, 220, 250), "border": (200, 245, 255),
        "wall": (45, 85, 110), "bg": (18, 35, 50)
    },
    {   # 200 - 299: Drewniana twierdza
        "name": "DREWNO",
        "plat": (165, 110, 65), "border": (110, 70, 35),
        "wall": (75, 50, 35), "bg": (35, 22, 15)
    },
    {   # 300 - 399: Złota maszyneria
        "name": "ZŁOTO",
        "plat": (230, 190, 60), "border": (160, 120, 20),
        "wall": (80, 70, 40), "bg": (35, 30, 18)
    },
    {   # 400+: Kosmiczny kryształ
        "name": "KRYSZTAŁ",
        "plat": (190, 90, 240), "border": (235, 170, 255),
        "wall": (70, 35, 95), "bg": (28, 12, 42)
    }
]


def get_theme(floor_num):
    idx = (floor_num // 100) % len(THEMES)
    return THEMES[idx]


class Particle:
    def __init__(self, x, y, color):
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(random.uniform(-2.5, 2.5), random.uniform(-3.0, 1.0))
        self.size = random.randint(4, 8)
        self.color = color
        self.life = random.randint(20, 35)

    def update(self, scroll):
        self.vel.y += 0.15
        self.pos += self.vel
        self.pos.y += scroll
        self.life -= 1

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.rect(surface, self.color, (self.pos.x, self.pos.y, self.size, self.size))


class Platform:
    def __init__(self, x, y, width, floor_num, fragile=False, moving=False, move_speed=0.0):
        self.rect = pygame.Rect(x, y, width, 18)
        self.floor_num = floor_num
        self.fragile = fragile
        self.shaking = False
        self.break_timer = 35
        self.broken = False

        # Ruchome platformy
        self.moving = moving
        self.move_speed = move_speed
        self.dx = 0.0  # Przesunięcie w aktualnej klatce (do przenoszenia gracza)

    def update(self, particles):
        self.dx = 0.0

        if self.moving and not self.broken:
            old_x = self.rect.x
            self.rect.x += self.move_speed

            if self.rect.left < TOWER_LEFT:
                self.rect.left = TOWER_LEFT
                self.move_speed = abs(self.move_speed)
            elif self.rect.right > TOWER_RIGHT:
                self.rect.right = TOWER_RIGHT
                self.move_speed = -abs(self.move_speed)

            self.dx = self.rect.x - old_x

        if self.shaking and not self.broken:
            self.break_timer -= 1
            if self.break_timer <= 0:
                self.broken = True
                for _ in range(12):
                    px = random.uniform(self.rect.left, self.rect.right)
                    particles.append(Particle(px, self.rect.centery, (190, 120, 60)))

    def draw(self, surface, font):
        if self.broken:
            return

        theme = get_theme(self.floor_num)
        offset_x = random.randint(-3, 3) if self.shaking else 0
        offset_y = random.randint(-1, 2) if self.shaking else 0
        draw_rect = self.rect.move(offset_x, offset_y)

        if self.floor_num % 50 == 0:
            color = (220, 70, 60)
            border_col = (255, 180, 100)
        elif self.fragile:
            color = (230, 90, 50) if self.shaking else (195, 135, 70)
            border_col = (100, 50, 20)
        elif self.moving:
            color = (60, 190, 150)
            border_col = (170, 255, 225)
        else:
            color = theme["plat"]
            border_col = theme["border"]

        # [TEXTURES] Odkomentuj poniższy blok (i usuń/zakomentuj 2 linie pygame.draw.rect pod nim):
        # drawn_with_tiles = draw_tiled_platform(
        #     surface, draw_rect, self.floor_num, fragile=self.fragile, moving=self.moving
        # )
        # if not drawn_with_tiles:
        #     pygame.draw.rect(surface, color, draw_rect, border_radius=5)
        #     pygame.draw.rect(surface, border_col, draw_rect, 2, border_radius=5)

        pygame.draw.rect(surface, color, draw_rect, border_radius=5)
        pygame.draw.rect(surface, border_col, draw_rect, 2, border_radius=5)

        if self.fragile:
            cx = draw_rect.centerx
            pygame.draw.line(surface, (70, 40, 20), (cx - 15, draw_rect.top), (cx - 5, draw_rect.bottom - 2), 2)
            pygame.draw.line(surface, (70, 40, 20), (cx + 10, draw_rect.top), (cx + 2, draw_rect.bottom - 2), 2)
        elif self.moving:
            # Małe znaczniki ruchu na końcach platformy
            cy = int(draw_rect.centery)
            pygame.draw.circle(surface, (20, 90, 70), (int(draw_rect.left) + 10, cy), 3)
            pygame.draw.circle(surface, (20, 90, 70), (int(draw_rect.right) - 10, cy), 3)

        if self.floor_num % 10 == 0 and self.floor_num > 0:
            txt = font.render(str(self.floor_num), True, (255, 255, 255))
            surface.blit(txt, (draw_rect.centerx - txt.get_width() // 2, draw_rect.y + 1))


def spawn_platform(y, floor_num):
    if floor_num == 0 or floor_num % 50 == 0:
        return Platform(TOWER_LEFT, y, TOWER_WIDTH - 2 * WALL_WIDTH, floor_num)

    max_w = max(95, 220 - (floor_num // 2))
    min_w = max(75, 130 - (floor_num // 3))
    w = random.randint(min_w, max_w)
    x = random.randint(TOWER_LEFT, TOWER_RIGHT - w)

    # Najpierw losujemy ruchomą (od 11. piętra), a jeśli nie wypadnie – kruchą (od 6. piętra)
    if floor_num > 10 and random.random() < 0.20:
        speed = random.uniform(1.6, min(3.8, 2.0 + floor_num * 0.008))
        speed *= random.choice([-1, 1])
        return Platform(x, y, w, floor_num, moving=True, move_speed=speed)

    is_fragile = (floor_num > 5) and (random.random() < 0.22)
    return Platform(x, y, w, floor_num, fragile=is_fragile)