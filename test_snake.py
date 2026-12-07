"""Unit tests for graphics primitives, SOLID extensibility, game logic, and renderer."""

from __future__ import annotations

import math
import unittest

import pygame

from game import DOWN, LEFT, UP, SnakeGame
from graphics import (
    Color,
    ConvexPolygon,
    DDALine,
    MidpointCircle,
    draw_circle_midpoint,
    draw_ellipse_midpoint,
    draw_line_bresenham,
    draw_line_dda,
    fill_convex_polygon_scanline,
    mat_multiply,
    mat_rotate,
    mat_scale,
    mat_translate,
    plot_pixel,
    render_shapes,
    transform_points,
)
from renderer import RenderConfig, SnakeRenderer

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


class CustomCrossShape:
    """Example custom Drawable added without modifying graphics.py."""

    def __init__(self, cx: int, cy: int, size: int, color: Color) -> None:
        self.cx = cx
        self.cy = cy
        self.size = size
        self.color = color

    def draw(self, surface: pygame.Surface) -> None:
        for d in range(-self.size, self.size + 1):
            plot_pixel(surface, self.cx + d, self.cy, self.color)
            plot_pixel(surface, self.cx, self.cy + d, self.color)


class TestGraphicsPrimitives(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def setUp(self) -> None:
        self.surf = pygame.Surface((64, 64))
        self.surf.fill(BLACK)

    def test_dda_line_draws_endpoints_and_midpoint(self) -> None:
        draw_line_dda(self.surf, 5, 5, 25, 15, WHITE)
        self.assertEqual(self.surf.get_at((5, 5))[:3], WHITE)
        self.assertEqual(self.surf.get_at((25, 15))[:3], WHITE)
        self.assertEqual(self.surf.get_at((15, 10))[:3], WHITE)

    def test_bresenham_line_draws_all_octants(self) -> None:
        draw_line_bresenham(self.surf, 30, 30, 10, 18, WHITE)
        self.assertEqual(self.surf.get_at((30, 30))[:3], WHITE)
        self.assertEqual(self.surf.get_at((10, 18))[:3], WHITE)
        self.assertEqual(self.surf.get_at((20, 24))[:3], WHITE)

    def test_midpoint_circle_perimeter_and_fill(self) -> None:
        draw_circle_midpoint(self.surf, 32, 32, 10, WHITE, fill=False)
        for pt in [(42, 32), (22, 32), (32, 42), (32, 22)]:
            self.assertEqual(self.surf.get_at(pt)[:3], WHITE)
        self.assertEqual(self.surf.get_at((32, 32))[:3], BLACK)

        draw_circle_midpoint(self.surf, 32, 32, 10, WHITE, fill=True)
        self.assertEqual(self.surf.get_at((32, 32))[:3], WHITE)

    def test_midpoint_ellipse(self) -> None:
        draw_ellipse_midpoint(self.surf, 32, 32, 12, 6, WHITE, fill=False)
        for pt in [(44, 32), (20, 32), (32, 38), (32, 26)]:
            self.assertEqual(self.surf.get_at(pt)[:3], WHITE)
        self.assertEqual(self.surf.get_at((32, 32))[:3], BLACK)

    def test_convex_polygon_scanline_fill(self) -> None:
        diamond = [(32, 22), (42, 32), (32, 42), (22, 32)]
        fill_convex_polygon_scanline(self.surf, diamond, WHITE)
        self.assertEqual(self.surf.get_at((32, 32))[:3], WHITE)
        self.assertEqual(self.surf.get_at((25, 32))[:3], WHITE)
        self.assertEqual(self.surf.get_at((15, 15))[:3], BLACK)

    def test_homogeneous_transformations(self) -> None:
        pts = [(1.0, 0.0)]
        m = mat_multiply(
            mat_translate(10.0, 5.0),
            mat_multiply(mat_rotate(math.pi / 2), mat_scale(2.0, 2.0)),
        )
        res = transform_points(pts, m)
        self.assertAlmostEqual(res[0][0], 10.0, places=5)
        self.assertAlmostEqual(res[0][1], 7.0, places=5)

    def test_open_closed_drawable_shapes(self) -> None:
        shapes = [
            DDALine(0, 0, 10, 0, WHITE),
            MidpointCircle(32, 32, 4, WHITE, fill=True),
            ConvexPolygon([(50, 50), (58, 50), (54, 58)], WHITE),
            CustomCrossShape(16, 16, 3, WHITE),
        ]
        render_shapes(self.surf, shapes)
        self.assertEqual(self.surf.get_at((5, 0))[:3], WHITE)
        self.assertEqual(self.surf.get_at((32, 32))[:3], WHITE)
        self.assertEqual(self.surf.get_at((54, 53))[:3], WHITE)
        self.assertEqual(self.surf.get_at((19, 16))[:3], WHITE)
        self.assertEqual(self.surf.get_at((16, 13))[:3], WHITE)


class TestSnakeGameAndRenderer(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_movement_and_no_reverse(self) -> None:
        game = SnakeGame(cols=10, rows=10)
        head_before = game.snake[0]
        game.set_direction(LEFT)  # Opposite of RIGHT, should be ignored
        game.step()
        self.assertEqual(game.snake[0], (head_before[0] + 1, head_before[1]))

        game.set_direction(DOWN)
        game.step()
        self.assertEqual(game.snake[0], (head_before[0] + 1, head_before[1] + 1))

    def test_eat_food_grows_and_scores(self) -> None:
        game = SnakeGame(cols=10, rows=10)
        hx, hy = game.snake[0]
        game.food = (hx + 1, hy)
        initial_len = len(game.snake)
        game.step()
        self.assertEqual(game.score, 1)
        self.assertEqual(len(game.snake), initial_len + 1)

    def test_wall_collision_ends_game(self) -> None:
        game = SnakeGame(cols=6, rows=6)
        game.set_direction(UP)
        for _ in range(10):
            game.step()
        self.assertTrue(game.game_over)

    def test_renderer_offscreen(self) -> None:
        game = SnakeGame()
        game.bonus_food = (2, 2)
        game.bonus_timer = 10
        config = RenderConfig(cols=game.cols, rows=game.rows)
        surf = pygame.Surface((config.window_width, config.window_height))
        font = pygame.font.SysFont("consolas", 24, bold=True)
        small_font = pygame.font.SysFont("consolas", 16, bold=True)
        renderer = SnakeRenderer(config, font, small_font)

        renderer.render(surf, game, 1.25)
        game.game_over = True
        renderer.render(surf, game, 2.0)


if __name__ == "__main__":
    unittest.main()
