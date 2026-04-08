from __future__ import annotations

import heapq


class AStarPathfinder:
    def __init__(self, walkable_grid: list[list[bool]]):
        self.grid = walkable_grid
        self.rows = len(walkable_grid)
        self.cols = len(walkable_grid[0]) if self.rows else 0

    def in_bounds(self, tile: tuple[int, int]) -> bool:
        x, y = tile
        return 0 <= x < self.cols and 0 <= y < self.rows

    def is_walkable(self, tile: tuple[int, int]) -> bool:
        x, y = tile
        return self.in_bounds(tile) and self.grid[y][x]

    @staticmethod
    def heuristic(a: tuple[int, int], b: tuple[int, int]) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def neighbors(self, tile: tuple[int, int]) -> list[tuple[int, int]]:
        x, y = tile
        cands = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return [n for n in cands if self.is_walkable(n)]

    def reconstruct_path(
        self,
        came_from: dict[tuple[int, int], tuple[int, int]],
        current: tuple[int, int],
    ) -> list[tuple[int, int]]:
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def find_path(
        self, start: tuple[int, int], goal: tuple[int, int]
    ) -> list[tuple[int, int]]:
        if not self.is_walkable(start) or not self.is_walkable(goal):
            return []
        if start == goal:
            return []

        frontier: list[tuple[int, tuple[int, int]]] = []
        heapq.heappush(frontier, (0, start))

        came_from: dict[tuple[int, int], tuple[int, int]] = {}
        g_score = {start: 0}
        f_score = {start: self.heuristic(start, goal)}

        while frontier:
            _, current = heapq.heappop(frontier)
            if current == goal:
                path = self.reconstruct_path(came_from, current)
                return path[1:]  # Exclude the current tile.

            for nxt in self.neighbors(current):
                tentative_g = g_score[current] + 1
                if tentative_g < g_score.get(nxt, 10**9):
                    came_from[nxt] = current
                    g_score[nxt] = tentative_g
                    f_score[nxt] = tentative_g + self.heuristic(nxt, goal)
                    heapq.heappush(frontier, (f_score[nxt], nxt))

        return []
