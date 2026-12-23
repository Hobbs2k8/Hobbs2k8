"""Draws the header: a snowy hill, in wobbly ink. Run: python3 tools/make_header.py"""
import math
import random
from pathlib import Path

W, H = 880, 270
SKY = 30          # extra room above the hill
THEMES = {
    'dark':  dict(ink='#e6edf3', page='#0d1117', red='#ff6b57', face='#e6edf3', hair='#0d1117'),
    'light': dict(ink='#1f2328', page='#ffffff', red='#d93f2e', face='#ffffff', hair='#1f2328'),
}
HILL = [(-10, 66), (60, 60), (130, 66), (185, 104), (225, 118), (262, 112), (312, 146), (352, 168),
        (386, 160), (430, 196), (480, 218), (560, 222), (700, 220), (800, 224), (890, 220)]
rnd = random.Random()


# ---------- a pen that can't hold still ----------
def curve(pts, step=5):
    """A smooth line through the points, as evenly spaced dots."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        n = max(2, int(math.dist(b, c) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]


def ink(pts, width=2.4, wobble=0.7, smooth=True, color='ink', taper=True, step=5):
    """One brush stroke: it wanders a little, and swells in the middle."""
    dots = curve(pts, step) if smooth else [q for a, b in zip(pts, pts[1:]) for q in curve([a, b], 9)]
    phase, phase2 = rnd.uniform(0, 7), rnd.uniform(0, 7)
    left, right = [], []
    for i, (x, y) in enumerate(dots):
        x0, y0 = dots[max(0, i - 1)]
        x1, y1 = dots[min(len(dots) - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        off = wobble * (math.sin(i * 0.55 + phase) + 0.6 * math.sin(i * 1.3 + phase2)) * 0.6
        u = i / max(1, len(dots) - 1)
        w = width / 2 * (0.8 + 0.25 * math.sin(i * 0.3 + phase2))
        if taper:
            w *= 0.4 + 0.6 * min(1, 5 * u, 5 * (1 - u))
        left.append(f'{x + nx * (off + w):.1f} {y + ny * (off + w):.1f}')
        right.append(f'{x + nx * (off - w):.1f} {y + ny * (off - w):.1f}')
    return f'<path fill="{{{color}}}" d="M{"L".join(left + right[::-1])}Z"/>'


def blob(pts, color='page'):
    return f'<path fill="{{{color}}}" d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z"/>'


def ball(x, y, rx, ry):
    """A snowball: the ends of the circle never quite meet."""
    a0 = rnd.uniform(-2.2, -1.9)
    ring = [(x + rx * math.cos(a0 + a), y + ry * math.sin(a0 + a)) for a in [i * 0.42 for i in range(16)]]
    return blob(curve(ring)) + ink(ring)


def dot(x, y, r=1.7):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{{ink}}"/>'


LETTERS = {
    'L': [[(0, 0), (0, 10), (5, 10)]],
    'O': [[(3, 0), (0, 4), (1, 9), (4, 10), (6, 6), (5, 1), (2, 0)]],
    'C': [[(6, 2), (3, 0), (0, 4), (1, 9), (4, 10), (6, 9)]],
    'A': [[(0, 10), (3, 0), (6, 10)], [(1, 7), (5, 7)]],
    'M': [[(0, 10), (1, 0), (3.5, 6), (6, 0), (7, 10)]],
    'D': [[(0, 0), (0, 10), (4, 9), (6, 5), (4, 1), (0, 0)]],
    'E': [[(5, 0), (0, 0), (0, 10), (5, 10)], [(0, 5), (4, 5)]],
}


def write(text, x, y, size=1.0):
    out = ''
    for ch in text:
        for s in LETTERS.get(ch, []):
            out += ink([(x + a * size, y + b * size) for a, b in s], 1.7, 0.25, smooth=False, taper=False)
        x += (9.4 if ch == 'M' else 8.4) * size
    return out


# ---------- things ----------
def hill():
    return ink(HILL, 3, 0.8, taper=False)


def woods():
    """Heavy old trunks, too tall for the picture."""
    out = ''
    for x, lean, w in ((14, -5, 13), (43, 6, 8), (70, 3, 4.5)):
        out += ink([(x, 64), (x + lean * 0.3, 30), (x + lean * 0.7, -6), (x + lean, -40)], w, 1, taper=False)
        out += ink([(x - w * 0.9, 65), (x, 60), (x + w * 0.9, 64)], 3)
    for b in ([(45, 26), (56, 14), (59, 2)], [(12, 18), (25, 6), (28, -8)], [(71, 20), (82, 10), (92, 9)], [(80, 12), (85, 2)]):
        out += ink(b, 2.6)
    return out


def tufts():
    out = ''
    for x, y in ((215, 196), (420, 246), (668, 250)):
        out += ink([(x, y), (x + rnd.uniform(16, 26), y + 2)], 1.5)
    return out


def flying_snow():
    out = ''
    for x, y, r in ((-29, -5, 6), (-40, -10, 8), (-52, -5, 6), (-47, -21, 5)):
        x, y = x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)
        puff = [(x + r * math.cos(a * 0.6), y - r * 0.8 * math.sin(a * 0.6)) for a in range(-1, 7)]
        out += blob(curve(puff, 2)) + ink(puff, 1.7, 0.3, step=2)
    for x, y in ((-34, -24), (-60, -16), (-58, -28), (30, -14)):
        out += dot(round(x + rnd.uniform(-3, 3), 1), round(y + rnd.uniform(-3, 3), 1), 1.2)
    return out


def sled():
    """Drawn at 0,0; that's the point that touches the snow."""
    out = ''
    for i in range(4):                       # overdue reading
        dx = (-1, 2, 0, 3)[i]
        y = -13 - i * 4
        sheet = [(-15 + dx, y), (11 + dx, y), (11 + dx, y - 4), (-15 + dx, y - 4)]
        out += blob(sheet) + ink(sheet + sheet[:1], 1.4, 0.3, smooth=False)
    board = [(-22, -9), (17, -9), (17, -13), (-22, -13)]
    out += blob(board, 'red')
    out += ink([(-22, -11), (4, -11), (18, -12), (27, -17), (26, -23)], 4, 0.4, color='red')
    out += ink([(-24, -1), (0, 0), (18, -2), (26, -9)], 2.2, 0.4)
    return out + ink([(-14, -10), (-14, -1)], 1.8, 0.2) + ink([(9, -10), (9, -1)], 1.8, 0.2)


