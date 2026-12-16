import math
import random
import sys
import pygame


# ------------------------------------------------------------
# Configuration
# ------------------------------------------------------------
pygame.init()
pygame.joystick.init()

# Use the desktop resolution and run in fullscreen.
display_info = pygame.display.Info()
WINDOW_WIDTH = display_info.current_w
WINDOW_HEIGHT = display_info.current_h
BOARD_SIZE = min(WINDOW_WIDTH - 80, WINDOW_HEIGHT - 130)
BOARD_X = (WINDOW_WIDTH - BOARD_SIZE) // 2
BOARD_Y = (WINDOW_HEIGHT - BOARD_SIZE) // 2
FPS = 60

# Arcade controller mapping:
# Buttons 0-3 move the player; the analog stick aims; button 4 shoots.
# Keyboard fallback remains WASD/arrows + SPACE.
CONTROLLER_MOVE_UP = 0
CONTROLLER_MOVE_DOWN = 1
CONTROLLER_MOVE_LEFT = 2
CONTROLLER_MOVE_RIGHT = 3
CONTROLLER_SHOOT = 4
AIM_DEADZONE = 0.22

PLAYER_SPEED = 150.0  # 25% slower than the original speed
SIZE_SCALE = 1.25  # Reduced by 0.25 from the previous version
PLAYER_RADIUS = int(16 * SIZE_SCALE)
PLAYER_MAX_HEALTH = 3

BULLET_SPEED = 620.0
BULLET_RADIUS = int(5 * SIZE_SCALE)
SHOOT_COOLDOWN = 0.22

BACKGROUND_COLOR = (18, 20, 28)
BOARD_COLOR = (32, 38, 43)
BOARD_BORDER_COLOR = (115, 125, 135)
PLAYER_COLOR = (80, 190, 255)
BULLET_COLOR = (255, 235, 130)
TEXT_COLOR = (240, 240, 245)

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Prairie Shooter")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", int(21 * SIZE_SCALE))
small_font = pygame.font.SysFont("arial", int(15 * SIZE_SCALE))
large_font = pygame.font.SysFont("arial", int(58 * SIZE_SCALE), bold=True)

board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_SIZE, BOARD_SIZE)

# ------------------------------------------------------------
# Sprite assets
# ------------------------------------------------------------
from pathlib import Path

ASSET_DIR = Path(__file__).resolve().parent / "assets"

def load_sprite(filename, size):
    """Load a PNG sprite and scale it with pixel-art friendly filtering."""
    image_path = ASSET_DIR / filename
    try:
        image = pygame.image.load(str(image_path)).convert_alpha()
        return pygame.transform.scale(image, size)
    except (pygame.error, FileNotFoundError):
        print(f"Warning: could not load sprite: {image_path}")
        return None

PLAYER_SPRITE = load_sprite("cowgirl.png", (int(48 * SIZE_SCALE), int(48 * SIZE_SCALE)))
ENEMY_SPRITES = {
    "normal": load_sprite("horse-zombie.png", (int(48 * SIZE_SCALE), int(48 * SIZE_SCALE))),
    "fast": load_sprite("wolf.png", (int(48 * SIZE_SCALE), int(48 * SIZE_SCALE))),
    "armored": load_sprite("cowgirl-zombie.png", (int(48 * SIZE_SCALE), int(48 * SIZE_SCALE))),
}
CACTUS_SPRITES = [
    load_sprite("cactus.png", (int(48 * SIZE_SCALE), int(48 * SIZE_SCALE))),
    load_sprite("cactus-flower.png", (int(48 * SIZE_SCALE), int(48 * SIZE_SCALE))),
]


