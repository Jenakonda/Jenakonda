"""Torn-paper risograph section dividers -> assets/divider_cut.svg, divider_garland.svg, divider_wave.svg, divider_crumbs.svg
Every animation shows a complete picture on its first frame (the GitHub mobile app draws only that frame)."""
import base64, math, os, random
from riso import INKS, PAPER, FONTS, BUILD, ASSETS, paper_grain

PINK, OR, NAVY = INKS['pink'], INKS['orange'], INKS['navy']
W, H = 1280, 84
def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()
gp = os.path.join(BUILD, 'grain_strip.png')
paper_grain(640, 42, gp, seed=7)
GRAIN = b64(gp)
def fontcss(*names):
    files = {'SM': 'space-mono-latin-700-normal.woff2', 'AB': 'archivo-black-latin-400-normal.woff2'}
    return ''.join(f'@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(os.path.join(FONTS, files[n]))}) format("woff2")}}' for n in names)

def torn(seed):
    """Paper strip with ragged top and bottom edges."""
    rnd = random.Random(seed)
    top = [(0, 10)] + [(x, rnd.uniform(4, 14)) for x in range(12, W, 12)] + [(W, 10)]
    bot = [(W, H - 10)] + [(x, H - rnd.uniform(4, 14)) for x in range(W - 12, 0, -12)] + [(0, H - 10)]
    return 'M' + ' L'.join(f'{x:.0f} {y:.1f}' for x, y in top + bot) + 'Z'

def wrap(name, seed, body, css='', fonts=()):
    edge = torn(seed)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>{fontcss(*fonts)}.ink{{mix-blend-mode:multiply}}text{{font-family:SM,ui-monospace,monospace}}{css}</style>
