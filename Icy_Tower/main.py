import pygame
import sys
from settings import (
    GAME_WIDTH, GAME_HEIGHT, SIDEBAR_WIDTH, TOWER_WIDTH,
    WALL_WIDTH, TOWER_LEFT, TOWER_RIGHT, FPS, HURRY_INTERVAL, START_FLOOR
)
from entities import spawn_platform, get_theme
# [TEXTURES] Odkomentuj poniższą linię po odkomentowaniu pliku textures.py:
from textures import draw_tiled_background, draw_tiled_walls
from player import Player
from ui import draw_sidebar, draw_game_over_modal
from highscore import load_highscores, save_highscore
from arcade_api import ArcadeApiClient


def reset_game():
    player = Player()
    player.current_floor = START_FLOOR
    player.highest_floor = START_FLOOR
    player.jump_start_floor = START_FLOOR

    platforms = []
    particles = []
    current_floor = START_FLOOR
    for i in range(10):
        platforms.append(spawn_platform(GAME_HEIGHT - 40 - i * 85, current_floor))
        current_floor += 1
    return player, platforms, particles, current_floor, False, 0, 1, 0



def main():
    pygame.init()
    arcade_api = ArcadeApiClient()

    info = pygame.display.Info()
    MONITOR_W, MONITOR_H = info.current_w, info.current_h

    fullscreen = True
    screen = pygame.display.set_mode((MONITOR_W, MONITOR_H), pygame.FULLSCREEN)
    pygame.display.set_caption("Pygame-CE Tower")

    game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 16, bold=True)
    ui_font = pygame.font.SysFont("consolas", 28, bold=True)

    highscores = load_highscores()
    player, platforms, particles, current_floor, game_over, hurry_timer, speed_level, hurry_msg_timer = reset_game()

    waiting_for_continue = False
    # [TEXTURES] Odkomentuj poniższą zmienną, żeby tło i ściany przewijały się płynnie z wieżą:
    total_scroll = 0.0

    def try_start_round():
        """Pobiera 1 kredyt za 1 życie. Jeśli brak kredytów, prosi launcher o monetę."""
        nonlocal player, platforms, particles, current_floor, game_over
        nonlocal hurry_timer, speed_level, hurry_msg_timer, waiting_for_continue
        # [TEXTURES] Dodaj też do nonlocal:
        nonlocal total_scroll

        if arcade_api.spend_credit(1):
            player, platforms, particles, current_floor, game_over, hurry_timer, speed_level, hurry_msg_timer = reset_game()
            waiting_for_continue = False
            # [TEXTURES] Reset przewijania tekstur przy nowej rundzie:
            total_scroll = 0.0
        else:
            game_over = True
            if not waiting_for_continue:
                waiting_for_continue = True
                arcade_api.request_continue(max_credits=0)

    # Pierwsze uruchomienie od razu pobiera 1 kredyt za pierwsze życie
    try_start_round()

    def quit_game():
        arcade_api.stop()
        pygame.quit()
        sys.exit()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_game()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    quit_game()
                if event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((MONITOR_W, MONITOR_H), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT), pygame.RESIZABLE)

                if not game_over and event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    player.queue_jump()

                if game_over and not waiting_for_continue and event.key == pygame.K_r:
                    try_start_round()

        # Obsługa odpowiedzi z launchera (wrzucenie monety / anulowanie)
        if waiting_for_continue:
            if arcade_api.consume_continue_granted():
                try_start_round()
            elif arcade_api.consume_continue_rejected():
                waiting_for_continue = False

        if not game_over:
            player.handle_movement()
            prev_bottom = player.rect.bottom
            player.apply_physics()
            player.update_combo(particles)

            for plat in platforms:
                plat.update(particles)

            if player.on_ground and player.current_platform:
                plat = player.current_platform
                if plat.moving and not plat.broken:
                    player.rect.x += plat.dx
                    if player.rect.left < TOWER_LEFT:
                        player.rect.left = TOWER_LEFT
                    elif player.rect.right > TOWER_RIGHT:
                        player.rect.right = TOWER_RIGHT

                if plat.broken or player.rect.right <= plat.rect.left or player.rect.left >= plat.rect.right:
                    player.on_ground = False
                    player.current_platform = None
                else:
                    player.rect.bottom = plat.rect.top
                    player.vel.y = 0

            if not player.on_ground and player.vel.y > 0:
                for plat in platforms:
                    if not plat.broken and player.rect.colliderect(plat.rect) and prev_bottom <= plat.rect.top + 8:
                        player.rect.bottom = plat.rect.top
                        player.vel.y = 0
                        player.on_land(plat)
                        break

            scroll = 0
            if player.rect.top < GAME_HEIGHT * 0.35:
                scroll = (GAME_HEIGHT * 0.35) - player.rect.top

            if player.highest_floor >= 5:
                hurry_timer += 1
                if hurry_timer >= HURRY_INTERVAL:
                    hurry_timer = 0
                    speed_level += 1
                    hurry_msg_timer = 90

                auto_scroll_speed = 0.8 + (speed_level * 0.45)
                scroll = max(scroll, auto_scroll_speed)

            if hurry_msg_timer > 0:
                hurry_msg_timer -= 1

            if scroll > 0:
                player.rect.y += scroll
                for plat in platforms:
                    plat.rect.y += scroll
                # [TEXTURES] Przesuwanie tekstur ścian i tła razem ze scrollem:
                total_scroll += scroll

            for part in particles:
                part.update(scroll)
            particles = [pt for pt in particles if pt.life > 0]

            platforms = [p for p in platforms if p.rect.top < GAME_HEIGHT and not p.broken]
            while len(platforms) < 12:
                highest_y = min(p.rect.y for p in platforms)
                platforms.append(spawn_platform(highest_y - 85, current_floor))
                current_floor += 1

            if player.rect.top > GAME_HEIGHT:
                player.finish_combo()
                final_score = player.highest_floor * 10 + player.total_score
                highscores = save_highscore(final_score, player.highest_floor)
                game_over = True

        # --- RYSOWANIE ---
        current_theme = get_theme(player.highest_floor)
        game_surface.fill(current_theme["bg"])

        # [TEXTURES] Odkomentuj poniższy blok (i usuń/zakomentuj 2 linie pygame.draw.rect pod nim):
        draw_tiled_background(game_surface, player.highest_floor, scroll_offset=total_scroll, parallax=0.5)
        if not draw_tiled_walls(game_surface, player.highest_floor, scroll_offset=total_scroll):
            pygame.draw.rect(game_surface, current_theme["wall"], (SIDEBAR_WIDTH, 0, WALL_WIDTH, GAME_HEIGHT))
            pygame.draw.rect(game_surface, current_theme["wall"], (GAME_WIDTH - WALL_WIDTH, 0, WALL_WIDTH, GAME_HEIGHT))

        # pygame.draw.rect(game_surface, current_theme["wall"], (SIDEBAR_WIDTH, 0, WALL_WIDTH, GAME_HEIGHT))
        # pygame.draw.rect(game_surface, current_theme["wall"], (GAME_WIDTH - WALL_WIDTH, 0, WALL_WIDTH, GAME_HEIGHT))

        for plat in platforms:
            plat.draw(game_surface, font)
        for part in particles:
            part.draw(game_surface)
        player.draw(game_surface, font)

        if hurry_msg_timer > 0:
            h_surf = ui_font.render("HURRY UP!", True, (255, 220, 50))
            tower_center_x = SIDEBAR_WIDTH + TOWER_WIDTH // 2
            game_surface.blit(h_surf, (tower_center_x - h_surf.get_width() // 2, 120))

        draw_sidebar(game_surface, player, hurry_timer, HURRY_INTERVAL, speed_level, highscores, font, ui_font)

        if game_over:
            draw_game_over_modal(game_surface, player, highscores, font, ui_font, waiting_for_continue)

        # --- SKALOWANIE NA MONITOR ---
        win_w, win_h = screen.get_size()
        scale = min(win_w / GAME_WIDTH, win_h / GAME_HEIGHT)
        scaled_w, scaled_h = int(GAME_WIDTH * scale), int(GAME_HEIGHT * scale)
        offset_x, offset_y = (win_w - scaled_w) // 2, (win_h - scaled_h) // 2

        screen.fill((10, 10, 15))
        scaled_game = pygame.transform.smoothscale(game_surface, (scaled_w, scaled_h))
        screen.blit(scaled_game, (offset_x, offset_y))
        pygame.draw.rect(screen, (80, 80, 100), (offset_x, offset_y, scaled_w, scaled_h), 2)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()