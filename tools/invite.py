"""Risograph 'invitation' card with typed lines -> assets/invitation.svg ; footer -> assets/footer.svg"""
import base64, html, os
from riso import INKS, PAPER, FONTS, BUILD, ASSETS, paper_grain

def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()
mono = b64(os.path.join(FONTS, 'space-mono-latin-400-normal.woff2'))
monob = b64(os.path.join(FONTS, 'space-mono-latin-700-normal.woff2'))
black = b64(os.path.join(FONTS, 'archivo-black-latin-400-normal.woff2'))
if not os.path.exists(os.path.join(BUILD, 'grain.png')):
    paper_grain(640, 224, os.path.join(BUILD, 'grain.png'))
grain = b64(os.path.join(BUILD, 'grain.png'))
PINK, OR, NAVY = INKS['pink'], INKS['orange'], INKS['navy']
FONTCSS = (f'@font-face{{font-family:SM;src:url(data:font/woff2;base64,{mono}) format("woff2")}}'
           f'@font-face{{font-family:SM;font-weight:700;src:url(data:font/woff2;base64,{monob}) format("woff2")}}'
           f'@font-face{{font-family:AB;src:url(data:font/woff2;base64,{black}) format("woff2")}}')

# ------------------------- invitation -------------------------
W = 1280
FS, CW, LH = 22, 22 * 0.612, 40    # Space Mono advance = 0.6em
X0, Y0 = 92, 196
rows_ = [
    ('WHO', 'Jenakonda', NAVY),
    ('WHAT', 'Software Engineering student @ KNU, Kyiv', NAVY),
    ('NOW BAKING', 'ByteNews / AutoLab / Cheating Daddy Krypton', OR),
    ('AFTER HOURS', 'local LLMs / voice cloning / photography', NAVY),
    ('GUESTS', '0  (the cake is all mine)', PINK),
    ('DRESS CODE', 'clown makeup optional, bugs mandatory', NAVY),
]
H = Y0 + LH * len(rows_) + 70
CYC = 24.0
css, rows, clips = [], [], []
t = 1.0
for i, (k, v, col) in enumerate(rows_):
    key = f'{k} '.ljust(14, '.') + ' '
    n = len(key) + len(v)
    y = Y0 + i * LH
    wpx = n * CW + 14
    dur = n * 0.03
    a, b = t / CYC * 100, (t + dur) / CYC * 100
    clips.append(f'<clipPath id="c{i}"><rect class="r{i}" x="{X0-2}" y="{y-28}" width="{wpx:.0f}" height="38"/></clipPath>')
    # frame 0 shows the full text, so renderers that draw a single static frame (GitHub mobile app) still show it
    css.append(f'.r{i}{{animation:r{i} {CYC}s infinite}}@keyframes r{i}{{0%{{transform:translateX(0)}}0.3%,{a:.2f}%{{transform:translateX(-{wpx:.0f}px);animation-timing-function:steps({n},end)}}{b:.2f}%,100%{{transform:translateX(0)}}}}')
    rows.append(f'<g clip-path="url(#c{i})"><text x="{X0}" y="{y}" xml:space="preserve"><tspan fill="{NAVY}" opacity=".55">{html.escape(key)}</tspan><tspan fill="{col}" font-weight="700">{html.escape(v)}</tspan></text></g>')
    t += dur + .35
stamp_t = t / CYC * 100
css.append(f'.stamp{{transform-origin:1060px 300px;animation:st {CYC}s infinite}}'
           f'@keyframes st{{0%{{opacity:.9;transform:rotate(-14deg) scale(1)}}0.3%,{stamp_t:.1f}%{{opacity:0;transform:rotate(-14deg) scale(1.6)}}{stamp_t+1.2:.1f}%,100%{{opacity:.9;transform:rotate(-14deg) scale(1)}}}}')

