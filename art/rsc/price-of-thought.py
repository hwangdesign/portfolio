"""Art poster: 인건비보다 비싸진 AI 사용료 — AI 시대, 가장 비싼 것은 생각이다. (brunch @hwangdesign/107)
Layout: two towering columns of Hangul (solid + offset outline layer), small accent text blocks
on a loose grid, bold Latin headline, large numerals, a symbol grid.
Renders at 2x and downsamples. Usage: python3 price-of-thought.py OUT.png
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

S = 2
W, H = 1080 * S, 1920 * S
BG = (255, 255, 255)
INK = (0, 0, 0)
ACC = (0, 51, 255)          # cobalt

FD = os.path.expanduser('~/Library/Fonts/')
MJ_XB = FD + 'NanumMyeongjoExtraBold.otf'
MJ_B = FD + 'NanumMyeongjoBold.otf'
MJ = FD + 'NanumMyeongjo.otf'
SANS_B = FD + 'NotoSansCJKkr-Bold.otf'

def F(path, px):
    return ImageFont.truetype(path, int(px * S))

def u(v):                   # design units → pixels
    return int(v * S)

# ── big glyph columns ──────────────────────────────────────────
def glyph_mask(ch, font, stretch):
    """tight mask of one glyph, stretched vertically"""
    l, t, r, b = font.getbbox(ch)
    m = Image.new('L', (r - l + 8, b - t + 8), 0)
    ImageDraw.Draw(m).text((4 - l, 4 - t), ch, font=font, fill=255)
    return m.resize((m.width, int(m.height * stretch)), Image.LANCZOS)

def column(chars, cx, top, bottom, size, stretch):
    """stack glyphs centred on cx, distributed evenly between top and bottom"""
    font = F(MJ_XB, size)
    masks = [glyph_mask(c, font, stretch) for c in chars]
    total = sum(m.height for m in masks)
    gap = ((bottom - top) - total) / max(1, len(masks) - 1)
    layer = Image.new('L', (W, H), 0)
    y = top
    for m in masks:
        layer.paste(m, (int(cx - m.width / 2), int(y)), m)
        y += m.height + gap
    return layer

solid = Image.new('L', (W, H), 0)
outline_src = Image.new('L', (W, H), 0)

# left tower: 생각은 / right tower: 비싸진다
solid = ImageChops.lighter(solid, column("생각은", u(255), u(330), u(1540), 390, 1.30))
solid = ImageChops.lighter(solid, column("비싸진다", u(775), u(20), u(1760), 380, 1.26))
# outline ghosts: same words, shifted and slightly larger
outline_src = ImageChops.lighter(outline_src, column("생각은", u(225), u(-20), u(1300), 420, 1.30))
outline_src = ImageChops.lighter(outline_src, column("비싸진다", u(815), u(210), u(2000), 400, 1.26))

# outline = dilated - mask
edge = ImageChops.subtract(outline_src.filter(ImageFilter.MaxFilter(5)), outline_src)

img = Image.new('RGB', (W, H), BG)
img.paste(INK, (0, 0), solid)
# outline lines: black on paper, white where they cross solid glyphs
inv = ImageChops.multiply(edge, solid.point(lambda v: 255 if v > 127 else 0))
img.paste(INK, (0, 0), edge)
img.paste(BG, (0, 0), inv)

d = ImageDraw.Draw(img)

# ── small text blocks ─────────────────────────────────────────
small = F(MJ, 19)
small_b = F(MJ_B, 19)
LH = u(30)

def block(x, y, lines, font=small, fill=ACC, lh=LH):
    # white knock-out stroke keeps small text legible where it crosses black glyphs
    for i, t in enumerate(lines):
        d.text((u(x), u(y) + i * lh), t, font=font, fill=fill, stroke_width=u(2.5), stroke_fill=BG)

# top-left: the opening
block(56, 120, [
    "AI를 도입하면 사람을 줄이고",
    "더 많은 일을 할 수 있을 거라",
    "믿었다. 사람을 줄였고, AI를",
    "들였다. 그런데 비용은 줄지",
    "않았다. 오히려 늘었다.",
    "질문 하나, 이미지 한 장,",
    "코드 한 줄마다 돈이 든다.",
    "AI는 수도요금처럼 청구된다.",
    "보이지 않을 뿐이다.",
])

# right column questions
block(890, 250, ["왜 만들어야", "하는가?"], small_b)
block(890, 700, ["AI는 결과를", "만든다. 하지만", "방향은 만들지", "못한다."], small_b)
block(890, 1080, ["어디까지", "자동화할 것인가?"], small_b)

# left mid question
block(56, 760, ["사람에게 맡길", "판단은 무엇인가?"], small_b)

# middle body, overlapping the towers
block(350, 760, [
    "AI는 수천 개의 화면을",
    "만들 수 있다. 하지만",
    "어떤 화면을 만들지는",
    "여전히 사람이 결정한다.",
    "화면을 만드는 시간은",
    "줄었고, 생각하는 시간은",
    "늘었다. 질문은 ‘어떻게’",
    "에서 ‘왜’로 바뀌었다.",
    "미래의 디자이너는 픽셀을",
    "다루는 사람이 아니라",
    "비용과 가치의 균형을",
    "설계하는 사람이다.",
])

# Latin headline
hl = F(SANS_B, 62)
for i, t in enumerate(["THE", "PRICE OF", "THOUGHT"]):
    d.text((u(560), u(400) + i * u(70)), t, font=hl, fill=ACC, stroke_width=u(4), stroke_fill=BG)

# Korean sub-headline pair (mid column, large)
mid = F(MJ, 44)
for i, t in enumerate(["가장 비싼", "것은 생각"]):
    d.text((u(560), u(1170) + i * u(56)), t, font=mid, fill=ACC, stroke_width=u(3), stroke_fill=BG)

# big numerals
num = F(SANS_B, 76)
d.text((u(50), u(1130)), "2026", font=num, fill=ACC, stroke_width=u(4), stroke_fill=BG)
d.text((u(50), u(1210)), ".06.01", font=num, fill=ACC, stroke_width=u(4), stroke_fill=BG)

# info block (like a dated note)
block(350, 1300, [
    "토큰",
    "",
    "AI가 읽고 쓰는 단위.",
    "기획서, 코드, 회의록,",
    "이미지 생성이 모두",
    "토큰 비용이 된다.",
    "",
    "사용량이 곧 비용",
], small_b)

# symbol grid: metered cost growing row by row
sym = F(SANS_B, 44)
for r in range(5):
    for c in range(r + 1):
        d.text((u(640) + c * u(64), u(1300) + r * u(64)), "₩", font=sym, fill=ACC, stroke_width=u(3), stroke_fill=BG)

# bottom two lists
block(56, 1580, ["AI가 하는 일"], small_b)
block(56, 1630, ["결과", "속도", "수천 개의 화면", "기획서, 코드, 회의록", "그리고 매달의 청구서"])
block(350, 1580, ["사람이 하는 일"], small_b)
block(350, 1630, ["방향", "우선순위", "무엇을 만들지", "무엇을 AI에게 맡길지", "어디서 멈출지"])

# bottom-right closing line
cl = F(MJ_B, 21)
for i, t in enumerate(["AI는 계속 싸질 것이다.", "하지만 생각은 계속 비싸질 것이다."]):
    d.text((u(56), u(1820) + i * u(32)), t, font=cl, fill=ACC, stroke_width=u(2.5), stroke_fill=BG)

out = img.resize((W // S, H // S), Image.LANCZOS)
out.save(sys.argv[1] if len(sys.argv) > 1 else 'poster.png', optimize=True)
print('ok', out.size)
