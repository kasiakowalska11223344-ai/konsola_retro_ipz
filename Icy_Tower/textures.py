# =============================================================================
# SZABLON WŁASNYCH GRAFIK KAFELKOWYCH DO ICY TOWER (NA RAZIE ZAKOMENTOWANY)
# =============================================================================
# Jak uruchomić własne grafiki:
#   1. Wrzuć swoje pliki PNG np. do katalogu Icy_Tower/assets/
#   2. Podmień nazwy plików w słownikach THEME_TEXTURES i SPECIAL_PLATFORM_TEXTURES
#      (dla niewybranych elementów zostaw None -> gra użyje dotychczasowych kolorów).
#   3. Odkomentuj kod w tym pliku (usuń początkowe "# " w liniach poniżej).
#   4. Odkomentuj oznaczone bloki "# [TEXTURES]" w plikach:
#        - Icy_Tower/entities.py
#        - Icy_Tower/main.py
#
# Jak działają kafelki platform (losowa szerokość):
#   - Jeśli podasz plat_left, plat_mid i plat_right:
#       [plat_left][plat_mid][plat_mid]...[plat_right]
#     Środkowy kafelek powtarza się tyle razy, ile trzeba (bez rozciągania!).
#   - Jeśli masz tylko 1 teksturę kafelka platformy:
#     ustaw plat_left = None, plat_right = None i podaj tylko plat_mid.
#     Kafelek zostanie powtórzony równo na całą szerokość platformy i przycięty na krawędzi.
#
# Jak działają ściany i tło:
#   - wall_left powtarza się pionowo i przesuwa razem z wieżą (scroll).
#   - Jeśli wall_right = None, prawa ściana automatycznie odbije lustrzanie wall_left.
#   - bg_tile powtarza się kafelkowo w pionie i poziomie z lekkim paralaksą (0.5x).
# =============================================================================

