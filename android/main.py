"""Minesweeper Prototype — Kivy/Android port.
Same Board logic as the desktop game (board.py, no tkinter).
Tap = reveal, long-press = flag cycle, tap a revealed number = chord.
Cheats (touch adaptations of the classic codes):
  * xyzzy detector: triple-tap the smiley to arm it; the dot at the
    top-left turns white over a safe square / black over a mine while
    you touch a cell.
  * Timer freeze: triple-tap the timer.
"""
import math, random, time
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from board import Board, LEVELS

NUM_COLORS = {1: (0, 0, 1, 1), 2: (0, .5, 0, 1), 3: (1, 0, 0, 1),
              4: (0, 0, .5, 1), 5: (.5, 0, 0, 1), 6: (0, .5, .5, 1),
              7: (0, 0, 0, 1), 8: (.5, .5, .5, 1)}


class Cell(Button):
    def __init__(self, app, x, y, **kw):
        super().__init__(**kw)
        self.app, self.x, self.y = app, x, y
        self._down_at = 0
        self._long = None

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._down_at = time.time()
            self.app.detector_touch(self.x, self.y)
            self._long = Clock.schedule_once(lambda dt: self.app.flag(self.x, self.y), 0.45)
            return True
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self._long:
            self._long.cancel(); self._long = None
        if self.collide_point(*touch.pos) and time.time() - self._down_at < 0.45:
            self.app.tap(self.x, self.y)
            return True
        return super().on_touch_up(touch)


class WinOverlay(Widget):
    """Big cool smiley + confetti celebration (original drawing)."""
    def __init__(self, elapsed, on_dismiss, **kw):
        super().__init__(**kw)
        self.elapsed, self.on_dismiss = elapsed, on_dismiss
        self.until = time.time() + 5
        colors = [(1, .25, .25), (1, .82, .25), (.25, .65, 1),
                  (.32, .85, .54), (1, .48, .78), (.61, .36, .9)]
        self.pieces = [{"x": random.random(), "y": random.uniform(1, 1.25),
                        "vy": random.uniform(.12, .28),
                        "s": random.uniform(6, 13),
                        "c": random.choice(colors),
                        "ph": random.uniform(0, 6.28)} for _ in range(140)]
        mins, secs = divmod(elapsed, 60)
        t = "%d:%02d" % (mins, secs) if mins else "%d seconds" % secs
        self.title = Label(text="You win!", font_size=44, bold=True,
                           color=(0, 0, 0, 1))
        self.sub = Label(text="Time: %s\nTap to close" % t, font_size=22,
                         halign="center", color=(.2, .2, .2, 1))
        self.add_widget(self.title)
        self.add_widget(self.sub)
        self.bind(size=self._layout, pos=self._layout)
        self._job = Clock.schedule_interval(self._step, 1 / 30)

    def _layout(self, *_):
        self.title.center = (self.center_x, self.center_y - 90)
        self.sub.center = (self.center_x, self.center_y - 150)

    def _step(self, dt):
        for p in self.pieces:
            p["y"] -= p["vy"] * dt
            if p["y"] < -0.03 and time.time() < self.until:
                p["y"] = random.uniform(1, 1.1)
                p["x"] = random.random()
        self.pieces = [p for p in self.pieces if p["y"] > -0.04]
        self.canvas.before.clear()
        with self.canvas.before:
            Color(.75, .75, .75, .96)
            Rectangle(pos=self.pos, size=self.size)
            # big yellow cool face with sunglasses
            r = min(self.width, self.height) * 0.18
            cx, cy = self.center_x, self.center_y + 60
            Color(1, .92, 0, 1)
            Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
            Color(0, 0, 0, 1)
            Line(circle=(cx, cy, r), width=3)
            Rectangle(pos=(cx - .72 * r, cy + .08 * r),
                      size=(.62 * r, .38 * r))
            Rectangle(pos=(cx + .1 * r, cy + .08 * r),
                      size=(.62 * r, .38 * r))
            pts = []
            for i in range(21):
                a = math.pi + i / 20 * math.pi
                pts += [cx + .55 * r * math.cos(a),
                        cy - .12 * r + .42 * r * math.sin(a)]
            Line(points=pts, width=4)
            for p in self.pieces:
                Color(*p["c"], 1)
                Rectangle(pos=(self.x + p["x"] * self.width,
                               self.y + p["y"] * self.height),
                          size=(p["s"], p["s"] * .55))
        if not self.pieces:
            self._job.cancel()

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._job.cancel()
            self.on_dismiss()
            return True
        return super().on_touch_down(touch)


