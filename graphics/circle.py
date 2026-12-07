"""Midpoint Circle rasterization algorithm."""

from __future__ import annotations

import pygame

from graphics.pixel import Color, draw_horizontal_span, plot_pixel


def _plot_circle_octants(
    surface: pygame.Surface,
    xc: int,
    yc: int,
    x: int,
    y: int,
    color: Color,
    fill: bool,
) -> None:
    """Plot or fill the 8 symmetric octants of a circle."""
    if fill:
        draw_horizontal_span(surface, xc - x, xc + x, yc + y, color)
        draw_horizontal_span(surface, xc - x, xc + x, yc - y, color)
        draw_horizontal_span(surface, xc - y, xc + y, yc + x, color)
        draw_horizontal_span(surface, xc - y, xc + y, yc - x, color)
        return

    for px, py in (
        (xc + x, yc + y), (xc - x, yc + y),
        (xc + x, yc - y), (xc - x, yc - y),
        (xc + y, yc + x), (xc - y, yc + x),
        (xc + y, yc - x), (xc - y, yc - x),
    ):
        plot_pixel(surface, px, py, color)


def draw_circle_midpoint(
    surface: pygame.Surface,
    xc: int,
    yc: int,
    r: int,
    color: Color,
    fill: bool = False,
) -> None:
    """Draw (or fill) a circle centered at (xc, yc) using Midpoint Circle."""
    xc, yc, r = int(round(xc)), int(round(yc)), int(round(r))
    if r < 0:
        return
    if r == 0:
        plot_pixel(surface, xc, yc, color)
        return

    x, y, p = 0, r, 1 - r
    _plot_circle_octants(surface, xc, yc, x, y, color, fill)
    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
        _plot_circle_octants(surface, xc, yc, x, y, color, fill)