class Player:
    def __init__(self):
        self.position = pygame.Vector2(board_rect.center)
        self.radius = PLAYER_RADIUS
        self.speed = PLAYER_SPEED
        self.health = PLAYER_MAX_HEALTH
        self.invulnerability_timer = 0.0
        self.shoot_timer = 0.0
        self.aim_direction = pygame.Vector2(1, 0)
        self.facing_right = True

    def update(self, dt, keys, bullets, controller=None):
        movement = pygame.Vector2(0, 0)
        shooting = False

        if controller is not None:
            # Physical buttons move the character independently of aiming.
            if controller.get_button(CONTROLLER_MOVE_UP):
                movement.y -= 1
            if controller.get_button(CONTROLLER_MOVE_DOWN):
                movement.y += 1
            if controller.get_button(CONTROLLER_MOVE_LEFT):
                movement.x -= 1
            if controller.get_button(CONTROLLER_MOVE_RIGHT):
                movement.x += 1

            # Analog joystick aims in 360 degrees. A deadzone prevents drift.
            aim = pygame.Vector2(controller.get_axis(0), controller.get_axis(1))
            if aim.length_squared() >= AIM_DEADZONE * AIM_DEADZONE:
                self.aim_direction = aim.normalize()

            # Hold the fifth physical button to shoot continuously.
            shooting = controller.get_button(CONTROLLER_SHOOT)
        else:
            # Keyboard fallback for desktop testing.
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                movement.y -= 1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                movement.y += 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                movement.x -= 1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                movement.x += 1
            shooting = keys[pygame.K_SPACE]

            # On keyboard, movement direction also sets the firing direction.
            if movement.length_squared() > 0:
                self.aim_direction = movement.normalize()

        if movement.length_squared() > 0:
            movement = movement.normalize() * self.speed * dt
            move_entity_with_walls(self, movement)

        # Character sprite faces horizontally toward the aiming direction.
        if abs(self.aim_direction.x) > 0.08:
            self.facing_right = self.aim_direction.x > 0

        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        self.invulnerability_timer = max(0.0, self.invulnerability_timer - dt)

        if shooting and self.shoot_timer <= 0:
            bullet_position = self.position + self.aim_direction * (
                self.radius + int(8 * SIZE_SCALE)
            )
            bullet_velocity = self.aim_direction * BULLET_SPEED
            bullets.append(Bullet(bullet_position, bullet_velocity))
            self.shoot_timer = SHOOT_COOLDOWN

    def draw(self, surface):
        # Blink while temporarily invulnerable after taking damage.
        if self.invulnerability_timer > 0 and int(self.invulnerability_timer * 12) % 2 == 0:
            return

        if PLAYER_SPRITE:
            sprite = PLAYER_SPRITE if self.facing_right else pygame.transform.flip(PLAYER_SPRITE, True, False)
            sprite_rect = sprite.get_rect(center=(round(self.position.x), round(self.position.y)))
            surface.blit(sprite, sprite_rect)
        else:
            pygame.draw.circle(surface, PLAYER_COLOR, self.position, self.radius)
            gun_end = self.position + self.aim_direction * int(27 * SIZE_SCALE)
            pygame.draw.line(surface, (220, 245, 255), self.position, gun_end, int(6 * SIZE_SCALE))
            pygame.draw.circle(surface, (230, 250, 255), self.position, int(5 * SIZE_SCALE))


class Bullet:
    def __init__(self, position, velocity):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)
        self.radius = BULLET_RADIUS

    def update(self, dt):
        self.position += self.velocity * dt

    def is_outside_board(self):
        return not board_rect.collidepoint(self.position.x, self.position.y)

    def draw(self, surface):
        pygame.draw.circle(surface, BULLET_COLOR, self.position, self.radius)


