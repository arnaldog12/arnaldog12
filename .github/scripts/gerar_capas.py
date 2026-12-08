"""Gera as capas em pixel art dos projetos (assets/projeto-*.svg)."""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets"
BG, DIM, G, L, W, Y, B = "#0a1530", "#1a2a52", "#8fa8d3", "#d3dbe8", "#f1f4f9", "#ffd27a", "#6f9dff"


class Px:
    def __init__(self, w, h):
        self.w, self.h, self.c = w, h, {}
        for x in range(0, w, 6):
            for y in range(0, h, 6):
                self.p(x, y, DIM)

    def p(self, x, y, c, s=1):
        for i in range(s):
            for j in range(s):
                if 0 <= x + i < self.w and 0 <= y + j < self.h:
                    self.c[(x + i, y + j)] = c

    def line(self, x0, y0, x1, y1, c, s=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.p(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c, s)

    def disc(self, cx, cy, r, c):
        for x in range(cx - r, cx + r + 1):
            for y in range(cy - r, cy + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * .6:
                    self.p(x, y, c)

    def node(self, x, y, r, c):
        self.disc(x, y, r, c)
        self.disc(x, y, r - 2, BG)
        self.p(x, y, c)

    def box(self, x, y, w, h, c):
        for i in range(w):
            for j in range(h):
                self.p(x + i, y + j, c if i in (0, w - 1) or j in (0, h - 1) else BG)

    def save(self, name, label, s=8):
        r = "".join(f'<rect x="{x * s}" y="{y * s}" width="{s - 1}" height="{s - 1}" fill="{c}"/>' for (x, y), c in self.c.items())
        (OUT / f"projeto-{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w * s} {self.h * s}" role="img" aria-label="{label}">'
            f'<rect width="100%" height="100%" rx="12" fill="{BG}"/>{r}'
            f'<rect x="2" y="2" width="{self.w * s - 4}" height="{self.h * s - 4}" rx="11" fill="none" stroke="{G}" stroke-width="3"/></svg>',
            encoding="utf-8")


def net(d, xs, layers, cy, gap, r, cols):
    pos = [[(x, round(cy + (i - (n - 1) / 2) * gap)) for i in range(n)] for x, n in zip(xs, layers)]
    for a, b in zip(pos, pos[1:]):
        for p in a:
            for q in b:
                d.line(*p, *q, "#3d5590")
    for col, c in zip(pos, cols):
        for p in col:
            d.node(*p, r, c)


random.seed(7)
# curso: um neuronio, do somatorio ate a curva sigmoide
d = Px(120, 30)
for i, c in enumerate((Y, L, B)):
    d.line(16, 6 + i * 9, 50, 15, "#3d5590")
    d.node(14, 6 + i * 9, 3, c)
d.disc(52, 15, 9, G); d.disc(52, 15, 7, BG)
for a, b in (((49, 11), (55, 11)), ((49, 11), (52, 15)), ((52, 15), (49, 19)), ((49, 19), (55, 19))):
    d.line(*a, *b, W)
d.line(62, 15, 72, 15, G)
d.box(74, 4, 34, 23, L)
prev = None
for x in range(76, 106):
    y = round(23 - 15 / (1 + math.exp(-(x - 91) / 2.6)))
    if prev:
        d.line(*prev, x, y, Y)
    prev = (x, y)
d.save("manual", "Pixel art: a neuron and a sigmoid curve")

# machine learning: dispersao e fronteira
d = Px(60, 30)
d.line(6, 3, 6, 26, L); d.line(6, 26, 54, 26, L)
for _ in range(13):
    d.p(random.randint(10, 24), random.randint(5, 14), Y, 2)
    d.p(random.randint(34, 50), random.randint(13, 22), B, 2)
d.line(14, 24, 46, 4, G)
d.save("ml", "Pixel art: scatter plot with a decision boundary")

# deep learning: rede
d = Px(60, 30)
net(d, (9, 23, 37, 51), (3, 4, 4, 2), 15, 7, 2, (Y, G, G, B))
d.save("dl", "Pixel art: a neural network")

# adk: um orquestrador e tres agentes
d = Px(60, 30)
for x, c in ((10, Y), (30, L), (50, B)):
    d.line(30, 9, x, 20, "#3d5590")
    d.box(x - 5, 18, 11, 8, c); d.p(x - 2, 21, c); d.p(x + 2, 21, c); d.line(x - 1, 23, x + 1, 23, c)
d.box(22, 3, 17, 9, G); d.line(26, 6, 34, 6, W); d.line(26, 8, 31, 8, W)
d.save("adk", "Pixel art: an orchestrator and three agents")

# cartola: campo e bola
d = Px(60, 30)
for x in range(5, 55):                  # gramado em faixas
    for y in range(4, 26):
        d.p(x, y, "#2f9e4f" if (x - 5) // 5 % 2 else "#278a44")
for x0, y0, x1, y1 in ((5, 4, 54, 4), (5, 25, 54, 25), (5, 4, 5, 25), (54, 4, 54, 25), (30, 4, 30, 25),
                       (5, 10, 12, 10), (5, 19, 12, 19), (12, 10, 12, 19),
                       (47, 10, 54, 10), (47, 19, 54, 19), (47, 10, 47, 19)):
    d.line(x0, y0, x1, y1, W)
d.disc(30, 15, 6, W)
for x, y in ((29, 14), (25, 12), (34, 12), (26, 18), (33, 18), (30, 9)):
    d.p(x, y, "#141d33", 2)
d.save("cartola", "Pixel art: a football pitch and a ball")

# icaonet: retrato biometrico e lista de verificacao
d = Px(60, 30)
d.box(8, 4, 25, 22, G)
d.disc(20, 12, 4, L)
for y in range(17, 22):
    d.line(13 + max(0, 19 - y), y, 27 - max(0, 19 - y), y, L)
for y in (8, 14, 20):
    d.line(38, y, 40, y + 2, Y)
    d.line(40, y + 2, 44, y - 2, Y)
    d.line(48, y, 54, y, B)
d.save("icaonet", "Pixel art: a biometric portrait and compliance checklist")
