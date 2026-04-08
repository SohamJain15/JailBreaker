from __future__ import annotations

import pygame

from settings import BG_COLOR, KEY_GOLD, NEON_BLUE, PANEL_BORDER, PANEL_COLOR, TEXT_COLOR


class HUD:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.title_font = pygame.font.SysFont("Bahnschrift", 24, bold=True)
        self.value_font = pygame.font.SysFont("Segoe UI Semibold", 20)
        self.objective_font = pygame.font.SysFont("Segoe UI", 16)
        self.small_font = pygame.font.SysFont("Consolas", 15, bold=True)

    @staticmethod
    def _fmt_time(seconds: float) -> str:
        mins = int(seconds) // 60
        secs = int(seconds) % 60
        return f"{mins:02d}:{secs:02d}"

    def draw(
        self,
        surface: pygame.Surface,
        keys_collected: int,
        total_keys: int,
        health: int,
        elapsed_seconds: float,
        debug_mode: bool,
        objective_text: str = "",
    ) -> None:
        panel = pygame.Surface((self.width - 28, self.height - 16), pygame.SRCALPHA)
        panel.fill((*PANEL_COLOR, 230))
        panel_rect = panel.get_rect(topleft=(14, 8))
        surface.blit(panel, panel_rect)
        pygame.draw.rect(surface, PANEL_BORDER, panel_rect, 2, border_radius=10)

        split_y = panel_rect.top + 42
        pygame.draw.line(
            surface,
            (NEON_BLUE[0], NEON_BLUE[1], NEON_BLUE[2], 52),
            (panel_rect.left + 16, split_y),
            (panel_rect.right - 16, split_y),
            1,
        )

        row_top = panel_rect.top + 10
        title = self.title_font.render("Jail Breaker", True, TEXT_COLOR)
        title_rect = title.get_rect(topleft=(panel_rect.left + 16, row_top))
        surface.blit(title, title_rect)

        keys_label = self.value_font.render(f"Keys: {keys_collected}/{total_keys}", True, KEY_GOLD)
        keys_rect = keys_label.get_rect(midtop=(int(panel_rect.left + panel_rect.width * 0.32), row_top + 2))
        surface.blit(keys_label, keys_rect)

        time_label = self.value_font.render(f"Time: {self._fmt_time(elapsed_seconds)}", True, NEON_BLUE)
        time_rect = time_label.get_rect(midtop=(int(panel_rect.left + panel_rect.width * 0.54), row_top + 2))
        surface.blit(time_label, time_rect)

        health_text = self.value_font.render("Health:", True, TEXT_COLOR)
        health_rect = health_text.get_rect(midtop=(int(panel_rect.left + panel_rect.width * 0.76), row_top + 2))
        surface.blit(health_text, health_rect)

        hearts_start_x = health_rect.right + 18
        hearts_y = health_rect.centery + 1
        for i in range(3):
            col = (255, 92, 92) if i < health else (85, 70, 85)
            cx = hearts_start_x + i * 32
            pygame.draw.circle(surface, col, (cx, hearts_y), 8)
            pygame.draw.circle(surface, BG_COLOR, (cx, hearts_y), 8, 1)

        if objective_text:
            objective = self.objective_font.render(objective_text, True, (142, 214, 242))
            objective_rect = objective.get_rect(center=(panel_rect.centerx, panel_rect.top + 57))
            surface.blit(objective, objective_rect)

        if debug_mode:
            debug_txt = self.small_font.render("DEBUG: ON (V to toggle)", True, (255, 140, 140))
            debug_rect = debug_txt.get_rect(midright=(panel_rect.right - 16, panel_rect.top + 57))
            surface.blit(debug_txt, debug_rect)
