from __future__ import annotations

import pygame


def move_with_collisions(
    entity: pygame.sprite.Sprite,
    velocity: pygame.Vector2,
    dt: float,
    wall_rects: list[pygame.Rect],
) -> None:
    """Move an entity with axis-separated wall collision resolution."""
    if velocity.x != 0:
        next_x = entity.pos.x + velocity.x * dt
        entity.rect.centerx = round(next_x)
        hit_walls_x = [wall for wall in wall_rects if entity.rect.colliderect(wall)]
        if hit_walls_x:
            if velocity.x > 0:
                entity.rect.right = min(wall.left for wall in hit_walls_x)
            else:
                entity.rect.left = max(wall.right for wall in hit_walls_x)
            velocity.x = 0
        entity.pos.x = float(entity.rect.centerx)

    if velocity.y != 0:
        next_y = entity.pos.y + velocity.y * dt
        entity.rect.centery = round(next_y)
        hit_walls_y = [wall for wall in wall_rects if entity.rect.colliderect(wall)]
        if hit_walls_y:
            if velocity.y > 0:
                entity.rect.bottom = min(wall.top for wall in hit_walls_y)
            else:
                entity.rect.top = max(wall.bottom for wall in hit_walls_y)
            velocity.y = 0
        entity.pos.y = float(entity.rect.centery)