class Enemy:
    ENEMY_SETTINGS = {
        "normal": {
            "speed": PLAYER_SPEED,
            "health": 1,
            "radius": int(15 * SIZE_SCALE),
            "color": (225, 75, 75),
            "score": 10,
        },
        "fast": {
            "speed": PLAYER_SPEED * 1.15,
            "health": 1,
            "radius": int(13 * SIZE_SCALE),
            "color": (255, 155, 65),
            "score": 15,
        },
        "armored": {
            "speed": PLAYER_SPEED,
            "health": 2,
            "radius": int(18 * SIZE_SCALE),
            "color": (175, 105, 235),
            "score": 25,
        },
    }

    def __init__(self, enemy_type, position):
        settings = self.ENEMY_SETTINGS[enemy_type]
        self.enemy_type = enemy_type
        self.position = pygame.Vector2(position)
        self.speed = settings["speed"]
        self.health = settings["health"]
        self.max_health = settings["health"]
        self.radius = settings["radius"]
        self.color = settings["color"]
        self.score_value = settings["score"]
        self.facing_right = True

    def update(self, dt, player_position):
        direction = player_position - self.position
        if direction.length_squared() > 0:
            # Turn the enemy horizontally toward the player.
            if direction.x < 0:
                self.facing_right = False
            elif direction.x > 0:
                self.facing_right = True

            movement = direction.normalize() * self.speed * dt
            move_entity_with_walls(self, movement)

    def draw(self, surface):
        enemy_sprite = ENEMY_SPRITES.get(self.enemy_type)
        if enemy_sprite:
            # Enemy sprites are authored facing right, so flip them when
            # the player is to their left.
            sprite = (
                enemy_sprite
                if self.facing_right
                else pygame.transform.flip(enemy_sprite, True, False)
            )
            sprite_rect = sprite.get_rect(center=(round(self.position.x), round(self.position.y)))
            surface.blit(sprite, sprite_rect)
        else:
            pygame.draw.circle(surface, self.color, self.position, self.radius)
            pygame.draw.circle(surface, (25, 25, 30), self.position, self.radius, 2)

        # The armored enemy has two visible armor segments.
        if self.enemy_type == "armored":
            bar_width = int(34 * SIZE_SCALE)
            bar_height = int(5 * SIZE_SCALE)
            bar_x = int(self.position.x - bar_width / 2)
            bar_y = int(self.position.y - self.radius - int(11 * SIZE_SCALE))
            pygame.draw.rect(surface, (65, 65, 75),
                             (bar_x, bar_y, bar_width, bar_height))
            segment_width = bar_width // self.max_health
            for segment in range(self.health):
                pygame.draw.rect(
                    surface,
                    (235, 235, 245),
                    (bar_x + segment * segment_width, bar_y,
                     segment_width - 2, bar_height),
                )


# ------------------------------------------------------------
# Arena geometry
# ------------------------------------------------------------
WALL_THICKNESS = int(14 * SIZE_SCALE)
GATE_WIDTH = int(110 * SIZE_SCALE)
CENTER_SIZE = int(170 * SIZE_SCALE)
CENTER_GATE_WIDTH = int(58 * SIZE_SCALE)
WALL_COLOR = (105, 91, 72)
WALL_EDGE_COLOR = (55, 48, 42)
OBSTACLE_COLOR = (76, 91, 76)


