"""Application entry point for the Classic Nokia Snake Game."""

from __future__ import annotations

import pygame

from game import DOWN, LEFT, RIGHT, UP, Direction, SnakeGame
from renderer import RenderConfig, SnakeRenderer

FPS = 60
BASE_STEP_MS = 140
MIN_STEP_MS = 65
SPEEDUP_PER_FOOD_MS = 3

KEY_TO_DIRECTION: dict[int, Direction] = {
    pygame.K_UP: UP,
    pygame.K_w: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_d: RIGHT,
}


def compute_step_interval_ms(foods_eaten: int) -> int:
    """Compute the movement tick interval in milliseconds based on score."""
    return max(MIN_STEP_MS, BASE_STEP_MS - foods_eaten * SPEEDUP_PER_FOOD_MS)


def handle_keydown(key: int, game: SnakeGame) -> bool:
    """Handle a single key press; return False if the user requested to quit."""
    if key == pygame.K_ESCAPE:
        return False
    if key in KEY_TO_DIRECTION:
        game.set_direction(KEY_TO_DIRECTION[key])
    elif key == pygame.K_p:
        game.toggle_pause()
    elif game.game_over and key in (pygame.K_SPACE, pygame.K_RETURN):
        game.reset()
    return True


def process_events(game: SnakeGame) -> bool:
    """Poll Pygame events and return False when the game should exit."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN and not handle_keydown(event.key, game):
            return False
    return True


def main() -> None:
    """Initialize Pygame, create game & renderer, and run the main loop."""
    pygame.init()
    game = SnakeGame()
    config = RenderConfig(cols=game.cols, rows=game.rows)
    screen = pygame.display.set_mode((config.window_width, config.window_height))
    pygame.display.set_caption("Classic Nokia Snake - Computer Graphics")

    font = pygame.font.SysFont("consolas", 24, bold=True)
    small_font = pygame.font.SysFont("consolas", 16, bold=True)
    renderer = SnakeRenderer(config, font, small_font)

    clock = pygame.time.Clock()
    step_accumulator = 0
    elapsed_sec = 0.0

    while process_events(game):
        dt_ms = clock.tick(FPS)
        elapsed_sec += dt_ms / 1000.0
        step_accumulator += dt_ms

        interval_ms = compute_step_interval_ms(game.foods_eaten)
        while step_accumulator >= interval_ms:
            step_accumulator -= interval_ms
            game.step()

        renderer.render(screen, game, elapsed_sec)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
