import pygame
import math
from settings import SIDEBAR_WIDTH, TOWER_WIDTH, GAME_HEIGHT
from entities import get_theme


def draw_sidebar(surface, player, hurry_timer, hurry_max, speed_level, highscores, font, ui_font):
    pygame.draw.rect(surface, (35, 30, 45), (0, 0, SIDEBAR_WIDTH, GAME_HEIGHT))
    pygame.draw.line(surface, (90, 85, 110), (SIDEBAR_WIDTH - 2, 0), (SIDEBAR_WIDTH - 2, GAME_HEIGHT), 4)

    # 1. ZEGAR
    clock_center = (SIDEBAR_WIDTH // 2, 85)
    clock_radius = 50
    pygame.draw.circle(surface, (235, 230, 210), clock_center, clock_radius)
    pygame.draw.circle(surface, (180, 140, 60), clock_center, clock_radius, 6)

    progress = hurry_timer / hurry_max
    angle = -math.pi / 2 + (progress * 2 * math.pi)
    hand_x = clock_center[0] + int(math.cos(angle) * (clock_radius - 12))
    hand_y = clock_center[1] + int(math.sin(angle) * (clock_radius - 12))
    pygame.draw.line(surface, (200, 40, 40), clock_center, (hand_x, hand_y), 4)
    pygame.draw.circle(surface, (40, 40, 40), clock_center, 5)

    lvl_txt = font.render(f"TEMPO: x{speed_level}", True, (255, 200, 80))
    surface.blit(lvl_txt, (SIDEBAR_WIDTH // 2 - lvl_txt.get_width() // 2, 145))

    # Nazwa aktualnego motywu (co 100 pięter)
    theme_name = get_theme(player.highest_floor)["name"]
    th_txt = font.render(f"STREFA: {theme_name}", True, (160, 210, 255))
    surface.blit(th_txt, (SIDEBAR_WIDTH // 2 - th_txt.get_width() // 2, 170))

    # 2. PASEK COMBO
    bar_x, bar_y, bar_w, bar_h = 70, 210, 60, 240
    pygame.draw.rect(surface, (20, 20, 25), (bar_x, bar_y, bar_w, bar_h), border_radius=8)

    if player.combo_timer > 0:
        fill_ratio = player.combo_timer / player.MAX_COMBO_TIME
        fill_h = int(bar_h * fill_ratio)
        pygame.draw.rect(
            surface, (255, 90, 30),
            (bar_x, bar_y + bar_h - fill_h, bar_w, fill_h),
            border_radius=8
        )
        c_txt = ui_font.render(f"{player.combo_floors}", True, (255, 255, 255))
        surface.blit(c_txt, (SIDEBAR_WIDTH // 2 - c_txt.get_width() // 2, bar_y + bar_h // 2 - 15))

    pygame.draw.rect(surface, (140, 140, 160), (bar_x, bar_y, bar_w, bar_h), 3, border_radius=8)
    combo_label = font.render("COMBO METER", True, (200, 200, 220))
    surface.blit(combo_label, (SIDEBAR_WIDTH // 2 - combo_label.get_width() // 2, bar_y + bar_h + 8))

    if player.last_combo_text_timer > 0:
        pop_txt = font.render(player.last_combo_text, True, (100, 255, 120))
        surface.blit(pop_txt, (SIDEBAR_WIDTH // 2 - pop_txt.get_width() // 2, bar_y + bar_h + 30))

    # 3. WYNIKI I REKORD
    total_pts = player.highest_floor * 10 + player.total_score
    best_score = max([total_pts] + [s["score"] for s in highscores])

    fl_label = font.render("PIĘTRO:", True, (170, 170, 190))
    fl_val = ui_font.render(str(player.highest_floor), True, (255, 255, 255))
    surface.blit(fl_label, (20, 520))
    surface.blit(fl_val, (20, 540))

    sc_label = font.render("PUNKTY:", True, (170, 170, 190))
    sc_val = ui_font.render(str(total_pts), True, (255, 215, 0))
    surface.blit(sc_label, (20, 600))
    surface.blit(sc_val, (20, 620))

    hi_label = font.render("REKORD:", True, (255, 140, 140))
    hi_val = ui_font.render(str(best_score), True, (255, 100, 100))
    surface.blit(hi_label, (20, 680))
    surface.blit(hi_val, (20, 700))


def draw_game_over_modal(surface, player, highscores, font, ui_font):
    """Rysuje tabelę TOP 5 wyników na środku ekranu po upadku."""
    tower_center_x = SIDEBAR_WIDTH + TOWER_WIDTH // 2
    box_w, box_h = 420, 360
    box_x = tower_center_x - box_w // 2
    box_y = GAME_HEIGHT // 2 - box_h // 2

    # Półprzezroczyste tło tabeli
    pygame.draw.rect(surface, (20, 20, 32), (box_x, box_y, box_w, box_h), border_radius=12)
    pygame.draw.rect(surface, (220, 180, 60), (box_x, box_y, box_w, box_h), 3, border_radius=12)

    title = ui_font.render("KONIEC GRY!", True, (255, 85, 85))
    surface.blit(title, (tower_center_x - title.get_width() // 2, box_y + 20))

    sub = font.render("--- TABELA REKORDÓW (TOP 5) ---", True, (255, 215, 0))
    surface.blit(sub, (tower_center_x - sub.get_width() // 2, box_y + 65))

    current_total = player.highest_floor * 10 + player.total_score
    highlighted = False

    for i, entry in enumerate(highscores):
        y_pos = box_y + 105 + i * 36
        # Podświetlamy na zielono nasz właśnie wbity wynik
        if not highlighted and entry["score"] == current_total and entry["floor"] == player.highest_floor:
            color = (100, 255, 120)
            highlighted = True
        else:
            color = (230, 230, 240)

        row_str = f"{i + 1}.  {entry['score']:>7} pkt   (piętro {entry['floor']})"
        row_surf = font.render(row_str, True, color)
        surface.blit(row_surf, (box_x + 55, y_pos))

    restart_txt = font.render("Wciśnij [R], aby zagrać ponownie", True, (180, 200, 255))
    surface.blit(restart_txt, (tower_center_x - restart_txt.get_width() // 2, box_y + box_h - 40))