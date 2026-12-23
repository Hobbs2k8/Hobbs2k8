"""Draws the header: a desk at night. Run: python3 tools/make_header.py"""
import random
from pathlib import Path

W, H, S = 220, 66, 4          # art pixels, and how big each one is drawn
DESK = 57
THEMES = {
    'dark':  dict(far='#1b2233', near='#252e45', window='#46527a', line='#8d9ac4', body='#161b28',
                  paper='#c3cbe6', accent='#9db4ff', star='#46527a'),
    'light': dict(far='#eceff8', near='#dde3f3', window='#b9c4e6', line='#54628f', body='#ffffff',
                  paper='#ffffff', accent='#4a69e2', star='#c3cce8'),
}


def rect(x, y, w, h, c, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"{extra}/>'


def blink(name, seconds, delay):
    return f' class="{name}" style="animation-duration:{seconds:.1f}s;animation-delay:-{delay:.1f}s"'


def skyline(t, rnd):
    """Two rows of buildings. The front rooftops are also a price chart."""
    out = []
    x = 0
    while x < W:
        w = rnd.randint(7, 13)
        h = rnd.randint(14, 30)
        out.append(rect(x, DESK - h, min(w, W - x), h, t['far']))
        x += w
    x, level, roofs = 0, 13, []
    while x < W:
        w = min(rnd.randint(8, 14), W - x)
        level = max(9, min(37, level + rnd.choice([-4, -2, 1, 3, 5])))
        top = DESK - level
        out.append(rect(x, top, w, level, t['near']))
        for wy in range(top + 3, DESK - 2, 4):
            for wx in range(x + 2, x + w - 2, 3):
                if rnd.random() < 0.34:
                    lit = blink('lamp', rnd.uniform(9, 22), rnd.uniform(0, 22)) if rnd.random() < 0.4 else ''
                    out.append(rect(wx, wy, 1, 2, t['window'], lit))
        roofs.append((x, w, top))
        x += w
    path = f'M0 {roofs[0][2] - 0.5}'
    for x, w, top in roofs:
        path += f'V{top - 0.5}H{x + w}'
    out.append(f'<path d="{path}" fill="none" stroke="{t["accent"]}" pathLength="100" class="chart"/>')
    out.append(rect(W - 2, roofs[-1][2] - 2, 3, 3, t['accent'], ' class="pulse"'))
    return out


def sky(t, rnd):
    out = [rect(rnd.randint(4, W - 4), rnd.randint(2, 16), 1, 1, t['star'],
                blink('lamp', rnd.uniform(5, 12), rnd.uniform(0, 12))) for _ in range(20)]
    moon = ['..###..', '.###...', '###....', '###....', '###....', '.###..#', '..####.']
    out += [rect(26 + i, 6 + j, 1, 1, t['line']) for j, row in enumerate(moon) for i, c in enumerate(row) if c == '#']
    return out


def outlined(x, y, w, h, t, fill=None):
    return [rect(x + 1, y, w - 2, h, t['line']), rect(x, y + 1, w, h - 2, t['line']),
            rect(x + 1, y + 1, w - 2, h - 2, fill or t['body'])]


def computer(t, rnd):
    x, y = 92, DESK - 29
    out = outlined(x, y, 36, 25, t) + outlined(x + 3, y + 3, 30, 18, t)
    out += [rect(x + 29, y + 22, 3, 1, t['accent'], ' class="pulse"')]
    out += [rect(x + 11, y + 25, 14, 2, t['line']), rect(x + 7, y + 27, 22, 2, t['line'])]
    k = 0                                   # tokens, one after another
    for row in range(5):
        tx = x + 5
        while True:
            w = rnd.randint(2, 5)
            if tx + w > x + 31 or (row == 4 and tx > x + 14):
                break
            color = t['accent'] if rnd.random() < 0.3 else t['window']
            out.append(rect(tx, y + 5 + row * 3, w, 1, color, f' class="token" style="animation-delay:{k * 0.28:.2f}s"'))
            tx += w + 1
            k += 1
    out.append(rect(tx, y + 16, 2, 2, t['accent'], ' class="cursor"'))
    return out


def papers(t):
    out = []
    for i, dx in enumerate([0, 2, -1, 1]):
        out += outlined(56 + dx, DESK - 4 - i * 3, 24, 4, t, t['paper'])
    x, y = 57, DESK - 23                    # the one being read, propped on top
    out += outlined(x, y, 14, 11, t, t['paper'])
    out += [rect(x + 2, y + 2, 7, 1, t['accent'])]
    out += [rect(x + 2, y + 4 + i * 2, w, 1, t['window']) for i, w in enumerate([10, 9, 6])]
    return out


def mug(t):
    x, y = 142, DESK - 9
    out = [rect(x + 8, y + 2, 3, 5, t['line']), rect(x + 8, y + 3, 2, 3, t['body'])]
    out += outlined(x, y, 9, 9, t) + [rect(x + 2, y + 3, 5, 1, t['accent'])]
    for i, (dx, dy) in enumerate([(2, -3), (5, -4), (3, -7)]):
        out.append(rect(x + dx, y + dy, 1, 2, t['line'], f' class="steam" style="animation-delay:-{i * 1.3}s"'))
    return out


STYLE = '''
.lamp{animation:lamp 12s steps(1) infinite}
@keyframes lamp{0%,72%{opacity:1}73%,100%{opacity:.25}}
.chart{stroke-dasharray:100;animation:chart 5s ease-out both}
@keyframes chart{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
.pulse,.cursor{animation:pulse 1.6s steps(1) infinite}
@keyframes pulse{0%,55%{opacity:1}56%,100%{opacity:.15}}
.token{animation:token 14s steps(1) infinite both}
@keyframes token{0%{opacity:0}1%,88%{opacity:1}89%,100%{opacity:0}}
.steam{animation:steam 4s steps(5) infinite}
@keyframes steam{0%{opacity:0;transform:translateY(2px)}40%{opacity:.8}100%{opacity:0;transform:translateY(-4px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
'''


def draw(t):
    rnd = random.Random(19)
    parts = sky(t, rnd) + skyline(t, rnd)
    parts += papers(t) + computer(t, rnd) + mug(t)
    parts += [rect(0, DESK, W, 1, t['line'])]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H - 6}" width="{W * S}" height="{(H - 6) * S}" '
            f'shape-rendering="crispEdges"><style>{STYLE}</style>{"".join(parts)}</svg>\n')


assets = Path(__file__).resolve().parent.parent / 'assets'
assets.mkdir(exist_ok=True)
for name, theme in THEMES.items():
    (assets / f'desk-{name}.svg').write_text(draw(theme))
