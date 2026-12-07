"""Computer Graphics package: rasterization algorithms, transforms, and shapes."""

from graphics.circle import draw_circle_midpoint
from graphics.ellipse import draw_ellipse_midpoint
from graphics.lines import draw_line_bresenham, draw_line_dda
from graphics.pixel import Color, Point, draw_horizontal_span, plot_pixel
from graphics.polygon import fill_convex_polygon_scanline
from graphics.shapes import (
    BresenhamLine,
    ConvexPolygon,
    DDALine,
    Drawable,
    MidpointCircle,
    MidpointEllipse,
    render_shapes,
)
from graphics.transforms import (
    Matrix3x3,
    mat_identity,
    mat_multiply,
    mat_rotate,
    mat_scale,
    mat_translate,
    transform_points,
)

__all__ = [
    "BresenhamLine",
    "Color",
    "ConvexPolygon",
    "DDALine",
    "Drawable",
    "Matrix3x3",
    "MidpointCircle",
    "MidpointEllipse",
    "Point",
    "draw_circle_midpoint",
    "draw_ellipse_midpoint",
    "draw_horizontal_span",
    "draw_line_bresenham",
    "draw_line_dda",
    "fill_convex_polygon_scanline",
    "mat_identity",
    "mat_multiply",
    "mat_rotate",
    "mat_scale",
    "mat_translate",
    "plot_pixel",
    "render_shapes",
    "transform_points",
]
