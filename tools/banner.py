"""Risograph birthday poster banner (1280x448) -> assets/banner.svg"""
import base64, math, random, io
import numpy as np
from PIL import Image
import os
from riso import Plate, INKS, ANGLE, PAPER, font, radial, linear, halftone, to_png, paper_grain, BUILD, ASSETS

random.seed(4)
W, H = 1280, 448
P = {k: Plate(W, H) for k in INKS}
pink, orange, navy = P['pink'], P['orange'], P['navy']

# ---------------- typography ----------------
navy.text((60, 46), 'JENAKONDA PRESENTS  —  A PARTY FOR ONE', font('monob', 19))
navy.line([(60, 76), (600, 76)], 3)
big = font('black', 150)
# HAPPY: orange solid, pink halftone drop shadow
m = pink.text((72, 104), 'HAPPY', big, 0.42)
orange.text((60, 92), 'HAPPY', big, 1.0)
# B-DAY?: pink solid, navy halftone shadow, orange halftone fill gradient inside
m2 = navy.text((72, 252), 'B-DAY?', big, 0.3)
mpink = pink.text((60, 240), 'B-DAY?', big, 1.0)
# little handwritten-ish aside
navy.text((548, 236), '(i guess)', font('mono', 22))
navy.line([(548, 264), (660, 262)], 2)
navy.text((62, 404), '+1 YEAR    +0 GUESTS    +999 BUGS', font('monob', 22))

# ---------------- illustration ----------------
CX, CY = 975, 238
# big halftone spot behind the cake
pink.mask(radial(W, H, CX, CY - 10, 200, 0.6, 0.0) * (radial(W, H, CX, CY - 10, 200, 1, 1) > 0), 1)
# orange sun rays (thin halftone wedges)
for k in range(14):
    a = k / 14 * 2 * math.pi + .1
    p1 = (CX + 210 * math.cos(a - .05), CY - 10 + 210 * math.sin(a - .05))
    p2 = (CX + 210 * math.cos(a + .05), CY - 10 + 210 * math.sin(a + .05))
    p0 = (CX + 120 * math.cos(a), CY - 10 + 120 * math.sin(a))
    orange.poly([p0, p1, p2], 0.28)

# plate: thick rim, tinted well, contact shadow. Everything under it is repainted, so nothing shows through.
RX, RY = 105, 30                       # round cake: radii of the top / base ellipses
TY, BY = 214, 332                      # y of the top-rim centre and of the base-ellipse centre
PL = (CX - 195, BY - 46, CX + 195, BY + 46)
PLO = (PL[0], PL[1] + 10, PL[2], PL[3] + 10)          # underside of the plate = thickness
S = Plate(W, H)                        # scratch plate, only used for its masks
def wipe(m):
    for k in P.values():
        k.erase(m)
m_lo = S.ellipse(PLO); wipe(m_lo)
orange.ellipse(PLO, 0.5); navy.outline_ellipse(PLO, 4)
m_top = S.ellipse(PL); wipe(m_top)
orange.ellipse(PL, 0.3); navy.outline_ellipse(PL, 4)
navy.outline_ellipse((PL[0] + 44, PL[1] + 15, PL[2] - 44, PL[3] - 15), 2, .8)
navy.ellipse((CX - RX - 18, BY - RY - 2, CX + RX + 18, BY + RY + 12), 0.35)      # contact shadow

# round layer cake
def arc(ink, box, w):                  # lower (front) half of an ellipse
    return ink._stamp(lambda d: d.arc(box, 0, 180, fill=255, width=w), 1.0)
def ell(y, ry=RY): return (CX - RX, y - ry, CX + RX, y + ry)
sil = np.maximum.reduce([S.ellipse(ell(TY)), S.rect((CX - RX, TY, CX + RX, BY)), S.ellipse(ell(BY))])
wipe(sil)
def band_mask(y0, y1):
    return np.clip(np.maximum(S.rect((CX - RX, y0, CX + RX, y1)), S.ellipse(ell(y1))) - S.ellipse(ell(y0)), 0, 1)
