"""Pygame renderer for SnakeGame using Computer Graphics primitives."""

from __future__ import annotations

import math
from dataclasses import dataclass

import pygame

from game import DOWN, LEFT, RIGHT, UP, Direction, GridPos, SnakeGame
from graphics import (
    BresenhamLine,
    Color,
    ConvexPolygon,
    DDALine,
    Drawable,
    MidpointCircle,
    MidpointEllipse,
    Point,
    mat_multiply,
    mat_rotate,
    mat_scale,
    mat_translate,
    render_shapes,
    transform_points,
)

# Classic Nokia 3310 LCD palette
LCD_BG: Color = (155, 188, 15)
LCD_GRID: Color = (139, 172, 15)
LCD_MID: Color = (48, 98, 48)
LCD_DARK: Color = (15, 56, 15)

CELL_SIZE = 24
MARGIN_X = 24
HUD_HEIGHT = 48
MARGIN_BOTTOM = 24

UNIT_SQUARE: tuple[Point, ...] = (
    (-1.0, -1.0),
    (1.0, -1.0),
    (1.0, 1.0),
    (-1.0, 1.0),
)
UNIT_DIAMOND: tuple[Point, ...] = (
    (0.0, -1.0),
    (1.0, 0.0),
    (0.0, 1.0),
    (-1.0, 0.0),
)
DIRECTION_ANGLES: dict[Direction, float] = {
    RIGHT: 0.0,
    DOWN: math.pi / 2.0,
    LEFT: math.pi,
    UP: -math.pi / 2.0,
}


@dataclass(frozen=True)
class RenderConfig:
    """Layout dimensions for the Snake arena."""

    cols: int
    rows: int
    cell_size: int = CELL_SIZE
    margin_x: int = MARGIN_X
    hud_height: int = HUD_HEIGHT
    margin_bottom: int = MARGIN_BOTTOM

    @property
    def arena_width(self) -> int:
        return self.cols * self.cell_size

    @property
    def arena_height(self) -> int:
        return self.rows * self.cell_size

    @property
    def window_width(self) -> int:
        return self.arena_width + 2 * self.margin_x

    @property
    def window_height(self) -> int:
        return self.hud_height + self.arena_height + self.margin_bottom

    def cell_center(self, cell: GridPos) -> Point:
        """Convert a (col, row) grid coordinate to pixel center (cx, cy)."""
        cx = self.margin_x + cell[0] * self.cell_size + self.cell_size / 2.0
        cy = self.hud_height + cell[1] * self.cell_size + self.cell_size / 2.0
        return (cx, cy)


def _build_rectangle_border(
    x0: int, y0: int, x1: int, y1: int, color: Color, thickness: int = 1
) -> list[Drawable]:
    """Create BresenhamLine shapes for an axis-aligned rectangle border."""
    lines: list[Drawable] = []
    for t in range(thickness):
        lines.extend([
            BresenhamLine(x0 - t, y0 - t, x1 + t, y0 - t, color),
            BresenhamLine(x1 + t, y0 - t, x1 + t, y1 + t, color),
            BresenhamLine(x1 + t, y1 + t, x0 - t, y1 + t, color),
            BresenhamLine(x0 - t, y1 + t, x0 - t, y0 - t, color),
        ])
    return lines


def _build_grid_lines(cfg: RenderConfig) -> list[Drawable]:
    """Create DDALine shapes for the background grid and HUD separator."""
    shapes: list[Drawable] = []
    x0, y0 = cfg.margin_x, cfg.hud_height
    x1, y1 = x0 + cfg.arena_width, y0 + cfg.arena_height

    for col in range(1, cfg.cols):
        gx = x0 + col * cfg.cell_size
        shapes.append(DDALine(gx, y0, gx, y1, LCD_GRID))
    for row in range(1, cfg.rows):
        gy = y0 + row * cfg.cell_size
        shapes.append(DDALine(x0, gy, x1, gy, LCD_GRID))

    shapes.append(DDALine(x0, cfg.hud_height - 8, x1, cfg.hud_height - 8, LCD_DARK))
    return shapes


