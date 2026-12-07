"""Extensible Drawable protocol and concrete shape classes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Protocol, Sequence

import pygame

from graphics.circle import draw_circle_midpoint
from graphics.ellipse import draw_ellipse_midpoint
from graphics.lines import draw_line_bresenham, draw_line_dda
from graphics.pixel import Color, Point
from graphics.polygon import fill_convex_polygon_scanline


class Drawable(Protocol):
    """Protocol for any rasterizable shape. Add new shapes by implementing draw()."""

    def draw(self, surface: pygame.Surface) -> None:
        """Render this shape onto the given Pygame surface."""
        ...


@dataclass(frozen=True)
class DDALine:
    x0: float
    y0: float
    x1: float
    y1: float
    color: Color

    def draw(self, surface: pygame.Surface) -> None:
        draw_line_dda(surface, self.x0, self.y0, self.x1, self.y1, self.color)


@dataclass(frozen=True)
class BresenhamLine:
    x0: int
    y0: int
    x1: int
    y1: int
    color: Color

    def draw(self, surface: pygame.Surface) -> None:
        draw_line_bresenham(surface, self.x0, self.y0, self.x1, self.y1, self.color)


@dataclass(frozen=True)
class MidpointCircle:
    xc: int
    yc: int
    r: int
    color: Color
    fill: bool = False

    def draw(self, surface: pygame.Surface) -> None:
        draw_circle_midpoint(surface, self.xc, self.yc, self.r, self.color, self.fill)


@dataclass(frozen=True)
class MidpointEllipse:
    xc: int
    yc: int
    rx: int
    ry: int
    color: Color
    fill: bool = False

    def draw(self, surface: pygame.Surface) -> None:
        draw_ellipse_midpoint(
            surface, self.xc, self.yc, self.rx, self.ry, self.color, self.fill
        )


@dataclass(frozen=True)
class ConvexPolygon:
    vertices: Sequence[Point]
    color: Color

    def draw(self, surface: pygame.Surface) -> None:
        fill_convex_polygon_scanline(surface, self.vertices, self.color)


def render_shapes(surface: pygame.Surface, shapes: Iterable[Drawable]) -> None:
    """Render any collection of Drawable shapes without knowing their concrete types."""
    for shape in shapes:
        shape.draw(surface)
