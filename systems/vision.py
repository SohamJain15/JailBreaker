from __future__ import annotations

import pygame


def has_line_of_sight(
    start_pos: pygame.Vector2,
    end_pos: pygame.Vector2,
    wall_rects: list[pygame.Rect],
    sample_step: int = 6,
) -> bool:
    """Ray-sample between points; any wall hit blocks vision."""
    segment = end_pos - start_pos
    distance = segment.length()
    if distance <= 1:
        return True

    steps = max(1, int(distance // sample_step))
    for i in range(1, steps):
        check = start_pos.lerp(end_pos, i / steps)
        for wall in wall_rects:
            if wall.collidepoint(check.x, check.y):
                return False
    return True


def can_detect_player(
    enemy_pos: pygame.Vector2,
    player_pos: pygame.Vector2,
    radius: float,
    wall_rects: list[pygame.Rect],
) -> bool:
    if enemy_pos.distance_to(player_pos) > radius:
        return False
    return has_line_of_sight(enemy_pos, player_pos, wall_rects)
