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
        (378, 160), (394, 150), (402, 172), (428, 204), (480, 219), (560, 222), (700, 220), (800, 224), (890, 220)]
LIP = 394         # where the hill runs out
CRASH = (630, 186)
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
        w = width / 2 * (0.85 + 0.4 * math.sin(i * step * 0.045 + phase2))
        if taper:
            w *= 0.15 + 0.85 * min(1, 6 * u, 2.5 * (1 - u))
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
    for x, y, w in ((215, 196, 26), (236, 201, 12), (420, 246, 30), (640, 250, 22), (668, 247, 34)):
        out += ink([(x, y), (x + w / 2, y - 1), (x + w, y + 2)], 1.8)
    return out


def fence():
    """What's left of one, wandering off to the right."""
    out = ''
    posts = ((752, 22, 5), (790, 18, 4.4), (823, 15, 3.8), (852, 12, 3.2))
    for i, (x, tall, w) in enumerate(posts):
        out += ink([(x, 224), (x + (2, -2, 1, 3)[i], 222 - tall)], w, 0.4, taper=False)
    out += ink([(746, 208), (772, 211), (793, 208)], 2.2) + ink([(819, 212), (838, 213), (858, 212)], 1.8)
    return out


def flying_snow():
    out = ''
    for x, y, r in ((-38, -5, 6), (-49, -10, 8), (-62, -5, 6), (-56, -21, 5)):
        x, y = x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)
        puff = [(x + r * math.cos(a * 0.6), y - r * 0.8 * math.sin(a * 0.6)) for a in range(-1, 7)]
        out += blob(curve(puff, 2)) + ink(puff, 1.7, 0.3, step=2)
    for x, y in ((-46, -26), (-70, -16), (-68, -28), (42, -14)):
        out += dot(round(x + rnd.uniform(-3, 3), 1), round(y + rnd.uniform(-3, 3), 1), 1.2)
    return out


def sled():
    """Drawn at 0,0; that's the point that touches the snow."""
    board = [(-36, -9), (24, -9), (24, -12), (-36, -13)]
    out = blob(board, 'red') + ink([(-37, -11), (6, -11), (25, -12), (36, -18), (34, -25)], 4.4, 0.4, color='red')
    out += ink([(-38, -1), (0, 0), (24, -2), (35, -10)], 2.4, 0.4)
    return out + ink([(-22, -10), (-22, -1)], 1.8, 0.2) + ink([(14, -10), (14, -1)], 1.8, 0.2)


def dog(going):
    """Big, scruffy, up front. Has the better view."""
    def pen(pts, width, color='ink', **k):
        return ink(pts, width, 0.35, color=color, step=2, **k)

    body = [(2, -13), (-1, -23), (4, -33), (12, -36), (20, -31), (22, -22), (21, -13), (2, -13)]
    out = blob(curve(body, 2), 'face') + pen(body, 2.2)
    out += pen([(16, -26), (19, -19), (20, -12), (25, -12)], 2.2)
    for x, y in ((3, -25), (6, -19), (9, -29)):                      # shag
        out += f'<path d="M{x} {y}l3 3" stroke="#1f2328" stroke-width="1.2" stroke-linecap="round"/>'
    return out + dog_head(going)


def dog_head(going):
    pen = lambda pts, width, color='ink': ink(pts, width, 0.35, color=color, step=2)
    out = ''
    head = [(8, -40), (10, -49), (18, -53), (25, -49), (34, -46), (37, -41), (32, -36), (22, -35), (13, -34), (8, -40)]
    out += blob(curve(head, 2), 'face') + pen(head, 2.2)
    if going:                                 # ears find out about wind
        ear = [(16, -52), (11, -59), (4, -62), (0, -58), (4, -53), (11, -47), (16, -52)]
        tongue = [(29, -37), (26, -31), (20, -30)]
        out += pen(tongue, 4.5, 'red')
    else:
        ear = [(15, -51), (8, -50), (5, -42), (6, -33), (11, -33), (14, -42), (15, -51)]
    out += blob(curve(ear, 2), 'hair') + pen(ear, 1.8)
    out += '<ellipse cx="36" cy="-44.5" rx="3.4" ry="2.7" fill="#1f2328" stroke="{ink}" stroke-width="1.2"/><circle cx="23" cy="-45" r="1.5" fill="#1f2328"/>'
    out += '<path d="M35 -40q-5 3 -10 1.500" fill="none" stroke="#1f2328" stroke-width="1.3" stroke-linecap="round"/>'
    return out


