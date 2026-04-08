from __future__ import annotations

import random

from settings import (
    ENEMY_IDLE_MAX,
    ENEMY_IDLE_MIN,
    ENEMY_SEARCH_SECONDS,
    PATH_REFRESH_SECONDS,
)
from systems.vision import can_detect_player


PATROL = "PATROL"
CHASE = "CHASE"
SEARCH = "SEARCH"
IDLE = "IDLE"


class EnemyAI:
    def __init__(self, enemy):
        self.enemy = enemy
        self.state = PATROL
        self.last_known_player_tile: tuple[int, int] | None = None
        self.search_timer = ENEMY_SEARCH_SECONDS
        self.idle_timer = random.uniform(ENEMY_IDLE_MIN, ENEMY_IDLE_MAX)
        self.path_refresh_timer = 0.0

    def set_state(self, state: str) -> None:
        self.state = state
        self.enemy.current_state = state

        if state == IDLE:
            self.idle_timer = random.uniform(ENEMY_IDLE_MIN, ENEMY_IDLE_MAX)
            self.enemy.set_path([])
        elif state == SEARCH:
            self.search_timer = ENEMY_SEARCH_SECONDS
            self.path_refresh_timer = 0.0
        elif state == CHASE:
            self.path_refresh_timer = 0.0

    def _update_chase_path(self, pathfinder, player_tile) -> None:
        if self.path_refresh_timer <= 0:
            start_tile = self.enemy.current_tile()
            self.enemy.set_path(pathfinder.find_path(start_tile, player_tile))
            self.path_refresh_timer = PATH_REFRESH_SECONDS

    def update(self, dt, player, wall_rects, pathfinder) -> None:
        enemy_tile = self.enemy.current_tile()
        player_tile = self.enemy.world_to_tile(player.pos)

        sees_player = can_detect_player(
            self.enemy.pos,
            player.pos,
            self.enemy.detection_radius,
            wall_rects,
        )

        if sees_player:
            self.last_known_player_tile = player_tile

        # FSM:
        # PATROL -> CHASE when player is visible.
        # CHASE -> SEARCH when player breaks line-of-sight.
        # SEARCH -> IDLE after timeout at last known location.
        # IDLE   -> PATROL after short pause.
        if self.state == PATROL:
            self.enemy.alerted = False
            if sees_player:
                self.set_state(CHASE)
            else:
                reached_patrol_target = self.enemy.follow_patrol(dt, wall_rects)
                if reached_patrol_target:
                    self.set_state(IDLE)

        elif self.state == CHASE:
            self.enemy.alerted = True
            self.path_refresh_timer -= dt
            self._update_chase_path(pathfinder, player_tile)
            self.enemy.follow_path(dt, wall_rects, self.enemy.chase_speed)

            if not sees_player:
                self.set_state(SEARCH)
                if self.last_known_player_tile:
                    self.enemy.set_path(
                        pathfinder.find_path(enemy_tile, self.last_known_player_tile)
                    )

        elif self.state == SEARCH:
            self.enemy.alerted = False
            if sees_player:
                self.set_state(CHASE)
            else:
                self.search_timer -= dt
                reached = self.enemy.follow_path(dt, wall_rects, self.enemy.search_speed)
                if reached and self.search_timer <= 0:
                    self.set_state(IDLE)

        elif self.state == IDLE:
            self.enemy.alerted = False
            self.idle_timer -= dt
            self.enemy.velocity *= 0
            if sees_player:
                self.set_state(CHASE)
            elif self.idle_timer <= 0:
                self.set_state(PATROL)

    def reset(self) -> None:
        self.last_known_player_tile = None
        self.set_state(PATROL)
