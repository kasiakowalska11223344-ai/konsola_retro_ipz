import os
import pygame
import random
from settings import (
    SIDEBAR_WIDTH, TOWER_WIDTH, GAME_HEIGHT, GRAVITY, ACCEL, FRICTION,
    BASE_JUMP, MOMENTUM_JUMP_FACTOR, COMBO_SPEED_THRESHOLD, TOWER_LEFT, TOWER_RIGHT
)
from entities import Particle


class Player:
    def __init__(self):
        start_x = SIDEBAR_WIDTH + (TOWER_WIDTH // 2) - 20
        self.rect = pygame.FRect(start_x, GAME_HEIGHT - 100, 40, 50)
        self.vel = pygame.Vector2(0, 0)
        self.acc = pygame.Vector2(0, 0)
        self.on_ground = False
        self.current_platform = None

        self.current_floor = 0
        self.highest_floor = 0
        self.jump_start_floor = 0
        self.jump_buffer = 0

        self.wall_bounce_cooldown = 0

        self.angle = 0.0
        self.doing_flip = False
        self.facing_right = True

        self.combo_floors = 0
        self.combo_jumps = 0
        self.combo_timer = 0
        self.MAX_COMBO_TIME = 150
        self.total_score = 0
        self.last_combo_text = ""
        self.last_combo_text_timer = 0

        self.sprite_right = None
        self.sprite_left = None
        self._load_sprite("icyman_64.png")

    def _load_sprite(self, path):
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            self.sprite_right = pygame.transform.smoothscale(img, (int(self.rect.width), int(self.rect.height)))
            self.sprite_left = pygame.transform.flip(self.sprite_right, True, False)

    def queue_jump(self):
        self.jump_buffer = 6

    def handle_movement(self):
        self.acc = pygame.Vector2(0, GRAVITY)
        keys = pygame.key.get_pressed()

        if self.wall_bounce_cooldown > 0:
            self.wall_bounce_cooldown -= 1
        else:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.acc.x = -ACCEL
                self.facing_right = False
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.acc.x = ACCEL
                self.facing_right = True

        if self.jump_buffer > 0:
            self.jump_buffer -= 1

        if self.jump_buffer > 0 and self.on_ground:
            jump_boost = abs(self.vel.x) * MOMENTUM_JUMP_FACTOR
            self.vel.y = BASE_JUMP - jump_boost
            self.on_ground = False
            self.current_platform = None
            self.jump_buffer = 0
            self.jump_start_floor = self.current_floor

            if abs(self.vel.x) > COMBO_SPEED_THRESHOLD - 0.7:
                self.doing_flip = True

    def apply_physics(self):
        self.acc.x += self.vel.x * FRICTION
        self.vel += self.acc
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0

        self.rect.x += self.vel.x
        self.rect.y += self.vel.y

        if self.rect.left < TOWER_LEFT:
            self.rect.left = TOWER_LEFT + 2
            self.vel.x = max(abs(self.vel.x) * 0.9, 5.0)
            self.facing_right = True
            self.wall_bounce_cooldown = 7
            if not self.on_ground and abs(self.vel.x) > 5.0:
                self.doing_flip = True
        elif self.rect.right > TOWER_RIGHT:
            self.rect.right = TOWER_RIGHT - 2
            self.vel.x = -max(abs(self.vel.x) * 0.9, 5.0)
            self.facing_right = False
            self.wall_bounce_cooldown = 7
            if not self.on_ground and abs(self.vel.x) > 5.0:
                self.doing_flip = True

        if not self.on_ground and self.doing_flip:
            direction = -1 if self.vel.x >= 0 else 1
            self.angle = (self.angle + direction * 12) % 360
        else:
            self.angle = 0.0

    def update_combo(self, particles):
        if self.combo_timer > 0:
            self.combo_timer -= 1
            if random.random() < 0.6:
                star_color = random.choice([(255, 230, 50), (255, 120, 40), (100, 255, 255)])
                particles.append(Particle(self.rect.centerx, self.rect.centery, star_color))

            if self.combo_timer == 0:
                self.finish_combo()

        if self.last_combo_text_timer > 0:
            self.last_combo_text_timer -= 1

    def finish_combo(self):
        if self.combo_jumps >= 2:
            pts = (self.combo_floors ** 2)
            self.total_score += pts
            self.last_combo_text = f"+{pts} PKT! ({self.combo_floors}p)"
            self.last_combo_text_timer = 110
        self.combo_floors = 0
        self.combo_jumps = 0
        self.combo_timer = 0

    def on_land(self, plat):
        self.on_ground = True
        self.doing_flip = False
        self.angle = 0.0
        self.current_platform = plat
        landed_floor = plat.floor_num

        if plat.fragile and not plat.shaking:
            plat.shaking = True

        floors_gained = landed_floor - self.jump_start_floor

        if floors_gained >= 2:
            self.combo_floors += floors_gained
            self.combo_jumps += 1
            self.combo_timer = self.MAX_COMBO_TIME
        elif floors_gained == 1 and landed_floor != self.current_floor:
            if self.combo_timer > 0:
                self.finish_combo()
        elif floors_gained < 0:
            if self.combo_timer > 0:
                self.finish_combo()

        self.current_floor = landed_floor
        self.jump_start_floor = landed_floor

        if landed_floor > self.highest_floor:
            self.highest_floor = landed_floor

    def draw(self, surface, font):
        if self.sprite_right:
            p_surf = self.sprite_right if self.facing_right else self.sprite_left
            if self.angle != 0:
                p_surf = pygame.transform.rotate(p_surf, self.angle)
            rot_rect = p_surf.get_rect(center=self.rect.center)
            surface.blit(p_surf, rot_rect.topleft)
        else:
            is_fast = abs(self.vel.x) > COMBO_SPEED_THRESHOLD
            base_color = (255, 215, 0) if is_fast else (50, 200, 255)

            surf_w, surf_h = 64, 64
            p_surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
            bx, by = 12, 12
            bw, bh = int(self.rect.width), int(self.rect.height)

            pygame.draw.rect(p_surf, base_color, (bx, by, bw, bh), border_radius=6)

            eye_offset = 4 if self.facing_right else -4
            pygame.draw.rect(p_surf, (25, 25, 40), (bx + 8 + eye_offset, by + 12, bw - 16, 7), border_radius=2)

            if self.combo_timer > 0:
                pygame.draw.rect(p_surf, (255, 60, 60), (bx, by, bw, bh), 3, border_radius=6)

            cap_main = (220, 40, 50)
            cap_visor = (175, 25, 35)
            pygame.draw.rect(p_surf, cap_main, (bx - 2, by - 7, bw + 4, 12), border_radius=5)
            pygame.draw.circle(p_surf, (245, 245, 255), (bx + bw // 2, by - 9), 4)
            if self.facing_right:
                pygame.draw.rect(p_surf, cap_visor, (bx + bw // 2, by - 1, bw // 2 + 11, 5), border_radius=2)
            else:
                pygame.draw.rect(p_surf, cap_visor, (bx - 11, by - 1, bw // 2 + 11, 5), border_radius=2)

            if self.angle != 0:
                p_surf = pygame.transform.rotate(p_surf, self.angle)

            rot_rect = p_surf.get_rect(center=self.rect.center)
            surface.blit(p_surf, rot_rect.topleft)

        if self.combo_timer > 0:
            c_tag = font.render(f"COMBO x{self.combo_floors}!", True, (255, 230, 60))
            surface.blit(c_tag, (self.rect.centerx - c_tag.get_width() // 2, self.rect.top - 28))