from __future__ import annotations

import math
import random

import pygame

from ai.enemy_ai import EnemyAI
from settings import (
    ENEMY_ACCEL,
    ENEMY_CHASE_SPEED,
    ENEMY_DETECTION_RADIUS,
    ENEMY_HITBOX_SIZE,
    ENEMY_PATROL_SPEED,
    ENEMY_SEARCH_SPEED,
    MAP_OFFSET_X,
    MAP_OFFSET_Y,
    TILE_SIZE,
)
from systems.collision import move_with_collisions


class Enemy(pygame.sprite.Sprite):
    def __init__(
        self,
        spawn_pos: tuple[float, float],
        spawn_tile: tuple[int, int],
        image: pygame.Surface,
        patrol_points: list[tuple[int, int]],
    ):
        super().__init__()
        self.base_image = image.convert_alpha()
        self.image = self.base_image.copy()
        self.rect = pygame.Rect(0, 0, ENEMY_HITBOX_SIZE, ENEMY_HITBOX_SIZE)
        self.rect.center = spawn_pos
        self.radius = ENEMY_HITBOX_SIZE // 2
        self.pos = pygame.Vector2(spawn_pos)
        self.spawn_pos = pygame.Vector2(spawn_pos)
        self.spawn_tile = spawn_tile

        self.velocity = pygame.Vector2()
        self.accel = ENEMY_ACCEL
        self.patrol_speed = ENEMY_PATROL_SPEED
        self.chase_speed = ENEMY_CHASE_SPEED
        self.search_speed = ENEMY_SEARCH_SPEED
        self.detection_radius = ENEMY_DETECTION_RADIUS

        self.path: list[tuple[int, int]] = []
        self.patrol_points = patrol_points or [spawn_tile]
        self.patrol_index = 0

        self.alerted = False
        self.current_state = "PATROL"
        self.anim_clock = random.random() * 2.5
        self.visual_scale = 1.0

        self.ai = EnemyAI(self)

    @staticmethod
    def tile_to_world(tile: tuple[int, int]) -> pygame.Vector2:
        tx, ty = tile
        return pygame.Vector2(
            MAP_OFFSET_X + tx * TILE_SIZE + TILE_SIZE // 2,
            MAP_OFFSET_Y + ty * TILE_SIZE + TILE_SIZE // 2,
        )

    @staticmethod
    def world_to_tile(world_pos: pygame.Vector2 | tuple[float, float]) -> tuple[int, int]:
        x, y = world_pos
        tile_x = int((x - MAP_OFFSET_X) // TILE_SIZE)
        tile_y = int((y - MAP_OFFSET_Y) // TILE_SIZE)
        return tile_x, tile_y

    def current_tile(self) -> tuple[int, int]:
        return self.world_to_tile(self.pos)

    def set_path(self, path: list[tuple[int, int]]) -> None:
        self.path = list(path)

    def _move_towards(
        self, target_world: pygame.Vector2, speed: float, dt: float, wall_rects
    ) -> bool:
        offset = target_world - self.pos
        distance = offset.length()
        if distance <= 3.0:
            self.velocity *= 0
            return True

        direction = offset.normalize()
        target_vel = direction * speed
        blend = min(1.0, self.accel * dt)
        self.velocity = self.velocity.lerp(target_vel, blend)
        move_with_collisions(self, self.velocity, dt, wall_rects)
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        return False

    def follow_path(self, dt: float, wall_rects: list[pygame.Rect], speed: float) -> bool:
        if not self.path:
            self.velocity *= 0
            return True

        target_world = self.tile_to_world(self.path[0])
        reached = self._move_towards(target_world, speed, dt, wall_rects)
        if reached and self.path:
            self.path.pop(0)
        return len(self.path) == 0

    def follow_patrol(self, dt: float, wall_rects: list[pygame.Rect]) -> bool:
        if not self.patrol_points:
            return True

        patrol_target_tile = self.patrol_points[self.patrol_index]
        reached = self._move_towards(
            self.tile_to_world(patrol_target_tile),
            self.patrol_speed,
            dt,
            wall_rects,
        )
        if reached:
            self.patrol_index = (self.patrol_index + 1) % len(self.patrol_points)
        return reached

    def update(self, dt, player, wall_rects, pathfinder) -> None:
        self.ai.update(dt, player, wall_rects, pathfinder)

        self.anim_clock += dt
        self.visual_scale = 1.0 + 0.03 * math.sin(self.anim_clock * 6.4)

    def reset_to_spawn(self) -> None:
        self.pos = self.spawn_pos.copy()
        self.velocity *= 0
        self.path.clear()
        self.patrol_index = 0
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.ai.reset()

    def draw(
        self,
        surface: pygame.Surface,
        debug: bool = False,
        debug_font: pygame.font.Font | None = None,
    ) -> None:
        draw_size = max(16, int(self.base_image.get_width() * self.visual_scale))
        draw_image = pygame.transform.smoothscale(self.base_image, (draw_size, draw_size))
        draw_rect = draw_image.get_rect(center=self.rect.center)

        shadow = pygame.Surface((max(18, draw_rect.width - 8), 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 95), shadow.get_rect())
        shadow_rect = shadow.get_rect(center=(self.rect.centerx, draw_rect.bottom + 6))
        surface.blit(shadow, shadow_rect)

        surface.blit(draw_image, draw_rect)

        if self.alerted:
            exclam_font = pygame.font.SysFont("Bahnschrift", 24, bold=True)
            exclamation = exclam_font.render("!", True, (255, 80, 80))
            ex_rect = exclamation.get_rect(center=(self.rect.centerx, draw_rect.top - 15))
            surface.blit(exclamation, ex_rect)

        if debug:
            vision_surface = pygame.Surface(
                (self.detection_radius * 2, self.detection_radius * 2), pygame.SRCALPHA
            )
            pygame.draw.circle(
                vision_surface, (255, 80, 80, 28), (self.detection_radius,) * 2, self.detection_radius
            )
            pygame.draw.circle(
                vision_surface, (255, 80, 80, 90), (self.detection_radius,) * 2, self.detection_radius, 1
            )
            vision_rect = vision_surface.get_rect(center=self.rect.center)
            surface.blit(vision_surface, vision_rect)

            if len(self.path) > 1:
                points = [self.tile_to_world(tile) for tile in self.path]
                pygame.draw.lines(surface, (255, 120, 120), False, points, 2)

            if debug_font:
                state_img = debug_font.render(self.current_state, True, (255, 210, 210))
                state_rect = state_img.get_rect(center=(self.rect.centerx, draw_rect.bottom + 14))
                surface.blit(state_img, state_rect)