class MinesweeperApp(App):
    def build(self):
        self.level = "Beginner"
        self.detector = False
        self.frozen = False
        self.elapsed = 0
        self.started = False
        self._face_taps = []
        self._timer_taps = []
        self.overlay = None
        outer = FloatLayout()
        root = BoxLayout(orientation="vertical")
        header = BoxLayout(size_hint_y=None, height=64)
        self.dot = Label(text=" ", size_hint_x=None, width=24)
        self.mines_lbl = Label(text="010", color=(1, 0, 0, 1), font_size=32)
        self.face = Button(text=":-)", font_size=24)
        self.face.bind(on_release=lambda *_: self.face_tap())
        self.timer_lbl = Button(text="000", color=(1, 0, 0, 1), font_size=32,
                                 background_color=(0, 0, 0, 1))
        self.timer_lbl.bind(on_release=lambda *_: self.timer_tap())
        spinner = Spinner(text=self.level, values=list(LEVELS))
        spinner.bind(text=lambda _, v: self.new_game(v))
        for w in (self.dot, self.mines_lbl, self.face, self.timer_lbl, spinner):
            header.add_widget(w)
        root.add_widget(header)
        self.grid = GridLayout(cols=9)
        root.add_widget(self.grid)
        outer.add_widget(root)
        self.outer = outer
        Clock.schedule_interval(self.tick, 1)
        self.new_game(self.level)
        return outer

    def show_win(self):
        self.hide_win()
        self.overlay = WinOverlay(self.elapsed, self.hide_win,
                                  size_hint=(1, 1))
        self.outer.add_widget(self.overlay)

    def hide_win(self):
        if self.overlay:
            self.outer.remove_widget(self.overlay)
            self.overlay = None

    def new_game(self, level):
        self.hide_win()
        self.level = level
        w, h, mines = LEVELS[level]
        self.board = Board(w, h, mines)
        self.elapsed, self.started, self.frozen = 0, False, False
        self.grid.clear_widgets()
        self.grid.cols = w
        self.cells = {}
        for y in range(h):
            for x in range(w):
                c = Cell(self, x, y, text="")
                self.cells[(x, y)] = c
                self.grid.add_widget(c)
        self.refresh()

    def _triple(self, taps):
        now = time.time()
        taps[:] = [t for t in taps if now - t < 1.0] + [now]
        return len(taps) >= 3

    def face_tap(self):
        if self._triple(self._face_taps):
            self.detector = not self.detector
            self._face_taps = []
        else:
            Clock.schedule_once(
                lambda dt: self.new_game(self.level) if not self._face_taps else None, 1.05)

    def timer_tap(self):
        if self._triple(self._timer_taps):
            self.frozen = True
            self._timer_taps = []

    def detector_touch(self, x, y):
        if self.detector and self.board.placed:
            mine = self.board.mine[y][x]
            self.dot.text = "●"
            self.dot.color = (0, 0, 0, 1) if mine else (1, 1, 1, 1)

    def tap(self, x, y):
        b = self.board
        if b.revealed[y][x]:
            result = b.chord(x, y)
        else:
            result = b.reveal(x, y)
            if result:
                self.started = True
        self.refresh(result)

    def flag(self, x, y):
        self.board.toggle_flag(x, y)
        self.refresh()

    def tick(self, dt):
        if self.started and not self.frozen and not self.board.over:
            self.elapsed = min(999, self.elapsed + 1)
            self.timer_lbl.text = "%03d" % self.elapsed

    def refresh(self, result=None):
        b = self.board
        if result == "win":
            for y in range(b.h):
                for x in range(b.w):
                    if b.mine[y][x]:
                        b.flag[y][x] = 1
            self.show_win()
        self.mines_lbl.text = "%03d" % (b.mines - b.flags_used())
        self.timer_lbl.text = "%03d" % self.elapsed
        self.face.text = "B-)" if b.won else "X-(" if b.over else ":-)"
        for (x, y), c in self.cells.items():
            if b.revealed[y][x]:
                if b.mine[y][x]:
                    c.text, c.color = "*", (1, 0, 0, 1)
                else:
                    n = b.count(x, y)
                    c.text = str(n) if n else ""
                    c.color = NUM_COLORS.get(n, (0, 0, 0, 1))
                c.background_color = (.85, .85, .85, 1)
            elif b.over and b.mine[y][x] and b.flag[y][x] != 1:
                c.text, c.color = "*", (0, 0, 0, 1)
            else:
                c.text = {0: "", 1: "F", 2: "?"}[b.flag[y][x]]
                c.color = (1, 0, 0, 1)
                c.background_color = (.75, .75, .75, 1)


if __name__ == "__main__":
    MinesweeperApp().run()
