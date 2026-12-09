import os
import pygame
from settings import (
    SIDEBAR_WIDTH, GAME_WIDTH, GAME_HEIGHT,
    WALL_WIDTH, TOWER_LEFT, TOWER_RIGHT
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_TILE_CACHE = {}

BG_TILE_SCALE = 1.0

THEME_TEXTURES = [
    {   # 0 - 99: ZIEMIA
        "name": "ZIEMIA",
        "bg_tile": (
        ["assets/stone-backwall.png"] * 9
        + ["assets/stone-backwall-moss.png"] * 5
        + ["assets/stone-backwall-crystal.png"] * 1
        ),
        "wall_left": "assets/dirt-wall.png",
        "wall_right": None,
        "plat_left": None,
        "plat_mid": [
            "assets/dirt.png",
            "assets/dirt-stone.png",
        ],
        "plat_right": None,
    },
    {   # 100 - 199: KAMIEŃ
        "name": "KAMIEŃ",
        "bg_tile": [
            "assets/stone-backwall.png",
            "assets/stone-backwall-moss.png",
            "assets/stone-backwall-crystal.png",
        ],
        "wall_left": "assets/stone-wall.png",
        "wall_right": None,
        "plat_left": None,
        "plat_mid": [
            "assets/stone.png",
            "assets/stone-moss.png",
        ],
        "plat_right": None,
    },
    {   # 200 - 299: LÓD
        "name": "LÓD",
        "bg_tile": "assets/ice-backwall.png",
        "wall_left": "assets/ice-wall.png",
        "wall_right": None,
        "plat_left": None,
        "plat_mid": "assets/ice.png",
        "plat_right": None,
    },
    {   # 300+: KRYSZTAŁ
        "name": "KRYSZTAŁ",
        "bg_tile": "assets/crystal-backwall.png",
        "wall_left": "assets/crystal-wall.png",
        "wall_right": None,
        "plat_left": None,
        "plat_mid": "assets/crystal.png",
        "plat_right": None,
    },
]

SPECIAL_PLATFORM_TEXTURES = {
    "milestone_50": {
        "plat_left": None,
        "plat_mid": "assets/checkpoint.png",
        "plat_right": None,
    },
    "fragile": {
        "plat_left": None,
        "plat_mid": "assets/broken.png",
        "plat_right": None,
    },
    # "moving": {
    #     "plat_left": "assets/moving_left.png",
    #     "plat_mid": "assets/moving_mid.png",
    #     "plat_right": "assets/moving_right.png",
    # },
}


def _get_theme_tex(floor_num):
    idx = (floor_num // 100) % len(THEME_TEXTURES)
    return THEME_TEXTURES[idx]


def _load_tile(rel_path, target_w=None, target_h=None, scale=None, flip_x=False):
    if not rel_path:
        return None

    key = (rel_path, target_w, target_h, scale, flip_x)
    if key in _TILE_CACHE:
        return _TILE_CACHE[key]

    full_path = os.path.join(BASE_DIR, rel_path)
    if not os.path.exists(full_path):
        _TILE_CACHE[key] = None
        return None

    img = pygame.image.load(full_path).convert_alpha()
    orig_w, orig_h = img.get_size()

    if target_w and target_h:
        new_size = (int(target_w), int(target_h))
    elif target_h:
        new_w = max(1, int(orig_w * (target_h / orig_h)))
        new_size = (new_w, int(target_h))
    elif target_w:
        new_h = max(1, int(orig_h * (target_w / orig_w)))
        new_size = (int(target_w), new_h)
    elif scale and scale != 1.0:
        new_size = (max(1, int(orig_w * scale)), max(1, int(orig_h * scale)))
    else:
        new_size = (orig_w, orig_h)

    if new_size != (orig_w, orig_h):
        img = pygame.transform.scale(img, new_size)

    if flip_x:
        img = pygame.transform.flip(img, True, False)

    _TILE_CACHE[key] = img
    return img


def _load_tile_list(cfg_val, target_w=None, target_h=None, scale=None):
    """Wczytuje pojedynczą ścieżkę lub listę ścieżek i zwraca listę dostępnych Surface."""
    if not cfg_val:
        return []
    paths = cfg_val if isinstance(cfg_val, (list, tuple)) else [cfg_val]
    tiles = []
    for p in paths:
        t = _load_tile(p, target_w=target_w, target_h=target_h, scale=scale)
        if t is not None:
            tiles.append(t)
    return tiles


def draw_tiled_background(surface, floor_num, scroll_offset=0.0, parallax=0.5):
    tex = _get_theme_tex(floor_num)
    tiles = _load_tile_list(tex.get("bg_tile"), scale=BG_TILE_SCALE)
    if not tiles:
        return False

    tw, th = tiles[0].get_size()
    tower_rect = pygame.Rect(TOWER_LEFT, 0, TOWER_RIGHT - TOWER_LEFT, GAME_HEIGHT)
    old_clip = surface.get_clip()
    surface.set_clip(tower_rect)

    scroll_px = int(scroll_offset * parallax)
    first_row = -(scroll_px // th) - 1
    num_rows = (GAME_HEIGHT // th) + 3
    num_cols = ((TOWER_RIGHT - TOWER_LEFT) // tw) + 2

    for r in range(first_row, first_row + num_rows):
        y = r * th + scroll_px
        for c in range(num_cols):
            x = TOWER_LEFT + c * tw
            tile_idx = ((c * 73856093) ^ (r * 19349663)) % len(tiles)
            surface.blit(tiles[tile_idx], (x, y))

    surface.set_clip(old_clip)
    return True


def draw_tiled_walls(surface, floor_num, scroll_offset=0.0):
    tex = _get_theme_tex(floor_num)
    left_tile = _load_tile(tex.get("wall_left"), target_w=WALL_WIDTH)
    if left_tile is None:
        return False

    if tex.get("wall_right"):
        right_tile = _load_tile(tex.get("wall_right"), target_w=WALL_WIDTH) or left_tile
    else:
        right_tile = _load_tile(tex.get("wall_left"), target_w=WALL_WIDTH, flip_x=True)

    th_l = left_tile.get_height()
    th_r = right_tile.get_height()
    old_clip = surface.get_clip()

    left_rect = pygame.Rect(SIDEBAR_WIDTH, 0, WALL_WIDTH, GAME_HEIGHT)
    surface.set_clip(left_rect)
    start_y_l = (int(scroll_offset) % th_l) - th_l
    for y in range(start_y_l, GAME_HEIGHT, th_l):
        surface.blit(left_tile, (SIDEBAR_WIDTH, y))

    right_x = GAME_WIDTH - WALL_WIDTH
    right_rect = pygame.Rect(right_x, 0, WALL_WIDTH, GAME_HEIGHT)
    surface.set_clip(right_rect)
    start_y_r = (int(scroll_offset) % th_r) - th_r
    for y in range(start_y_r, GAME_HEIGHT, th_r):
        surface.blit(right_tile, (right_x, y))

    surface.set_clip(old_clip)
    return True


def draw_tiled_platform(surface, draw_rect, floor_num, fragile=False, moving=False):
    r = pygame.Rect(int(draw_rect.x), int(draw_rect.y), int(draw_rect.w), int(draw_rect.h))

    if floor_num % 50 == 0:
        cfg = SPECIAL_PLATFORM_TEXTURES.get("milestone_50", {})
    elif fragile:
        cfg = SPECIAL_PLATFORM_TEXTURES.get("fragile", {})
    elif moving:
        cfg = SPECIAL_PLATFORM_TEXTURES.get("moving", {})
        if not cfg:
            return False
    else:
        cfg = {}

    theme_cfg = _get_theme_tex(floor_num)
    h = r.height

    mid_tiles = _load_tile_list(cfg.get("plat_mid"), target_h=h)
    if mid_tiles:
        left_tile = _load_tile(cfg.get("plat_left"), target_h=h)
        right_tile = _load_tile(cfg.get("plat_right"), target_h=h)
    else:
        mid_tiles = _load_tile_list(theme_cfg.get("plat_mid"), target_h=h)
        if not mid_tiles:
            return False
        left_tile = _load_tile(theme_cfg.get("plat_left"), target_h=h)
        right_tile = _load_tile(theme_cfg.get("plat_right"), target_h=h)

    old_clip = surface.get_clip()
    surface.set_clip(r)

    mid_w = mid_tiles[0].get_width()
    if left_tile and right_tile and r.width >= left_tile.get_width() + right_tile.get_width():
        lw = left_tile.get_width()
        rw = right_tile.get_width()
        surface.blit(left_tile, (r.left, r.top))

        inner_x = r.left + lw
        inner_w = r.width - lw - rw
        if inner_w > 0:
            surface.set_clip(pygame.Rect(inner_x, r.top, inner_w, h))
            for i, x in enumerate(range(inner_x, inner_x + inner_w, mid_w)):
                tile_idx = ((floor_num * 73856093) ^ (i * 19349663)) % len(mid_tiles)
                surface.blit(mid_tiles[tile_idx], (x, r.top))

        surface.set_clip(r)
        surface.blit(right_tile, (r.right - rw, r.top))
    else:
        for i, x in enumerate(range(r.left, r.right, mid_w)):
            tile_idx = ((floor_num * 73856093) ^ (i * 19349663)) % len(mid_tiles)
            surface.blit(mid_tiles[tile_idx], (x, r.top))

    surface.set_clip(old_clip)
    return True
