from __future__ import annotations

import random

import pygame


class Particle(pygame.sprite.Sprite):
    def __init__(
        self,
        pos: tuple[int, int],
        color: tuple[int, int, int],
        size_range: tuple[int, int] = (3, 6),
        life_range: tuple[float, float] = (0.35, 0.8),
        speed_range: tuple[float, float] = (55, 170),
    ):
        super().__init__()
        self.pos = pygame.Vector2(pos)
        angle = random.uniform(0, 360)
        speed = random.uniform(*speed_range)
        self.velocity = pygame.Vector2(1, 0).rotate(angle) * speed
        self.life = random.uniform(*life_range)
        self.max_life = self.life
        self.radius = random.randint(*size_range)
        self.color = color
        self.gravity = pygame.Vector2(0, 120)
        self.rect = pygame.Rect(int(self.pos.x), int(self.pos.y), self.radius * 2, self.radius * 2)

    def update(self, dt: float) -> None:
        self.life -= dt
        if self.life <= 0:
            self.kill()
            return
        self.velocity += self.gravity * dt
        self.pos += self.velocity * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def draw(self, surface: pygame.Surface) -> None:
        alpha = int(255 * (self.life / self.max_life))
        p_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(
            p_surface,
            (*self.color, alpha),
            (p_surface.get_width() // 2, p_surface.get_height() // 2),
            self.radius,
        )
        surface.blit(p_surface, p_surface.get_rect(center=self.rect.center))
