# main.py
import pygame
import sys
from settings import *
from player import Player
from level import Level
from ghosts import Ghost
from sounds import SoundManager
from arcade_api import ArcadeApiClient


class Game:
    def __init__(self):
        pygame.init()
        self.sounds = SoundManager()
        self.arcade_api = ArcadeApiClient()

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.board_surface = pygame.Surface((WIDTH, HEIGHT))

        pygame.display.set_caption("Pac-Man w Pygame-CE")
        self.clock = pygame.time.Clock()
        self.running = True

        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_big = pygame.font.SysFont("Arial", 56, bold=True)

        self.waiting_for_continue = False
        self.continue_requested = False

        self.mode_schedule = [
            (7 * FPS, "scatter"),
            (20 * FPS, "chase"),
            (7 * FPS, "scatter"),
            (20 * FPS, "chase"),
            (5 * FPS, "scatter"),
            (999999, "chase")
        ]

        self.reset_game()
        self.start_round_with_credit()

    def reset_game(self):
        self.level_num = 1
        self.lives = 3
        self.load_level(keep_score=False)

    def load_level(self, keep_score=False):
        old_score = self.player.score if keep_score else 0

        self.level = Level("map.txt", "maze.png")
        self.player = Player(14, 23)
        self.player.score = old_score

        # Skalowanie trudności co poziom
        ghost_speed = min(1.8 + (self.level_num - 1) * 0.15, 2.4)
        self.frightened_duration = max(7 - (self.level_num - 1), 2) * FPS

        self.blinky = Ghost(13, 14, (255, 0, 0), 0, "blinky")
        self.pinky = Ghost(14, 14, (255, 184, 255), 100, "pinky")
        self.inky = Ghost(12, 14, (0, 255, 255), 300, "inky")
        self.clyde = Ghost(15, 14, (255, 184, 82), 500, "clyde")

        self.ghosts = [self.blinky, self.pinky, self.inky, self.clyde]
        for ghost in self.ghosts:
            ghost.speed = ghost_speed

        self.current_phase = 0
        self.mode_timer = 0
        self.ghost_mode = "scatter"
        self.ghost_eat_combo = 0

        self.respawn_timer = int(1.5 * FPS)
        self.game_over = False

    def reset_positions(self):
        current_score = self.player.score
        self.player = Player(14, 23)
        self.player.score = current_score

        for ghost in self.ghosts:
            ghost.respawn()

        self.current_phase = 0
        self.mode_timer = 0
        self.ghost_mode = "scatter"
        self.ghost_eat_combo = 0
        self.respawn_timer = int(1.5 * FPS)

    def start_round_with_credit(self):
        if self.arcade_api.spend_credit(1):
            self.waiting_for_continue = False
            self.continue_requested = False
            self.reset_game()
        else:
            self.request_launcher_continue()

    def request_launcher_continue(self):
        if self.continue_requested:
            return
        self.game_over = True
        self.waiting_for_continue = True
        self.continue_requested = True
        self.arcade_api.request_continue(max_credits=0)

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_SPACE and not self.waiting_for_continue:
                        self.start_round_with_credit()
                else:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.player.next_direction = pygame.math.Vector2(UP)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.player.next_direction = pygame.math.Vector2(DOWN)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.player.next_direction = pygame.math.Vector2(LEFT)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.player.next_direction = pygame.math.Vector2(RIGHT)

    def update(self):
        if self.waiting_for_continue and self.arcade_api.consume_continue_granted():
            self.start_round_with_credit()
            return

        if not self.game_over:
            if self.respawn_timer > 0:
                self.respawn_timer -= 1
                return

            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                self.player.next_direction = pygame.math.Vector2(UP)
            elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.player.next_direction = pygame.math.Vector2(DOWN)
            elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.player.next_direction = pygame.math.Vector2(LEFT)
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.player.next_direction = pygame.math.Vector2(RIGHT)

            any_frightened = any(g.frightened_timer > 0 for g in self.ghosts)
            if not any_frightened:
                self.mode_timer += 1
                duration, mode = self.mode_schedule[self.current_phase]
                if self.mode_timer >= duration:
                    self.mode_timer = 0
                    self.current_phase += 1
                    new_mode = self.mode_schedule[self.current_phase][1]

                    if new_mode != self.ghost_mode:
                        self.ghost_mode = new_mode
                        for ghost in self.ghosts:
                            if new_mode != self.ghost_mode:
                                self.ghost_mode = new_mode
                                for ghost in self.ghosts:
                                    ghost.reverse_direction()

            pellets_before = len(self.level.pellets)

            ate_power = self.player.update(
                self.level.walls,
                self.level.doors,
                self.level.pellets,
                self.level.power_pellets
            )

            if len(self.level.pellets) < pellets_before:
                self.sounds.play_waka()

            if ate_power:
                self.sounds.play_power()
                self.ghost_eat_combo = 0
                for ghost in self.ghosts:
                    ghost.make_frightened(self.frightened_duration)

            for ghost in self.ghosts:
                ghost.update(
                    self.level.walls,
                    self.level.doors,
                    self.player.score,
                    self.player,
                    self.blinky,
                    self.ghost_mode
                )

                if self.player.rect.colliderect(ghost.rect):
                    if ghost.frightened_timer > 0:
                        self.sounds.play_eat_ghost()
                        self.ghost_eat_combo += 1
                        self.player.score += 200 * (2 ** (self.ghost_eat_combo - 1))
                        ghost.respawn()
                    else:
                        self.sounds.play_death()
                        self.lives -= 1
                        if self.lives > 0:
                            self.reset_positions()
                        else:
                            self.game_over = True
                        break

            if len(self.level.pellets) == 0 and len(self.level.power_pellets) == 0:
                self.level_num += 1
                self.load_level(keep_score=True)

    def draw(self):
        self.screen.fill(BLACK)

        self.board_surface.fill(BLACK)
        self.level.draw(self.board_surface)
        self.player.draw(self.board_surface)

        for ghost in self.ghosts:
            ghost.draw(self.board_surface)

        self.screen.blit(self.board_surface, (OFFSET_X, OFFSET_Y))
        pygame.draw.rect(self.screen, BLUE, (OFFSET_X - 2, OFFSET_Y - 2, WIDTH + 4, HEIGHT + 4), 2)

        score_text = self.font.render(f"WYNIK: {self.player.score}", True, WHITE)
        self.screen.blit(score_text, (40, 40))

        mode_str = "POŚCIG (CHASE)" if self.ghost_mode == "chase" else "ROZPROSZENIE (SCATTER)"
        mode_color = (255, 80, 80) if self.ghost_mode == "chase" else (100, 255, 100)
        mode_text = self.font_small.render(f"TRYB: {mode_str}", True, mode_color)
        self.screen.blit(mode_text, (40, 80))

        level_text = self.font.render(f"POZIOM: {self.level_num}", True, YELLOW)
        self.screen.blit(level_text, (40, 120))

        lives_label = self.font_small.render("ŻYCIA:", True, WHITE)
        self.screen.blit(lives_label, (40, 170))
        for i in range(self.lives):
            lx = 52 + i * 32
            ly = 212
            pygame.draw.circle(self.screen, YELLOW, (lx, ly), 11)
            pygame.draw.polygon(self.screen, BLACK, [(lx, ly), (lx + 12, ly - 6), (lx + 12, ly + 6)])

        if not self.game_over and self.respawn_timer > 0:
            ready_text = self.font.render("GOTOWY!", True, YELLOW)
            ready_rect = ready_text.get_rect(center=(OFFSET_X + WIDTH // 2, OFFSET_Y + 17 * CELL_SIZE + CELL_SIZE // 2))
            pygame.draw.rect(self.screen, BLACK, ready_rect.inflate(16, 8))
            self.screen.blit(ready_text, ready_rect)

        if self.game_over:
            if self.waiting_for_continue:
                text_str = "BRAK KREDYTÓW"
                sub_str = "Wrzuć monetę, aby grać dalej"
                color = YELLOW
            else:
                text_str = "GAME OVER"
                sub_str = "CZERWONY PRZYCISK aby zagrać ponownie"
                color = (255, 0, 0)

            text = self.font_big.render(text_str, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))

            restart_text = self.font.render(sub_str, True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 35))

            bg_rect = text_rect.union(restart_rect).inflate(40, 40)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            pygame.draw.rect(self.screen, color, bg_rect, 3)

            self.screen.blit(text, text_rect)
            self.screen.blit(restart_text, restart_rect)

        pygame.display.flip()

    def run(self):
        while self.running:
            self.events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        self.arcade_api.close()
        pygame.quit()
        sys.exit()


if __name__ == '__main__':
    game = Game()
    game.run()