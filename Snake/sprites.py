"""Load gameplay artwork and render the snake along its existing path."""

import math
from collections import Counter
from functools import lru_cache
from pathlib import Path

import pygame

from settings import BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT, CELL_SIZE, DIRECTIONS

PROJECT_DIR = Path(__file__).resolve().parent
IMAGE_DIRECTORIES = (
    PROJECT_DIR / "assets" / "images",
    PROJECT_DIR.parent / "grafiki",  # Shared repository's graphics folder
    PROJECT_DIR / "grafiki",  # Also support a standalone project
)

# Direction the original head PNG faces before rotation. Change this to
# RIGHT, UP or DOWN if the new artwork has a different orientation.
HEAD_SOURCE_DIRECTION = "LEFT"


@lru_cache(maxsize=None)
def load_tile_image(filename, *aliases):
    """Load an image once, preserving alpha and sharp pixel-art edges."""
    for directory in IMAGE_DIRECTORIES:
        for name in (filename, *aliases):
            path = directory / name
            if path.is_file():
                image = pygame.image.load(str(path)).convert_alpha()
                if image.get_size() != (CELL_SIZE, CELL_SIZE):
                    image = pygame.transform.scale(image, (CELL_SIZE, CELL_SIZE))
                return image

    locations = ", ".join(str(path) for path in IMAGE_DIRECTORIES)
    raise FileNotFoundError(f"Missing {filename}. Looked in: {locations}")


def _connector_color(image):
    """Match the opaque outline of the new body art at the joins."""
    width, height = image.get_size()
    edge = [(x, y) for x in range(width) for y in range(height)
            if x in (0, width - 1) or y in (0, height - 1)]
    colors = [tuple(image.get_at(pos))[:3] for pos in edge
              if image.get_at(pos).a == 255]
    if not colors:
        colors = [tuple(image.get_at((x, y)))[:3]
                  for x in range(width) for y in range(height)
                  if image.get_at((x, y)).a == 255]
    return Counter(colors).most_common(1)[0][0] if colors else (0, 0, 0)


class SnakeSprites:
    """Load static PNG sprites and cache their rotated versions."""

    def __init__(self):
        self.images = {
            "head": load_tile_image("Snakehead.png", "Snakhead.png"),
            "body": load_tile_image("Snakeskin.png"),
        }
        self.rotations = {}
        self.connector_color = _connector_color(self.images["body"])

    def _sprite(self, name, angle):
        # Cache 5-degree rotations for smooth late turns.
        angle = int(round(angle / 5)) * 5 % 360
        key = (name, angle)
        if key not in self.rotations:
            self.rotations[key] = pygame.transform.rotate(self.images[name], angle)
        return self.rotations[key]

    @staticmethod
    def _angle(dx, dy):
        # Keep the original horizontal body-sprite orientation convention.
        return 180 - math.degrees(math.atan2(dy, dx))

    @staticmethod
    def _head_angle(dx, dy):
        source_x, source_y = DIRECTIONS[HEAD_SOURCE_DIRECTION]
        source_angle = math.degrees(math.atan2(source_y, source_x))
        return source_angle - math.degrees(math.atan2(dy, dx))

    @staticmethod
    def _blit(screen, sprite, position):
        center = (round(position[0]), round(position[1]))
        screen.blit(sprite, sprite.get_rect(center=center))

    @staticmethod
    def _body_samples(points, count):
        """Sample one sprite center per tile of path length, head to tail."""
        samples = []
        target = CELL_SIZE
        travelled = 0.0

        for front, back in zip(points, points[1:]):
            dx, dy = back[0] - front[0], back[1] - front[1]
            length = math.hypot(dx, dy)
            if length <= 1e-8:
                continue

            while len(samples) < count and target <= travelled + length + 1e-6:
                fraction = max(0.0, min(1.0, (target - travelled) / length))
                position = (front[0] + dx * fraction, front[1] + dy * fraction)
                # Body art is horizontal; use cardinal rotations so square
                # tiles do not grow in size on a curve.
                angle = round(SnakeSprites._angle(-dx, -dy) / 90) * 90
                samples.append((position, angle))
                target += CELL_SIZE

            travelled += length
            if len(samples) == count:
                break

        # Account for any floating-point rounding at the end of the trail.
        if len(samples) < count and points:
            angle = samples[-1][1] if samples else 0
            samples.extend([(points[-1], angle)] * (count - len(samples)))

        return samples

    def draw(self, screen, points, snake_length, direction, turn_arc):
        """Draw the new head and body along the existing visual trail."""
        if not points:
            return

        body_samples = self._body_samples(points, snake_length - 1)

        # Rotated sprites can extend beyond a tile's bounding box. Keep
        # every pixel inside the playable board, including at the walls.
        old_clip = screen.get_clip()
        board_clip = pygame.Rect(BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT)
        screen.set_clip(old_clip.clip(board_clip))

        try:
            # Fill gaps using a tile-wide, square-ended strip. Do not stamp
            # circles along the trail: they produce visible corner bulges.
            color = self.connector_color
            half = CELL_SIZE // 2
            pixels = [(round(x), round(y)) for x, y in points]
            for (x1, y1), (x2, y2) in zip(pixels, pixels[1:]):
                if x1 == x2 or y1 == y2:
                    pygame.draw.rect(screen, color, (
                        min(x1, x2) - half,
                        min(y1, y2) - half,
                        abs(x2 - x1) + CELL_SIZE,
                        abs(y2 - y1) + CELL_SIZE,
                    ))
                else:
                    # Only the active head-to-neck pivot can be diagonal.
                    pygame.draw.line(screen, color, (x1, y1), (x2, y2), CELL_SIZE)

            # Paint tail-to-head so the head stays visible on tight turns.
            for position, angle in reversed(body_samples):
                self._blit(screen, self._sprite("body", angle), position)

            if turn_arc is not None:
                progress = min(1.0, turn_arc["elapsed"] / turn_arc["duration"])
                radians = turn_arc["start_angle"] + turn_arc["angle_delta"] * progress
                head_angle = self._head_angle(math.cos(radians), math.sin(radians))
            else:
                head_angle = self._head_angle(*DIRECTIONS[direction])

            self._blit(screen, self._sprite("head", head_angle), points[0])
        finally:
            screen.set_clip(old_clip)
