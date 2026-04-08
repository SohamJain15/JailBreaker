from __future__ import annotations

import math

import pygame

from settings import KEY_GOLD


class KeyItem(pygame.sprite.Sprite):
    def __init__(self, center_pos: tuple[int, int], image: pygame.Surface):
        super().__init__()
        self.base_image = image.convert_alpha()
        self.image = self.base_image.copy()
        self.pos = pygame.Vector2(center_pos)
        self.rect = self.image.get_rect(center=center_pos)
        self.anim_time = 0.0

    def update(self, dt: float) -> None:
        self.anim_time += dt
        bob = math.sin(self.anim_time * 4.0) * 4.0
        self.rect.center = (round(self.pos.x), round(self.pos.y + bob))

    def draw(self, surface: pygame.Surface) -> None:
        glow_radius = int(16 + 4 * math.sin(self.anim_time * 5.0))
        glow = pygame.Surface((glow_radius * 4, glow_radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(
            glow,
            (KEY_GOLD[0], KEY_GOLD[1], KEY_GOLD[2], 40),
            (glow.get_width() // 2, glow.get_height() // 2),
            glow_radius,
        )
        glow_rect = glow.get_rect(center=self.rect.center)
        surface.blit(glow, glow_rect)
        surface.blit(self.image, self.rect)