layers = [(TY, 246, 'cream'), (246, 268, 'orange'), (268, 282, 'pink'), (282, 304, 'cream'), (304, BY, 'orange')]
for (y0, y1, kind) in layers:
    m = band_mask(y0, y1)
    if kind == 'orange':
        orange.mask(m, 1.0)
    elif kind == 'pink':
        pink.mask(m, 1.0)
    else:
        orange.mask(m, .18)
body = band_mask(TY, BY)
navy.mask(body * (np.arange(W)[None, :] > CX + RX * .5), .28)       # shade on the right side
pink.ellipse(ell(TY), 0.85)                                          # top frosting
# drips over the front rim
for (dx, l) in [(-80, 20), (-52, 12), (-22, 28), (10, 14), (44, 24), (74, 12)]:
    x = CX + dx; y = TY + RY * math.sqrt(1 - (dx / RX) ** 2)
    pink.rect((x - 6, y - 6, x + 6, y + l), 1.0)
    pink.ellipse((x - 6, y + l - 6, x + 6, y + l + 6), 1.0)
    navy.line([(x - 6, y + 2), (x - 6, y + l)], 3); navy.line([(x + 6, y + 2), (x + 6, y + l)], 3)
    arc(navy, (x - 6, y + l - 6, x + 6, y + l + 6), 3)
# sprinkles on the top
rnd = random.Random(11)
n = 0
while n < 26:
    x = rnd.uniform(CX - RX + 12, CX + RX - 12); y = rnd.uniform(TY - RY + 6, TY + RY - 10)
    if ((x - CX) / (RX - 14)) ** 2 + ((y - TY) / (RY - 8)) ** 2 > 1:
        continue
    a = rnd.uniform(0, math.pi); n += 1
    rnd.choice([navy, orange]).line([(x, y), (x + 7 * math.cos(a), y + 3 * math.sin(a))], 3)
# outlines: rim, walls, base, layer seams
navy.outline_ellipse(ell(TY), 4)
navy.line([(CX - RX, TY), (CX - RX, BY)], 4); navy.line([(CX + RX, TY), (CX + RX, BY)], 4)
arc(navy, ell(BY), 4)
for (y0, y1, kind) in layers[:-1]:
    arc(navy, ell(y1), 3)

# candles
CANDLES = [(948, 150), (1018, 140)]
for i, (x, y) in enumerate(CANDLES):
    top, bot = y, 224 - (i * 14)
    (pink if i == 0 else orange).rect((x, top, x + 16, bot), 1.0)
    for sy in range(top + 6, bot, 16):
        navy.poly([(x, sy), (x + 16, sy - 6), (x + 16, sy + 2), (x, sy + 8)], .45)
    navy.outline_poly([(x, top), (x + 16, top), (x + 16, bot), (x, bot)], 3)
    navy.line([(x + 8, top), (x + 8, top - 12)], 3)
    # wax drip
    (pink if i == 0 else orange).ellipse((x + 12, top + 8, x + 20, top + 26), 1.0)

# fallen party hat on the left
hat = [(685, 352), (767, 300), (781, 372)]
orange.poly(hat, 1.0)
for (x, y) in [(725, 345), (752, 322), (765, 352)]:
    pink.ellipse((x - 6, y - 6, x + 6, y + 6), 1.0)
navy.outline_poly(hat, 3)
pink.ellipse((677, 344, 695, 362), 1.0); navy.outline_ellipse((677, 344, 695, 362), 2)
# elastic string
navy.line([(767, 300), (785, 330), (781, 372)], 2, .9)

# static confetti
for _ in range(38):
    x = random.uniform(660, 1250); y = random.uniform(30, 420)
    if 775 < x < 1180 and 130 < y < 400:
        continue
    ink = random.choice([pink, orange, navy])
    a = random.uniform(0, math.pi)
    if random.random() < .5:
        ink.line([(x, y), (x + 10 * math.cos(a), y + 10 * math.sin(a))], 5)
    else:
        ink.line([(x, y), (x + 6, y + 5), (x + 12, y), (x + 18, y + 5)], 3)
