from __future__ import annotations

import os
import random
import sys

import pygame

from ai.pathfinding import AStarPathfinder
from entities.enemy import Enemy
from entities.exit_door import ExitDoor
from entities.key_item import KeyItem
from entities.particle import Particle
from entities.player import Player
from settings import (
    ASSETS_DIR,
    BG_COLOR,
    ENEMY_RED,
    FPS,
    FLOOR_COLOR,
    HIT_PARTICLE_COUNT,
    HUD_HEIGHT,
    KEYS_TO_ESCAPE,
    KEY_GOLD,
    KEY_PARTICLE_COUNT,
    LEVEL_PATH,
    MAP_COLS,
    MAP_OFFSET_X,
    MAP_OFFSET_Y,
    MAP_ROWS,
    NEON_BLUE,
    PLAYER_MAX_HEALTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TILE_SIZE,
    TITLE,
    WALL_COLOR,
)
from ui.hud import HUD
from ui.menu import MenuUI


def _build_player_surface() -> pygame.Surface:
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    pygame.draw.circle(surf, (76, 212, 255), (TILE_SIZE // 2, TILE_SIZE // 2), TILE_SIZE // 2 - 2)
    pygame.draw.circle(surf, (180, 245, 255), (TILE_SIZE // 2 - 4, TILE_SIZE // 2 - 5), 6)
    pygame.draw.circle(surf, (20, 25, 40), (TILE_SIZE // 2 + 4, TILE_SIZE // 2 + 3), 3)
    return surf


def _build_enemy_surface() -> pygame.Surface:
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    pygame.draw.polygon(
        surf,
        (255, 100, 100),
        [
            (TILE_SIZE // 2, 2),
            (TILE_SIZE - 4, TILE_SIZE // 2),
            (TILE_SIZE // 2, TILE_SIZE - 2),
            (4, TILE_SIZE // 2),
        ],
    )
    pygame.draw.circle(surf, (255, 165, 165), (TILE_SIZE // 2, TILE_SIZE // 2), 6, 2)
    return surf


def _build_floor_surface() -> pygame.Surface:
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    surf.fill(FLOOR_COLOR)
    for i in range(0, TILE_SIZE, 4):
        alpha = 13 if i % 8 == 0 else 8
        pygame.draw.line(surf, (60, 76, 104, alpha), (0, i), (TILE_SIZE, i))
    for _ in range(12):
        x = random.randint(0, TILE_SIZE - 1)
        y = random.randint(0, TILE_SIZE - 1)
        surf.set_at((x, y), (65, 84, 114, 36))
    return surf


def _build_wall_surface() -> pygame.Surface:
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    surf.fill(WALL_COLOR)
    pygame.draw.rect(surf, (78, 82, 112), (2, 2, TILE_SIZE - 4, TILE_SIZE - 4), border_radius=5)
    pygame.draw.rect(surf, (42, 45, 66), (0, TILE_SIZE - 6, TILE_SIZE, 6))
    pygame.draw.rect(surf, (126, 132, 168), (2, 2, TILE_SIZE - 4, TILE_SIZE - 4), 1, border_radius=5)
    return surf


def _build_key_surface() -> pygame.Surface:
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    center = (TILE_SIZE // 2 - 2, TILE_SIZE // 2 - 2)
    pygame.draw.circle(surf, KEY_GOLD, center, 6, 3)
    pygame.draw.rect(surf, KEY_GOLD, (center[0] + 6, center[1] - 1, 12, 3), border_radius=2)
    pygame.draw.rect(surf, KEY_GOLD, (center[0] + 14, center[1] - 1, 2, 7))
    pygame.draw.rect(surf, KEY_GOLD, (center[0] + 10, center[1] - 1, 2, 5))
    return surf


def _build_exit_surface() -> pygame.Surface:
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    pygame.draw.rect(surf, (75, 122, 160), (6, 3, TILE_SIZE - 12, TILE_SIZE - 6), border_radius=4)
    pygame.draw.rect(surf, (42, 58, 82), (8, 5, TILE_SIZE - 16, TILE_SIZE - 10), border_radius=3)
    pygame.draw.circle(surf, (170, 210, 240), (TILE_SIZE - 11, TILE_SIZE // 2), 2)
    return surf


def ensure_assets() -> None:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    generators = {
        "player.png": _build_player_surface,
        "enemy.png": _build_enemy_surface,
        "wall.png": _build_wall_surface,
        "floor.png": _build_floor_surface,
        "key.png": _build_key_surface,
        "exit.png": _build_exit_surface,
    }
    for filename, build in generators.items():
        path = os.path.join(ASSETS_DIR, filename)
        if not os.path.exists(path):
            pygame.image.save(build(), path)


def load_assets() -> dict[str, pygame.Surface]:
    return {
        "player": pygame.image.load(os.path.join(ASSETS_DIR, "player.png")).convert_alpha(),
        "enemy": pygame.image.load(os.path.join(ASSETS_DIR, "enemy.png")).convert_alpha(),
        "wall": pygame.image.load(os.path.join(ASSETS_DIR, "wall.png")).convert_alpha(),
        "floor": pygame.image.load(os.path.join(ASSETS_DIR, "floor.png")).convert_alpha(),
        "key": pygame.image.load(os.path.join(ASSETS_DIR, "key.png")).convert_alpha(),
        "exit": pygame.image.load(os.path.join(ASSETS_DIR, "exit.png")).convert_alpha(),
    }


class Level:
    def __init__(self, level_path: str, assets: dict[str, pygame.Surface]):
        self.assets = assets
        self.map_rect = pygame.Rect(
            MAP_OFFSET_X,
            MAP_OFFSET_Y,
            MAP_COLS * TILE_SIZE,
            MAP_ROWS * TILE_SIZE,
        )
        # Keep player movement inside the inner walkable area,
        # excluding the outer border wall ring.
        self.play_rect = pygame.Rect(
            MAP_OFFSET_X + TILE_SIZE,
            MAP_OFFSET_Y + TILE_SIZE,
            (MAP_COLS - 2) * TILE_SIZE,
            (MAP_ROWS - 2) * TILE_SIZE,
        )
        self.grid = self._load_grid(level_path)
        self.walkable: list[list[bool]] = []
        self.wall_rects: list[pygame.Rect] = []
        self.wall_tiles: list[tuple[int, int]] = []
        self.key_tiles: list[tuple[int, int]] = []
        self.enemy_tiles: list[tuple[int, int]] = []
        self.player_tile = (1, 1)
        self.exit_tile = (MAP_COLS - 2, MAP_ROWS - 2)
        self._parse_grid()
        self.map_surface = self._render_map()

    @staticmethod
    def _load_grid(level_path: str) -> list[str]:
        with open(level_path, "r", encoding="utf-8") as f:
            lines = [line.rstrip("\n") for line in f if line.strip()]
        if len(lines) != MAP_ROWS or any(len(line) != MAP_COLS for line in lines):
            raise ValueError("Level map must be exactly 20x20 tiles.")
        return lines

    def _parse_grid(self) -> None:
        for y, row in enumerate(self.grid):
            walk_row: list[bool] = []
            for x, cell in enumerate(row):
                tile_rect = pygame.Rect(
                    MAP_OFFSET_X + x * TILE_SIZE,
                    MAP_OFFSET_Y + y * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                )
                is_wall = cell == "#"
                walk_row.append(not is_wall)
                if is_wall:
                    self.wall_rects.append(tile_rect)
                    self.wall_tiles.append((x, y))
                if cell == "P":
                    self.player_tile = (x, y)
                elif cell == "K":
                    self.key_tiles.append((x, y))
                elif cell == "G":
                    self.enemy_tiles.append((x, y))
                elif cell == "E":
                    self.exit_tile = (x, y)
            self.walkable.append(walk_row)

    def _render_map(self) -> pygame.Surface:
        surface = pygame.Surface((MAP_COLS * TILE_SIZE, MAP_ROWS * TILE_SIZE), pygame.SRCALPHA)

        for y in range(MAP_ROWS):
            for x in range(MAP_COLS):
                surface.blit(self.assets["floor"], (x * TILE_SIZE, y * TILE_SIZE))
                if (x + y) % 2 == 0:
                    shade = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                    shade.fill((0, 0, 0, 16))
                    surface.blit(shade, (x * TILE_SIZE, y * TILE_SIZE))

        for x, y in self.wall_tiles:
            shadow = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(shadow, (0, 0, 0, 90), (2, 4, TILE_SIZE - 2, TILE_SIZE - 2), border_radius=4)
            surface.blit(shadow, (x * TILE_SIZE, y * TILE_SIZE))
            surface.blit(self.assets["wall"], (x * TILE_SIZE, y * TILE_SIZE))
        return surface

    @staticmethod
    def tile_to_world(tile: tuple[int, int]) -> tuple[int, int]:
        tx, ty = tile
        return (
            MAP_OFFSET_X + tx * TILE_SIZE + TILE_SIZE // 2,
            MAP_OFFSET_Y + ty * TILE_SIZE + TILE_SIZE // 2,
        )

    def is_walkable(self, tile: tuple[int, int]) -> bool:
        tx, ty = tile
        return 0 <= tx < MAP_COLS and 0 <= ty < MAP_ROWS and self.walkable[ty][tx]

    def patrol_for_spawn(self, spawn_tile: tuple[int, int]) -> list[tuple[int, int]]:
        points = [spawn_tile]
        for dx, dy in ((4, 0), (0, 4), (-4, 0), (0, -4)):
            chosen = None
            for step in range(4, 0, -1):
                candidate = (spawn_tile[0] + dx * step // 4, spawn_tile[1] + dy * step // 4)
                if self.is_walkable(candidate):
                    chosen = candidate
                    break
            if chosen and chosen not in points:
                points.append(chosen)

        if len(points) <= 1:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                candidate = (spawn_tile[0] + dx, spawn_tile[1] + dy)
                if self.is_walkable(candidate):
                    points.append(candidate)
        return points


class AIGuardianGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        ensure_assets()
        self.assets = load_assets()

        self.menu_ui = MenuUI(self.screen.get_rect())
        self.hud = HUD(SCREEN_WIDTH, HUD_HEIGHT)
        self.debug_font = pygame.font.SysFont("Consolas", 14, bold=True)

        self.state = "menu"
        self.debug_ai = False
        self.final_time = 0.0
        self.score = 0
        self.elapsed_seconds = 0.0

        self.start_new_game()
        self.state = "menu"

    def start_new_game(self) -> None:
        self.level = Level(LEVEL_PATH, self.assets)
        self.pathfinder = AStarPathfinder(self.level.walkable)

        self.player = Player(self.level.tile_to_world(self.level.player_tile), self.assets["player"])
        self.player.health = PLAYER_MAX_HEALTH
        self.player.keys_collected = 0

        self.keys = pygame.sprite.Group()
        for tile in self.level.key_tiles:
            self.keys.add(KeyItem(self.level.tile_to_world(tile), self.assets["key"]))

        self.enemies = pygame.sprite.Group()
        for tile in self.level.enemy_tiles:
            patrol_points = self.level.patrol_for_spawn(tile)
            self.enemies.add(
                Enemy(
                    spawn_pos=self.level.tile_to_world(tile),
                    spawn_tile=tile,
                    image=self.assets["enemy"],
                    patrol_points=patrol_points,
                )
            )

        self.exit_door = ExitDoor(self.level.tile_to_world(self.level.exit_tile), self.assets["exit"])
        self.particles = pygame.sprite.Group()
        self.entity_group = pygame.sprite.Group(self.player, *self.enemies.sprites())

        self.round_start_ms = pygame.time.get_ticks()
        self.elapsed_seconds = 0.0
        self.final_time = 0.0
        self.score = 0

    def spawn_particles(
        self,
        pos: tuple[int, int],
        count: int,
        color: tuple[int, int, int],
    ) -> None:
        for _ in range(count):
            self.particles.add(Particle(pos, color))

    def calculate_score(self, victory: bool) -> int:
        time_bonus = max(0, int(900 - self.elapsed_seconds * 8))
        key_bonus = self.player.keys_collected * 220
        hp_bonus = self.player.health * 180
        state_bonus = 600 if victory else 0
        return max(0, key_bonus + hp_bonus + time_bonus + state_bonus)

    def _handle_menu_action(self, action: str | None) -> None:
        if action is None:
            return
        if action in ("start", "restart"):
            self.start_new_game()
            self.state = "playing"
        elif action == "instructions":
            self.state = "instructions"
        elif action == "menu":
            self.state = "menu"
        elif action == "exit":
            self.running = False

    def _player_caught(self) -> None:
        if not self.player.take_hit():
            return
        self.spawn_particles(self.player.rect.center, HIT_PARTICLE_COUNT, ENEMY_RED)
        if self.player.health <= 0:
            self.final_time = self.elapsed_seconds
            self.score = self.calculate_score(victory=False)
            self.state = "game_over"
            return

        self.player.reset_to_spawn()
        for enemy in self.enemies:
            enemy.reset_to_spawn()

    def update_playing(self, dt: float) -> None:
        self.elapsed_seconds = (pygame.time.get_ticks() - self.round_start_ms) / 1000.0

        self.player.update(dt, self.level.wall_rects, self.level.play_rect)
        self.keys.update(dt)
        self.exit_door.update(dt, self.player.keys_collected)
        self.particles.update(dt)

        for enemy in self.enemies:
            enemy.update(dt, self.player, self.level.wall_rects, self.pathfinder)

        pickup_zone = self.player.rect.inflate(14, 14)
        collected = [key for key in self.keys.sprites() if pickup_zone.colliderect(key.rect)]
        if collected:
            for key in collected:
                key.kill()
            self.player.keys_collected += len(collected)
            for key in collected:
                self.spawn_particles(key.rect.center, KEY_PARTICLE_COUNT, KEY_GOLD)

        if pygame.sprite.spritecollideany(
            self.player, self.enemies, collided=pygame.sprite.collide_circle
        ):
            self._player_caught()

        if self.exit_door.unlocked and pickup_zone.colliderect(self.exit_door.rect):
            self.final_time = self.elapsed_seconds
            self.score = self.calculate_score(victory=True)
            self.state = "victory"

    def draw_playing(self) -> None:
        self.screen.fill(BG_COLOR)

        vignette = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.ellipse(
            vignette, (0, 0, 0, 90), pygame.Rect(60, HUD_HEIGHT + 24, SCREEN_WIDTH - 120, SCREEN_HEIGHT - 130), 2
        )
        pygame.draw.rect(vignette, (0, 0, 0, 25), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

        self.screen.blit(self.level.map_surface, (MAP_OFFSET_X, MAP_OFFSET_Y))
        self.exit_door.draw(self.screen)

        for key in self.keys:
            key.draw(self.screen)

        drawables = [*self.enemies.sprites(), self.player]
        drawables.sort(key=lambda spr: spr.rect.centery)
        for sprite in drawables:
            if isinstance(sprite, Player):
                sprite.draw(self.screen)
            else:
                sprite.draw(self.screen, debug=self.debug_ai, debug_font=self.debug_font)

        for particle in self.particles:
            particle.draw(self.screen)

        self.screen.blit(vignette, (0, 0))

        self.hud.draw(
            self.screen,
            keys_collected=self.player.keys_collected,
            total_keys=KEYS_TO_ESCAPE,
            health=self.player.health,
            elapsed_seconds=self.elapsed_seconds,
            debug_mode=self.debug_ai,
            objective_text=(
                "Collect all keys to unlock exit"
                if not self.exit_door.unlocked
                else "Exit unlocked - reach the door!"
            ),
        )

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "playing":
                            self.state = "menu"
                        else:
                            self.running = False
                    elif event.key == pygame.K_v and self.state == "playing":
                        self.debug_ai = not self.debug_ai
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state in ("menu", "instructions", "game_over", "victory"):
                        action = self.menu_ui.resolve_click(self.state, mouse_pos)
                        self._handle_menu_action(action)

            if self.state == "playing":
                self.update_playing(dt)
                self.draw_playing()
            elif self.state == "menu":
                self.menu_ui.draw_start(self.screen, mouse_pos)
            elif self.state == "instructions":
                self.menu_ui.draw_instructions(self.screen, mouse_pos)
            elif self.state == "game_over":
                self.menu_ui.draw_end(
                    self.screen,
                    mouse_pos,
                    victory=False,
                    elapsed=self.final_time,
                    score=self.score,
                )
            elif self.state == "victory":
                self.menu_ui.draw_end(
                    self.screen,
                    mouse_pos,
                    victory=True,
                    elapsed=self.final_time,
                    score=self.score,
                )

            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = AIGuardianGame()
    game.run()
