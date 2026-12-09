# main.py
import random
import sys
import pygame

from settings import (
    GAME_WIDTH, GAME_HEIGHT, ARENA_LEFT, ARENA_RIGHT, ARENA_WIDTH,
    PLAY_LEFT, PLAY_RIGHT, GROUND_Y, FPS,
    MAX_PLAYER_BULLETS, STARTING_LIVES, EXTRA_LIFE_SCORE,
    INVADER_ROWS, INVADER_COLS, INVADER_STEP_X, INVADER_DROP_DISTANCE,
    ENEMY_BULLET_SPEED_BASE, UFO_MIN_INTERVAL, UFO_MAX_INTERVAL,
    NEON_GREEN, NEON_RED, NEON_YELLOW, NEON_CYAN, WHITE
)
from entities import (
    Star, Bullet, UFO, FloatingText,
    get_sector, spawn_invader_wave, spawn_bunkers, spawn_explosion
)
from player import Player
from ui import draw_sidebar, draw_ready_banner, draw_game_over_modal
from highscore import load_highscores, save_highscore
from sounds import SoundManager
from arcade_api import ArcadeApiClient


class Game:
    def __init__(self):
        pygame.init()
        self.sounds = SoundManager()
        self.arcade_api = ArcadeApiClient()

        info = pygame.display.Info()
        self.monitor_w = info.current_w or GAME_WIDTH
        self.monitor_h = info.current_h or GAME_HEIGHT

        self.fullscreen = True
        self.screen = pygame.display.set_mode((self.monitor_w, self.monitor_h), pygame.FULLSCREEN)
        pygame.display.set_caption("Space Invaders w Pygame-CE")

        self.game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        font_stack = "consolas,dejavusansmono,liberationmono,monospace"
        self.small_font = pygame.font.SysFont(font_stack, 14, bold=True)
        self.font = pygame.font.SysFont(font_stack, 16, bold=True)
        self.ui_font = pygame.font.SysFont(font_stack, 28, bold=True)

        self.stars = [Star() for _ in range(95)]
        self.highscores = load_highscores()
        self.waiting_for_continue = False

        self.reset_state()
        self.try_start_round()

    def reset_state(self):
        self.score = 0
        self.wave = 1
        self.lives = STARTING_LIVES
        self.next_extra_life_score = EXTRA_LIFE_SCORE
        self.game_over = False
        self.game_over_cooldown = 0
        self.score_saved = False

        self.player = Player()
        self.bunkers = spawn_bunkers()
        self.particles = []
        self.floating_texts = []
        self.player_bullets = []
        self.enemy_bullets = []

        self.ufo = None
        self.ufo_spawn_timer = random.randint(UFO_MIN_INTERVAL, UFO_MAX_INTERVAL)

        self.ready_timer = int(1.4 * FPS)
        self.ready_message = "GOTOWY!"
        self.setup_wave(keep_bunkers=False)

    def setup_wave(self, keep_bunkers=False):
        self.invaders = spawn_invader_wave(self.wave)
        if not keep_bunkers:
            self.bunkers = spawn_bunkers()
        self.invader_dir = 1
        self.invader_anim = 0
        self.march_timer = 0
        self.enemy_shoot_timer = max(25, 65 - self.wave * 5)
        self.player_bullets.clear()
        self.enemy_bullets.clear()
        self.ufo = None
        self.ufo_spawn_timer = random.randint(UFO_MIN_INTERVAL, UFO_MAX_INTERVAL)

    def try_start_round(self):
        if self.arcade_api.spend_credit(1):
            self.reset_state()
            self.waiting_for_continue = False
        else:
            self.game_over = True
            if not self.waiting_for_continue:
                self.waiting_for_continue = True
                self.arcade_api.request_continue(max_credits=0)

    def trigger_game_over(self):
        if not self.game_over:
            self.game_over = True
            self.game_over_cooldown = int(0.8 * FPS)
            self.sounds.play_game_over()
        if not self.score_saved:
            self.highscores = save_highscore(self.score, self.wave)
            self.score_saved = True

    def add_score(self, points, popup_x=None, popup_y=None, popup_color=NEON_YELLOW):
        self.score += points
        if popup_x is not None and popup_y is not None:
            self.floating_texts.append(FloatingText(popup_x, popup_y, f"+{points}", popup_color))

        if self.score >= self.next_extra_life_score:
            self.next_extra_life_score += 3000
            if self.lives < 5:
                self.lives += 1
                self.sounds.play_extra_life()
                self.floating_texts.append(
                    FloatingText(ARENA_LEFT + ARENA_WIDTH // 2, self.player.rect.top - 24, "DODATKOWE ŻYCIE!", NEON_GREEN, 90)
                )

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_F11:
                    self.fullscreen = not self.fullscreen
                    if self.fullscreen:
                        self.screen = pygame.display.set_mode((self.monitor_w, self.monitor_h), pygame.FULLSCREEN)
                    else:
                        self.screen = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT), pygame.RESIZABLE)
                elif self.game_over and not self.waiting_for_continue and self.game_over_cooldown == 0:
                    if event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN):
                        self.try_start_round()
                elif not self.game_over and self.ready_timer == 0:
                    if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                        self._try_player_shoot()

    def _try_player_shoot(self):
        if self.player.can_shoot(len(self.player_bullets), MAX_PLAYER_BULLETS):
            self.player_bullets.append(self.player.shoot())
            self.sounds.play_shoot()

    def _get_march_interval(self):
        total = INVADER_ROWS * INVADER_COLS
        alive = max(1, len(self.invaders))
        ratio = (alive - 1) / max(1, total - 1)
        base_slow = max(14, 40 - (self.wave - 1) * 3)
        base_fast = max(3, 5 - (self.wave - 1) // 3)
        return int(base_fast + (base_slow - base_fast) * (ratio ** 1.35))

    def _update_invaders(self):
        if not self.invaders:
            return

        self.march_timer += 1
        if self.march_timer < self._get_march_interval():
            return

        self.march_timer = 0
        self.invader_anim = 1 - self.invader_anim
        self.sounds.play_march()

        step = INVADER_STEP_X * self.invader_dir
        hit_edge = False
        for inv in self.invaders:
            next_left = inv.rect.left + step
            next_right = inv.rect.right + step
            if next_left < PLAY_LEFT or next_right > PLAY_RIGHT:
                hit_edge = True
                break

        if hit_edge:
            self.invader_dir *= -1
            for inv in self.invaders:
                inv.rect.y += INVADER_DROP_DISTANCE
        else:
            for inv in self.invaders:
                inv.rect.x += step

        for inv in self.invaders:
            for bunker in self.bunkers:
                bunker.erode_by_rect(inv.rect)
            if inv.rect.bottom >= self.player.rect.top:
                spawn_explosion(self.particles, self.player.rect.centerx, self.player.rect.centery, NEON_RED, count=24, speed_scale=1.3)
                self.lives = 0
                self.trigger_game_over()
                return

    def _update_enemy_shooting(self):
        if not self.invaders:
            return

        self.enemy_shoot_timer -= 1
        if self.enemy_shoot_timer > 0:
            return

        max_enemy_bullets = min(6, 2 + (self.wave + 1) // 2)
        if len(self.enemy_bullets) < max_enemy_bullets:
            bottom_by_col = {}
            for inv in self.invaders:
                if inv.col not in bottom_by_col or inv.row > bottom_by_col[inv.col].row:
                    bottom_by_col[inv.col] = inv

            shooters = list(bottom_by_col.values())
            if random.random() < 0.35:
                shooter = min(shooters, key=lambda i: abs(i.rect.centerx - self.player.rect.centerx))
            else:
                shooter = random.choice(shooters)

            style = random.choice(["zigzag", "plunger", "rolling"])
            speed = min(7.2, ENEMY_BULLET_SPEED_BASE + (self.wave - 1) * 0.35)
            self.enemy_bullets.append(
                Bullet(shooter.rect.centerx, shooter.rect.bottom + 2, speed, is_player=False, style=style)
            )

        min_cd = max(16, 42 - self.wave * 3)
        max_cd = max(28, 72 - self.wave * 4)
        self.enemy_shoot_timer = random.randint(min_cd, max_cd)

    def _update_ufo(self):
        if self.ufo is None:
            self.ufo_spawn_timer -= 1
            if self.ufo_spawn_timer <= 0 and len(self.invaders) >= 6:
                direction = random.choice([-1, 1])
                self.ufo = UFO(direction)
                self.ufo_spawn_timer = random.randint(UFO_MIN_INTERVAL, UFO_MAX_INTERVAL)
        else:
            self.ufo.update()
            if self.ufo.ping_timer % 18 == 1:
                self.sounds.play_ufo_ping()
            if self.ufo.is_offscreen():
                self.ufo = None

    def _update_bullets_and_collisions(self):
        # Pociski gracza
        active_p_bullets = []
        for bullet in self.player_bullets:
            bullet.update()
            if bullet.rect.bottom < 0:
                continue

            if any(bunker.hit_by_bullet(bullet.rect, self.particles) for bunker in self.bunkers):
                continue

            shot_down = False
            for eb in list(self.enemy_bullets):
                if bullet.rect.colliderect(eb.rect):
                    self.enemy_bullets.remove(eb)
                    spawn_explosion(self.particles, bullet.rect.centerx, bullet.rect.centery, NEON_YELLOW, count=8, speed_scale=0.8)
                    shot_down = True
                    break
            if shot_down:
                continue

            if self.ufo and bullet.rect.colliderect(self.ufo.rect):
                self.sounds.play_ufo_hit()
                spawn_explosion(self.particles, self.ufo.rect.centerx, self.ufo.rect.centery, NEON_RED, count=22, speed_scale=1.2)
                self.add_score(self.ufo.points, self.ufo.rect.centerx, self.ufo.rect.centery, NEON_YELLOW)
                self.ufo = None
                continue

            hit_invader = None
            for inv in self.invaders:
                if bullet.rect.colliderect(inv.rect):
                    hit_invader = inv
                    break

            if hit_invader:
                self.invaders.remove(hit_invader)
                self.sounds.play_invader_hit()
                spawn_explosion(self.particles, hit_invader.rect.centerx, hit_invader.rect.centery, hit_invader.color, count=14)
                self.add_score(hit_invader.points, hit_invader.rect.centerx, hit_invader.rect.top, hit_invader.color)
                continue

            active_p_bullets.append(bullet)

        self.player_bullets = active_p_bullets

        # Pociski wrogów
        active_e_bullets = []
        for bullet in self.enemy_bullets:
            bullet.update()
            if bullet.rect.top > GROUND_Y:
                spawn_explosion(self.particles, bullet.rect.centerx, GROUND_Y, NEON_GREEN, count=5, speed_scale=0.5)
                continue

            if any(bunker.hit_by_bullet(bullet.rect, self.particles) for bunker in self.bunkers):
                continue

            if self.player.invuln_timer == 0 and bullet.rect.colliderect(self.player.rect):
                self._damage_player()
                continue

            active_e_bullets.append(bullet)

        self.enemy_bullets = active_e_bullets

    def _damage_player(self):
        self.sounds.play_player_hit()
        spawn_explosion(self.particles, self.player.rect.centerx, self.player.rect.centery, NEON_GREEN, count=22, speed_scale=1.2)
        spawn_explosion(self.particles, self.player.rect.centerx, self.player.rect.centery, NEON_YELLOW, count=10, speed_scale=0.9)

        self.lives -= 1
        self.enemy_bullets.clear()
        self.player_bullets.clear()

        if self.lives <= 0:
            self.trigger_game_over()
        else:
            self.player.reset_position()
            self.player.invuln_timer = int(2.0 * FPS)
            self.ready_timer = int(1.1 * FPS)
            self.ready_message = "GOTOWY!"

    def update(self):
        for star in self.stars:
            star.update()

        if self.waiting_for_continue:
            if self.arcade_api.consume_continue_granted():
                self.try_start_round()
            elif self.arcade_api.consume_continue_rejected():
                self.waiting_for_continue = False

        for part in self.particles:
            part.update()
        self.particles = [p for p in self.particles if p.life > 0]

        for ft in self.floating_texts:
            ft.update()
        self.floating_texts = [t for t in self.floating_texts if t.life > 0]

        if self.game_over:
            if self.game_over_cooldown > 0:
                self.game_over_cooldown -= 1
            return

        if self.ready_timer > 0:
            self.ready_timer -= 1
            return

        keys = pygame.key.get_pressed()
        self.player.update(keys)
        if keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]:
            self._try_player_shoot()

        self._update_invaders()
        if self.game_over:
            if self.game_over_cooldown > 0:
                self.game_over_cooldown -= 1
            return

        self._update_enemy_shooting()
        self._update_ufo()
        self._update_bullets_and_collisions()

        # Kolejna fala po wyczyszczeniu wszystkich najeźdźców
        if not self.invaders and not self.game_over:
            self.sounds.play_wave_clear()
            self.wave += 1
            self.setup_wave(keep_bunkers=False)
            self.player.reset_position()
            self.ready_timer = int(1.6 * FPS)
            self.ready_message = "FALA POKONANA!"

    def draw(self):
        sector = get_sector(self.wave)
        self.game_surface.fill(sector["bg"])

        # Gwiazdy tła
        for star in self.stars:
            star.draw(self.game_surface)

        # Linia obrony na dole areny
        pygame.draw.line(self.game_surface, NEON_GREEN, (PLAY_LEFT, GROUND_Y), (PLAY_RIGHT, GROUND_Y), 3)

        # Bunkry
        for bunker in self.bunkers:
            bunker.draw(self.game_surface)

        # Najeźdźcy i UFO
        for inv in self.invaders:
            inv.draw(self.game_surface, self.invader_anim)
        if self.ufo:
            self.ufo.draw(self.game_surface)

        # Pociski
        for bullet in self.player_bullets:
            bullet.draw(self.game_surface)
        for bullet in self.enemy_bullets:
            bullet.draw(self.game_surface)

        # Gracz
        if not self.game_over:
            self.player.draw(self.game_surface)

        # Cząsteczki i pływające punkty
        for part in self.particles:
            part.draw(self.game_surface)
        for ft in self.floating_texts:
            ft.draw(self.game_surface, self.font)

        # Panel boczny (HUD)
        draw_sidebar(
            self.game_surface,
            self.score,
            self.wave,
            self.lives,
            len(self.invaders),
            self.highscores,
            self.font,
            self.small_font,
            self.ui_font,
        )

        if not self.game_over and self.ready_timer > 0:
            draw_ready_banner(self.game_surface, self.wave, self.ready_message, self.font, self.ui_font)

        if self.game_over:
            draw_game_over_modal(
                self.game_surface,
                self.score,
                self.wave,
                self.highscores,
                self.font,
                self.ui_font,
                self.waiting_for_continue,
            )

        # Skalowanie z zachowaniem proporcji (jak w Icy_Tower)
        win_w, win_h = self.screen.get_size()
        scale = min(win_w / GAME_WIDTH, win_h / GAME_HEIGHT)
        scaled_w, scaled_h = int(GAME_WIDTH * scale), int(GAME_HEIGHT * scale)
        offset_x, offset_y = (win_w - scaled_w) // 2, (win_h - scaled_h) // 2

        self.screen.fill((8, 8, 14))
        scaled_game = pygame.transform.smoothscale(self.game_surface, (scaled_w, scaled_h))
        self.screen.blit(scaled_game, (offset_x, offset_y))
        pygame.draw.rect(self.screen, sector["border"], (offset_x, offset_y, scaled_w, scaled_h), 2)

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        self.arcade_api.stop()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