def _build_food_shapes(
    game: SnakeGame, cfg: RenderConfig, elapsed_sec: float
) -> list[Drawable]:
    """Build Drawable shapes for regular food and optional bonus food."""
    fx, fy = cfg.cell_center(game.food)
    shapes: list[Drawable] = [
        MidpointCircle(int(round(fx)), int(round(fy)), cfg.cell_size // 3, LCD_DARK, fill=True),
        MidpointCircle(int(round(fx - 2)), int(round(fy - 2)), 2, LCD_BG, fill=True),
    ]

    if game.bonus_food is not None:
        bx, by = cfg.cell_center(game.bonus_food)
        pulse = (cfg.cell_size * 0.36) * (1.0 + 0.18 * math.sin(elapsed_sec * 8.0))
        angle = elapsed_sec * 2.5
        matrix = mat_multiply(
            mat_translate(bx, by),
            mat_multiply(mat_rotate(angle), mat_scale(pulse, pulse)),
        )
        verts = transform_points(UNIT_DIAMOND, matrix)
        shapes.append(ConvexPolygon(verts, LCD_DARK))
        shapes.append(MidpointCircle(int(round(bx)), int(round(by)), 3, LCD_BG, fill=True))

    return shapes


def _build_snake_body_shapes(game: SnakeGame, cfg: RenderConfig) -> list[Drawable]:
    """Build tapered ConvexPolygon shapes for each snake body segment."""
    shapes: list[Drawable] = []
    total = max(1, len(game.snake) - 1)
    for idx, cell in enumerate(game.snake[1:], start=1):
        cx, cy = cfg.cell_center(cell)
        taper = 1.0 - 0.25 * (idx / total)
        half = (cfg.cell_size * 0.42) * taper
        matrix = mat_multiply(mat_translate(cx, cy), mat_scale(half, half))
        color = LCD_DARK if idx % 2 == 1 else LCD_MID
        shapes.append(ConvexPolygon(transform_points(UNIT_SQUARE, matrix), color))
    return shapes


def _build_snake_head_shapes(game: SnakeGame, cfg: RenderConfig) -> list[Drawable]:
    """Build MidpointCircle head and rotated MidpointEllipse eyes."""
    hx, hy = cfg.cell_center(game.snake[0])
    head_r = int(cfg.cell_size * 0.46)
    shapes: list[Drawable] = [
        MidpointCircle(int(round(hx)), int(round(hy)), head_r, LCD_DARK, fill=True)
    ]

    angle = DIRECTION_ANGLES[game.direction]
    eye_matrix = mat_multiply(mat_translate(hx, hy), mat_rotate(angle))
    eye_centers = transform_points([(3.0, -4.0), (3.0, 4.0)], eye_matrix)
    horizontal_facing = game.direction in (LEFT, RIGHT)
    rx, ry = (2, 3) if horizontal_facing else (3, 2)

    for ex, ey in eye_centers:
        shapes.append(MidpointEllipse(int(round(ex)), int(round(ey)), rx, ry, LCD_BG, fill=True))
    return shapes


class SnakeRenderer:
    """Renders a SnakeGame state onto a Pygame surface using CG primitives."""

    def __init__(
        self,
        config: RenderConfig,
        font: pygame.font.Font,
        small_font: pygame.font.Font,
    ) -> None:
        self.config = config
        self.font = font
        self.small_font = small_font
        self._bg_cache: pygame.Surface | None = None

    def render(
        self,
        surface: pygame.Surface,
        game: SnakeGame,
        elapsed_sec: float,
    ) -> None:
        """Render a complete frame for the given game state."""
        surface.blit(self._get_background(), (0, 0))
        self._draw_hud(surface, game)

        frame_shapes: list[Drawable] = []
        frame_shapes.extend(_build_food_shapes(game, self.config, elapsed_sec))
        frame_shapes.extend(_build_snake_body_shapes(game, self.config))
        frame_shapes.extend(_build_snake_head_shapes(game, self.config))
        render_shapes(surface, frame_shapes)

        if game.paused or game.game_over:
            self._draw_overlay(surface, game)

    def _get_background(self) -> pygame.Surface:
        """Build and cache the static arena background (DDA grid + Bresenham border)."""
        if self._bg_cache is not None:
            return self._bg_cache

        cfg = self.config
        bg = pygame.Surface((cfg.window_width, cfg.window_height))
        bg.fill(LCD_BG)

        x0, y0 = cfg.margin_x, cfg.hud_height
        x1, y1 = x0 + cfg.arena_width, y0 + cfg.arena_height
        static_shapes: list[Drawable] = _build_grid_lines(cfg)
        static_shapes.extend(_build_rectangle_border(x0, y0, x1, y1, LCD_DARK, thickness=2))
        render_shapes(bg, static_shapes)

        self._bg_cache = bg
        return bg

    def _draw_hud(self, surface: pygame.Surface, game: SnakeGame) -> None:
        """Draw score and bonus/control status in the top HUD bar."""
        score_surf = self.font.render(f"SCORE: {game.score}", True, LCD_DARK)
        surface.blit(score_surf, (self.config.margin_x, 12))

        hint_text = (
            f"BONUS: {game.bonus_timer}" if game.bonus_food is not None else "P: PAUSE"
        )
        hint_surf = self.small_font.render(hint_text, True, LCD_DARK)
        surface.blit(
            hint_surf,
            (
                self.config.window_width - self.config.margin_x - hint_surf.get_width(),
                16,
            ),
        )

    def _draw_overlay(self, surface: pygame.Surface, game: SnakeGame) -> None:
        """Draw a centered dialog box for Pause or Game Over."""
        title = "GAME OVER" if game.game_over else "PAUSED"
        subtitle = "SPACE/ENTER: RESTART" if game.game_over else "PRESS P TO RESUME"

        cx = self.config.window_width // 2
        cy = self.config.hud_height + self.config.arena_height // 2
        bx0, by0, bx1, by1 = cx - 130, cy - 42, cx + 130, cy + 42

        render_shapes(
            surface,
            [
                ConvexPolygon([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], LCD_BG),
                *_build_rectangle_border(bx0, by0, bx1, by1, LCD_DARK, thickness=2),
            ],
        )

        title_surf = self.font.render(title, True, LCD_DARK)
        sub_surf = self.small_font.render(subtitle, True, LCD_DARK)
        surface.blit(title_surf, (cx - title_surf.get_width() // 2, cy - 28))
        surface.blit(sub_surf, (cx - sub_surf.get_width() // 2, cy + 8))