def kid(going):
    """Sitting on the papers. Polite until the sled moves."""
    def pen(pts, width, color='ink', **k):
        return ink(pts, width, 0.25, color=color, step=2, **k)

    if going:                                 # scarf straight out behind him
        out = pen([(-3, -47), (-13, -50), (-23, -46), (-34, -50)], 5.5, 'red')
    else:
        out = pen([(-5, -47), (-11, -43), (-13, -35)], 5.5, 'red')
    legs = [(1, -32), (9, -35), (15, -33), (18, -27)]
    out += pen(legs, 8, taper=False) + pen(legs, 4.6, 'page', taper=False)
    out += pen([(16, -27), (20, -27), (24, -28)], 5, taper=False)
    coat = [(-9, -29), (-10, -38), (-6, -48), (3, -48), (7, -39), (6, -29), (-9, -29)]
    out += blob(curve(coat, 2)) + pen(coat, 2)
    if going:
        out += pen([(-5, -44), (-13, -54), (-15, -66)], 2.6) + pen([(4, -44), (13, -53), (17, -64)], 2.6)
        out += dot(-15, -68, 3) + dot(17.5, -66, 3)
    else:
        out += pen([(-1, -43), (4, -38), (11, -37)], 2.6) + dot(12, -37, 2.6)

    hx, hy = 1, -58
    face = [(hx + 10 * math.cos(a * 0.42), hy + 9.5 * math.sin(a * 0.42)) for a in range(16)]
    out += blob(curve(face, 2), 'face') + pen(face, 1.9)
    out += pen([(-6, -48), (0, -46), (7, -48)], 5.5, 'red')
    # a floppy mop that has never met a comb
    up = 2.5 if going else 0
    mop = [(hx + 9, hy - 4), (hx + 5, hy - 3), (hx + 2, hy - 6), (hx - 2, hy - 2), (hx - 4, hy - 3), (hx - 6, hy + 3),
           (hx - 10, hy + 5 - up), (hx - 12 - up, hy), (hx - 11, hy - 6 - up), (hx - 6, hy - 11 - up),
           (hx, hy - 12 - up), (hx + 6, hy - 11), (hx + 10, hy - 7)]
    out += blob(curve(mop + mop[:1], 2), 'hair') + pen(mop + mop[:1], 1.7)
    out += pen([(hx - 4, hy - 11 - up), (hx - 8, hy - 15 - up), (hx - 12, hy - 14 - up)], 1.7)     # that one bit
    for ex in (3, 7.5):
        out += f'<circle cx="{hx + ex}" cy="{hy + 0.5}" r="1.3" fill="#1f2328"/>'
    if going:
        out += f'<ellipse cx="{hx + 5}" cy="{hy + 5}" rx="2.2" ry="2.7" fill="#1f2328"/>'
    else:
        out += f'<path d="M{hx + 3} {hy + 4.8}q2.2 .8 4.4 -.6" fill="none" stroke="#1f2328" stroke-width="1.2" stroke-linecap="round"/>'
    return out


