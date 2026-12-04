"""Art poster: 디자이너의 미래는 — 기술이 아니라 방향이다. (brunch @hwangdesign/92)
Layout: monospaced type grid filling the sheet + two twisting ribbons carrying text + small credit.
Renders at 2x and downsamples. Usage: python3 poster.py OUT.png
"""
import math, sys
from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample
W, H = 1080 * S, 1920 * S
BG = (255, 255, 0)         # brand yellow
INK = (0, 0, 0)

MONO = '/System/Library/Fonts/SFNSMono.ttf'
KR = '/System/Library/Fonts/AppleSDGothicNeo.ttc'

def mono(size, weight='Light'):
    f = ImageFont.truetype(MONO, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f

def kr(size, index=6):     # AppleSDGothicNeo: 6 ≈ Bold
    return ImageFont.truetype(KR, size, index=index)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)

# ── 1. Type grid ───────────────────────────────────────────────
M = 40 * S                 # outer margin
COLS = 6                   # horizontal block columns; + 1 vertical column on the right
cell = (W - 2 * M) / (COLS + 1)
rowh = cell * 1.32
gfont = mono(int(cell * 1.55), 'Light')

lines = [
    "DESIGN",
    "ER'S F",
    "UTURE:",
    "DIRECT",
    "ION  N",
    "OT  TE",
    "CHNOLO",
    "GY.  →",
]
rows = len(lines)
for r, line in enumerate(lines):
    for c, ch in enumerate(line):
        if ch == ' ':
            continue
        cx = M + c * cell + cell / 2
        cy = M + r * rowh + rowh / 2
        d.text((cx, cy), ch, font=gfont, fill=INK, anchor='mm')

# right column: vertical text, read top→bottom
vtext = "QUESTION→JUDGMENT"
vfont = mono(int(cell * 0.98), 'Light')
step = (rows * rowh) / len(vtext)
for i, ch in enumerate(vtext):
    tile = Image.new('L', (int(cell * 1.4), int(cell * 1.4)), 0)
    ImageDraw.Draw(tile).text((tile.width / 2, tile.height / 2), ch, font=vfont, fill=255, anchor='mm')
    tile = tile.rotate(-90, resample=Image.BICUBIC)
    tile = tile.crop(tile.getbbox())          # centre on actual glyph ink
    cx = W - M - cell * 0.42
    cy = M + i * step + step / 2
    img.paste(INK, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)