def kid(going):
    """Sitting down. Polite until the sled moves."""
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
        out += pen([(-5, -44), (-13, -54), (-15, -66)], 2.6) + pen([(4, -44), (14, -56), (15, -72)], 2.6)
        out += dot(-15, -68, 3) + dot(15, -74, 3)
    else:
        out += pen([(-1, -43), (6, -39), (16, -40)], 2.6) + dot(17, -40, 2.6)

    return out + kid_head(1, -58, going)


def kid_head(hx, hy, going):
    pen = lambda pts, width, color='ink': ink(pts, width, 0.25, color=color, step=2)
    out = ''
    face = [(hx + 10 * math.cos(a * 0.42), hy + 9.5 * math.sin(a * 0.42)) for a in range(16)]
    out += blob(curve(face, 2), 'face') + pen(face, 1.9)
    out += pen([(hx - 7, hy + 10), (hx - 1, hy + 12), (hx + 6, hy + 10)], 5.5, 'red')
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


def snowman(x=676, y=222):
    out = ball(x, y - 18, 27, 19) + ball(x + 2, y - 47, 18, 15) + ball(x - 3, y - 71, 13, 12)
    # leaning back a bit, one glance at that hill
    out += dot(x - 11, y - 74, 1.8) + dot(x - 4, y - 74, 1.8)
    out += ink([(x - 12, y - 64), (x - 7, y - 66), (x - 1, y - 63)], 1.7, 0.2)
    out += ink([(x - 7, y - 70), (x - 21, y - 68)], 3.4, 0.2, color='red')
    out += ink([(x - 14, y - 50), (x - 27, y - 61), (x - 37, y - 77)], 2.2) + ink([(x - 32, y - 68), (x - 42, y - 70)], 1.7)
    out += ink([(x + 18, y - 50), (x + 32, y - 60), (x + 38, y - 76)], 2.2) + ink([(x + 34, y - 65), (x + 44, y - 68)], 1.7)
    return out + dot(x + 1, y - 52) + dot(x + 2, y - 43)


def legs_up(x=676, y=222):
    """All that's left to see."""
    out = ''
    for a, b in ((-20, -26), (-6, -3)):
        leg = [(x + a, y - 30), (x + a + 1, y - 48), (x + b, y - 62)]
        out += ink(leg, 8, 0.2, taper=False, step=2) + ink(leg, 4.6, 0.2, color='page', taper=False, step=2)
        out += ink([(x + b - 2, y - 63), (x + b + 8, y - 65)], 5.5, 0.2, taper=False, step=2)
    out += ink([(x + 24, y - 24), (x + 32, y - 46), (x + 44, y - 53), (x + 41, y - 60)], 4.6, 0.4, color='red')     # tail
    return out


def heads_up(x=676, y=222):
    out = kid_head(x - 24, y - 53, True)
    cap = [(x - 36, y - 62), (x - 32, y - 71), (x - 22, y - 74), (x - 13, y - 69), (x - 12, y - 63), (x - 23, y - 66), (x - 36, y - 62)]
    out += blob(curve(cap, 2)) + ink(cap, 1.8, 0.3, step=2)
    carrot = ink([(27, -37), (38, -35), (50, -31)], 5, 0.2, color='red', step=2)          # finders keepers
    return out + f'<g transform="translate({x + 2} {y - 8})">{dog_head(False)}{carrot}</g>'


