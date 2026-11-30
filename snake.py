"""贪吃蛇 —— 单文件版，只用 Python 自带 tkinter，无需安装任何库。

运行：python snake.py
操作：方向键 / WASD 移动    空格 暂停     R 重新开始
"""

import random
import tkinter as tk

CELL, COLS, ROWS = 24, 22, 22
W, H = CELL * COLS, CELL * ROWS
BASE_MS, MIN_MS, STEP_MS = 140, 60, 5

UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)

BG, GRID, HEAD, BODY, FOOD, TEXT, DIM = (
    "#0f172a", "#1b2437", "#22c55e", "#4ade80", "#f43f5e", "#e2e8f0", "#94a3b8",
)


class Game:
    def __init__(self, root):
        self.root = root
        root.title("贪吃蛇")
        root.resizable(False, False)
        root.configure(bg=BG)

        self.bar = tk.Label(root, bg=BG, fg=TEXT, anchor="w", padx=12, pady=8,
                            font=("Segoe UI", 12, "bold"))
        self.bar.pack(fill="x")

        self.cv = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
        self.cv.pack()

        self.best = 0
        self.timer = None
        self.bind()
        self.reset()

    # ---------- 输入 ----------
    def bind(self):
        keys = {
            UP: ("<Up>", "<w>", "<W>"),
            DOWN: ("<Down>", "<s>", "<S>"),
            LEFT: ("<Left>", "<a>", "<A>"),
            RIGHT: ("<Right>", "<d>", "<D>"),
        }
        for d, names in keys.items():
            for n in names:
                self.root.bind(n, lambda e, d=d: self.turn(d))
        self.root.bind("<space>", lambda e: self.pause())
        self.root.bind("<r>", lambda e: self.reset())
        self.root.bind("<R>", lambda e: self.reset())

    def turn(self, d):
        if self.state == "over":
            return
        if self.state == "ready":
            self.state = "running"
        # 禁止掉头：与当前方向相反或相同的输入直接丢弃
        if d == self.dir or d == (-self.dir[0], -self.dir[1]):
            return
        self.next_dir = d

    def pause(self):
        if self.state == "running":
            self.state, self.cancel()
        elif self.state == "paused":
            self.state = "running"
            self.timer = self.root.after(self.ms, self.tick)
        self.draw()

    # ---------- 状态 ----------
    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.dir = self.next_dir = RIGHT
        self.score = 0
        self.ms = BASE_MS
        self.state = "ready"
        self.won = False
        self.cancel()
        self.food = self.new_food()
        self.draw()

    def new_food(self):
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in self.snake]
        return random.choice(free) if free else None

    def cancel(self):
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None

    # ---------- 主循环 ----------
    def tick(self):
        self.timer = None
        if self.state != "running":
            return

        self.dir = self.next_dir
        hx, hy = self.snake[0]
        head = (hx + self.dir[0], hy + self.dir[1])

        if not (0 <= head[0] < COLS and 0 <= head[1] < ROWS) or head in self.snake[:-1]:
            return self.over()

        self.snake.insert(0, head)
        if head == self.food:
            self.score += 10
            self.best = max(self.best, self.score)
            self.ms = max(MIN_MS, self.ms - STEP_MS)
            self.food = self.new_food()
            if self.food is None:
                return self.over(won=True)
        else:
            self.snake.pop()

        self.draw()
        self.timer = self.root.after(self.ms, self.tick)

    def over(self, won=False):
        self.state, self.won = "over", won
        self.cancel()
        self.draw()

    # ---------- 绘制 ----------
    def draw(self):
        c = self.cv
        c.delete("all")

        for x in range(COLS + 1):
            c.create_line(x * CELL, 0, x * CELL, H, fill=GRID)
        for y in range(ROWS + 1):
            c.create_line(0, y * CELL, W, y * CELL, fill=GRID)

        if self.food:
            fx, fy, p = *self.food, 3
            c.create_oval(fx * CELL + p, fy * CELL + p,
                          (fx + 1) * CELL - p, (fy + 1) * CELL - p,
                          fill=FOOD, outline="")

        for i, (x, y) in enumerate(self.snake):
            p = 0 if i == 0 else 1
            c.create_rectangle(x * CELL + p, y * CELL + p,
                               (x + 1) * CELL - p, (y + 1) * CELL - p,
                               fill=HEAD if i == 0 else BODY, outline="")

        self.bar.config(text=f"得分 {self.score}    长度 {len(self.snake)}    "
                             f"最高 {self.best}    速度 {self.ms}ms")

        if self.state == "ready":
            self.tip("按方向键开始", "方向键 / WASD 移动    空格暂停    R 重开")
        elif self.state == "paused":
            self.tip("已暂停", "按空格继续")
        elif self.state == "over":
            self.tip("通关！" if self.won else "游戏结束",
                     f"得分 {self.score}    按 R 重新开始")

    def tip(self, title, sub):
        self.cv.create_rectangle(0, 0, W, H, fill=BG, stipple="gray50", outline="")
        self.cv.create_text(W / 2, H / 2 - 18, text=title, fill=TEXT,
                            font=("Microsoft YaHei", 26, "bold"))
        self.cv.create_text(W / 2, H / 2 + 22, text=sub, fill=DIM,
                            font=("Microsoft YaHei", 11))


if __name__ == "__main__":
    root = tk.Tk()
    Game(root)
    root.mainloop()
