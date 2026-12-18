"""Board logic copied from ../minesweeper.py (UI-free, no tkinter)."""
import random

LEVELS = {"Beginner": (9, 9, 10), "Intermediate": (16, 16, 40), "Expert": (30, 16, 99)}


class Board:
    """Pure game logic (headless-testable)."""
    def __init__(self, w, h, mines, rng=None):
        self.w, self.h, self.mines = w, h, mines
        self.rng = rng or random.Random()
        self.reset()

    def reset(self):
        self.mine = [[False]*self.w for _ in range(self.h)]
        self.revealed = [[False]*self.w for _ in range(self.h)]
        self.flag = [[0]*self.w for _ in range(self.h)]  # 0 none 1 flag 2 ?
        self.placed = False
        self.over = False
        self.won = False
        self.exploded = None
        self.revealed_count = 0

    def neighbors(self, x, y):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    nx, ny = x+dx, y+dy
                    if 0 <= nx < self.w and 0 <= ny < self.h:
                        yield nx, ny

    def place(self, safe_x, safe_y):
        cells = [(x, y) for y in range(self.h) for x in range(self.w)
                 if not (x == safe_x and y == safe_y)]
        for x, y in self.rng.sample(cells, self.mines):
            self.mine[y][x] = True
        self.placed = True

    def count(self, x, y):
        return sum(self.mine[ny][nx] for nx, ny in self.neighbors(x, y))

    def flags_used(self):
        return sum(c == 1 for row in self.flag for c in row)

    def reveal(self, x, y):
        """Returns 'mine', 'win', 'ok', or None if no-op."""
        if self.over or self.revealed[y][x] or self.flag[y][x] == 1:
            return None
        if not self.placed:
            self.place(x, y)  # first click never a mine (classic rule)
        if self.mine[y][x]:
            self.over, self.exploded = True, (x, y)
            self.revealed[y][x] = True
            return "mine"
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if self.revealed[cy][cx] or self.flag[cy][cx] == 1:
                continue
            self.revealed[cy][cx] = True
            self.revealed_count += 1
            if self.count(cx, cy) == 0:
                stack.extend(self.neighbors(cx, cy))
        if self.revealed_count == self.w*self.h - self.mines:
            self.over = self.won = True
            return "win"
        return "ok"

    def chord(self, x, y):
        if not self.revealed[y][x] or self.over:
            return None
        ns = list(self.neighbors(x, y))
        if sum(self.flag[ny][nx] == 1 for nx, ny in ns) != self.count(x, y):
            return None
        result = "ok"
        for nx, ny in ns:
            if not self.revealed[ny][nx] and self.flag[ny][nx] != 1:
                r = self.reveal(nx, ny)
                if r in ("mine", "win"):
                    result = r
        return result

    def toggle_flag(self, x, y):
        if self.over or self.revealed[y][x]:
            return None
        self.flag[y][x] = (self.flag[y][x] + 1) % 3
        return self.flag[y][x]