def snowman(x=590, y=222):
    out = ink([(x + 18, y - 48), (x + 34, y - 58), (x + 50, y - 55)], 2)      # sign arm
    out += ball(x, y - 18, 27, 19) + ball(x + 2, y - 48, 19, 16) + ball(x - 1, y - 74, 14, 13)
    # one glance at that hill
    for ex in (-8, 2):
        out += f'<circle cx="{x + ex}" cy="{y - 77}" r="3.6" fill="{{page}}" stroke="{{ink}}" stroke-width="1.3"/>'
        out += dot(x + ex - 1.8, y - 76, 1.4)
    out += ink([(x - 8, y - 66), (x - 4, y - 68), (x, y - 65), (x + 4, y - 67)], 1.7, 0.2)
    out += ink([(x - 2, y - 72), (x - 13, y - 70)], 3, 0.2, color='red')
    out += ink([(x - 16, y - 50), (x - 32, y - 66), (x - 30, y - 77)], 2) + ink([(x - 32, y - 66), (x - 40, y - 70)], 1.7)
    out += dot(x + 1, y - 52) + dot(x + 2, y - 44)
    for a, b in ((-7, 0), (0, 3), (5, -1)):                                   # hair, sort of
        out += ink([(x + a, y - 86), (x + a + b, y - 97)], 1.6, 0.3)
    # the sign: it only goes up
    sx, sy = x + 46, y - 62
    out += ink([(sx, sy + 26), (sx + 1, sy - 6)], 2.2)
    sign = [(sx - 15, sy - 36), (sx + 23, sy - 39), (sx + 25, sy - 8), (sx - 14, sy - 6)]
    out += blob(sign) + ink(sign + sign[:1], 2, 0.4, smooth=False)
    out += ink([(sx - 9, sy - 13), (sx - 2, sy - 20), (sx + 4, sy - 16), (sx + 17, sy - 31)], 2.4, 0.2, False, 'red')
    return out + ink([(sx + 10, sy - 31), (sx + 17, sy - 31), (sx + 17, sy - 24)], 2, 0.1, False, 'red')


def box(x=722, y=223):
    front = [(x, y - 1), (x + 2, y - 56), (x + 86, y - 58), (x + 85, y)]
    side = [(x + 85, y), (x + 86, y - 58), (x + 106, y - 70), (x + 105, y - 14)]
    top = [(x + 2, y - 56), (x + 86, y - 58), (x + 106, y - 70), (x + 24, y - 68)]
    out = ''
    for face in (side, top, front):
        out += blob(face) + ink(face + face[:1], 2.4, 0.6, smooth=False)
    out += write('LOCAL', x + 10, y - 47, 0.98) + write('MODEL', x + 9, y - 30, 0.98)
    out += f'<circle cx="{x + 69}" cy="{y - 40}" r="7.5" fill="{{page}}" stroke="{{ink}}" stroke-width="1.8"/>'
    out += ink([(x + 69, y - 40), (x + 73, y - 45)], 2.2, 0.1, color='red')
    out += ink([(x + 8, y - 10), (x + 40, y - 11)], 1.4) + ink([(x + 60, y - 12), (x + 76, y - 12)], 1.4)
    out += ink([(x + 62, y - 65), (x + 63, y - 80), (x + 58, y - 88), (x + 65, y - 95)], 2)     # aerial
    return out


# ---------- putting it together ----------
def boil(draw):
    """Three takes of the same drawing, flicked through, so the ink feels alive."""
    out = ''
    for i in range(3):
        rnd.seed(i * 101 + 7)
        out += f'<g class="take t{i}">{draw()}</g>'
    return out


def ride_path():
    return [p for p in curve(HILL, 4) if 112 <= p[0] <= 506]


def when(u):
    """How far through the loop (in %) the sled is once it has covered u of the hill."""
    return 34 + 16 * (0.55 * math.sqrt(u) + 0.45 * u)


def trail():
    """The groove it leaves, drawn in as it goes."""
    d = 'M' + 'L'.join(f'{x - 6:.1f} {y + 7 + math.sin(i * 0.9):.1f}' for i, (x, y) in enumerate(ride_path()[:-5]))
    return f'<path class="trail" pathLength="100" d="{d}" fill="none" stroke="{{ink}}" stroke-width="1.3" stroke-linecap="round"/>'


