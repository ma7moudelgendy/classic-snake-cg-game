"""Line rasterization algorithms: DDA and Bresenham."""

from __future__ import annotations

import pygame

from graphics.pixel import Color, plot_pixel


def draw_line_dda(
    surface: pygame.Surface,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    color: Color,
) -> None:
    """Draw a line from (x0, y0) to (x1, y1) using the DDA Line Algorithm."""
    dx = x1 - x0
    dy = y1 - y0
    steps = int(max(abs(dx), abs(dy)))

    if steps == 0:
        plot_pixel(surface, int(round(x0)), int(round(y0)), color)
        return

    x_inc = dx / steps
    y_inc = dy / steps
    x, y = float(x0), float(y0)
    for _ in range(steps + 1):
        plot_pixel(surface, int(round(x)), int(round(y)), color)
        x += x_inc
        y += y_inc


def draw_line_bresenham(
    surface: pygame.Surface,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: Color,
) -> None:
    """Draw a line from (x0, y0) to (x1, y1) using Bresenham's Line Algorithm."""
    x0, y0 = int(round(x0)), int(round(y0))
    x1, y1 = int(round(x1)), int(round(y1))

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while True:
        plot_pixel(surface, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy
