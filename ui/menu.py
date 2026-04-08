from __future__ import annotations

import pygame

from settings import BUTTON_GAP, BUTTON_HEIGHT, BUTTON_WIDTH, NEON_BLUE, PANEL_COLOR, TEXT_COLOR


class Button:
    def __init__(self, text: str, center: tuple[int, int], action: str):
        self.text = text
        self.action = action
        self.rect = pygame.Rect(0, 0, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.rect.center = center

    def draw(
        self, surface: pygame.Surface, font: pygame.font.Font, mouse_pos: tuple[int, int]
    ) -> None:
        hovered = self.rect.collidepoint(mouse_pos)
        fill = (38, 48, 72) if hovered else (29, 35, 53)
        border = (120, 225, 255) if hovered else NEON_BLUE
        glow = pygame.Surface((self.rect.width + 24, self.rect.height + 24), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*NEON_BLUE, 40 if hovered else 18), glow.get_rect(), border_radius=18)
        surface.blit(glow, glow.get_rect(center=self.rect.center))

        pygame.draw.rect(surface, fill, self.rect, border_radius=12)
        pygame.draw.rect(surface, border, self.rect, 2, border_radius=12)
        text_img = font.render(self.text, True, TEXT_COLOR)
        surface.blit(text_img, text_img.get_rect(center=self.rect.center))

    def clicked(self, mouse_pos: tuple[int, int]) -> bool:
        return self.rect.collidepoint(mouse_pos)


class MenuUI:
    def __init__(self, screen_rect: pygame.Rect):
        self.screen_rect = screen_rect
        self.title_font = pygame.font.SysFont("Bahnschrift", 68, bold=True)
        self.end_title_font = pygame.font.SysFont("Bahnschrift", 72, bold=True)
        self.subtitle_font = pygame.font.SysFont("Segoe UI", 20)
        self.button_font = pygame.font.SysFont("Segoe UI Semibold", 42 // 2 + 5, bold=True)
        self.metric_font = pygame.font.SysFont("Segoe UI", 22)
        self.body_font = pygame.font.SysFont("Segoe UI", 20)

        cx = screen_rect.centerx
        self.start_buttons = [
            Button("Start Game", (cx, 0), "start"),
            Button("Instructions", (cx, 0), "instructions"),
            Button("Exit", (cx, 0), "exit"),
        ]
        self.instructions_buttons = [Button("Back", (cx, 0), "menu")]
        self.end_buttons = [
            Button("Play Again", (cx, 0), "restart"),
            Button("Main Menu", (cx, 0), "menu"),
        ]

    @staticmethod
    def _draw_text_with_shadow(
        surface: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        center: tuple[int, int],
        shadow_alpha: int = 80,
    ) -> pygame.Rect:
        shadow = font.render(text, True, (0, 0, 0))
        shadow.set_alpha(shadow_alpha)
        shadow_rect = shadow.get_rect(center=(center[0], center[1] + 3))
        surface.blit(shadow, shadow_rect)
        img = font.render(text, True, color)
        rect = img.get_rect(center=center)
        surface.blit(img, rect)
        return rect

    @staticmethod
    def _stack_buttons(buttons: list[Button], center_x: int, start_y: int) -> None:
        y = start_y
        for button in buttons:
            button.rect.center = (center_x, y)
            y += BUTTON_HEIGHT + BUTTON_GAP

    def _draw_background(self, surface: pygame.Surface) -> None:
        top = pygame.Color(24, 27, 44)
        bottom = pygame.Color(16, 18, 31)
        for y in range(self.screen_rect.height):
            t = y / self.screen_rect.height
            color = top.lerp(bottom, t)
            pygame.draw.line(surface, color, (0, y), (self.screen_rect.width, y))

        halo = pygame.Surface((700, 700), pygame.SRCALPHA)
        pygame.draw.circle(halo, (87, 208, 255, 40), (350, 350), 210)
        pygame.draw.circle(halo, (87, 208, 255, 16), (350, 350), 300)
        surface.blit(halo, halo.get_rect(center=(self.screen_rect.centerx, 130)))

    def _draw_panel(self, surface: pygame.Surface, height: int = 460) -> pygame.Rect:
        panel = pygame.Surface((self.screen_rect.width - 180, height), pygame.SRCALPHA)
        panel.fill((*PANEL_COLOR, 215))
        panel_rect = panel.get_rect(center=(self.screen_rect.centerx, self.screen_rect.centery))
        surface.blit(panel, panel_rect)
        pygame.draw.rect(surface, (87, 208, 255), panel_rect, 2, border_radius=18)
        return panel_rect

    def draw_start(self, surface: pygame.Surface, mouse_pos: tuple[int, int]) -> None:
        self._draw_background(surface)
        panel_rect = self._draw_panel(surface)

        title_rect = self._draw_text_with_shadow(
            surface,
            "Jail Breaker",
            self.title_font,
            TEXT_COLOR,
            (panel_rect.centerx, panel_rect.top + 74),
        )
        subtitle = self.subtitle_font.render(
            "Smart Enemy NPC Stealth Game", True, (134, 205, 238)
        )
        subtitle_rect = subtitle.get_rect(center=(panel_rect.centerx, title_rect.bottom + 28))
        surface.blit(subtitle, subtitle_rect)

        self._stack_buttons(self.start_buttons, panel_rect.centerx, subtitle_rect.bottom + 74)

        for button in self.start_buttons:
            button.draw(surface, self.button_font, mouse_pos)

    def draw_instructions(self, surface: pygame.Surface, mouse_pos: tuple[int, int]) -> None:
        self._draw_background(surface)
        panel_rect = self._draw_panel(surface, 520)
        self._draw_text_with_shadow(
            surface,
            "How To Play",
            self.title_font,
            TEXT_COLOR,
            (panel_rect.centerx, panel_rect.top + 72),
        )

        lines = [
            "Move: W A S D or Arrow Keys",
            "Collect 3 keys, then reach the exit door.",
            "Avoid enemies with vision-based AI states:",
            "PATROL, CHASE, SEARCH, IDLE",
            "Walls block enemy sight.",
            "Press V to toggle AI debug view.",
        ]

        y = panel_rect.top + 152
        for line in lines:
            text = self.body_font.render(line, True, (210, 220, 246))
            surface.blit(text, text.get_rect(center=(panel_rect.centerx, y)))
            y += 44

        self.instructions_buttons[0].rect.center = (panel_rect.centerx, panel_rect.bottom - 56)
        for button in self.instructions_buttons:
            button.draw(surface, self.button_font, mouse_pos)

    def draw_end(
        self,
        surface: pygame.Surface,
        mouse_pos: tuple[int, int],
        victory: bool,
        elapsed: float,
        score: int,
    ) -> None:
        self._draw_background(surface)
        panel_rect = self._draw_panel(surface, 430)
        heading = "You Escaped!" if victory else "Game Over"
        heading_col = (132, 232, 182) if victory else (255, 120, 120)
        self._draw_text_with_shadow(
            surface,
            heading,
            self.end_title_font,
            heading_col,
            (panel_rect.centerx, panel_rect.top + 68),
            shadow_alpha=90,
        )

        mins, secs = int(elapsed) // 60, int(elapsed) % 60
        line1 = self.metric_font.render(f"Time: {mins:02d}:{secs:02d}", True, TEXT_COLOR)
        line2 = self.metric_font.render(f"Score: {score}", True, (255, 220, 125))
        line1_rect = line1.get_rect(center=(panel_rect.centerx, panel_rect.top + 140))
        line2_rect = line2.get_rect(center=(panel_rect.centerx, panel_rect.top + 178))
        surface.blit(line1, line1_rect)
        surface.blit(line2, line2_rect)

        self.end_buttons[0].text = "Play Again" if victory else "Restart"
        self._stack_buttons(self.end_buttons, panel_rect.centerx, panel_rect.top + 282)
        for button in self.end_buttons:
            button.draw(surface, self.button_font, mouse_pos)

    def resolve_click(self, state: str, mouse_pos: tuple[int, int]) -> str | None:
        if state == "menu":
            for button in self.start_buttons:
                if button.clicked(mouse_pos):
                    return button.action
        elif state == "instructions":
            for button in self.instructions_buttons:
                if button.clicked(mouse_pos):
                    return button.action
        else:
            for button in self.end_buttons:
                if button.clicked(mouse_pos):
                    return button.action
        return None