# ── 2. Ribbons ─────────────────────────────────────────────────
def catmull(pts, n=40):
    out = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t +
                                    (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return out

def resample(path, spacing):
    """evenly spaced points along polyline"""
    out = [path[0]]
    acc = 0.0
    for a, b in zip(path, path[1:]):
        seg = math.dist(a, b)
        while acc + seg >= spacing:
            t = (spacing - acc) / seg
            a = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            out.append(a)
            seg = math.dist(a, b)
            acc = 0.0
        acc += seg
    return out

def P(x, y):               # control points in 1080x1920 design units
    return (x * S, y * S)

class Ribbon:
    def __init__(self, ctrl, width, twist, phase, text, font, solid_front):
        self.pts = resample(catmull(ctrl, 60), 2.0 * S)
        self.width, self.twist, self.phase = width, twist, phase
        self.text, self.font, self.solid_front = text, font, solid_front
        n = len(self.pts)
        self.ang = []
        for i in range(n):
            a = self.pts[max(0, i - 2)]
            b = self.pts[min(n - 1, i + 2)]
            self.ang.append(math.atan2(b[1] - a[1], b[0] - a[0]))

    def f(self, i):        # twist factor: cos of the band's roll angle
        return math.cos(self.phase + i * self.twist)

    def edges(self, i):
        x, y = self.pts[i]
        a = self.ang[i]
        hw = self.width / 2 * abs(self.f(i))
        nx, ny = -math.sin(a) * hw, math.cos(a) * hw
        return (x + nx, y + ny), (x - nx, y - ny)

    def draw_range(self, img, i0, i1):
        dr = ImageDraw.Draw(img)
        lw = int(2.2 * S)
        for i in range(i0, min(i1, len(self.pts) - 1)):
            l0, r0 = self.edges(i)
            l1, r1 = self.edges(i + 1)
            front = self.f(i) >= 0
            solid = front == self.solid_front
            quad = [l0, l1, r1, r0]
            dr.polygon(quad, fill=INK if solid else BG)
            dr.line([l0, l1], fill=INK, width=lw)
            dr.line([r0, r1], fill=INK, width=lw)
        self.draw_text(img, i0, i1)

    def layout(self):
        """absolute point index for each character, from real glyph advances"""
        if hasattr(self, '_lay'):
            return self._lay
        lay, pos, k = [], 0.0, 0
        step = 2.0 * S
        while pos / step < len(self.pts):
            ch = self.text[k % len(self.text)]
            adv = self.font.getlength(ch) * (0.55 if ch == ' ' else 1.02)
            lay.append((int((pos + adv / 2) / step), ch))
            pos += adv
            k += 1
        self._lay = lay
        return lay

    def draw_text(self, img, i0, i1):
        # characters sit along the band; squashed by the twist; ink colour flips on solid side
        for idx, ch in self.layout():
            if idx < i0 or idx >= min(i1, len(self.pts)) or ch == ' ':
                continue
            f = self.f(idx)
            if abs(f) <= 0.28:
                continue
            front = f >= 0
            solid = front == self.solid_front
            color = BG if solid else INK
            box = int(self.width * 1.2)
            tile = Image.new('L', (box, box), 0)
            ImageDraw.Draw(tile).text((box / 2, box / 2), ch, font=self.font, fill=255, anchor='mm')
            sh = max(1, int(box * abs(f)))
            tile = tile.resize((box, sh), Image.BICUBIC)
            tile = tile.rotate(-math.degrees(self.ang[idx]), resample=Image.BICUBIC, expand=True)
            x, y = self.pts[idx]
            img.paste(color, (int(x - tile.width / 2), int(y - tile.height / 2)), tile)

# Ribbon A: thin, outlined, carries the essay's process sentence (Korean)
A = Ribbon(
    ctrl=[P(-80, 300), P(260, 160), P(700, 260), P(940, 520), P(700, 820), P(300, 760),
          P(180, 1000), P(420, 1260), P(860, 1180), P(1000, 1420), P(760, 1680), P(320, 1600), P(-80, 1820)],
    width=86 * S, twist=0.0042, phase=0.3,
    text="좋은 질문에서 시작되고, 좋은 판단을 거쳐, 적절한 기술을 통해 구현된다 · ",
    font=kr(int(50 * S), 6), solid_front=False)

# Ribbon B: wide, solid, carries the four criteria
B = Ribbon(
    ctrl=[P(1180, 120), P(820, 220), P(440, 520), P(380, 900), P(640, 1100), P(820, 900),
          P(600, 700), P(240, 1180), P(200, 1460), P(560, 1640), P(1180, 1540)],
    width=150 * S, twist=0.0024, phase=0.35,
    text="문제를 정의하는 사람 · 사용자를 이해하는 사람 · 데이터로 판단하는 사람 · 기술을 연결하는 사람 · ",
    font=kr(int(70 * S), 6), solid_front=True)

# interleave for over/under weaving
na, nb = len(A.pts), len(B.pts)
A.draw_range(img, 0, int(na * 0.38))
B.draw_range(img, 0, int(nb * 0.55))
A.draw_range(img, int(na * 0.38), int(na * 0.72))
B.draw_range(img, int(nb * 0.55), nb)
A.draw_range(img, int(na * 0.72), na)

out = img.resize((W // S, H // S), Image.LANCZOS)
out.save(sys.argv[1] if len(sys.argv) > 1 else 'poster.png', optimize=True)
print('ok', out.size)
