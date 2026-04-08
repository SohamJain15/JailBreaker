from __future__ import annotations

import math

import pygame

from settings import KEYS_TO_ESCAPE, NEON_BLUE


class ExitDoor(pygame.sprite.Sprite):
    def __init__(self, center_pos: tuple[int, int], image: pygame.Surface):
        super().__init__()
        self.base_image = image.convert_alpha()
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=center_pos)
        self.center = pygame.Vector2(center_pos)
        self.unlocked = False
        self.anim_time = 0.0

    def update(self, dt: float, keys_collected: int) -> None:
        self.anim_time += dt
        self.unlocked = keys_collected >= KEYS_TO_ESCAPE
        pulse = 1.0 + 0.02 * math.sin(self.anim_time * 4.5)
        w, h = self.base_image.get_size()
        self.image = pygame.transform.smoothscale(
            self.base_image, (max(18, int(w * pulse)), max(18, int(h * pulse)))
        )
        self.rect = self.image.get_rect(center=(round(self.center.x), round(self.center.y)))

    def draw(self, surface: pygame.Surface) -> None:
        glow_col = (80, 150, 255, 44) if self.unlocked else (120, 120, 130, 22)
        glow_radius = 30 if self.unlocked else 20
        glow = pygame.Surface((glow_radius * 3, glow_radius * 3), pygame.SRCALPHA)
        pygame.draw.circle(
            glow,
            glow_col,
            (glow.get_width() // 2, glow.get_height() // 2),
            glow_radius,
        )
        surface.blit(glow, glow.get_rect(center=self.rect.center))

        if self.unlocked:
            frame = self.image.copy()
            frame.fill((*NEON_BLUE, 0), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(frame, self.rect)
        else:
            surface.blit(self.image, self.rect)
