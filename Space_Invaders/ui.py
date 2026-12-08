# ui.py
import pygame
from settings import (
    SIDEBAR_WIDTH, ARENA_LEFT, ARENA_WIDTH, GAME_HEIGHT,
    INVADER_ROWS, INVADER_COLS,
    NEON_GREEN, NEON_CYAN, NEON_MAGENTA, NEON_YELLOW, NEON_RED, WHITE
)
from entities import (
    SQUID_FRAMES, CRAB_FRAMES, OCTOPUS_FRAMES, UFO_PATTERN, PLAYER_PATTERN,
    build_sprite, get_sector
)

_ICON_CACHE = {}


def _get_icons():
    if not _ICON_CACHE:
        _ICON_CACHE["life"] = build_sprite(PLAYER_PATTERN, NEON_GREEN, scale=2)
        _ICON_CACHE["squid"] = build_sprite(SQUID_FRAMES[0], NEON_MAGENTA, scale=2)
        _ICON_CACHE["crab"] = build_sprite(CRAB_FRAMES[0], NEON_CYAN, scale=2)
        _ICON_CACHE["octopus"] = build_sprite(OCTOPUS_FRAMES[0], NEON_GREEN, scale=2)
        _ICON_CACHE["ufo"] = build_sprite(UFO_PATTERN, NEON_RED, scale=2)
    return _ICON_CACHE


