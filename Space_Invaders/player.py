# player.py
import pygame
from settings import (
    ARENA_LEFT, ARENA_WIDTH, PLAY_LEFT, PLAY_RIGHT, PLAYER_Y,
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED, PLAYER_SHOOT_COOLDOWN,
    PLAYER_BULLET_SPEED, NEON_GREEN, NEON_CYAN, WHITE
)
from entities import Bullet, PLAYER_PATTERN, build_sprite


class Player:
    def __init__(self):
        self.sprite = build_sprite(PLAYER_PATTERN, NEON_GREEN, scale=4)
        w, h = self.sprite.get_size()
        self.rect = pygame.Rect(0, 0, w, h)
        self.reset_position()

        self.speed = PLAYER_SPEED
        self.shoot_cooldown = 0
        self.invuln_timer = 0
        self.muzzle_flash = 0

    def reset_position(self):
        center_x = ARENA_LEFT + ARENA_WIDTH // 2
        self.rect.center = (center_x, PLAYER_Y)

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed

        if self.rect.left < PLAY_LEFT:
            self.rect.left = PLAY_LEFT
        elif self.rect.right > PLAY_RIGHT:
            self.rect.right = PLAY_RIGHT

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.invuln_timer > 0:
            self.invuln_timer -= 1
        if self.muzzle_flash > 0:
            self.muzzle_flash -= 1

    def can_shoot(self, active_player_bullets, max_bullets):
        return self.shoot_cooldown == 0 and active_player_bullets < max_bullets

    def shoot(self):
        self.shoot_cooldown = PLAYER_SHOOT_COOLDOWN
        self.muzzle_flash = 4
        return Bullet(self.rect.centerx, self.rect.top - 2, -PLAYER_BULLET_SPEED, is_player=True)

    def draw(self, surface):
        if self.invuln_timer > 0 and (self.invuln_timer // 4) % 2 == 0:
            return

        surface.blit(self.sprite, self.rect.topleft)
        # Delikatny akcent na rdzeniu działa
        pygame.draw.rect(
            surface,
            NEON_CYAN,
            (self.rect.centerx - 4, self.rect.top + 14, 8, 6),
        )
        if self.muzzle_flash > 0:
            pygame.draw.circle(surface, WHITE, (self.rect.centerx, self.rect.top - 3), 5)
            pygame.draw.circle(surface, NEON_CYAN, (self.rect.centerx, self.rect.top - 3), 3)
