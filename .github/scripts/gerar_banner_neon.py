"""Gera assets/banner-neon.svg — banner pixel neon animado do perfil.

Tudo é desenhado em código (pixel art com <rect>) e animado só com CSS,
que é o que o GitHub aceita dentro de um SVG exibido como <img>.

Uso:  python .github/scripts/gerar_banner_neon.py
"""
import base64
import math
from pathlib import Path

W, H = 1000, 280
OUT = Path(__file__).resolve().parents[2] / "assets" / "banner-neon.svg"

BG = "#0a1530"
ACC = "#8fa8d3"
ACC_L = "#d3dbe8"
WHITE = "#f1f4f9"

parts = []  # pedaços de SVG
CSS_EXTRA = []  # keyframes gerados no meio do desenho
add = parts.append


# ---------------------------------------------------------------- utilidades
def darken(hex_color, f=0.45):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


class Grid:
    """Grade de pixels; cada célula guarda uma cor (ou None)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.c = [[None] * w for _ in range(h)]

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.c[y][x] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.c[y][x]
        return None

    def rect(self, x0, y0, x1, y1, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def ellipse(self, cx, cy, rx, ry, col, cond=None):
        for y in range(self.h):
            for x in range(self.w):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    if cond is None or cond(x, y):
                        self.set(x, y, col)

    def outline(self, col=None):
        add_cells = []
        for y in range(self.h):
            for x in range(self.w):
                if self.c[y][x] is None:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        n = self.get(x + dx, y + dy)
                        if n is not None:
                            add_cells.append((x, y, col or darken(n)))
                            break
        for x, y, c in add_cells:
            self.c[y][x] = c

    def svg(self, ox, oy, s):
        """Converte em <rect>s, juntando pixels vizinhos da mesma cor."""
        out = []
        for y in range(self.h):
            x = 0
            while x < self.w:
                col = self.c[y][x]
                if col is None:
                    x += 1
                    continue
                x2 = x
                while x2 + 1 < self.w and self.c[y][x2 + 1] == col:
                    x2 += 1
                out.append(f'<rect x="{ox + x * s}" y="{oy + y * s}" width="{(x2 - x + 1) * s}" height="{s}" fill="{col}"/>')
                x = x2 + 1
        return "".join(out)


# ---------------------------------------------------------------- fonte 5x7
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "&": [".##..", "#..#.", ".##..", ".##.#", "#..#.", "#..#.", ".##.#"],
    ">": ["#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."],
    " ": ["....."] * 7,
}


def glyph(ch, x, y, p, fill, gap=1, rx=0):
    out = []
    for r, row in enumerate(FONT[ch]):
        for c, v in enumerate(row):
            if v == "#":
                out.append(f'<rect x="{x + c * p}" y="{y + r * p}" width="{p - gap}" height="{p - gap}" rx="{rx}" fill="{fill}"/>')
    return "".join(out)


def text_width(s, p):
    return len(s) * 6 * p - p


# ---------------------------------------------------------------- estilos
CSS = """
.tw{animation:tw 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes tw{0%,100%{opacity:.15;transform:scale(.6)}50%{opacity:1;transform:scale(1)}}
.ch{opacity:0;animation:show .01s linear forwards}
@keyframes show{to{opacity:1}}
.cur{opacity:0;animation:show .01s linear forwards,blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.drop{opacity:0;animation:drop .5s cubic-bezier(.2,1.6,.4,1) forwards}
@keyframes drop{from{opacity:0;transform:translateY(-30px)}to{opacity:1;transform:translateY(0)}}
.wave{animation:wave 3.2s ease-in-out infinite}
@keyframes wave{0%,100%{opacity:1}50%{opacity:.55}}
.neon{animation:neon 7s linear 3s infinite}
@keyframes neon{0%,86%,90%,94%,100%{opacity:1}88%,92%{opacity:.35}}
.fade{opacity:0;animation:fade .8s ease-out forwards}
@keyframes fade{to{opacity:1}}
.lineL{transform-box:fill-box;transform-origin:right;transform:scaleX(0);animation:grow .7s ease-out forwards}
.lineR{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow .7s ease-out forwards}
@keyframes grow{to{transform:scaleX(1)}}
.tag{animation:tag 4.5s ease-in-out infinite}
@keyframes tag{0%,100%{fill:#9aa7bd}12%,22%{fill:#c6d0e0}}
.beat{transform-box:fill-box;transform-origin:center;animation:beat 1.2s ease-in-out infinite}
@keyframes beat{0%,100%{transform:scale(1)}15%{transform:scale(1.3)}30%{transform:scale(1)}45%{transform:scale(1.18)}}
.bob{animation:bob 2.6s ease-in-out infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
.blink{opacity:0;animation:eyes 4.2s steps(1) infinite}
@keyframes eyes{0%,90%{opacity:0}91%,95%{opacity:1}96%,100%{opacity:0}}
.typeL{animation:typ .32s steps(1) infinite}
.typeR{animation:typ .32s steps(1) .16s infinite}
@keyframes typ{0%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.screen{animation:scr 2s ease-in-out infinite}
@keyframes scr{0%,100%{opacity:.75}50%{opacity:1}}
.ph{animation:ph 2s ease-in-out infinite}
@keyframes ph{0%,100%{opacity:1}50%{opacity:.6}}
.tail{transform-box:fill-box;transform-origin:left bottom;animation:tail 2.4s ease-in-out infinite}
@keyframes tail{0%,100%{transform:rotate(0)}50%{transform:rotate(-14deg)}}
.ear{transform-box:fill-box;transform-origin:bottom;animation:ear 5s ease-in-out infinite}
@keyframes ear{0%,88%,100%{transform:rotate(0)}91%{transform:rotate(-18deg)}94%{transform:rotate(0)}}
.breath{transform-box:fill-box;transform-origin:bottom;animation:breath 3s ease-in-out infinite}
@keyframes breath{0%,100%{transform:scaleY(1)}50%{transform:scaleY(1.05)}}
.z{opacity:0;animation:z 3.6s ease-out infinite}
@keyframes z{0%{opacity:0;transform:translate(0,0)}20%{opacity:1}100%{opacity:0;transform:translate(12px,-14px)}}
.float{animation:float 5s ease-in-out infinite}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
.spin{transform-box:fill-box;transform-origin:center;animation:spin 3.4s ease-in-out infinite}
@keyframes spin{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.15)}}
.bar{transform-box:fill-box;transform-origin:bottom;animation:bar 2.8s ease-in-out infinite}
@keyframes bar{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}
.pulse{stroke-dasharray:14 400;animation:pulse 4s linear infinite}
@keyframes pulse{from{stroke-dashoffset:414}to{stroke-dashoffset:0}}
.node{animation:node 2s ease-in-out infinite}
@keyframes node{0%,100%{opacity:.35}50%{opacity:1}}
.floor{animation:floor 1.6s linear infinite}
@keyframes floor{from{transform:translateY(0)}to{transform:translateY(10px)}}
.frame{animation:frame 4s ease-in-out infinite}
@keyframes frame{0%,100%{stroke-opacity:.45}50%{stroke-opacity:.95}}
"""

add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
    f'aria-label="Hello world! I am Arnaldo — AI Agents, LLM and Deep Learning">')
STYLE_AT = len(parts)
add("")
add('<defs>'
    '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<filter id="glow2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    f'<clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
    '<clipPath id="floorclip"><rect x="0" y="236" width="1000" height="44"/></clipPath>'
    '<radialGradient id="bgl" cx="70%" cy="55%" r="55%"><stop offset="0" stop-color="#1f3a78" stop-opacity=".55"/>'
    '<stop offset="1" stop-color="#1f3a78" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fa8d3" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#8fa8d3" stop-opacity=".55"/></linearGradient>'
    '<mask id="floormask"><rect x="0" y="236" width="1000" height="44" fill="url(#fl)"/></mask>'
    '</defs>')
add('<g clip-path="url(#r)">')
add(f'<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#bgl)"/>')

# ---------------------------------------------------------------- piso em grade
fl = ['<g clip-path="url(#floorclip)"><g mask="url(#floormask)" stroke="#8fa8d3" stroke-width="1.2" fill="none">']
vx, vy = 640, 150
for i in range(-14, 15):
    bx = vx + i * 70
    fl.append(f'<line x1="{vx}" y1="{vy}" x2="{bx}" y2="{H + 40}"/>')
fl.append('<g class="floor">')
for y in range(226, 300, 10):
    fl.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>')
fl.append('</g></g></g>')
add("".join(fl))

# ---------------------------------------------------------------- circuitos (esquerda)
circ = [
    "M0 40 H18 L34 56 V74",
    "M0 175 H114",                      # o Android fica em pé nesta trilha
]
for i, d in enumerate(circ):
    add(f'<path d="{d}" stroke="#34497a" stroke-width="2" fill="none"/>')
    add(f'<path class="pulse" d="{d}" stroke="{ACC}" stroke-width="2.4" fill="none" filter="url(#glow)" '
        f'style="animation-delay:{i * 0.9:.1f}s"/>')
for i, (x, y) in enumerate([(34, 78), (118, 175)]):
    add(f'<circle class="node" cx="{x}" cy="{y}" r="4" fill="none" stroke="{ACC}" stroke-width="2" '
        f'style="animation-delay:{i * 0.5:.1f}s"/>')

# ---------------------------------------------------------------- estrelinhas
def sparkle(x, y, size, col, delay, dur):
    s = size
    g = (f'<rect x="{-s}" y="{-s * 3}" width="{s * 2}" height="{s * 6}" fill="{col}"/>'
         f'<rect x="{-s * 3}" y="{-s}" width="{s * 6}" height="{s * 2}" fill="{col}"/>')
    return (f'<g transform="translate({x} {y})"><g class="tw" style="animation-delay:{delay}s;animation-duration:{dur}s">'
            f'{g}</g></g>')


stars = [(70, 40, 3, "#ffd27a", 0, 2.6), (95, 62, 2, "#ffd27a", .8, 3.1), (150, 28, 1, WHITE, 1.2, 2.4),
         (250, 18, 1, WHITE, .3, 3.3), (420, 22, 1, WHITE, 2.0, 2.8), (520, 92, 1, WHITE, 1.5, 3.0),
         (585, 150, 1, ACC_L, .6, 2.5), (620, 200, 2, ACC_L, 1.9, 3.4), (700, 30, 1, WHITE, .9, 2.7),
         (770, 110, 1, WHITE, 2.3, 3.2), (960, 30, 2, WHITE, .4, 2.9), (978, 96, 1, ACC_L, 1.1, 2.6),
         (830, 110, 1, WHITE, 1.7, 3.0), (30, 255, 1, WHITE, 2.5, 2.8), (330, 262, 1, ACC_L, .2, 3.1)]
for st in stars:
    add(sparkle(*st))
for i, (x, y) in enumerate([(200, 60), (300, 150), (470, 160), (560, 40), (640, 250), (930, 245), (820, 20)]):
    add(f'<rect class="tw" x="{x}" y="{y}" width="2" height="2" fill="{WHITE}" style="animation-delay:{i * 0.45:.2f}s"/>')

# ---------------------------------------------------------------- tempos da jogada (segundos)
T = 8.1                                 # duração do loop
T_LIFT = 1.68                           # último toque: a bola sobe
T_HIT = 2.60                            # bicicleta
T_TOWER = 2.98                          # bola bate na torre e volta
T_SHOT = 3.83                           # chute de primeira no rebote
T_GOAL = 4.21                           # bola na rede


def pct(t):
    return f"{t / T * 100:.2f}%"


# ---------------------------------------------------------------- fogos de artifício do gol (atrás de tudo)
MINT, CORAL = "#7ee0c3", "#ff8f7a"
# x, y, raio, cor, atraso depois do gol
FIREWORKS = [(905, 70, 48, "#ffd27a", .1), (700, 44, 38, CORAL, .25), (480, 46, 42, MINT, .4), (850, 100, 36, "#ffd27a", .55),
             (215, 46, 40, CORAL, .7), (560, 200, 42, "#ffd27a", .85), (355, 40, 38, ACC_L, 1.0), (950, 60, 42, CORAL, 1.15),
             (640, 42, 36, MINT, 1.3), (250, 236, 36, "#ffd27a", 1.4), (440, 236, 36, MINT, 1.55), (870, 56, 42, "#ffd27a", 1.65)]
for i, (x, y, rad, col, d) in enumerate(FIREWORKS):
    t0 = T_GOAL + d
    CSS_EXTRA.append(
        f".fw{i}{{opacity:0;animation:fw{i} {T}s infinite}}@keyframes fw{i}{{0%,{pct(t0 - .01)}{{opacity:0;transform:scale(.1)}}"
        f"{pct(t0)}{{opacity:1;transform:scale(.1);animation-timing-function:cubic-bezier(.1,.7,.3,1)}}"
        f"{pct(t0 + .4)}{{opacity:1;transform:scale(1)}}{pct(t0 + .8)},100%{{opacity:0;transform:translateY(10px) scale(1.08)}}}}"
        f".fr{i}{{opacity:0;animation:fr{i} {T}s linear infinite}}@keyframes fr{i}{{0%,{pct(t0 - .3)}{{opacity:0;transform:translateY(70px)}}"
        f"{pct(t0 - .29)}{{opacity:.9;transform:translateY(68px)}}{pct(t0 - .01)}{{opacity:.9;transform:translateY(0)}}"
        f"{pct(t0)},100%{{opacity:0;transform:translateY(0)}}}}")
    sparks = []
    for k in range(12):
        ca, sa = math.cos(math.radians(k * 30)), math.sin(math.radians(k * 30))
        for f, sz, c in ((1, 7, col), (.72, 5, col), (.42, 4, WHITE)):
            if f == .72 and k % 2:
                continue
            sparks.append(f'<rect x="{ca * rad * f - sz / 2:.1f}" y="{sa * rad * f - sz / 2:.1f}" width="{sz}" height="{sz}" fill="{c}"/>')
    add(f'<g transform="translate({x} {y})"><g class="fr{i}"><rect x="-2" y="-2" width="4" height="4" fill="{WHITE}"/>'
        f'<rect x="-1.5" y="4" width="3" height="10" fill="{col}" opacity=".6"/></g><g class="fw{i}">{"".join(sparks)}</g></g>')

# ---------------------------------------------------------------- textos
CX = 330  # centro do bloco de texto
t = 0.4   # relógio da animação de entrada

# linha 1: "> HELLO WORLD! I AM" digitando
p1 = 4
l1 = "HELLO WORLD! I AM"
full = "> " + l1
x0 = CX - text_width(full, p1) // 2
y1 = 54
add(f'<g filter="url(#glow)">{glyph(">", x0, y1, p1, ACC, rx=1)}</g>')
xs = x0 + 2 * 6 * p1
add('<g filter="url(#glow)">')
for i, ch in enumerate(l1):
    if ch != " ":
        add(f'<g class="ch" style="animation-delay:{t + i * 0.09:.2f}s">{glyph(ch, xs + i * 6 * p1, y1, p1, WHITE, rx=1)}</g>')
add('</g>')
t_end1 = t + len(l1) * 0.09
add(f'<rect class="cur" x="{xs + len(l1) * 6 * p1 + 2}" y="{y1 - 2}" width="5" height="{7 * p1 + 4}" fill="{ACC}" '
    f'style="animation-delay:{t_end1:.2f}s,{t_end1:.2f}s"/>')

# linha 2: ARNALDO em letreiro neon
p2 = 10
l2 = "ARNALDO"
x2 = CX - text_width(l2, p2) // 2
y2 = 100
t2 = t_end1 + 0.15
add('<g class="neon" filter="url(#glow2)">')
for i, ch in enumerate(l2):
    add(f'<g class="drop" style="animation-delay:{t2 + i * 0.12:.2f}s"><g class="wave" style="animation-delay:{i * 0.22:.2f}s">'
        f'{glyph(ch, x2 + i * 6 * p2, y2, p2, "#c6d0e0", gap=1, rx=1)}</g></g>')
add('</g>')
t5 = t2 + len(l2) * 0.12 + 0.4

# linha 3: tags acendendo em sequência
tags = [("AI AGENTS", 90), ("LLM", 30), ("DEEP LEARNING", 130), ("MLOPS", 50)]
gapt = 32
xt = CX - (sum(w for _, w in tags) + gapt * (len(tags) - 1)) // 2
add(f'<g class="fade" style="animation-delay:{t5:.2f}s" font-family="\'Courier New\',Courier,monospace" font-size="14" '
    f'font-weight="bold">')
for i, (tg, w) in enumerate(tags):
    add(f'<text class="tag" x="{xt}" y="214" fill="#9aa7bd" textLength="{w}" lengthAdjust="spacingAndGlyphs" '
        f'style="animation-delay:{i * 1.1:.1f}s">{tg}</text>')
    xt += w
    if i < len(tags) - 1:
        add(f'<rect class="node" x="{xt + gapt // 2 - 3}" y="205" width="5" height="5" fill="{ACC}" '
            f'style="animation-delay:{i * 0.5:.1f}s"/>')
        xt += gapt
add('</g>')

# ---------------------------------------------------------------- Big Ben (treme quando a bola bate)
TW_S, TW_X, TW_Y = 3, 748, 13
ST, ST_L, ST_D, ST_X = "#b0814f", "#d9b07a", "#7f5733", "#4a2f1d"   # pedra: base, luz, sombra, vão
ROOF, ROOF_L, GOLD, FACE = "#59402f", "#80604a", "#ffd27a", "#fff3d0"
tower = Grid(25, 79)
tower.rect(12, 0, 12, 5, GOLD)
tower.rect(11, 2, 13, 2, GOLD)
for y in range(6, 15):                  # agulha
    h = (y - 5) // 3 + 1
    tower.rect(12 - h, y, 12 + h, y, ROOF)
    tower.rect(12 - h, y, 12 - h + 1, y, ROOF_L)
tower.rect(7, 15, 17, 18, ST)           # lanterna acesa
for x in (8, 11, 13, 16):
    tower.rect(x, 16, x, 18, GOLD)
for y in range(19, 25):                 # telhado
    h = 6 + (y - 19) * 4 // 5
    tower.rect(12 - h, y, 12 + h, y, ROOF)
    tower.rect(12 - h, y, 12 - h + 1, y, ROOF_L)
for x in (9, 12, 15):
    tower.set(x, 22, GOLD)
tower.rect(1, 25, 23, 43, ST)           # caixa do relógio
tower.rect(1, 25, 2, 43, ST_L)
tower.rect(22, 25, 23, 43, ST_D)
tower.rect(0, 25, 24, 25, ST_L)
tower.rect(0, 43, 24, 43, ST_L)
tower.rect(1, 44, 23, 44, ST_D)
tower.ellipse(12, 34, 8.4, 8.4, GOLD)
tower.ellipse(12, 34, 7.3, 7.3, FACE)
for x, y in ((12, 28), (12, 40), (6, 34), (18, 34)):
    tower.set(x, y, ST_X)
tower.rect(12, 30, 12, 34, ST_X)        # ponteiros
tower.rect(12, 34, 15, 34, ST_X)
tower.rect(3, 45, 21, 78, ST)           # corpo
tower.rect(3, 45, 4, 78, ST_L)
tower.rect(20, 45, 21, 78, ST_D)
for x in (7, 11, 15):
    tower.rect(x, 47, x + 1, 76, ST_X)
for y in (55, 65, 75):
    tower.rect(3, y, 21, y, ST_L)
    tower.rect(3, y + 1, 21, y + 1, ST_D)
tower.outline("#21140e")

shake = [(0, 0), (.05, 2.6), (.13, -2.1), (.21, 1.6), (.29, -1.2), (.38, .8), (.47, -.4), (.56, 0)]
CSS_EXTRA.append(
    f".tower{{transform-origin:{TW_X + 12.5 * TW_S}px 250px;animation:tower {T}s linear infinite}}@keyframes tower{{0%,"
    + "".join(f"{pct(T_TOWER + d)}{{transform:rotate({r}deg)}}" for d, r in shake) + "100%{transform:rotate(0)}}")
add(f'<g class="tower">{tower.svg(TW_X, TW_Y, TW_S)}</g>')


# ---------------------------------------------------------------- avatar (sprite do primeiro banner, retrô)
# Boneco baseado na foto do GitHub: cabelo castanho, oculos escuros, camiseta branca.
DOLL = [
    "........aaaaaa........",
    ".....aaabbkkbbaa......",
    "....abbbkkbbkkbbaa....",
    "...abbkkbbbkkbbbbba...",
    "...abkbbbkkbbbkkbba...",
    "..abbbbkkbbbkkbbbbba..",
    "..abbhbbbbhbbbbbhbba..",
    "..ahbhhbhhhhbhhhhbha..",
    "..ahhnnnhhnnnhhnnhha..",
    "..ahnlllllllllllllha..",
    "..ahllllllllllllllha..",
    ".aaGGGGGGGGGGGGGGGGaa.",
    ".alnGrrGGGGGGrrGGGnla.",
    ".alnGrGGGGllGrGGGGnla.",
    ".aanGGGGGGllGGGGGGnaa.",
    "..allGGGGlnnlGGGGlla..",
    "..alllllllnnllllllla..",
    "..assllllllllllllssa..",
    "..aassslmttttmlsssaa..",
    "...aassssmmmmssssaa...",
    ".....aannnnnnnnaa.....",
    "..aawwwvnnnnnnvwwwaa..",
    ".awwwwwwvvvvvvwwwwwwa.",
    ".awwwawwwwwwwwwwawwwa.",
    ".awvwawwwwwwwwwwawvwa.",
    ".aaaaawwwwwwwwwwaaaaa.",
    ".allnawvwwwwwwvwanlla.",
    "..alnawvvwwwwvvwanla..",
    "....aajjjjjjjjjjaa....",
    ".....ajjjJaaJjjja.....",
    ".....ajjJa..aJjja.....",
    ".....ajjJa..aJjja.....",
    ".....ajjJa..aJjja.....",
    ".....ajjJa..aJjja.....",
    "....azzzza..azzzza....",
    "....aaaaaa..aaaaaa....",
]
assert all(len(r) == 22 for r in DOLL), [len(r) for r in DOLL]
DOLL_COLS = {
    "a": "#1c1a24",
    "h": "#2e1d15", "b": "#4a3022", "k": "#6d4a33",          # cabelo castanho
    "l": "#f0bf98", "n": "#d99f78", "s": "#cf9c7c",          # pele e barba rala
    "G": "#0c0c12", "r": "#5d6a80",                          # oculos escuros
    "m": "#a4574a", "t": "#ffffff",                          # sorriso
    "w": "#f5f3ee", "v": "#d3d0c9",                          # camiseta branca
    "j": "#3f5f94", "J": "#2c4470", "z": "#ffffff",          # jeans e tenis
}
AX, AY, AS = 600, 140, 3                # menos da metade da altura da torre
HIP = 29                                # linha onde as pernas comecam


def sprite(rows):
    g = Grid(max(len(r) for r in rows), len(rows))
    for y, row in enumerate(rows):
        for x, v in enumerate(row):
            if v in DOLL_COLS:
                g.set(x, y, DOLL_COLS[v])
    return g


# corpo e perna de apoio ficam parados; a outra perna tem tres quadros
body = sprite([r if y < HIP else r[:11] for y, r in enumerate(DOLL)])
leg_stand = sprite([r[11:] for r in DOLL[HIP:]])
leg_mid = sprite([
    "jjjjjaa.......",
    "Jjjjjjjaa.....",
    "aJjjjjjjja....",
    ".aaJjjjjjjaaa.",
    "...aaJjjjazzza",
    ".....aaaazzzza",
    "........aaaaaa",
])
leg_kick = sprite([
    "jjjjjjaaaa.....",
    "jjjjjjjjjjazzza",
    "Jjjjjjjjjjazzza",
    "aJJJJJJJJJazzza",
    ".aaaaaaaaaaaaaa",
])

# reflexo que passa nas lentes
glint = Grid(22, 33)
for x0 in (5, 14):
    for k in range(3):
        glint.set(x0 + 2 - k, 12 + k, "#e6eeff")
        glint.set(x0 + 3 - k, 12 + k, "#e6eeff")

# bola de futebol
foot = Grid(13, 13)
foot.ellipse(6, 6, 6.2, 6.2, "#141d33")
foot.ellipse(6, 6, 5.3, 5.3, "#ffffff")
for x0, y0, x1, y1 in ((5, 5, 7, 7), (6, 4, 6, 4), (2, 3, 3, 4), (9, 3, 10, 4), (3, 9, 4, 10), (8, 9, 9, 10), (6, 1, 6, 1)):
    foot.rect(x0, y0, x1, y1, "#141d33")

# ---- poses da bicicleta: cabeça+tronco girados na própria grade de pixels; braços e pernas desenhados por cima
GX, GY = 20, 10                         # onde o boneco parado começa na grade de animação
BODY_ROWS = [r if y < 21 else "....." + r[5:17] + "....." for y, r in enumerate(DOLL[:29])]
HEAD_TORSO = sprite(BODY_ROWS)
INK = DOLL_COLS["a"]


def rot(x, y, ang):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return x * c - y * s, x * s + y * c


def stamp(g, pts, rad, col):
    """Linha grossa passando pelos pontos."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        d2 = dx * dx + dy * dy or 1
        for y in range(g.h):
            for x in range(g.w):
                px, py = x + .5 - x0, y + .5 - y0
                k = max(0, min(1, (px * dx + py * dy) / d2))
                if math.hypot(px - k * dx, py - k * dy) <= rad:
                    g.set(x, y, col)


def pose(hx, hy, ang, legs, arms):
    """hx,hy = quadril na grade; ang = giro horário; pernas e braços em coordenadas do corpo."""
    g = Grid(64, 52)

    def world(pts):
        return [(hx + rx, hy + ry) for rx, ry in (rot(x, y, ang) for x, y in pts)]

    for i, leg in enumerate(legs):
        w = world(leg)
        (kx, ky), (fx, fy) = w[-2], w[-1]
        n = math.hypot(fx - kx, fy - ky) or 1
        toe = [(fx + (fx - kx) / n, fy + (fy - ky) / n)] * 2
        stamp(g, w, 2.9, INK)
        stamp(g, toe, 2.9, INK)
        stamp(g, w, 1.9, DOLL_COLS["J" if i == 0 else "j"])
        stamp(g, toe, 1.9, DOLL_COLS["z"])
    for arm in arms:
        w = world(arm)
        stamp(g, w, 2.3, INK)
        stamp(g, w, 1.4, DOLL_COLS["l"])
        stamp(g, w[:2], 1.6, DOLL_COLS["w"])
    for y in range(g.h):                # voto da maioria em 5x5 subamostras mantém o contorno limpo
        for x in range(g.w):
            votes = {}
            for j in range(5):
                for i in range(5):
                    sx, sy = rot(x + .1 + i * .2 - hx, y + .1 + j * .2 - hy, -ang)
                    col = HEAD_TORSO.get(math.floor(sx + 11), math.floor(sy + 29))
                    votes[col] = votes.get(col, 0) + 1
            best = max(votes, key=votes.get)
            if best:
                g.set(x, y, best)
    return g


def stand(leg):
    g = Grid(64, 52)
    for src, ox, oy in ((body, 0, 0), (leg, 11, HIP)):
        for y in range(src.h):
            for x in range(src.w):
                if src.c[y][x]:
                    g.set(GX + ox + x, GY + oy + y, src.c[y][x])
    return g


def cheer(hy):
    """Braços para cima, com as pernas do boneco parado."""
    g = pose(31, hy, 0, [], ARMS_UP)
    for y, row in enumerate(DOLL[HIP:]):
        for x, v in enumerate(row):
            if v in DOLL_COLS:
                g.set(GX + x, hy + y, DOLL_COLS[v])
    return g


ARMS_UP = [[(-5, -6), (-8, -8), (-12, -12)], [(5, -6), (8, -8), (12, -12)]]
ARMS_DOWN = [[(-5, -6), (-8, -4), (-9, -1)], [(5, -6), (8, -4), (9, -1)]]
ARMS_OUT = [[(-5, -6), (-8, -5), (-11, -3)], [(5, -6), (8, -5), (12, -3)]]
LEGS_ON = [[(-3, 0), (-3, 4)], [(3, 0), (3, 4)]]
CROUCH = [[(-3, 0), (-5, 1.5), (-4, 2)], [(3, 0), (5, 1.5), (4, 2)]]
TUCK = [[(3, 0), (5, 3), (2, 5)], [(-3, 0), (-6, 2), (-4, 5)]]
FRAMES = {
    "s": stand(leg_stand), "m": stand(leg_mid), "k": stand(leg_kick),
    "crouch": pose(31, 41, 0, CROUCH, ARMS_DOWN),
    "jump": pose(29, 35, 20, LEGS_ON, ARMS_UP),
    "lean": pose(24, 29, 55, [[(3, 0), (2, 5), (0, 8)], [(-3, 0), (-6, 3), (-5, 7)]], ARMS_OUT),
    "bike": pose(20, 26, 90, [[(3, 0), (3, 5), (-1, 8)], [(-3, 0), (-8, 1), (-13, 1)]], [[(5, -6), (8, -4), (12, -1)]]),
    "f1": pose(21, 20, 135, TUCK, ARMS_OUT),
    "f2": pose(30, 13, 180, TUCK, ARMS_OUT),
    "f3": pose(40, 18, 235, TUCK, ARMS_OUT),
    "f4": pose(40, 30, 300, TUCK, ARMS_OUT),
    "yay": cheer(39),
    "yay2": cheer(37),
}
T1, T2 = .84, T_LIFT                    # toques no pé (o primeiro é em 0)
T_FLICK = T - .5                        # puxa a bola de volta para o pé
TIMELINE = [(0, "k"), (.13, "m"), (.25, "s"), (T1 - .2, "m"), (T1 - .08, "k"), (T1 + .13, "m"), (T1 + .25, "s"),
            (T2 - .2, "m"), (T2 - .08, "k"), (T2 + .13, "m"), (T2 + .22, "s"), (T_HIT - .48, "crouch"),
            (T_HIT - .28, "jump"), (T_HIT - .16, "lean"), (T_HIT - .05, "bike"), (T_HIT + .17, "f1"),
            (T_HIT + .26, "f2"), (T_HIT + .35, "f3"), (T_HIT + .44, "f4"), (T_HIT + .53, "crouch"),
            (T_HIT + .68, "s"), (T_SHOT - .2, "m"), (T_SHOT - .07, "k"), (T_SHOT + .2, "m"), (T_SHOT + .3, "s"),
            *[(T_GOAL + .2 + i * .16, "yay2" if i % 2 else "yay") for i in range(13)],
            (T_GOAL + 2.28, "s"), (T_FLICK - .1, "m"), (T_FLICK + .12, "s"), (T - .2, "m"), (T - .08, "k")]

# ---- trajetória da bola: cada trecho é uma parábola (t0, p0) -> (t1, p1) com gravidade G
BS, G = 1.8, 816
FOOT, STRIKE, HIT = (674, 218), (597, 81), (736, 96)
NET, REST, NEAR = (944, 168), (936, 232), (682, 236)
STEPS = [(0, FOOT, G), (T1, FOOT, G), (T2, FOOT, G), (T_HIT, STRIKE, G), (T_TOWER, HIT, G), (T_SHOT, FOOT, 200),
         (T_GOAL, NET, G), (T_GOAL + .42, REST, 0), (T_GOAL + 2.2, REST, 0), (T_FLICK, NEAR, G), (T, FOOT, G)]


def ball(t):
    for (t0, (xa, ya), g), (t1, (xb, yb), _) in zip(STEPS, STEPS[1:]):
        if t <= t1:
            d, u = t1 - t0, t - t0
            return xa + (xb - xa) * u / d, ya + (yb - ya) * u / d - g / 2 * u * (d - u)


times = sorted({round(i * .06, 3) for i in range(int(T / .06) + 1)} | {s[0] for s in STEPS})
CSS_EXTRA.append(f".ball{{animation:ball {T}s linear infinite}}@keyframes ball{{"
                 + "".join("%s{transform:translate(%.1fpx,%.1fpx)}" % (pct(t), *ball(t)) for t in times) + "}"
                 f".bspin{{animation:bspin {T}s linear infinite}}@keyframes bspin{{"
                 + "".join(f"{pct(t)}{{transform:rotate({a}deg)}}" for t, a in (
                     (0, 0), (T_HIT, -540), (T_TOWER, 0), (T_SHOT, -360), (T_GOAL, 0), (T_GOAL + .42, 60),
                     (T_GOAL + 2.2, 60), (T_FLICK, -1080), (T, -1440))) + "}")


def paths(g, ox, oy, s):
    """Igual a Grid.svg, mas um <path> por cor (bem mais leve)."""
    d = {}
    for y in range(g.h):
        x = 0
        while x < g.w:
            col, x2 = g.c[y][x], x
            while x2 + 1 < g.w and g.c[y][x2 + 1] == col:
                x2 += 1
            if col:
                d.setdefault(col, []).append(f"M{x} {y}h{x2 - x + 1}v1h-{x2 - x + 1}z")
            x = x2 + 1
    return (f'<g transform="translate({ox} {oy}) scale({s})" shape-rendering="crispEdges">'
            + "".join(f'<path fill="{c}" d="{"".join(v)}"/>' for c, v in d.items()) + "</g>")


# altura extra do pulo em cada quadro (px)
LIFT = {"jump": 12, "lean": 30, "bike": 42, "f1": 42, "f2": 34, "f3": 20, "f4": 8}
for name, g in FRAMES.items():
    keys, prev = [], None
    for t, f in TIMELINE:
        on = int(f == name)
        if on != prev:
            keys.append(f"{pct(t)}{{opacity:{on}}}")
            prev = on
    CSS_EXTRA.append(f".p-{name}{{opacity:{int(name == 's')};animation:p-{name} {T}s steps(1) infinite}}"
                     f"@keyframes p-{name}{{{''.join(keys)}100%{{opacity:{prev}}}}}")
    add(f'<g class="p-{name}">{paths(g, AX - GX * AS, AY - GY * AS - LIFT.get(name, 0), AS)}</g>')
CSS_EXTRA.append(f".gl{{opacity:0;animation:gl {T}s steps(1) infinite}}"
                 "@keyframes gl{0%,8%{opacity:0}9%,12%{opacity:1}13%,100%{opacity:0}}")
add(f'<g class="gl">{glint.svg(AX, AY, AS)}</g>')

# ---- trave de frente, à direita da torre
Q, QX, QY = 2, 834, 126


def cell(p):
    return (p[0] - QX) // Q, (p[1] - QY) // Q


def bar(g, a, b, col, thick=1):
    (xa, ya), (xb, yb) = cell(a), cell(b)
    n = max(abs(xb - xa), abs(yb - ya))
    for i in range(n + 1):
        x, y = round(xa + (xb - xa) * i / n), round(ya + (yb - ya) * i / n)
        g.rect(x, y, x + thick - 1, y + thick - 1, col)


def mesh(g, a, b, c, d, nu, nv):
    """Rede no quadrilátero a-b (em cima) e d-c (embaixo)."""
    def mix(p, q, k):
        return p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k

    def at(u, v):
        x, y = mix(mix(a, b, u), mix(d, c, u), v)
        return round(x), round(y)
    for i in range(nu + 1):
        bar(g, at(i / nu, 0), at(i / nu, 1), "#b9c6de")
    for j in range(nv + 1):
        bar(g, at(0, j / nv), at(1, j / nv), "#b9c6de")


TL, TR, BR, BL = (842, 134), (982, 134), (982, 248), (842, 248)        # moldura
tl, tr, br, bl = (860, 148), (966, 148), (966, 238), (860, 238)        # fundo da rede
net, posts = Grid(80, 66), Grid(80, 66)
mesh(net, tl, tr, br, bl, 9, 7)
mesh(net, TL, TR, tr, tl, 9, 1)
mesh(net, TL, tl, bl, BL, 1, 7)
mesh(net, tr, TR, BR, br, 1, 7)
for a, b in ((TL, TR), (TL, BL), (TR, BR)):
    bar(posts, a, b, WHITE, 3)
posts.outline("#141d33")
CSS_EXTRA.append(f".net{{animation:net {T}s ease-out infinite}}@keyframes net{{0%,{pct(T_GOAL - .03)}{{transform:none}}"
                 + "".join(f"{pct(T_GOAL + d)}{{transform:translate({x}px,{y}px)}}"
                           for d, x, y in ((.06, 5, -2), (.18, -2, 4), (.3, 3, -2), (.42, -1, 2), (.55, 0, 0)))
                 + "100%{transform:none}}"
                 # a bola diminui um pouco quando vai para o fundo do gol
                 f".deep{{animation:deep {T}s linear infinite}}@keyframes deep{{0%,{pct(T_SHOT)}{{transform:scale(1)}}"
                 f"{pct(T_GOAL)},{pct(T_GOAL + 2.2)}{{transform:scale(.84)}}{pct(T_GOAL + 2.6)},100%{{transform:scale(1)}}}}")
add(f'<g class="net" opacity=".5">{paths(net, QX, QY, Q)}</g>{paths(posts, QX, QY, Q)}')
add(f'<g class="ball"><g class="deep"><g class="bspin">{foot.svg(-6.5 * BS, -6.5 * BS, BS)}</g></g></g>')

# faíscas do impacto na torre
CSS_EXTRA.append(f".hit{{opacity:0;transform-origin:{HIT[0] + 11}px {HIT[1]}px;animation:hit {T}s linear infinite}}"
                 f"@keyframes hit{{0%,{pct(T_TOWER - .01)}{{opacity:0;transform:scale(.4)}}{pct(T_TOWER)}{{opacity:1;transform:scale(.5)}}"
                 f"{pct(T_TOWER + .16)}{{opacity:1;transform:scale(1.1)}}{pct(T_TOWER + .26)},100%{{opacity:0;transform:scale(1.3)}}}}")
add('<g class="hit">' + "".join(
    f'<rect x="{HIT[0] + 11 + dx - 3}" y="{HIT[1] + dy - 3}" width="6" height="6" fill="{c}"/>'
    for dx, dy, c in ((-6, -30, "#ffd27a"), (-24, -22, WHITE), (16, -26, WHITE), (-6, 30, "#ffd27a"), (-26, 20, WHITE),
                      (18, 24, "#ffd27a"))) + '</g>')

# ---------------------------------------------------------------- GOOOL! (uma letra por vez, em cima do Arnaldo)
GOL, PG = "GOOOL!", 5
gx, gy = 654 - text_width(GOL, PG) // 2, 91
for i, ch in enumerate(GOL):
    t0 = T_GOAL + .05 + i * .07
    CSS_EXTRA.append(
        f".g{i}{{opacity:0;transform-box:fill-box;transform-origin:center;animation:g{i} {T}s linear infinite}}"
        f"@keyframes g{i}{{0%,{pct(t0 - .01)}{{opacity:0;transform:scale(.2)}}{pct(t0 + .1)}{{opacity:1;transform:scale(1.25)}}"
        f"{pct(t0 + .2)}{{opacity:1;transform:scale(1)}}"
        + "".join(f"{pct(t0 + .5 + k * .25)}{{transform:translateY({-4 if k % 2 == 0 else 0}px)}}" for k in range(4))
        + f"{pct(T_GOAL + 2.1)}{{opacity:1;transform:translateY(0)}}{pct(T_GOAL + 2.3)},100%{{opacity:0;transform:translateY(-8px)}}}}")
    add(f'<g class="g{i}">{glyph(ch, gx + i * 6 * PG + 2, gy + 3, PG, "#7f5733", gap=0)}'
        f'{glyph(ch, gx + i * 6 * PG, gy, PG, "#ffd27a", gap=0)}</g>')

# ---------------------------------------------------------------- Android dando joinha (animação da Tamires)
# assets/android-joinha.png: os 9 quadros do GIF original lado a lado, com fundo transparente.
# O PNG vai embutido no SVG e os quadros passam com steps(), no mesmo ritmo do GIF (180 ms cada).
FW, FH, FN = 348, 374, 9
DH = 50                                 # altura no banner
DX, DY = 66, 174 - DH                   # ao lado do primeiro A, em pé na trilha do circuito
png = base64.b64encode((OUT.parent / "android-joinha.png").read_bytes()).decode()
CSS_EXTRA.append(f".droid{{animation:droid {FN * 0.18:.2f}s steps({FN}) infinite}}"
                 f"@keyframes droid{{to{{transform:translateX(-{FW * FN}px)}}}}")
add(f'<svg x="{DX}" y="{DY}" width="{DH * FW / FH:.1f}" height="{DH}" viewBox="0 0 {FW} {FH}" overflow="hidden">'
    f'<image class="droid" width="{FW * FN}" height="{FH}" href="data:image/png;base64,{png}"/></svg>')

# ---------------------------------------------------------------- notebook embaixo do Android, codando sozinho
LX, LY, LW, LH = -40, 0, 80, 54         # desenhado em tamanho cheio e reduzido para combinar com o Android
add('<g transform="translate(86 188) scale(.62)">')
add(f'<g filter="url(#glow)">'
    f'<rect x="{LX}" y="{LY}" width="{LW}" height="{LH}" rx="3" fill="#b9c3d3" stroke="#3b4a66" stroke-width="2"/>'
    f'<rect x="{LX + 5}" y="{LY + 5}" width="{LW - 10}" height="{LH - 10}" fill="#081026"/></g>')
code = [(10, 10, 28, ACC_L), (10, 17, 48, "#7ee0c3"), (17, 24, 36, WHITE), (17, 31, 50, "#ffd27a"),
        (17, 38, 24, ACC_L), (10, 45, 40, "#7ee0c3")]
for i, (x, y, w, col) in enumerate(code):
    a, b = 5 + i * 12, 5 + i * 12 + 9
    CSS_EXTRA.append(f".c{i}{{transform-box:fill-box;transform-origin:left;animation:c{i} 6s steps(6) infinite}}"
                     f"@keyframes c{i}{{0%,{a}%{{transform:scaleX(0)}}{b}%,90%{{transform:scaleX(1);opacity:1}}"
                     f"96%,100%{{transform:scaleX(1);opacity:0}}}}")
    add(f'<rect class="c{i}" x="{LX + x}" y="{LY + y}" width="{w}" height="4" fill="{col}"/>')
add(f'<rect class="cur" x="{LX + 54}" y="{LY + 45}" width="5" height="4" fill="{ACC}" style="animation-delay:0s,0s"/>')
add(f'<polygon points="{LX - 8},{LY + LH + 14} {LX + LW + 8},{LY + LH + 14} {LX + LW},{LY + LH} {LX},{LY + LH}" '
    f'fill="#dfe4ec" stroke="#3b4a66" stroke-width="2" stroke-linejoin="round"/>')
add("".join(f'<rect x="{LX + 4 + c * 9}" y="{LY + LH + 3 + r * 5}" width="6" height="3" fill="#7c8aa3"/>'
            for r in range(2) for c in range(8)))

add('</g>')

# ---------------------------------------------------------------- moldura
add('</g>')
add(f'<rect class="frame" x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="15" fill="none" stroke="{ACC}" '
    f'stroke-width="2" filter="url(#glow)"/>')
add("</svg>")
parts[STYLE_AT] = "<style>" + CSS + "".join(CSS_EXTRA) + "</style>"

OUT.write_text("\n".join(parts), encoding="utf-8")
print(f"ok: {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