def build_walls_and_obstacles():
    walls = []
    left, top = board_rect.left, board_rect.top
    right, bottom = board_rect.right, board_rect.bottom
    mid_x, mid_y = board_rect.center
    half_gate = GATE_WIDTH // 2

    # Outer wall with one centered opening on each side.
    walls.extend([
        pygame.Rect(left, top, mid_x - half_gate - left, WALL_THICKNESS),
        pygame.Rect(mid_x + half_gate, top, right - mid_x - half_gate, WALL_THICKNESS),
        pygame.Rect(left, bottom - WALL_THICKNESS, mid_x - half_gate - left, WALL_THICKNESS),
        pygame.Rect(mid_x + half_gate, bottom - WALL_THICKNESS, right - mid_x - half_gate, WALL_THICKNESS),
        pygame.Rect(left, top, WALL_THICKNESS, mid_y - half_gate - top),
        pygame.Rect(left, mid_y + half_gate, WALL_THICKNESS, bottom - mid_y - half_gate),
        pygame.Rect(right - WALL_THICKNESS, top, WALL_THICKNESS, mid_y - half_gate - top),
        pygame.Rect(right - WALL_THICKNESS, mid_y + half_gate, WALL_THICKNESS, bottom - mid_y - half_gate),
    ])

    # Small central square wall, also with four centered openings.
    half = CENTER_SIZE // 2
    gap = CENTER_GATE_WIDTH // 2
    c_left, c_right = mid_x - half, mid_x + half
    c_top, c_bottom = mid_y - half, mid_y + half
    walls.extend([
        pygame.Rect(c_left, c_top, half - gap, WALL_THICKNESS),
        pygame.Rect(mid_x + gap, c_top, half - gap, WALL_THICKNESS),
        pygame.Rect(c_left, c_bottom - WALL_THICKNESS, half - gap, WALL_THICKNESS),
        pygame.Rect(mid_x + gap, c_bottom - WALL_THICKNESS, half - gap, WALL_THICKNESS),
        pygame.Rect(c_left, c_top, WALL_THICKNESS, half - gap),
        pygame.Rect(c_left, mid_y + gap, WALL_THICKNESS, half - gap),
        pygame.Rect(c_right - WALL_THICKNESS, c_top, WALL_THICKNESS, half - gap),
        pygame.Rect(c_right - WALL_THICKNESS, mid_y + gap, WALL_THICKNESS, half - gap),
    ])

    # Random obstacles, away from the spawn gates and central square.
    obstacles = []
    obstacle_sprites = []
    center_keepout_size = int(260 * SIZE_SCALE)
    center_keepout = pygame.Rect(mid_x - center_keepout_size // 2, mid_y - center_keepout_size // 2, center_keepout_size, center_keepout_size)
    attempts = 0
    while len(obstacles) < 4 and attempts < 600:
        attempts += 1
        # Small cactus obstacles leave more room to move around.
        width = int(48 * SIZE_SCALE)
        height = int(48 * SIZE_SCALE)
        candidate = pygame.Rect(
            random.randint(left + int(85 * SIZE_SCALE), right - width - int(85 * SIZE_SCALE)),
            random.randint(top + int(85 * SIZE_SCALE), bottom - height - int(85 * SIZE_SCALE)),
            width, height
        )
        if candidate.colliderect(center_keepout):
            continue
        if any(candidate.inflate(int(25 * SIZE_SCALE), int(25 * SIZE_SCALE)).colliderect(wall) for wall in walls):
            continue
        if any(candidate.inflate(int(30 * SIZE_SCALE), int(30 * SIZE_SCALE)).colliderect(other) for other in obstacles):
            continue
        obstacles.append(candidate)
        obstacle_sprites.append(random.choice(CACTUS_SPRITES))

    return walls, obstacles, obstacle_sprites


def circle_hits_rect(position, radius, rect):
    closest_x = max(rect.left, min(position.x, rect.right))
    closest_y = max(rect.top, min(position.y, rect.bottom))
    dx = position.x - closest_x
    dy = position.y - closest_y
    return dx * dx + dy * dy < radius * radius


def collides_with_geometry(position, radius):
    return any(circle_hits_rect(position, radius, rect)
               for rect in arena_walls + obstacles)


def move_entity_with_walls(entity, movement):
    # Separate axis movement lets the player/enemies slide along walls.
    old_x = entity.position.x
    entity.position.x += movement.x
    entity.position.x = max(board_rect.left + entity.radius,
                            min(board_rect.right - entity.radius, entity.position.x))
    if collides_with_geometry(entity.position, entity.radius):
        entity.position.x = old_x

    old_y = entity.position.y
    entity.position.y += movement.y
    entity.position.y = max(board_rect.top + entity.radius,
                            min(board_rect.bottom - entity.radius, entity.position.y))
    if collides_with_geometry(entity.position, entity.radius):
        entity.position.y = old_y


def spawn_enemy():
    # Enemies enter only through the middle opening of a perimeter side.
    side = random.choice(("top", "bottom", "left", "right"))
    offset = random.randint(-GATE_WIDTH // 2 + 12, GATE_WIDTH // 2 - 12)
    mid_x, mid_y = board_rect.center

    if side == "top":
        position = (mid_x + offset, board_rect.top + int(22 * SIZE_SCALE))
    elif side == "bottom":
        position = (mid_x + offset, board_rect.bottom - int(22 * SIZE_SCALE))
    elif side == "left":
        position = (board_rect.left + int(22 * SIZE_SCALE), mid_y + offset)
    else:
        position = (board_rect.right - int(22 * SIZE_SCALE), mid_y + offset)

    enemy_type = random.choices(
        ["normal", "fast", "armored"], weights=[55, 25, 20], k=1
    )[0]
    return Enemy(enemy_type, position)


def draw_arena(surface):
    pygame.draw.rect(surface, BOARD_COLOR, board_rect)
    for rect in arena_walls:
        pygame.draw.rect(surface, WALL_EDGE_COLOR, rect.inflate(3, 3))
        pygame.draw.rect(surface, WALL_COLOR, rect)
    for rect, cactus_sprite in zip(obstacles, obstacle_sprites):
        if cactus_sprite:
            sprite_rect = cactus_sprite.get_rect(midbottom=rect.midbottom)
            surface.blit(cactus_sprite, sprite_rect)
        else:
            # Always draw a clearly visible cactus if its image is missing.
            # The fallback is intentionally drawn inside the same collision rectangle.
            cx = rect.centerx
            bottom = rect.bottom
            stem_w = max(10, rect.width // 3)
            stem_h = max(25, int(rect.height * 0.78))
            stem = pygame.Rect(cx - stem_w // 2, bottom - stem_h, stem_w, stem_h)
            dark_green = (25, 105, 48)
            cactus_green = (55, 170, 75)
            highlight = (105, 205, 105)
            pygame.draw.rect(surface, dark_green, stem.inflate(4, 2), border_radius=6)
            pygame.draw.rect(surface, cactus_green, stem, border_radius=5)
            pygame.draw.line(surface, highlight, (stem.left + 3, stem.top + 5),
                             (stem.left + 3, stem.bottom - 5), 2)
            arm_w = max(7, rect.width // 5)
            arm_h = max(13, rect.height // 3)
            left_arm = pygame.Rect(cx - stem_w // 2 - arm_w + 2,
                                   bottom - stem_h // 2, arm_w, arm_h)
            right_arm = pygame.Rect(cx + stem_w // 2 - 2,
                                    bottom - stem_h + arm_h // 2, arm_w, arm_h)
            pygame.draw.rect(surface, dark_green, left_arm.inflate(3, 3), border_radius=4)
            pygame.draw.rect(surface, cactus_green, left_arm, border_radius=4)
            pygame.draw.rect(surface, dark_green, right_arm.inflate(3, 3), border_radius=4)
            pygame.draw.rect(surface, cactus_green, right_arm, border_radius=4)
            pygame.draw.ellipse(surface, (205, 75, 95),
                                (cx - 4, stem.top - 7, 8, 8))


def draw_heart(surface, x, y, color):
    """Draw a small heart icon for the lives counter."""
    pygame.draw.circle(surface, color, (x - int(5 * SIZE_SCALE), y - int(3 * SIZE_SCALE)), int(7 * SIZE_SCALE))
    pygame.draw.circle(surface, color, (x + int(5 * SIZE_SCALE), y - int(3 * SIZE_SCALE)), int(7 * SIZE_SCALE))
    pygame.draw.polygon(surface, color, [(x - int(12 * SIZE_SCALE), y), (x + int(12 * SIZE_SCALE), y), (x, y + int(14 * SIZE_SCALE))])


def draw_hud(surface, score, player):
    score_text = font.render(f"Score: {score}", True, TEXT_COLOR)
    lives_label = font.render("Lives:", True, TEXT_COLOR)
    wave_text = f"Wave: {wave_number}"
    if initial_wave_timer > 0:
        wave_text += f" (STARTS IN {math.ceil(initial_wave_timer)}s)"
    elif wave_intermission_timer is not None:
        wave_text += f" (NEXT IN {math.ceil(wave_intermission_timer)}s)"
    wave_label = font.render(wave_text, True, TEXT_COLOR)

    # Compact top bar: score, lives, hearts, and current wave.
    surface.blit(score_text, (BOARD_X, int(15 * SIZE_SCALE)))
    surface.blit(lives_label, (BOARD_X + int(190 * SIZE_SCALE), int(15 * SIZE_SCALE)))

    # Show remaining lives as filled hearts and lost lives as dark hearts.
    for index in range(PLAYER_MAX_HEALTH):
        heart_color = (235, 65, 85) if index < player.health else (75, 75, 85)
        draw_heart(
            surface,
            BOARD_X + int(270 * SIZE_SCALE) + index * int(29 * SIZE_SCALE),
            int(28 * SIZE_SCALE),
            heart_color
        )

    # Wave counter is displayed immediately to the right of the hearts.
    surface.blit(wave_label, (BOARD_X + int(410 * SIZE_SCALE), int(15 * SIZE_SCALE)))


def reset_game():
    global arena_walls, obstacles, obstacle_sprites
    global wave_number, enemies_to_spawn, enemy_spawn_timer
    global wave_intermission_timer, initial_wave_timer

    arena_walls, obstacles, obstacle_sprites = build_walls_and_obstacles()

    # The first wave starts after 5 seconds.
    wave_number = 1
    enemies_to_spawn = 0
    enemy_spawn_timer = 0.0
    wave_intermission_timer = None
    initial_wave_timer = 5.0

    return Player(), [], [], 0, 0.0, 15.0, False


def main():
    global arena_walls, obstacles, obstacle_sprites, wave_number
    global enemies_to_spawn, enemy_spawn_timer, wave_intermission_timer, initial_wave_timer
    arena_walls, obstacles, obstacle_sprites = build_walls_and_obstacles()
    player, bullets, enemies, score, spawn_timer, spawn_interval, game_over = reset_game()

    controller = None
    if pygame.joystick.get_count() > 0:
        controller = pygame.joystick.Joystick(0)
        controller.init()
        print(f"Controller connected: {controller.get_name()}")
        print("Buttons 0-3 move; joystick axes 0/1 aim; button 4 shoots.")
        print("Button 5 is unused.")
    else:
        print("No controller detected: use WASD/arrows to move and SPACE to shoot.")
    state = "game"
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r and game_over:
                    player, bullets, enemies, score, spawn_timer, spawn_interval, game_over = reset_game()

        if not game_over:
            player.update(dt, keys, bullets, controller)

            # Spawn enemies gradually. Wave 1 has 10 enemies;
            # every following wave contains 5 more than the previous one.
            if initial_wave_timer > 0:
                initial_wave_timer = max(0.0, initial_wave_timer - dt)
                if initial_wave_timer == 0:
                    enemies_to_spawn = 10
                    enemy_spawn_timer = 0.0

            elif enemies_to_spawn > 0:
                enemy_spawn_timer += dt
                if enemy_spawn_timer >= 0.9:
                    enemies.append(spawn_enemy())
                    enemies_to_spawn -= 1
                    enemy_spawn_timer = 0.0

            elif not enemies:
                # The next wave begins 3 seconds after the last enemy is defeated.
                if wave_intermission_timer is None:
                    wave_intermission_timer = 3.0
                else:
                    wave_intermission_timer = max(0.0, wave_intermission_timer - dt)
                    if wave_intermission_timer == 0:
                        wave_number += 1
                        enemies_to_spawn = 10 + (wave_number - 1) * 5
                        enemy_spawn_timer = 0.0
                        wave_intermission_timer = None

            for bullet in bullets:
                bullet.update(dt)
            bullets = [
                bullet for bullet in bullets
                if not bullet.is_outside_board()
                and not collides_with_geometry(bullet.position, bullet.radius)
            ]

            for enemy in enemies:
                enemy.update(dt, player.position)

            # Bullet-enemy collisions. One bullet can hit only one enemy.
            bullets_to_remove = set()
            enemies_to_remove = set()

            for bullet in bullets:
                for enemy in enemies:
                    if enemy in enemies_to_remove:
                        continue
                    distance = bullet.position.distance_to(enemy.position)
                    if distance <= bullet.radius + enemy.radius:
                        bullets_to_remove.add(bullet)
                        enemy.health -= 1
                        if enemy.health <= 0:
                            enemies_to_remove.add(enemy)
                            score += enemy.score_value
                        break

            bullets = [bullet for bullet in bullets if bullet not in bullets_to_remove]
            enemies = [enemy for enemy in enemies if enemy not in enemies_to_remove]

            # Enemy-player collisions.
            if player.invulnerability_timer <= 0:
                for enemy in enemies[:]:
                    distance = player.position.distance_to(enemy.position)
                    if distance <= player.radius + enemy.radius:
                        enemies.remove(enemy)
                        player.health -= 1
                        player.invulnerability_timer = 1.5
                        if player.health <= 0:
                            game_over = True
                        break

        # ----------------------------------------------------
        # Drawing
        # ----------------------------------------------------
        screen.fill(BACKGROUND_COLOR)
        draw_arena(screen)
        pygame.draw.rect(screen, BOARD_BORDER_COLOR, board_rect, 4)

        for bullet in bullets:
            bullet.draw(screen)
        for enemy in enemies:
            enemy.draw(screen)
        player.draw(screen)
        draw_hud(screen, score, player)

        if game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 175))
            screen.blit(overlay, (0, 0))

            game_over_text = large_font.render("GAME OVER", True, (255, 100, 100))
            score_end_text = font.render(f"Final score: {score}", True, TEXT_COLOR)
            restart_text = font.render("Press R to play again or ESC to quit", True, TEXT_COLOR)

            screen.blit(game_over_text, game_over_text.get_rect(center=(WINDOW_WIDTH // 2, 420)))
            screen.blit(score_end_text, score_end_text.get_rect(center=(WINDOW_WIDTH // 2, 490)))
            screen.blit(restart_text, restart_text.get_rect(center=(WINDOW_WIDTH // 2, 540)))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
