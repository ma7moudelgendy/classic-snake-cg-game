"""Pure Snake game state and rules (no rendering or Pygame dependencies)."""

from __future__ import annotations

import random

GridPos = tuple[int, int]
Direction = tuple[int, int]

UP: Direction = (0, -1)
DOWN: Direction = (0, 1)
LEFT: Direction = (-1, 0)
RIGHT: Direction = (1, 0)

DEFAULT_COLS = 24
DEFAULT_ROWS = 20
BONUS_SPAWN_INTERVAL = 5
BONUS_LIFETIME_TICKS = 35
BONUS_POINTS = 3


class SnakeGame:
    """Manages grid state, movement, collisions, food spawning, and scoring."""

    def __init__(
        self,
        cols: int = DEFAULT_COLS,
        rows: int = DEFAULT_ROWS,
        rng: random.Random | None = None,
    ) -> None:
        self.cols = cols
        self.rows = rows
        self._rng = rng or random.Random()
        self.reset()

    def reset(self) -> None:
        """Reset the game to its initial state."""
        cx, cy = self.cols // 2, self.rows // 2
        self.snake: list[GridPos] = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction: Direction = RIGHT
        self._pending_direction: Direction = RIGHT
        self.score: int = 0
        self.foods_eaten: int = 0
        self.game_over: bool = False
        self.paused: bool = False
        self.bonus_food: GridPos | None = None
        self.bonus_timer: int = 0
        self.food: GridPos = self._spawn_free_cell()

    def set_direction(self, new_dir: Direction) -> None:
        """Queue a direction change unless it reverses directly into the neck."""
        dx, dy = new_dir
        cur_dx, cur_dy = self.direction
        if (dx + cur_dx, dy + cur_dy) != (0, 0):
            self._pending_direction = new_dir

    def toggle_pause(self) -> None:
        """Toggle pause state when the game is active."""
        if not self.game_over:
            self.paused = not self.paused

    def step(self) -> None:
        """Advance the simulation by one grid tick."""
        if self.game_over or self.paused:
            return

        self.direction = self._pending_direction
        next_head = self._next_head()

        if self._is_wall_collision(next_head) or self._is_self_collision(next_head):
            self.game_over = True
            return

        self.snake.insert(0, next_head)
        grew = self._handle_food_at(next_head)
        if not grew:
            self.snake.pop()

        self._tick_bonus_food()

    def _next_head(self) -> GridPos:
        """Compute the next head coordinate in the current direction."""
        hx, hy = self.snake[0]
        dx, dy = self.direction
        return (hx + dx, hy + dy)

    def _is_wall_collision(self, pos: GridPos) -> bool:
        """Return True if pos lies outside the arena bounds."""
        x, y = pos
        return not (0 <= x < self.cols and 0 <= y < self.rows)

    def _is_self_collision(self, pos: GridPos) -> bool:
        """Return True if pos hits the snake body (excluding the vacating tail)."""
        return pos in self.snake[:-1]

    def _handle_food_at(self, head: GridPos) -> bool:
        """Consume regular or bonus food at head; return True if snake grows."""
        if head == self.food:
            self.score += 1
            self.foods_eaten += 1
            self.food = self._spawn_free_cell()
            if self.foods_eaten % BONUS_SPAWN_INTERVAL == 0 and self.bonus_food is None:
                self.bonus_food = self._spawn_free_cell()
                self.bonus_timer = BONUS_LIFETIME_TICKS
            return True

        if self.bonus_food is not None and head == self.bonus_food:
            self.score += BONUS_POINTS
            self.bonus_food = None
            self.bonus_timer = 0
            return True

        return False

    def _tick_bonus_food(self) -> None:
        """Decrement bonus food lifetime and expire it when the timer reaches 0."""
        if self.bonus_food is None:
            return
        self.bonus_timer -= 1
        if self.bonus_timer <= 0:
            self.bonus_food = None
            self.bonus_timer = 0

    def _spawn_free_cell(self) -> GridPos:
        """Pick a random grid cell not occupied by the snake or existing food."""
        occupied = set(self.snake)
        if hasattr(self, "food"):
            occupied.add(self.food)
        if self.bonus_food is not None:
            occupied.add(self.bonus_food)

        free = [
            (x, y)
            for x in range(self.cols)
            for y in range(self.rows)
            if (x, y) not in occupied
        ]
        return self._rng.choice(free) if free else (0, 0)
