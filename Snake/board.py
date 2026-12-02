"""Functions for drawing and positioning the game board."""

from functools import lru_cache

import pygame

from sprites import load_tile_image

from settings import (
    BLACK,
    BOARD_COLUMNS,
    BOARD_ROWS,
    BOARD_X,
    BOARD_Y,
    BOARD_WIDTH,
    BOARD_HEIGHT,
    BOARD_LEFT,
    BOARD_TOP,
    CELL_SIZE,
    WALL_THICKNESS,
    WALL_COLOR,
)


def grid_to_pixel(position):
    """Convert a tile coordinate into the pixel coordinate of its center."""
    column, row = position
    return (
        BOARD_X + column * CELL_SIZE + CELL_SIZE // 2,
        BOARD_Y + row * CELL_SIZE + CELL_SIZE // 2,
    )


@lru_cache(maxsize=1)
def _board_surface():
    """Build the static checkerboard once instead of redrawing each tile."""
    tile = load_tile_image("Tile.png")
    tile2 = load_tile_image("Tile2.png")
    surface = pygame.Surface((
        BOARD_WIDTH + 2 * WALL_THICKNESS,
        BOARD_HEIGHT + 2 * WALL_THICKNESS,
    )).convert()
    surface.fill(WALL_COLOR)

    for row in range(BOARD_ROWS):
        for column in range(BOARD_COLUMNS):
            # Even parity starts with Tile2 at grid coordinate (0, 0).
            image = tile2 if (row + column) % 2 == 0 else tile
            surface.blit(image, (
                WALL_THICKNESS + column * CELL_SIZE,
                WALL_THICKNESS + row * CELL_SIZE,
            ))
    return surface


def draw_board(screen):
    """Draw the textured checkerboard and its existing surrounding walls."""
    screen.fill(BLACK)
    screen.blit(_board_surface(), (BOARD_LEFT, BOARD_TOP))