<defs><clipPath id="paper"><path d="{edge}"/></clipPath>
<pattern id="hP" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="3.5" cy="3.5" r="2" fill="{PINK}"/></pattern></defs>
<path d="{edge}" fill="{PAPER}"/>
<g clip-path="url(#paper)"><g class="ink">{body}</g>
<image class="ink" width="{W}" height="{H}" href="data:image/png;base64,{GRAIN}" preserveAspectRatio="none"/></g>
</svg>'''
    open(os.path.join(ASSETS, name), 'w', encoding='utf-8').write(svg)
    print(name, len(svg) // 1024, 'KB')

# 1 ---- cut here ----
def scissor_half():
    # one half, pointing right, pivot at (0,0): pink ring handle + shank, navy tapered blade
    return (f'<path d="M-3 -3.5 C8 -4 22 -3 34 -0.6 C35.5 -0.3 35.5 0.6 34 0.8 C22 1.6 8 2 -3 1.8 Z" fill="{NAVY}"/>'
            f'<path d="M4 -2.2 C14 -2.4 24 -1.6 31 -0.4" stroke="{PAPER}" stroke-width="1" fill="none" opacity=".7"/>'
            f'<path d="M-2 -3 C-8 -4 -12 -6 -15 -9 L-12 -12 C-9 -8 -6 -6 1 -5.5 Z" fill="{PINK}" stroke="{NAVY}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<ellipse cx="-22" cy="-13" rx="10" ry="7.5" transform="rotate(-18 -22 -13)" fill="none" stroke="{PINK}" stroke-width="5"/>'
            f'<ellipse cx="-22" cy="-13" rx="12.5" ry="10" transform="rotate(-18 -22 -13)" fill="none" stroke="{NAVY}" stroke-width="1.5"/>'
            f'<ellipse cx="-22" cy="-13" rx="7.5" ry="5" transform="rotate(-18 -22 -13)" fill="none" stroke="{NAVY}" stroke-width="1.5"/>')
scissors = (f'<g class="sc"><g transform="translate(0 {H/2})">'
            f'<g class="up">{scissor_half()}</g>'
            f'<g transform="scale(1 -1)"><g class="up">{scissor_half()}</g></g>'
            f'<circle r="3.2" fill="{OR}" stroke="{NAVY}" stroke-width="1.5"/><circle r="1" fill="{NAVY}"/></g></g>')
wrap('divider_cut.svg', 1,
     # the dashed line is hidden by a mask whose black half-plane rides on the same `sc` animation as the
     # scissors, so everything behind the pivot (where the blades cross) is already cut -- never out of sync
     f'<mask id="cutmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
     f'<rect width="{W}" height="{H}" fill="#fff"/><rect class="sc" x="{-W}" y="0" width="{W}" height="{H}" fill="#000"/></mask>'
     f'<line x1="40" y1="{H/2}" x2="{W-40}" y2="{H/2}" stroke="{NAVY}" stroke-width="3" stroke-dasharray="12 9" mask="url(#cutmask)"/>'
     f'<rect x="{W-330}" y="{H/2-14}" width="290" height="28" fill="{PAPER}"/>'
     f'<text x="{W-44}" y="{H/2+6}" text-anchor="end" fill="{PINK}" font-size="16">CUT HERE · KEEP THE INVITE</text>'
     f'{scissors}',
     css=f'.up{{transform-origin:0 0;animation:snip .45s ease-in-out infinite}}@keyframes snip{{0%,100%{{transform:rotate(-13deg)}}50%{{transform:rotate(-1deg)}}}}'
         f'.sc{{animation:sc 9s ease-in-out infinite}}@keyframes sc{{0%{{transform:translateX(70px)}}10%{{transform:translateX(70px)}}85%,100%{{transform:translateX({W-360}px)}}}}',
     fonts=('SM',))

# 2 ---- garland + label ----
def cat(x0, x1, y0, sag):
    return [(x, y0 + sag * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)) for x in range(x0, x1 + 1, 4)]
string = cat(30, W - 30, 20, 20)
flags = []
cols = [PINK, OR, NAVY, 'url(#hP)']
for i, x in enumerate(range(54, W - 40, 46)):
    if 520 < x < 760:
        continue
    y = 20 + 20 * (1 - ((x - W / 2) / ((W - 60) / 2)) ** 2)
    flags.append(f'<g class="fg" style="transform-origin:{x+11}px {y:.1f}px;animation-delay:-{(i*0.37)%3:.2f}s">'
                 f'<polygon points="{x},{y:.1f} {x+22},{y:.1f} {x+11},{y+26:.1f}" fill="{cols[i % 4]}" stroke="{NAVY}" stroke-width="2" stroke-linejoin="round"/></g>')
wrap('divider_garland.svg', 2,
     f'<polyline points="{" ".join(f"{x},{y:.1f}" for x, y in string)}" fill="none" stroke="{NAVY}" stroke-width="2"/>{"".join(flags)}'
     f'<rect x="{W/2-112}" y="20" width="224" height="44" fill="{PINK}" transform="rotate(-2 {W/2} 42)"/>'
     f'<text x="{W/2+3}" y="54" text-anchor="middle" font-family="AB" font-size="26" fill="{NAVY}" opacity=".35" transform="rotate(-2 {W/2} 42)">PARTY FAVORS</text>'
     f'<text x="{W/2}" y="51" text-anchor="middle" font-family="AB" font-size="26" fill="{PAPER}" transform="rotate(-2 {W/2} 42)">PARTY FAVORS</text>',
     css='.fg{animation:fg 3s ease-in-out infinite}@keyframes fg{0%,100%{transform:rotate(0)}50%{transform:rotate(7deg)}}text{font-family:AB,Impact,sans-serif}',
     fonts=('AB',))

# 3 ---- halftone wave + sparkles ----
wave = 'M30 42 ' + ' '.join(f'Q{x+20} {42 - 16 if (x // 40) % 2 == 0 else 42 + 16} {x+40} 42' for x in range(30, W - 40, 40))
def spark(x, y, r, c, d):
    return (f'<g class="sp" style="transform-origin:{x}px {y}px;animation-delay:-{d}s"><path d="M{x} {y-r} L{x+r*.25} {y-r*.25} L{x+r} {y} L{x+r*.25} {y+r*.25} L{x} {y+r} '
            f'L{x-r*.25} {y+r*.25} L{x-r} {y} L{x-r*.25} {y-r*.25}Z" fill="{c}"/></g>')
dots = ''.join(f'<circle cx="{x}" cy="{42 + (14 if (x // 40) % 2 else -14)}" r="3" fill="{OR}"/>' for x in range(50, W - 40, 40))
wrap('divider_wave.svg', 3,
     f'<path d="{wave}" fill="none" stroke="url(#hP)" stroke-width="12" stroke-linecap="round"/>'
     f'<path d="{wave}" fill="none" stroke="{NAVY}" stroke-width="2"/>{dots}'
     + spark(120, 22, 10, NAVY, 0) + spark(640, 66, 12, PINK, .7) + spark(1160, 24, 9, NAVY, 1.3) + spark(400, 68, 7, OR, .4) + spark(900, 18, 8, OR, 1),
     css='.sp{animation:sp 1.8s ease-in-out infinite}@keyframes sp{0%,100%{transform:scale(1)}50%{transform:scale(.45) rotate(45deg)}}')

# 4 ---- crumb trail ----
rnd = random.Random(9)
crumbs = []
for i, x in enumerate(range(50, W - 330, 26)):
    y = 42 + 12 * math.sin(i * .7) + rnd.uniform(-3, 3)
    c = [NAVY, OR, PINK][i % 3]
    r = rnd.uniform(2.5, 5)
    crumbs.append(f'<circle class="cr" cx="{x}" cy="{y:.1f}" r="{r:.1f}" fill="{c}" style="transform-origin:{x}px {y:.1f}px;animation-delay:{i*0.12:.2f}s"/>')
wrap('divider_crumbs.svg', 4,
     ''.join(crumbs) +
     f'<text x="{W-44}" y="{H/2+7}" text-anchor="end" fill="{NAVY}" font-size="19">follow the crumbs →</text>',
     css='.cr{animation:cr 5s ease-in-out infinite}@keyframes cr{0%,100%{transform:scale(1)}8%{transform:scale(1.7)}16%{transform:scale(1)}}',
     fonts=('SM',))