def pile(x=676, y=222):
    top = [(x - 74, y + 1), (x - 58, y - 12), (x - 44, y - 30), (x - 24, y - 38), (x - 4, y - 35), (x + 14, y - 39),
           (x + 36, y - 33), (x + 50, y - 14), (x + 66, y + 1)]
    out = blob(curve(top)) + ink(top, 2.6)
    out += ink([(x - 34, y - 21), (x - 24, y - 26), (x - 12, y - 24)], 1.7) + ink([(x + 18, y - 9), (x + 32, y - 12), (x + 42, y - 7)], 1.7)
    out += ink([(x + 40, y - 22), (x + 56, y - 38), (x + 66, y - 41)], 2.2) + ink([(x + 56, y - 38), (x + 57, y - 48)], 1.7)
    out += ink([(x - 50, y - 16), (x - 66, y - 26), (x - 78, y - 24)], 2.2) + ink([(x - 66, y - 26), (x - 72, y - 34)], 1.7)
    return out + dot(x - 92, y - 1, 2.6) + dot(x + 78, y - 1, 2)


def burst():
    """Drawn around 0,0 and blown outward."""
    out = ''
    for i in range(13):
        a, far = i * 0.483 + rnd.uniform(-0.12, 0.12), (34, 52, 43)[i % 3]
        x, y, r = far * math.cos(a), far * 0.85 * math.sin(a) - 8, (8, 4, 6)[i % 3]
        lump = [(x + r * math.cos(k * 0.7), y + r * 0.85 * math.sin(k * 0.7)) for k in range(10)]
        out += blob(curve(lump, 2)) + ink(lump, 1.8, 0.4, step=2)
        out += ink([(x * 1.35, y * 1.35), (x * 1.65, y * 1.65)], 2)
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
    return [p for p in curve(HILL, 4) if 122 <= p[0] <= LIP]


GO, JUMP, SMACK, DIG = 34, 42, 49, 62        # the story, in % of the loop


def when(u):
    """When the sled has covered u of the hill."""
    return GO + (JUMP - GO) * (0.55 * math.sqrt(u) + 0.45 * u)


def trail():
    """The groove it leaves, drawn in as it goes. Stops where the hill does."""
    d = 'M' + 'L'.join(f'{x - 6:.1f} {y + 7 + math.sin(i * 0.9):.1f}' for i, (x, y) in enumerate(ride_path()[:-1]))
    return f'<path class="trail" pathLength="100" d="{d}" fill="none" stroke="{{ink}}" stroke-width="1.3" stroke-linecap="round"/>'


def sled_ride():
    """Keyframes: sit there thinking about it, go, leave the ground, meet the snowman."""
    path = ride_path()
    frames = []
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i - 3)], path[min(len(path) - 1, i + 3)]
        angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if i % 3 == 0 or i == len(path) - 1:
            frames.append((when(i / (len(path) - 1)), x, y, angle))
    x0, y0 = path[-1]
    fall = 290                                # gravity
    lift = fall - (CRASH[1] - y0)
    for i in range(1, 15):
        u = i / 14
        angle = 0.7 * math.degrees(math.atan2(2 * fall * u - lift, CRASH[0] - x0))
        frames.append((JUMP + (SMACK - JUMP) * u, x0 + (CRASH[0] - x0) * u, y0 - lift * u + fall * u * u, angle))
    spots = [(t, f'transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg)') for t, x, y, a in frames]
    start, end = spots[0][1], spots[-1][1]
    rows = [f'0%{{{start};opacity:0}}4%,{GO}%{{{start};opacity:1}}']
    rows += [f'{t:.2f}%{{{f};opacity:1}}' for t, f in spots[1:]]
    return ''.join(rows) + f'{SMACK + 0.3}%,99.9%{{{end};opacity:0}}100%{{{start};opacity:0}}', start


def rider():
    def pair(going):
        return f'<g transform="translate(-19 16)">{kid(going)}</g>{dog(going)}'

    calm, whee = boil(lambda: pair(False)), boil(lambda: pair(True))
    return f'<g class="spray">{boil(flying_snow)}</g><g class="calm">{calm}</g><g class="whee">{whee}</g>'


