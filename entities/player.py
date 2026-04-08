from __future__ import annotations

import math

import pygame

from settings import (
    PLAYER_ACCEL,
    PLAYER_HITBOX_SIZE,
    PLAYER_INVULN_SECONDS,
    PLAYER_MAX_HEALTH,
    PLAYER_SPEED,
    SOFT_BLUE,
)
from systems.collision import move_with_collisions


class Player(pygame.sprite.Sprite):
    def __init__(self, spawn_pos: tuple[float, float], image: pygame.Surface):
        super().__init__()
        self.base_image = image.convert_alpha()
        self.image = self.base_image.copy()
        self.rect = pygame.Rect(0, 0, PLAYER_HITBOX_SIZE, PLAYER_HITBOX_SIZE)
        self.rect.center = spawn_pos
        self.radius = PLAYER_HITBOX_SIZE // 2
        self.pos = pygame.Vector2(spawn_pos)
        self.spawn_pos = pygame.Vector2(spawn_pos)

        self.speed = PLAYER_SPEED
        self.accel = PLAYER_ACCEL
        self.velocity = pygame.Vector2(0, 0)
        self.move_input = pygame.Vector2(0, 0)

        self.health = PLAYER_MAX_HEALTH
        self.keys_collected = 0
        self.invuln_timer = 0.0
        self.anim_time = 0.0
        self.visual_scale = 1.0

    def _read_input(self) -> pygame.Vector2:
        keys = pygame.key.get_pressed()
        x = float(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - float(
            keys[pygame.K_a] or keys[pygame.K_LEFT]
        )
        y = float(keys[pygame.K_s] or keys[pygame.K_DOWN]) - float(
            keys[pygame.K_w] or keys[pygame.K_UP]
        )
        direction = pygame.Vector2(x, y)
        if direction.length_squared() > 0:
            direction = direction.normalize()
        return direction

    def update(
        self,
        dt: float,
        wall_rects: list[pygame.Rect],
        world_bounds: pygame.Rect | None = None,
    ) -> None:
        self.move_input = self._read_input()
        target_vel = self.move_input * self.speed
        blend = min(1.0, self.accel * dt)
        self.velocity = self.velocity.lerp(target_vel, blend)

        move_with_collisions(self, self.velocity, dt, wall_rects)

        if world_bounds is not None:
            half_w = self.rect.width // 2
            half_h = self.rect.height // 2
            min_x = world_bounds.left + half_w
            max_x = world_bounds.right - half_w
            min_y = world_bounds.top + half_h
            max_y = world_bounds.bottom - half_h
            self.pos.x = max(min_x, min(max_x, self.pos.x))
            self.pos.y = max(min_y, min(max_y, self.pos.y))

        self.rect.center = (round(self.pos.x), round(self.pos.y))

        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)

        self.anim_time += dt
        self.visual_scale = 1.0 + 0.04 * math.sin(self.anim_time * 7.0)

    def take_hit(self) -> bool:
        if self.invuln_timer > 0:
            return False
        self.health -= 1
        self.invuln_timer = PLAYER_INVULN_SECONDS
        return True

    def reset_to_spawn(self) -> None:
        self.pos = self.spawn_pos.copy()
        self.velocity *= 0
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def draw(self, surface: pygame.Surface) -> None:
        draw_size = max(16, int(self.base_image.get_width() * self.visual_scale))
        draw_image = pygame.transform.smoothscale(self.base_image, (draw_size, draw_size))
        draw_rect = draw_image.get_rect(center=self.rect.center)

        shadow = pygame.Surface((max(18, draw_rect.width - 6), 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
        shadow_rect = shadow.get_rect(center=(self.rect.centerx, draw_rect.bottom + 6))
        surface.blit(shadow, shadow_rect)

        if self.invuln_timer > 0 and int(self.invuln_timer * 20) % 2 == 0:
            ghost = draw_image.copy()
            ghost.fill((*SOFT_BLUE, 0), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(ghost, draw_rect)
        else:
            surface.blit(draw_image, draw_rect)