def draw_sidebar(surface, score, wave, lives, invaders_left, highscores, font, small_font, ui_font):
    icons = _get_icons()
    sector = get_sector(wave)

    pygame.draw.rect(surface, (20, 20, 34), (0, 0, SIDEBAR_WIDTH, GAME_HEIGHT))
    pygame.draw.line(surface, sector["border"], (SIDEBAR_WIDTH - 2, 0), (SIDEBAR_WIDTH - 2, GAME_HEIGHT), 4)

    # 1. NAGŁÓWEK
    title_1 = ui_font.render("SPACE", True, NEON_CYAN)
    title_2 = ui_font.render("INVADERS", True, NEON_GREEN)
    surface.blit(title_1, (SIDEBAR_WIDTH // 2 - title_1.get_width() // 2, 22))
    surface.blit(title_2, (SIDEBAR_WIDTH // 2 - title_2.get_width() // 2, 52))
    pygame.draw.line(surface, (60, 65, 95), (18, 92), (SIDEBAR_WIDTH - 20, 92), 2)

    # 2. SEKTOR I FALA
    wave_lbl = small_font.render("FALA:", True, (170, 175, 200))
    wave_val = ui_font.render(str(wave), True, sector["accent"])
    surface.blit(wave_lbl, (20, 108))
    surface.blit(wave_val, (20, 128))

    sec_lbl = small_font.render(f"SEKTOR: {sector['name']}", True, sector["accent"])
    surface.blit(sec_lbl, (20, 166))

    # 3. PASEK POSTĘPU FALI / ZAGROŻENIA
    total_invaders = INVADER_ROWS * INVADER_COLS
    ratio = invaders_left / total_invaders if total_invaders > 0 else 0.0

    bar_x, bar_y, bar_w, bar_h = 20, 206, SIDEBAR_WIDTH - 42, 22
    pygame.draw.rect(surface, (12, 12, 20), (bar_x, bar_y, bar_w, bar_h), border_radius=5)

    fill_w = int(bar_w * ratio)
    if fill_w > 0:
        if ratio > 0.5:
            bar_color = NEON_GREEN
        elif ratio > 0.22:
            bar_color = NEON_YELLOW
        else:
            bar_color = NEON_RED
        pygame.draw.rect(surface, bar_color, (bar_x, bar_y, fill_w, bar_h), border_radius=5)

    pygame.draw.rect(surface, (110, 115, 145), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=5)
    inv_txt = small_font.render(f"WROGOWIE: {invaders_left}/{total_invaders}", True, (210, 215, 235))
    surface.blit(inv_txt, (20, 234))

    pygame.draw.line(surface, (60, 65, 95), (18, 266), (SIDEBAR_WIDTH - 20, 266), 2)

    # 4. WYNIK I REKORD
    best_score = max([score] + [s["score"] for s in highscores])

    sc_lbl = small_font.render("PUNKTY:", True, (170, 175, 200))
    sc_val = ui_font.render(str(score), True, NEON_YELLOW)
    surface.blit(sc_lbl, (20, 282))
    surface.blit(sc_val, (20, 302))

    hi_lbl = small_font.render("REKORD:", True, (255, 140, 140))
    hi_val = ui_font.render(str(best_score), True, NEON_RED)
    surface.blit(hi_lbl, (20, 348))
    surface.blit(hi_val, (20, 368))

    # 5. ŻYCIA
    lives_lbl = small_font.render("ŻYCIA:", True, (170, 175, 200))
    surface.blit(lives_lbl, (20, 418))
    life_icon = icons["life"]
    for i in range(lives):
        lx = 22 + (i % 5) * 34
        ly = 446 + (i // 5) * 24
        surface.blit(life_icon, (lx, ly))

    pygame.draw.line(surface, (60, 65, 95), (18, 492), (SIDEBAR_WIDTH - 20, 492), 2)

    # 6. LEGENDA PUNKTACJI (klasyk z automatu arcade)
    leg_title = small_font.render("TABELA PUNKTÓW", True, (180, 195, 225))
    surface.blit(leg_title, (SIDEBAR_WIDTH // 2 - leg_title.get_width() // 2, 506))

    legend_rows = [
        ("ufo", "= ??? PKT", NEON_RED),
        ("squid", "=  30 PKT", NEON_MAGENTA),
        ("crab", "=  20 PKT", NEON_CYAN),
        ("octopus", "=  10 PKT", NEON_GREEN),
    ]
    for idx, (key, label, col) in enumerate(legend_rows):
        y = 540 + idx * 38
        icon = icons[key]
        surface.blit(icon, (38 - icon.get_width() // 2, y + 10 - icon.get_height() // 2))
        txt = font.render(label, True, col)
        surface.blit(txt, (74, y + 1))

    # 7. STEROWANIE NA DOLE
    pygame.draw.line(surface, (60, 65, 95), (18, 706), (SIDEBAR_WIDTH - 20, 706), 2)
    ctrl_1 = small_font.render("RUCH:  ←/→ lub A/D", True, (145, 155, 180))
    ctrl_2 = small_font.render("STRZAŁ: SPACJA / ↑", True, (145, 155, 180))
    ctrl_3 = small_font.render("EKRAN: F11 | ESC", True, (120, 130, 155))
    surface.blit(ctrl_1, (16, 720))
    surface.blit(ctrl_2, (16, 742))
    surface.blit(ctrl_3, (16, 764))


def draw_ready_banner(surface, wave, message, font, ui_font):
    arena_center_x = ARENA_LEFT + ARENA_WIDTH // 2
    box_w, box_h = 340, 96
    box_x = arena_center_x - box_w // 2
    box_y = GAME_HEIGHT // 2 - box_h // 2

    pygame.draw.rect(surface, (14, 16, 28), (box_x, box_y, box_w, box_h), border_radius=10)
    pygame.draw.rect(surface, NEON_CYAN, (box_x, box_y, box_w, box_h), 3, border_radius=10)

    t1 = ui_font.render(message, True, NEON_YELLOW)
    t2 = font.render(f"FALA {wave} - PRZYGOTUJ SIĘ!", True, WHITE)
    surface.blit(t1, (arena_center_x - t1.get_width() // 2, box_y + 16))
    surface.blit(t2, (arena_center_x - t2.get_width() // 2, box_y + 58))


def draw_game_over_modal(surface, score, wave, highscores, font, ui_font, waiting_for_continue=False):
    arena_center_x = ARENA_LEFT + ARENA_WIDTH // 2
    box_w, box_h = 460, 380
    box_x = arena_center_x - box_w // 2
    box_y = GAME_HEIGHT // 2 - box_h // 2

    pygame.draw.rect(surface, (16, 16, 28), (box_x, box_y, box_w, box_h), border_radius=12)
    border_col = NEON_YELLOW if waiting_for_continue else NEON_RED
    pygame.draw.rect(surface, border_col, (box_x, box_y, box_w, box_h), 3, border_radius=12)

    title_str = "BRAK KREDYTÓW" if waiting_for_continue else "KONIEC GRY!"
    title = ui_font.render(title_str, True, border_col)
    surface.blit(title, (arena_center_x - title.get_width() // 2, box_y + 20))

    summary = font.render(f"TWÓJ WYNIK: {score} pkt  |  FALA: {wave}", True, WHITE)
    surface.blit(summary, (arena_center_x - summary.get_width() // 2, box_y + 62))

    sub = font.render("--- TABELA REKORDÓW (TOP 5) ---", True, NEON_YELLOW)
    surface.blit(sub, (arena_center_x - sub.get_width() // 2, box_y + 94))

    highlighted = False
    if not highscores:
        empty_surf = font.render("Brak zapisanych wyników", True, (140, 145, 170))
        surface.blit(empty_surf, (arena_center_x - empty_surf.get_width() // 2, box_y + 185))
    else:
        for i, entry in enumerate(highscores):
            y_pos = box_y + 130 + i * 36
            if not highlighted and entry["score"] == score and entry.get("wave") == wave:
                color = NEON_GREEN
                highlighted = True
            else:
                color = (225, 230, 240)

            row_str = f"{i + 1}.  {entry['score']:>7} pkt   (fala {entry.get('wave', 1)})"
            row_surf = font.render(row_str, True, color)
            surface.blit(row_surf, (box_x + 70, y_pos))

    if waiting_for_continue:
        msg = "WRZUĆ MONETĘ / OCZEKIWANIE..."
        msg_color = NEON_YELLOW
    else:
        msg = "Wciśnij [SPACJA] lub [R], aby zagrać (1 KREDYT)"
        msg_color = (170, 210, 255)

    restart_txt = font.render(msg, True, msg_color)
    surface.blit(restart_txt, (arena_center_x - restart_txt.get_width() // 2, box_y + box_h - 42))