def sled_ride():
    """Keyframes that follow the hill: sit there thinking about it, go, regret it, start over."""
    path = ride_path()
    frames = []
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i - 3)], path[min(len(path) - 1, i + 3)]
        angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        u = i / (len(path) - 1)
        t = when(u)
        if i % 3 == 0 or i == len(path) - 1:
            frames.append((t, f'transform:translate({x:.1f}px,{y:.1f}px) rotate({angle:.1f}deg)'))
    start, end = frames[0][1], frames[-1][1]
    rows = [f'0%{{{start};opacity:0}}4%,34%{{{start};opacity:1}}']
    rows += [f'{t:.2f}%{{{f};opacity:1}}' for t, f in frames[1:]]
    return ''.join(rows) + f'93%{{{end};opacity:1}}97%,100%{{{end};opacity:0}}', start


def rider():
    calm, whee = boil(lambda: kid(False)), boil(lambda: flying_snow() + kid(True))
    return f'<g class="calm">{calm}</g><g class="whee">{whee}</g>'


def loose_pages():
    out = ''
    for i, (x, y) in enumerate(((236, 74), (322, 100), (404, 122))):
        rnd.seed(i)
        sheet = [(x, y), (x + 13, y - 4), (x + 17, y + 12), (x + 4, y + 16)]
        lines = ink([(x + 4, y + 4), (x + 11, y + 2)], 1.2, 0.1) + ink([(x + 6, y + 9), (x + 12, y + 7)], 1.2, 0.1)
        out += f'<g class="page" style="animation-delay:{(0.4, 1.1, 1.7)[i]}s">{blob(sheet)}{ink(sheet + sheet[:1], 1.5, 0.3, False)}{lines}</g>'
    return out


def thought(x=777, y=112):
    return ''.join(f'<circle class="dot" cx="{x + i * 10}" cy="{y}" r="2.6" fill="{{red}}" style="animation-delay:{i * 0.4}s"/>'
                   for i in range(3))


ride, parked = sled_ride()
groove = ''.join(f'{when(u / 8):.2f}%{{stroke-dashoffset:{100 - u * 12.5:g};opacity:1}}' for u in range(1, 9))
STYLE = f'''
.take{{animation:take .66s steps(1) infinite;opacity:0}}
.t1{{animation-delay:-.44s}}.t2{{animation-delay:-.22s}}
@keyframes take{{0%{{opacity:1}}33.4%,100%{{opacity:0}}}}
.sled{{animation:ride 16s linear infinite;{parked}}}
@keyframes ride{{{ride}}}
.calm{{animation:calm 16s steps(1) infinite}}.whee{{animation:whee 16s steps(1) infinite;opacity:0}}
@keyframes calm{{0%{{opacity:1}}35%{{opacity:0}}53%,100%{{opacity:1}}}}
@keyframes whee{{0%{{opacity:0}}35%{{opacity:1}}53%,100%{{opacity:0}}}}
.trail{{stroke-dasharray:100;animation:trail 16s linear infinite;opacity:0}}
@keyframes trail{{0%,34%{{stroke-dashoffset:100;opacity:0}}34.1%{{stroke-dashoffset:100;opacity:1}}{groove}90%{{stroke-dashoffset:0;opacity:1}}96%,100%{{stroke-dashoffset:0;opacity:0}}}}
.page{{animation:page 16s linear infinite;opacity:0}}
@keyframes page{{0%,36%{{opacity:0;transform:none}}38%{{opacity:1;transform:translate(0,-10px)}}44%{{transform:translate(12px,6px)}}50%{{opacity:1;transform:translate(2px,20px)}}56%,100%{{opacity:0;transform:translate(12px,34px)}}}}
.dot{{animation:dot 2.4s steps(1) infinite}}
@keyframes dot{{0%{{opacity:0}}25%{{opacity:1}}85%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.t0{{opacity:1}}}}
'''

scene = boil(lambda: woods() + hill() + tufts() + box() + snowman())
scene += trail() + loose_pages() + thought() + f'<g class="sled">{boil(sled)}{rider()}</g>'

assets = Path(__file__).resolve().parent.parent / 'assets'
for name, colors in THEMES.items():
    art = scene
    for key, value in colors.items():
        art = art.replace('{' + key + '}', value)
    (assets / f'hill-{name}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-SKY} {W} {H + SKY}" width="{W}" height="{H + SKY}">'
        f'<style>{STYLE}</style>{art}</svg>\n')
