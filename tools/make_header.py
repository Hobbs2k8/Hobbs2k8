"""Draws the header with one fat marker. Run: python3 tools/make_header.py"""
import math
import random
from pathlib import Path

W, H = 880, 250
PAPER, INK = '#f4b41a', '#1c1a17'
SPEED = 900        # how fast the marker moves, px per second
rnd = random.Random(4)

LETTERS = {        # on a 10 x 10 square
    'a': [[(8, 2), (4, 0), (0, 4), (2, 9), (6, 8), (8, 1), (8, 8), (10, 10)]],
    'r': [[(1, 0), (1, 10)], [(1, 5), (4, 1), (7, 1)]],
    'n': [[(1, 0), (1, 10)], [(1, 5), (4, 1), (7, 3), (8, 10)]],
    'v': [[(0, 0), (2, 5), (4, 10), (6, 5), (9, -1)]],
}


def name(x, y, size):
    out = []
    for i, ch in enumerate('arnav'):
        up = (0, 5, -3, 4, -4)[i]
        out += [[(x + a * size, y + up + b * size) for a, b in s] for s in LETTERS[ch]]
        x += (11.5, 9, 11, 11.5, 0)[i] * size
    return out


def loop(x, y, rx, ry, start=-1.8, extra=0.35):
    """A circle by someone in a hurry: it overshoots."""
    n = 11
    return [(x + rx * math.cos(start + i * (math.tau + extra) / n) + rnd.uniform(-1.5, 1.5),
             y + ry * math.sin(start + i * (math.tau + extra) / n) + rnd.uniform(-1.5, 1.5)) for i in range(n + 1)]


def tilt(strokes, x, y, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[(x + a * c - b * s, y + a * s + b * c) for a, b in st] for st in strokes]


HILL = [[(438, 176), (478, 184), (520, 206), (556, 200), (584, 168), (590, 196), (612, 220), (690, 224), (780, 221), (850, 225)]]
SLED = [
    [(-62, 0), (0, 3), (50, 0), (66, -9), (62, -22)],
    [(-32, -3), (-33, -36)],                                   # him
    loop(-33, -53, 16, 16),
    [(-66, -52), (-54, -32), (-33, -26), (-14, -32), (-5, -50)],
    [(6, -2), (6, -27), (22, -36), (30, -56), (48, -58), (70, -45), (54, -37), (40, -34), (40, -2)],      # dog
    [(33, -56), (18, -70), (10, -60)],
]
SNOWMAN = [
    loop(790, 190, 33, 29), loop(792, 138, 22, 20),
    [(770, 176), (752, 160), (746, 142)], [(818, 172), (836, 160), (846, 140)],
    [(783, 148), (790, 145), (798, 149)],
]
DOTS = [(633, 54), (643, 55), (784, 134), (795, 133)]


def path(pts):
    """Smooth line through the points, with a bit of hand shake."""
    p = [(x + rnd.uniform(-0.8, 0.8), y + rnd.uniform(-0.8, 0.8)) for x, y in pts]
    q = [p[0]] + p + [p[-1]]
    d = f'M{p[0][0]:.1f} {p[0][1]:.1f}'
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
        d += (f'C{b[0] + (c[0] - a[0]) / 6:.1f} {b[1] + (c[1] - a[1]) / 6:.1f} '
              f'{c[0] - (e[0] - b[0]) / 6:.1f} {c[1] - (e[1] - b[1]) / 6:.1f} {c[0]:.1f} {c[1]:.1f}')
    return d


out, t = '', 0.4
for width, strokes in ((13, name(52, 92, 6.4)), (6, HILL + SNOWMAN), (5.5, tilt(SLED, 662, 112, 8))):
    for s in strokes:
        long = max(0.12, sum(math.dist(a, b) for a, b in zip(s, s[1:])) / SPEED)
        out += f'<path pathLength="1" stroke-width="{width}" style="animation-duration:{long:.2f}s;animation-delay:{t:.2f}s" d="{path(s)}"/>'
        t += long + 0.07
    t += 0.25
for x, y in DOTS:                                              # the snowman sees it last
    out += f'<path pathLength="1" stroke-width="7" style="animation-duration:.05s;animation-delay:{t:.2f}s" d="M{x} {y}h.1"/>'
    t += 0.2

STYLE = '''path{stroke-dasharray:1.01;animation:draw linear both}
@keyframes draw{0%{stroke-dashoffset:1.01;opacity:0}1%{opacity:1}100%{stroke-dashoffset:0;opacity:1}}
@media (prefers-reduced-motion:reduce){path{animation:none}}'''
(Path(__file__).resolve().parent.parent / 'assets' / 'doodle.svg').write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><style>{STYLE}</style>'
    f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    f'<g fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">{out}</g></svg>\n')
print(f'drawn in {t:.1f}s')
