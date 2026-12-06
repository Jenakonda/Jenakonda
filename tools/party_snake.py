"""'WHO ATE THE CAKE?' — a party-garland snake in a party hat eats your contribution grid (risograph style).

In GitHub Actions:   GITHUB_TOKEN=... STATS_USER=Jenakonda python tools/party_snake.py --out dist/party_snake.svg
Local demo:          python tools/party_snake.py --demo --out party_snake_demo.svg
"""
import argparse, base64, json, os, random, urllib.request
from riso import INKS, PAPER, FONTS, BUILD, paper_grain

PINK, OR, NAVY = INKS['pink'], INKS['orange'], INKS['navy']
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{contributionCount weekday date}}}}}}"""

def fetch(user, token):
    req = urllib.request.Request('https://api.github.com/graphql',
                                 data=json.dumps({'query': QUERY, 'variables': {'login': user}}).encode(),
                                 headers={'Authorization': f'bearer {token}', 'User-Agent': 'riso-snake'})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    if 'errors' in d:
        raise SystemExit(d['errors'])
    cal = d['data']['user']['contributionsCollection']['contributionCalendar']
    weeks = [[(day['weekday'], day['contributionCount'], day['date']) for day in w['contributionDays']] for w in cal['weeks']]
    return cal['totalContributions'], weeks

def demo():
    random.seed(3)
    weeks, total = [], 0
    for w in range(53):
        days = []
        for wd in range(7):
            c = 0 if random.random() < .45 else int(random.expovariate(.25)) + 1
            total += c
            days.append((wd, c, ''))
        weeks.append(days)
    return total, weeks

def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()

def render(total, weeks):
    W, H = 1280, 330
    CELL, GX, GY = 20, 74, 132
    counts = sorted(c for w in weeks for _, c, _ in w if c > 0)
    q = [counts[int(len(counts) * f)] if counts else 1 for f in (.25, .5, .75)]
    def level(c):
        if c == 0: return 0
        return 1 + sum(c > t for t in q)
    STYLE = {0: (1.8, NAVY, .22), 1: (3.2, NAVY, .9), 2: (4.4, OR, 1), 3: (5.6, OR, 1), 4: (7, PINK, 1)}

    # boustrophedon path through every week column (down, up, down, ...)
    pts, cells = [(GX - 60, GY + 10)], []
    for ci, w in enumerate(weeks):
        x = GX + ci * CELL + CELL / 2
        order = list(range(7)) if ci % 2 == 0 else list(range(6, -1, -1))
        for wd in order:
            pts.append((x, GY + wd * CELL + CELL / 2))
    end_x = GX + len(weeks) * CELL + 120
    pts.append((end_x, pts[-1][1]))
    path = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    # distance along the path for each cell
    import math
    dist, L = [0.0], 0.0
    for a, b in zip(pts, pts[1:]):
        L += math.dist(a, b); dist.append(L)
    SPEED = 300.0                      # px per second
    T_MOVE = L / SPEED
    T = T_MOVE + 3.5                   # full cycle
    lookup = {}
    k = 1
    for ci, w in enumerate(weeks):
        order = list(range(7)) if ci % 2 == 0 else list(range(6, -1, -1))
        for wd in order:
            lookup[(ci, wd)] = dist[k] / SPEED; k += 1

    dots = []
    for ci, w in enumerate(weeks):
        for wd, c, _ in w:
            lv = level(c)
            r, col, op = STYLE[lv]
            cx, cy = GX + ci * CELL + CELL / 2, GY + wd * CELL + CELL / 2
            t = lookup[(ci, wd)]
            dots.append(f'<circle class="d" cx="{cx}" cy="{cy}" r="{r}" fill="{col}" opacity="{op}" style="animation-delay:{t:.2f}s;transform-origin:{cx}px {cy}px"/>')

    # body: party pennants that follow the head along the path
    body = []
    N, GAP = 16, 0.05
    cols = [PINK, OR, NAVY]
    for i in range(N, 0, -1):
        s = 1 - i / (N * 2.2)
        c = cols[i % 3]
        body.append(f'<g class="seg" style="animation-delay:{i * GAP:.2f}s"><polygon points="{-6*s:.1f},{-7*s:.1f} {-6*s:.1f},{7*s:.1f} {9*s:.1f},0" fill="{c}" stroke="{NAVY}" stroke-width="1.5" stroke-linejoin="round"/></g>')
    head = (f'<g class="seg head"><circle r="10" fill="{PINK}" stroke="{NAVY}" stroke-width="2.5"/>'
            f'<circle cx="3" cy="-3" r="2.2" fill="{NAVY}"/><circle cx="-3" cy="-3" r="2.2" fill="{NAVY}"/>'
            f'<path d="M-3 3 q3 3 6 0" stroke="{NAVY}" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<polygon points="-7,-9 7,-9 1,-30" fill="{OR}" stroke="{NAVY}" stroke-width="2" stroke-linejoin="round"/>'
            f'<circle cx="1" cy="-31" r="3" fill="{PINK}" stroke="{NAVY}" stroke-width="1.5"/>'
            f'<circle cx="-1" cy="-16" r="1.6" fill="{PINK}"/><circle cx="3" cy="-21" r="1.4" fill="{NAVY}"/></g>')

    months = []
    last = None
    for ci, w in enumerate(weeks):
        d = w[0][2]
        if d:
            m = d[5:7]
            if m != last and w[0][0] <= 6:
                months.append((ci, ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'][int(m) - 1]))
            last = m
    if not months:  # demo
        months = [(i * 4.4, n) for i, n in enumerate(['DEC','JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV'])]
    mtxt = ''.join(f'<text x="{GX + ci * CELL:.0f}" y="{GY - 12}" fill="{NAVY}" opacity=".55" font-size="12">{n}</text>' for ci, n in months)

    legend_x = GX + len(weeks) * CELL - 190
    legend = (f'<text x="{legend_x}" y="{GY + 7*CELL + 34}" fill="{NAVY}" opacity=".6" font-size="13">crumbs</text>' +
              ''.join(f'<circle cx="{legend_x + 70 + i*22}" cy="{GY + 7*CELL + 30}" r="{STYLE[i][0]}" fill="{STYLE[i][1]}" opacity="{STYLE[i][2]}"/>' for i in range(5)) +
              f'<text x="{legend_x + 70 + 5*22}" y="{GY + 7*CELL + 34}" fill="{NAVY}" opacity=".6" font-size="13">frosting</text>')

    mono = b64(os.path.join(FONTS, 'space-mono-latin-400-normal.woff2'))
    monob = b64(os.path.join(FONTS, 'space-mono-latin-700-normal.woff2'))
    black = b64(os.path.join(FONTS, 'archivo-black-latin-400-normal.woff2'))
    gp = os.path.join(BUILD, 'grain.png')
    if not os.path.exists(gp):
        paper_grain(640, 165, gp)
    grain = b64(gp)

    p_move = T_MOVE / T * 100
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>Who ate the cake? A party snake in a party hat eats {total} contributions from the last year.</title>
<style>
@font-face{{font-family:SM;src:url(data:font/woff2;base64,{mono}) format("woff2")}}
@font-face{{font-family:SM;font-weight:700;src:url(data:font/woff2;base64,{monob}) format("woff2")}}
@font-face{{font-family:AB;src:url(data:font/woff2;base64,{black}) format("woff2")}}
text{{font-family:SM,ui-monospace,monospace;font-size:17px}}
.t{{font-family:AB,Impact,sans-serif;font-size:42px}}
.ink{{mix-blend-mode:multiply}}
.d{{animation:eat {T:.2f}s linear infinite}}
@keyframes eat{{0%{{transform:scale(1.6)}}1.5%{{transform:scale(0)}}62%{{transform:scale(0)}}66%{{transform:scale(1.35)}}70%,100%{{transform:scale(1)}}}}
.seg{{offset-path:path("{path}");offset-rotate:auto;animation:go {T:.2f}s linear infinite}}
.head{{offset-rotate:0deg}}
@keyframes go{{0%{{offset-distance:0%}}{p_move:.2f}%,100%{{offset-distance:100%}}}}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<g class="ink">
<text class="t" x="{GX+4}" y="68" fill="{PINK}" opacity=".7">WHO ATE THE CAKE?</text>
<text class="t" x="{GX}" y="64" fill="{NAVY}">WHO ATE THE CAKE?</text>
<text x="{GX + 520}" y="62" fill="{NAVY}" opacity=".7">{total} contributions this year. every crumb eaten.</text>
{mtxt}
{''.join(dots)}
{legend}
</g>
<g class="ink">{''.join(body)}{head}</g>
<image class="ink" width="{W}" height="{H}" href="data:image/png;base64,{grain}" preserveAspectRatio="none"/>
</svg>'''

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='dist/party_snake.svg')
    ap.add_argument('--demo', action='store_true')
    a = ap.parse_args()
    total, weeks = demo() if a.demo else fetch(os.environ.get('STATS_USER', 'Jenakonda'), os.environ['GITHUB_TOKEN'])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, 'w').write(render(total, weeks))
    print('party snake ->', a.out, total, 'contributions')
