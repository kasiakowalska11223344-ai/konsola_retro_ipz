"""Food placement and rendering."""

import random

from board import grid_to_pixel
from sprites import load_tile_image
from settings import (
    BOARD_COLUMNS,
    BOARD_ROWS,
)


def spawn_food(snake_body):
    """Choose a random unoccupied tile, or return None if the board is full."""
    occupied_positions = set(snake_body)
    available_positions = [
        (column, row)
        for column in range(BOARD_COLUMNS)
        for row in range(BOARD_ROWS)
        if (column, row) not in occupied_positions
    ]

    return random.choice(available_positions) if available_positions else None


def draw_food(screen, food_position):
    """Draw the supplied apple sprite centered on its tile."""
    if food_position is None:
        return

    image = load_tile_image("Japko.png")
    screen.blit(image, image.get_rect(center=grid_to_pixel(food_position)))