# import os
# import pygame
# from settings import (
#     SIDEBAR_WIDTH, GAME_WIDTH, GAME_HEIGHT,
#     WALL_WIDTH, TOWER_LEFT, TOWER_RIGHT
# )
#
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# _TILE_CACHE = {}
#
# # Skala kafelków tła (np. 1.0 = oryginalny rozmiar PNG, 2.0 = powiększenie 2x dla pixel-artu)
# BG_TILE_SCALE = 1.0
#
# # =============================================================================
# # SZABLON NA WSZYSTKIE STREFY PIĘTER (odpowiada liście THEMES w entities.py)
# # Podmień ścieżki na swoje pliki PNG (relatywnie względem katalogu Icy_Tower/)
# # =============================================================================
# THEME_TEXTURES = [
#     {   # 0 - 99: KAMIEŃ (Kamienny loch)
#         "name": "KAMIEŃ",
#         "bg_tile": "assets/stone_bg.png",
#         "wall_left": "assets/stone_wall.png",
#         "wall_right": None,  # None = automatyczne odbicie lustrzane wall_left
#         "plat_left": "assets/stone_plat_left.png",
#         "plat_mid": "assets/stone_plat_mid.png",
#         "plat_right": "assets/stone_plat_right.png",
#     },
#     {   # 100 - 199: LÓD (Lodowa wieża)
#         "name": "LÓD",
#         "bg_tile": "assets/ice_bg.png",
#         "wall_left": "assets/ice_wall.png",
#         "wall_right": None,
#         "plat_left": "assets/ice_plat_left.png",
#         "plat_mid": "assets/ice_plat_mid.png",
#         "plat_right": "assets/ice_plat_right.png",
#     },
#     {   # 200 - 299: DREWNO (Drewniana twierdza)
#         "name": "DREWNO",
#         "bg_tile": "assets/wood_bg.png",
#         "wall_left": "assets/wood_wall.png",
#         "wall_right": None,
#         "plat_left": "assets/wood_plat_left.png",
#         "plat_mid": "assets/wood_plat_mid.png",
#         "plat_right": "assets/wood_plat_right.png",
#     },
#     {   # 300 - 399: ZŁOTO (Złota maszyneria)
#         "name": "ZŁOTO",
#         "bg_tile": "assets/gold_bg.png",
#         "wall_left": "assets/gold_wall.png",
#         "wall_right": None,
#         "plat_left": "assets/gold_plat_left.png",
#         "plat_mid": "assets/gold_plat_mid.png",
#         "plat_right": "assets/gold_plat_right.png",
#     },
#     {   # 400+: KRYSZTAŁ (Kosmiczny kryształ)
#         "name": "KRYSZTAŁ",
#         "bg_tile": "assets/crystal_bg.png",
#         "wall_left": "assets/crystal_wall.png",
#         "wall_right": None,
#         "plat_left": "assets/crystal_plat_left.png",
#         "plat_mid": "assets/crystal_plat_mid.png",
#         "plat_right": "assets/crystal_plat_right.png",
#     },
# ]
#
# # Opcjonalne osobne kafelki dla platform specjalnych (zostaw None, jeśli nie używasz)
# SPECIAL_PLATFORM_TEXTURES = {
#     "milestone_50": {   # Piętra 0, 50, 100, 150... (pełna szerokość)
#         "plat_left": "assets/special_50_left.png",
#         "plat_mid": "assets/special_50_mid.png",
#         "plat_right": "assets/special_50_right.png",
#     },
#     "fragile": {        # Kruche platformy (pękające)
#         "plat_left": "assets/fragile_left.png",
#         "plat_mid": "assets/fragile_mid.png",
#         "plat_right": "assets/fragile_right.png",
#     },
#     "moving": {         # Ruchome platformy
#         "plat_left": "assets/moving_left.png",
#         "plat_mid": "assets/moving_mid.png",
#         "plat_right": "assets/moving_right.png",
#     },
# }
#
#
# def _get_theme_tex(floor_num):
#     idx = (floor_num // 100) % len(THEME_TEXTURES)
#     return THEME_TEXTURES[idx]
#
#
# def _load_tile(rel_path, target_w=None, target_h=None, scale=None, flip_x=False):
#     if not rel_path:
#         return None
#
#     key = (rel_path, target_w, target_h, scale, flip_x)
#     if key in _TILE_CACHE:
#         return _TILE_CACHE[key]
#
#     full_path = os.path.join(BASE_DIR, rel_path)
#     if not os.path.exists(full_path):
#         _TILE_CACHE[key] = None
#         return None
#
#     img = pygame.image.load(full_path).convert_alpha()
#     orig_w, orig_h = img.get_size()
#
#     if target_w and target_h:
#         new_size = (int(target_w), int(target_h))
#     elif target_h:
#         new_w = max(1, int(orig_w * (target_h / orig_h)))
#         new_size = (new_w, int(target_h))
#     elif target_w:
#         new_h = max(1, int(orig_h * (target_w / orig_w)))
#         new_size = (int(target_w), new_h)
#     elif scale and scale != 1.0:
#         new_size = (max(1, int(orig_w * scale)), max(1, int(orig_h * scale)))
#     else:
#         new_size = (orig_w, orig_h)
#
#     if new_size != (orig_w, orig_h):
#         # Użyj pygame.transform.scale zamiast smoothscale, jeśli robisz ostry pixel-art
#         img = pygame.transform.scale(img, new_size)
#
#     if flip_x:
#         img = pygame.transform.flip(img, True, False)
#
#     _TILE_CACHE[key] = img
#     return img
#
#
# def draw_tiled_background(surface, floor_num, scroll_offset=0.0, parallax=0.5):
#     """Rysuje kafelkowane tło wewnątrz wieży. Zwraca False, jeśli brak pliku."""
#     tex = _get_theme_tex(floor_num)
#     tile = _load_tile(tex.get("bg_tile"), scale=BG_TILE_SCALE)
#     if tile is None:
#         return False
#
#     tw, th = tile.get_size()
#     tower_rect = pygame.Rect(TOWER_LEFT, 0, TOWER_RIGHT - TOWER_LEFT, GAME_HEIGHT)
#     old_clip = surface.get_clip()
#     surface.set_clip(tower_rect)
#
#     start_y = (int(scroll_offset * parallax) % th) - th
#     for y in range(start_y, GAME_HEIGHT, th):
#         for x in range(TOWER_LEFT, TOWER_RIGHT, tw):
#             surface.blit(tile, (x, y))
#
#     surface.set_clip(old_clip)
#     return True
#
#
# def draw_tiled_walls(surface, floor_num, scroll_offset=0.0):
#     """Rysuje kafelkowane ściany boczne przesuwające się z wieżą. Zwraca False, jeśli brak pliku."""
#     tex = _get_theme_tex(floor_num)
#     left_tile = _load_tile(tex.get("wall_left"), target_w=WALL_WIDTH)
#     if left_tile is None:
#         return False
#
#     if tex.get("wall_right"):
#         right_tile = _load_tile(tex.get("wall_right"), target_w=WALL_WIDTH) or left_tile
#     else:
#         right_tile = _load_tile(tex.get("wall_left"), target_w=WALL_WIDTH, flip_x=True)
#
#     th_l = left_tile.get_height()
#     th_r = right_tile.get_height()
#     old_clip = surface.get_clip()
#
#     # Lewa ściana
#     left_rect = pygame.Rect(SIDEBAR_WIDTH, 0, WALL_WIDTH, GAME_HEIGHT)
#     surface.set_clip(left_rect)
#     start_y_l = (int(scroll_offset) % th_l) - th_l
#     for y in range(start_y_l, GAME_HEIGHT, th_l):
#         surface.blit(left_tile, (SIDEBAR_WIDTH, y))
#
#     # Prawa ściana
#     right_x = GAME_WIDTH - WALL_WIDTH
#     right_rect = pygame.Rect(right_x, 0, WALL_WIDTH, GAME_HEIGHT)
#     surface.set_clip(right_rect)
#     start_y_r = (int(scroll_offset) % th_r) - th_r
#     for y in range(start_y_r, GAME_HEIGHT, th_r):
#         surface.blit(right_tile, (right_x, y))
#
#     surface.set_clip(old_clip)
#     return True
#
#
# def draw_tiled_platform(surface, draw_rect, floor_num, fragile=False, moving=False):
#     """
#     Rysuje platformę dowolnej szerokości kafelek po kafelku:
#     [plat_left] + powtarzany [plat_mid] + [plat_right] (albo sam [plat_mid]).
#     Zwraca False, jeśli dla tej strefy/typu nie znaleziono pliku graficznego.
#     """
#     if floor_num % 50 == 0:
#         cfg = SPECIAL_PLATFORM_TEXTURES.get("milestone_50", {})
#     elif fragile:
#         cfg = SPECIAL_PLATFORM_TEXTURES.get("fragile", {})
#     elif moving:
#         cfg = SPECIAL_PLATFORM_TEXTURES.get("moving", {})
#     else:
#         cfg = {}
#
#     theme_cfg = _get_theme_tex(floor_num)
#     h = draw_rect.height
#
#     mid_tile = _load_tile(cfg.get("plat_mid"), target_h=h)
#     if mid_tile is not None:
#         left_tile = _load_tile(cfg.get("plat_left"), target_h=h)
#         right_tile = _load_tile(cfg.get("plat_right"), target_h=h)
#     else:
#         mid_tile = _load_tile(theme_cfg.get("plat_mid"), target_h=h)
#         if mid_tile is None:
#             return False
#         left_tile = _load_tile(theme_cfg.get("plat_left"), target_h=h)
#         right_tile = _load_tile(theme_cfg.get("plat_right"), target_h=h)
#
#     old_clip = surface.get_clip()
#     surface.set_clip(draw_rect)
#
#     mid_w = mid_tile.get_width()
#     if left_tile and right_tile and draw_rect.width >= left_tile.get_width() + right_tile.get_width():
#         lw = left_tile.get_width()
#         rw = right_tile.get_width()
#         surface.blit(left_tile, (draw_rect.left, draw_rect.top))
#
#         inner_x = draw_rect.left + lw
#         inner_w = draw_rect.width - lw - rw
#         if inner_w > 0:
#             surface.set_clip(pygame.Rect(inner_x, draw_rect.top, inner_w, h))
#             for x in range(inner_x, inner_x + inner_w, mid_w):
#                 surface.blit(mid_tile, (x, draw_rect.top))
#
#         surface.set_clip(draw_rect)
#         surface.blit(right_tile, (draw_rect.right - rw, draw_rect.top))
#     else:
#         for x in range(draw_rect.left, draw_rect.right, mid_w):
#             surface.blit(mid_tile, (x, draw_rect.top))
#
#     surface.set_clip(old_clip)
#     return True
