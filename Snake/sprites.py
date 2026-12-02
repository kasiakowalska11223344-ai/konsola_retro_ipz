"""Animated pixel-art rendering for the snake (no movement logic)."""

import math
from pathlib import Path

import pygame

from settings import BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT, CELL_SIZE, DIRECTIONS

SPRITE_PATH = Path(__file__).resolve().parent / "assets" / "images" / "snake_sprites.png"
SOURCE_SIZE = 40
FRAME_COUNT = 6
FRAME_DURATION_MS = 250


class SnakeSprites:
    """Load the GIF-derived sprite sheet once and reuse rotated frames."""

    def __init__(self):
        sheet = pygame.image.load(str(SPRITE_PATH)).convert_alpha()
        self.frames = {}
        self.rotations = {}
        self.start_time = pygame.time.get_ticks()

        for row, name in enumerate(("head", "body")):
            for index in range(FRAME_COUNT):
                frame = sheet.subsurface((
                    index * SOURCE_SIZE, row * SOURCE_SIZE,
                    SOURCE_SIZE, SOURCE_SIZE,
                )).copy()
                if CELL_SIZE != SOURCE_SIZE:
                    frame = pygame.transform.scale(frame, (CELL_SIZE, CELL_SIZE))
                self.frames[name, index] = frame

        # Match the artwork's dark outline when filling small corner gaps.
        self.connector_colors = [
            self.frames["body", index].get_at((0, 0))
            for index in range(FRAME_COUNT)
        ]

    def _frame_index(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        return (elapsed // FRAME_DURATION_MS) % FRAME_COUNT

    def _sprite(self, name, index, angle):
        # Cache rotations; 5-degree steps look smooth at 40 x 40 pixels.
        angle = int(round(angle / 5)) * 5 % 360
        key = (name, index, angle)
        if key not in self.rotations:
            self.rotations[key] = pygame.transform.rotate(
                self.frames[name, index], angle
            )
        return self.rotations[key]

    @staticmethod
    def _angle(dx, dy):
        # The original head faces LEFT. Pygame rotates counterclockwise.
        return 180 - math.degrees(math.atan2(dy, dx))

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
        """Draw the animated head and body along the existing visual trail."""
        if not points:
            return

        frame = self._frame_index()
        body_samples = self._body_samples(points, snake_length - 1)

        # Rotated sprites can extend beyond a tile's bounding box. Keep
        # every pixel inside the playable board, including at the walls.
        old_clip = screen.get_clip()
        board_clip = pygame.Rect(BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT)
        screen.set_clip(old_clip.clip(board_clip))

        try:
            # Fill gaps using a tile-wide, square-ended strip. Do not stamp
            # circles along the trail: they produce visible corner bulges.
            color = self.connector_colors[frame]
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
                self._blit(screen, self._sprite("body", frame, angle), position)

            if turn_arc is not None:
                progress = min(1.0, turn_arc["elapsed"] / turn_arc["duration"])
                radians = turn_arc["start_angle"] + turn_arc["angle_delta"] * progress
                head_angle = self._angle(math.cos(radians), math.sin(radians))
            else:
                head_angle = self._angle(*DIRECTIONS[direction])

            self._blit(screen, self._sprite("head", frame, head_angle), points[0])
        finally:
            screen.set_clip(old_clip)