# sparkles
def sparkle(cx, cy, r, ink):
    ink.poly([(cx, cy - r), (cx + r * .25, cy - r * .25), (cx + r, cy), (cx + r * .25, cy + r * .25), (cx, cy + r), (cx - r * .25, cy + r * .25), (cx - r, cy), (cx - r * .25, cy - r * .25)], 1.0)
for (x, y, r, ink) in [(700, 90, 14, navy), (1225, 230, 10, navy), (760, 205, 8, orange), (640, 400, 9, pink)]:
    sparkle(x, y, r, ink)

# ---------------- print marks ----------------
for (x, y) in [(26, 26), (W - 26, 26), (26, H - 26), (W - 26, H - 26)]:
    navy.outline_ellipse((x - 7, y - 7, x + 7, y + 7), 2)
    navy.line([(x - 13, y), (x + 13, y)], 2); navy.line([(x, y - 13), (x, y + 13)], 2)
navy.text((W - 46, H - 30), 'RISO · 3 INKS · EDITION OF 1', font('mono', 13), anchor='rs')
for i, k in enumerate(['pink', 'orange', 'navy']):
    P[k].rect((W - 46 - 3 * 18 + i * 18, H - 64, W - 46 - 3 * 18 + i * 18 + 13, H - 51), 1.0)

# ---------------- balloon (separate animated layers) ----------------
B = {k: Plate(W, H) for k in INKS}
bx, by = 1185, 112
B['pink'].ellipse((bx - 46, by - 58, bx + 46, by + 50), 1.0)
from PIL import Image as _I, ImageDraw as _D
hm = _I.new('L', (W, H), 0); _D.Draw(hm).ellipse((bx - 30, by - 42, bx - 16, by - 16), fill=255)
B['pink'].erase(np.asarray(hm, np.float32) / 255)
B['navy'].poly([(bx - 8, by + 50), (bx + 8, by + 50), (bx, by + 62)], 1.0)
B['navy'].line([(bx + 20, by - 20), (bx + 30, by - 4), (bx + 24, by + 12)], 3, .8)  # wrinkle: it is deflating
B['navy'].line([(bx - 4, by + 4), (bx + 10, by + 22)], 2, .6)
B['navy'].outline_ellipse((bx - 46, by - 58, bx + 46, by + 50), 3, .9)
pts = [(bx, by + 62)]
for k in range(1, 12):
    pts.append((bx + 10 * math.sin(k * .9), by + 62 + k * 18))
B['navy'].line(pts, 2)

# ---------------- render ----------------
OFF = {'pink': (3, -2), 'orange': (-2, 2), 'navy': (0, 0)}
def enc(path):
    return 'data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode()
imgs, bal = {}, {}
for i, k in enumerate(INKS):
    ink = halftone(P[k].d, ANGLE[k], 7, seed=i)
    to_png(ink, INKS[k], os.path.join(BUILD, f'out_{k}.png'), OFF[k])
    imgs[k] = enc(os.path.join(BUILD, f'out_{k}.png'))
    bi = halftone(B[k].d, ANGLE[k], 7, seed=10 + i)
    to_png(bi, INKS[k], os.path.join(BUILD, f'bal_{k}.png'), OFF[k])
    bal[k] = enc(os.path.join(BUILD, f'bal_{k}.png'))
