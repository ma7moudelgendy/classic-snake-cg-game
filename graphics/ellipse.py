"""Midpoint Ellipse rasterization algorithm."""

from __future__ import annotations

import pygame

from graphics.pixel import Color, draw_horizontal_span, plot_pixel


def _plot_ellipse_quadrants(
    surface: pygame.Surface,
    xc: int,
    yc: int,
    x: int,
    y: int,
    color: Color,
    fill: bool,
) -> None:
    """Plot or fill the 4 symmetric quadrants of an ellipse."""
    if fill:
        draw_horizontal_span(surface, xc - x, xc + x, yc + y, color)
        draw_horizontal_span(surface, xc - x, xc + x, yc - y, color)
        return

    plot_pixel(surface, xc + x, yc + y, color)
    plot_pixel(surface, xc - x, yc + y, color)
    plot_pixel(surface, xc + x, yc - y, color)
    plot_pixel(surface, xc - x, yc - y, color)


def _ellipse_region_1(
    surface: pygame.Surface,
    xc: int,
    yc: int,
    rx2: int,
    ry2: int,
    ry: int,
    color: Color,
    fill: bool,
) -> tuple[int, int]:
    """Rasterize Region 1 of the Midpoint Ellipse algorithm; return final (x, y)."""
    two_rx2, two_ry2 = 2 * rx2, 2 * ry2
    x, y = 0, ry
    px, py = 0, two_rx2 * y
    p1 = ry2 - (rx2 * ry) + (0.25 * rx2)

    _plot_ellipse_quadrants(surface, xc, yc, x, y, color, fill)
    while px < py:
        x += 1
        px += two_ry2
        if p1 < 0:
            p1 += ry2 + px
        else:
            y -= 1
            py -= two_rx2
            p1 += ry2 + px - py
        _plot_ellipse_quadrants(surface, xc, yc, x, y, color, fill)
    return x, y


def _ellipse_region_2(
    surface: pygame.Surface,
    xc: int,
    yc: int,
    x: int,
    y: int,
    rx2: int,
    ry2: int,
    color: Color,
    fill: bool,
) -> None:
    """Rasterize Region 2 of the Midpoint Ellipse algorithm from (x, y)."""
    two_rx2, two_ry2 = 2 * rx2, 2 * ry2
    px, py = two_ry2 * x, two_rx2 * y
    p2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2

    while y > 0:
        y -= 1
        py -= two_rx2
        if p2 > 0:
            p2 += rx2 - py
        else:
            x += 1
            px += two_ry2
            p2 += rx2 - py + px
        _plot_ellipse_quadrants(surface, xc, yc, x, y, color, fill)


def draw_ellipse_midpoint(
    surface: pygame.Surface,
    xc: int,
    yc: int,
    rx: int,
    ry: int,
    color: Color,
    fill: bool = False,
) -> None:
    """Draw (or fill) an ellipse centered at (xc, yc) using Midpoint Ellipse."""
    xc, yc = int(round(xc)), int(round(yc))
    rx, ry = int(round(rx)), int(round(ry))

    if rx <= 0 or ry <= 0:
        if rx == 0 and ry == 0:
            plot_pixel(surface, xc, yc, color)
        return

    rx2, ry2 = rx * rx, ry * ry
    x, y = _ellipse_region_1(surface, xc, yc, rx2, ry2, ry, color, fill)
    _ellipse_region_2(surface, xc, yc, x, y, rx2, ry2, color, fill)
