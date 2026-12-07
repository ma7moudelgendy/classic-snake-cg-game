"""2D homogeneous geometric transformations using 3x3 matrices."""

from __future__ import annotations

import math
from typing import Iterable

from graphics.pixel import Point

Matrix3x3 = list[list[float]]


def mat_identity() -> Matrix3x3:
    """Return the 3x3 identity matrix."""
    return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]


def mat_translate(tx: float, ty: float) -> Matrix3x3:
    """Return a 3x3 homogeneous 2D translation matrix."""
    return [[1.0, 0.0, float(tx)], [0.0, 1.0, float(ty)], [0.0, 0.0, 1.0]]


def mat_scale(sx: float, sy: float) -> Matrix3x3:
    """Return a 3x3 homogeneous 2D scaling matrix."""
    return [[float(sx), 0.0, 0.0], [0.0, float(sy), 0.0], [0.0, 0.0, 1.0]]


def mat_rotate(angle_rad: float) -> Matrix3x3:
    """Return a 3x3 homogeneous 2D rotation matrix."""
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]


def mat_multiply(a: Matrix3x3, b: Matrix3x3) -> Matrix3x3:
    """Multiply two 3x3 matrices: A * B."""
    return [
        [
            a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]
            for j in range(3)
        ]
        for i in range(3)
    ]


def transform_points(points: Iterable[Point], matrix: Matrix3x3) -> list[Point]:
    """Apply a 3x3 homogeneous transformation matrix to a sequence of 2D points."""
    transformed: list[Point] = []
    for x, y in points:
        nx = matrix[0][0] * x + matrix[0][1] * y + matrix[0][2]
        ny = matrix[1][0] * x + matrix[1][1] * y + matrix[1][2]
        w = matrix[2][0] * x + matrix[2][1] * y + matrix[2][2]
        if w != 0.0 and w != 1.0:
            nx /= w
            ny /= w
        transformed.append((nx, ny))
    return transformed