paper_grain(W // 2, H // 2, os.path.join(BUILD, 'grain.png'))
grain = enc(os.path.join(BUILD, 'grain.png'))

# animated bits (vector, multiplied like ink)
fx, fy = CANDLES[0][0] + 8, CANDLES[0][1] - 14
sx, sy = CANDLES[1][0] + 8, CANDLES[1][1] - 14
conf = []
for i in range(9):
    x = random.uniform(640, 1260)
    c = random.choice(list(INKS.values()))
    d = random.uniform(9, 16)
    shape = f'<rect x="-5" y="-2" width="10" height="4" fill="{c}"/>' if i % 2 else f'<path d="M-8 0 Q-4 -5 0 0 T8 0" stroke="{c}" stroke-width="3" fill="none"/>'
    conf.append(f'<g class="cf" style="--x:{x:.0f}px;animation-duration:{d:.1f}s;animation-delay:-{random.uniform(0, d):.1f}s"><g class="spin" style="animation-duration:{random.uniform(1.5,3):.1f}s">{shape}</g></g>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>HAPPY B-DAY? (i guess) — a risograph party for one. +1 year, +0 guests, +999 bugs.</title>
<style>
.ink{{mix-blend-mode:multiply}}
.bp{{animation:bp 1.1s steps(1) infinite}}.bo{{animation:bo 1.3s steps(1) infinite}}
@keyframes bp{{0%{{transform:translate(0,0)}}33%{{transform:translate(1px,1px)}}66%{{transform:translate(-1px,0)}}}}
@keyframes bo{{0%{{transform:translate(0,0)}}50%{{transform:translate(-1px,1px)}}}}
.flame{{transform-origin:{fx}px {fy+14}px;animation:fl .18s steps(1) infinite alternate}}
@keyframes fl{{0%{{transform:scale(1,1) rotate(-3deg)}}50%{{transform:scale(.92,1.08) rotate(2deg)}}100%{{transform:scale(1.05,.95) rotate(4deg)}}}}
.smoke{{stroke-dasharray:60 200;animation:sm 3s linear infinite}}
@keyframes sm{{from{{stroke-dashoffset:60}}to{{stroke-dashoffset:-200}}}}
.balloon{{transform-origin:1185px 420px;animation:bl 6s ease-in-out infinite}}
@keyframes bl{{0%,100%{{transform:rotate(0) translateY(0)}}50%{{transform:rotate(-3deg) translateY(6px)}}}}
.cf{{transform:translate(var(--x),-20px);animation:cf linear infinite}}
@keyframes cf{{from{{transform:translate(var(--x),-20px)}}to{{transform:translate(calc(var(--x) - 40px),470px)}}}}
.spin{{animation:spin 2s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<g class="ink balloon"><image width="{W}" height="{H}" href="{bal['orange']}"/><image width="{W}" height="{H}" href="{bal['pink']}" class="ink"/><image width="{W}" height="{H}" href="{bal['navy']}" class="ink"/></g>
<image class="ink bo" width="{W}" height="{H}" href="{imgs['orange']}"/>
<image class="ink bp" width="{W}" height="{H}" href="{imgs['pink']}"/>
<image class="ink" width="{W}" height="{H}" href="{imgs['navy']}"/>
<g class="ink flame"><path d="M{fx} {fy-34} C{fx+16} {fy-12} {fx+14} {fy+12} {fx} {fy+12} C{fx-14} {fy+12} {fx-16} {fy-12} {fx} {fy-34}Z" fill="{INKS['orange']}"/><path d="M{fx} {fy-16} C{fx+8} {fy-4} {fx+7} {fy+8} {fx} {fy+8} C{fx-7} {fy+8} {fx-8} {fy-4} {fx} {fy-16}Z" fill="{INKS['pink']}"/></g>
<path class="ink smoke" d="M{sx} {sy} C{sx+14} {sy-18} {sx-14} {sy-30} {sx} {sy-48} S{sx+12} {sy-78} {sx-4} {sy-96}" stroke="{INKS['navy']}" stroke-width="3" fill="none" stroke-linecap="round"/>
<g class="ink">{''.join(conf)}</g>
<image class="ink" width="{W}" height="{H}" href="{grain}" preserveAspectRatio="none"/>
</svg>'''
open(os.path.join(ASSETS, 'banner.svg'), 'w', encoding='utf-8').write(svg)
print(len(svg) // 1024, 'KB')
