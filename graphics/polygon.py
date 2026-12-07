"""Convex Polygon Scan-Line Fill algorithm."""

from __future__ import annotations

import math
from typing import Sequence

import pygame

from graphics.pixel import Color, Point, draw_horizontal_span


def _scanline_intersections(vertices: Sequence[Point], y: int) -> list[float]:
    """Compute sorted x-intersections of scan-line y with polygon edges."""
    n = len(vertices)
    intersections: list[float] = []
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        # Half-open interval test avoids double-counting shared vertices.
        if (y1 <= y < y2) or (y2 <= y < y1):
            intersections.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    intersections.sort()
    return intersections


def fill_convex_polygon_scanline(
    surface: pygame.Surface,
    vertices: Sequence[Point],
    color: Color,
) -> None:
    """Fill a convex polygon using the Convex Polygon Scan-Line Fill Algorithm."""
    if len(vertices) < 3:
        return

    ys = [v[1] for v in vertices]
    y_min = int(math.ceil(min(ys)))
    y_max = int(math.floor(max(ys)))

    for y in range(y_min, y_max + 1):
        xs = _scanline_intersections(vertices, y)
        if len(xs) >= 2:
            draw_horizontal_span(
                surface, int(math.ceil(xs[0])), int(math.floor(xs[-1])), y, color
            )