title = "YOU'RE (NOT) INVITED"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>Invitation — Jenakonda, Software Engineering student at KNU, Kyiv. Now baking: ByteNews, AutoLab, Cheating Daddy Krypton.</title>
<style>{FONTCSS}
text{{font-family:SM,ui-monospace,monospace;font-size:{FS}px}}
.ink{{mix-blend-mode:multiply}}
.t{{font-family:AB,Impact,sans-serif;font-size:58px}}
{''.join(css)}
</style>
<defs>{''.join(clips)}
<pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="4.5" cy="4.5" r="2.1" fill="{PINK}"/></pattern>
<pattern id="dotsO" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(75)"><circle cx="4" cy="4" r="1.6" fill="{OR}"/></pattern>
</defs>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<g class="ink">
<rect x="30" y="30" width="{W-60}" height="{H-60}" fill="none" stroke="{NAVY}" stroke-width="3" stroke-dasharray="14 9"/>

<rect x="{W-330}" y="58" width="230" height="{H-116}" fill="url(#dotsO)" opacity=".8"/>
<text class="t" x="{X0+5}" y="127" fill="url(#dots)">{html.escape(title)}</text>
<text class="t" x="{X0}" y="122" fill="{NAVY}">{html.escape(title)}</text>
<rect x="{X0}" y="142" width="560" height="5" fill="{PINK}"/>
<text x="{X0}" y="{H-50}" fill="{NAVY}" opacity=".7" font-size="16">ADMIT ONE · NON-TRANSFERABLE · CAKE NOT INCLUDED</text>
</g>
<g class="ink">{''.join(rows)}</g>
<g class="ink stamp"><rect x="950" y="252" width="220" height="96" rx="10" fill="none" stroke="{PINK}" stroke-width="6"/><rect x="960" y="262" width="200" height="76" rx="6" fill="none" stroke="{PINK}" stroke-width="2"/>
<text x="1060" y="296" text-anchor="middle" fill="{PINK}" class="t" style="font-size:30px">SOLD OUT</text><text x="1060" y="326" text-anchor="middle" fill="{PINK}" font-weight="700" font-size="15">— ONE SLICE LEFT —</text></g>
<image class="ink" width="{W}" height="{H}" href="data:image/png;base64,{grain}" preserveAspectRatio="none"/>
</svg>'''
open(os.path.join(ASSETS, 'invitation.svg'), 'w', encoding='utf-8').write(svg)

# ------------------------- footer -------------------------
FW, FH = 1280, 120
foot = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FW} {FH}" width="{FW}" height="{FH}">
<title>Thanks for (not) coming. Next issue: next year.</title>
<style>{FONTCSS}
.ink{{mix-blend-mode:multiply}}text{{font-family:SM,monospace}}
.t{{font-family:AB,Impact,sans-serif;font-size:40px}}
.h{{animation:hb 1.4s ease-in-out infinite}}@keyframes hb{{0%,100%{{transform:scale(1)}}15%{{transform:scale(1.25)}}30%{{transform:scale(1)}}}}
.mv{{animation:mv 1s steps(1) infinite}}@keyframes mv{{0%{{transform:translate(0,0)}}50%{{transform:translate(2px,-1px)}}}}
</style>
<defs><pattern id="d" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="4" cy="4" r="2" fill="{PINK}"/></pattern></defs>
<rect width="{FW}" height="{FH}" fill="{PAPER}"/>
<g class="ink">
<text class="t mv" x="{FW/2+4}" y="64" text-anchor="middle" fill="url(#d)">THANKS FOR (NOT) COMING</text>
<text class="t" x="{FW/2}" y="60" text-anchor="middle" fill="{NAVY}">THANKS FOR (NOT) COMING</text>
<g class="h" style="transform-origin:272px 50px"><path d="M272 66 L254 48 A10 10 0 0 1 272 36 A10 10 0 0 1 290 48 Z" fill="{PINK}"/></g><g class="h" style="transform-origin:1008px 50px"><path d="M1008 66 L990 48 A10 10 0 0 1 1008 36 A10 10 0 0 1 1026 48 Z" fill="{PINK}"/></g>
<text x="{FW/2}" y="96" text-anchor="middle" fill="{OR}" font-weight="700" font-size="17">NEXT ISSUE: NEXT YEAR  ·  1 OF 1 COPIES</text>
</g>
<image class="ink" width="{FW}" height="{FH}" href="data:image/png;base64,{grain}" preserveAspectRatio="none"/>
</svg>'''
open(os.path.join(ASSETS, 'footer.svg'), 'w', encoding='utf-8').write(foot)
print('invitation.svg + footer.svg done')
