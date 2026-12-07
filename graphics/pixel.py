"""Shared geometry types and low-level pixel plotting helpers."""

from __future__ import annotations

import pygame

Point = tuple[float, float]
Color = tuple[int, int, int]


def plot_pixel(surface: pygame.Surface, x: int, y: int, color: Color) -> None:
    """Plot a single pixel on the surface if (x, y) is within bounds."""
    w, h = surface.get_size()
    if 0 <= x < w and 0 <= y < h:
        surface.set_at((x, y), color)


def draw_horizontal_span(
    surface: pygame.Surface, x_start: int, x_end: int, y: int, color: Color
) -> None:
    """Fill a horizontal span of pixels from x_start to x_end (inclusive) at y."""
    w, h = surface.get_size()
    if y < 0 or y >= h:
        return
    left = max(0, min(x_start, x_end))
    right = min(w - 1, max(x_start, x_end))
    for x in range(left, right + 1):
        surface.set_at((x, y), color)