def crash():
    out = f'<g class="snowman">{boil(snowman)}</g>'
    out += f'<g class="legs">{boil(legs_up)}</g><g class="heads">{boil(heads_up)}</g><g class="pile">{boil(pile)}</g>'
    return out + f'<g transform="translate(672 172)"><g class="burst">{boil(burst)}</g></g>'


ride, parked = sled_ride()
groove = ''.join(f'{when(u / 8):.2f}%{{stroke-dashoffset:{100 - u * 12.5:g};opacity:1}}' for u in range(1, 9))
STYLE = f'''
.take{{animation:take .66s steps(1) infinite;opacity:0}}
.t1{{animation-delay:-.44s}}.t2{{animation-delay:-.22s}}
@keyframes take{{0%{{opacity:1}}33.4%,100%{{opacity:0}}}}
.sled{{animation:ride 16s linear infinite;{parked}}}
@keyframes ride{{{ride}}}
.calm{{animation:calm 16s steps(1) infinite}}.whee{{animation:whee 16s steps(1) infinite;opacity:0}}.spray{{animation:spray 16s steps(1) infinite;opacity:0}}
@keyframes calm{{0%{{opacity:1}}{GO + 1}%,100%{{opacity:0}}}}
@keyframes whee{{0%{{opacity:0}}{GO + 1}%,100%{{opacity:1}}}}
@keyframes spray{{0%{{opacity:0}}{GO + 1}%{{opacity:1}}{JUMP}%,100%{{opacity:0}}}}
.snowman{{animation:snowman 16s linear infinite}}
@keyframes snowman{{0%,{SMACK}%{{opacity:1}}{SMACK + 0.2}%,96%{{opacity:0}}100%{{opacity:1}}}}
.pile{{animation:pile 16s linear infinite;opacity:0}}
@keyframes pile{{0%,{SMACK}%{{opacity:0}}{SMACK + 0.2}%,92%{{opacity:1}}96%,100%{{opacity:0}}}}
.legs{{animation:legs 16s linear infinite;opacity:0}}
@keyframes legs{{0%,{SMACK}%{{opacity:0;transform:none}}{SMACK + 0.2}%,{DIG - 2}%{{opacity:1;transform:none}}{DIG - 1}%{{opacity:1;transform:translateY(34px)}}{DIG - 0.9}%,100%{{opacity:0;transform:translateY(34px)}}}}
.heads{{animation:heads 16s linear infinite;opacity:0}}
@keyframes heads{{0%,{DIG}%{{opacity:0;transform:translateY(42px)}}{DIG + 0.1}%{{opacity:1;transform:translateY(42px)}}{DIG + 1.5}%{{opacity:1;transform:translateY(-4px)}}{DIG + 2.2}%,92%{{opacity:1;transform:none}}96%,100%{{opacity:0;transform:none}}}}
.burst{{animation:burst 16s linear infinite;opacity:0}}
@keyframes burst{{0%,{SMACK - 0.1}%{{opacity:0;transform:scale(.4)}}{SMACK}%{{opacity:1;transform:scale(.6)}}{SMACK + 2}%{{opacity:1;transform:scale(1.25)}}{SMACK + 5}%,100%{{opacity:0;transform:scale(1.5)}}}}
.trail{{stroke-dasharray:100;animation:trail 16s linear infinite;opacity:0}}
@keyframes trail{{0%,{GO}%{{stroke-dashoffset:100;opacity:0}}{GO + 0.1}%{{stroke-dashoffset:100;opacity:1}}{groove}90%{{stroke-dashoffset:0;opacity:1}}96%,100%{{stroke-dashoffset:0;opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.t0{{opacity:1}}}}
'''

scene = boil(lambda: woods() + hill() + tufts() + fence())
scene += trail() + f'<g class="sled">{boil(sled)}{rider()}</g>' + crash()

assets = Path(__file__).resolve().parent.parent / 'assets'
for name, colors in THEMES.items():
    art = scene
    for key, value in colors.items():
        art = art.replace('{' + key + '}', value)
    (assets / f'hill-{name}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-SKY} {W} {H + SKY}" width="{W}" height="{H + SKY}">'
        f'<style>{STYLE}</style>{art}</svg>\n')
