"""Risograph 'THE SCOREBOARD' card with real GitHub stats.

Runs inside GitHub Actions (see .github/workflows/snake.yml):
    GITHUB_TOKEN=... STATS_USER=Jenakonda python tools/stats.py --out dist/stats.svg
Local test without network:
    python tools/stats.py --demo --out assets/stats_demo.svg
"""
import argparse, base64, datetime, html, json, math, os, random, urllib.request
from riso import INKS, PAPER, FONTS, BUILD, paper_grain

PINK, OR, NAVY = INKS['pink'], INKS['orange'], INKS['navy']
GLAZE = '#fffaf3'   # white icing on top, so the top never blends into a pink first layer

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions restrictedContributionsCount
      totalPullRequestContributions totalIssueContributions
      contributionCalendar { totalContributions }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
  }
}"""

def fetch(user, token):
    req = urllib.request.Request('https://api.github.com/graphql',
                                 data=json.dumps({'query': QUERY, 'variables': {'login': user}}).encode(),
                                 headers={'Authorization': f'bearer {token}', 'User-Agent': 'riso-stats'})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if 'errors' in data:
        raise SystemExit(data['errors'])
    u = data['data']['user']
    cc = u['contributionsCollection']
    langs = {}
    for r in u['repositories']['nodes']:
        for e in r['languages']['edges']:
            langs[e['node']['name']] = langs.get(e['node']['name'], 0) + e['size']
    return {
        'commits': cc['totalCommitContributions'] + cc['restrictedContributionsCount'],
        'contribs': cc['contributionCalendar']['totalContributions'],
        'prs': cc['totalPullRequestContributions'],
        'issues': cc['totalIssueContributions'],
        'stars': sum(r['stargazerCount'] for r in u['repositories']['nodes']),
        'repos': u['repositories']['totalCount'],
        'followers': u['followers']['totalCount'],
        'langs': langs,
    }

DEMO = {'commits': 214, 'contribs': 387, 'prs': 12, 'issues': 5, 'stars': 9, 'repos': 14, 'followers': 3,
        'langs': {'Python': 52000, 'C#': 31000, 'JavaScript': 22000, 'C++': 12000, 'TypeScript': 8000, 'HTML': 5000, 'Rust': 2000}}

def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()

def render(s):
    W, H = 1280, 480
    mono = b64(os.path.join(FONTS, 'space-mono-latin-400-normal.woff2'))
    monob = b64(os.path.join(FONTS, 'space-mono-latin-700-normal.woff2'))
    black = b64(os.path.join(FONTS, 'archivo-black-latin-400-normal.woff2'))
    gp = os.path.join(BUILD, 'grain.png')
    if not os.path.exists(gp):
        paper_grain(640, 235, gp)
    grain = b64(gp)
    today = datetime.date.today().strftime('%d.%m.%Y')

    # ---- left: stats rows ----
    rows = [('COMMITS THIS YEAR', s['commits'], OR), ('CONTRIBUTIONS', s['contribs'], OR),
            ('PULL REQUESTS', s['prs'], NAVY), ('ISSUES OPENED', s['issues'], NAVY),
            ('STARS EARNED', s['stars'], PINK), ('PUBLIC REPOS', s['repos'], NAVY), ('GUESTS AT THE PARTY', s['followers'], PINK)]
    left = []
    for i, (k, v, c) in enumerate(rows):
        y = 168 + i * 42
        left.append(f'<text x="64" y="{y}" fill="{NAVY}" opacity=".6">{k} {"." * (26 - len(k))}</text>'
                    f'<text x="560" y="{y+4}" text-anchor="end" class="n" fill="{c}">{v:,}</text>'.replace(',', ' '))

    # ---- right: languages as cake layers ----
    langs = sorted(s['langs'].items(), key=lambda kv: -kv[1])[:6]
    total = sum(v for _, v in langs) or 1
    fills = [PINK, 'url(#hO)', NAVY, OR, 'url(#hP)', 'url(#hN)']
    ccx, crx, cry, CTOP, CH = 835, 105, 28, 214, 202   # round cake: centre x, radii, y of the top rim, body height
    cake, legend = [], []
    y = CTOP   # layers fill the cake from the very top; the frosting drips are drawn over them
    MIN_H = 10
    spare = CH - MIN_H * len(langs)
    def band(y0, y1, f):
        d = f'M{ccx-crx} {y0} A{crx} {cry} 0 0 0 {ccx+crx} {y0} L{ccx+crx} {y1} A{crx} {cry} 0 0 1 {ccx-crx} {y1}Z'
        return (f'<path d="{d}" fill="{PAPER}"/>'
                f'<path d="{d}" fill="{f}" stroke="{NAVY}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, (name, v) in enumerate(langs):
        h = MIN_H + round(spare * v / total)
        cake.append(band(y, y + h, fills[i]))
        ly = 196 + i * 40
        pct = round(100 * v / total)
        legend.append(f'<rect x="1010" y="{ly-16}" width="20" height="20" fill="{fills[i]}" stroke="{NAVY}" stroke-width="2"/>'
                      f'<text x="1042" y="{ly}" fill="{NAVY}" font-weight="700">{html.escape(name)}</text>'
                      f'<text x="1226" y="{ly}" text-anchor="end" fill="{NAVY}" opacity=".7">{pct}%</text>')
        y += h
    bottom = y

    # plate: thick rim, tinted well, contact shadow under the cake -- the cake stands IN it, not above it
    pcy, prx, pry = bottom + 3, crx + 58, cry + 14
    plate = (f'<ellipse cx="{ccx}" cy="{pcy+9}" rx="{prx}" ry="{pry}" fill="{PAPER}" stroke="{NAVY}" stroke-width="3"/>'
             f'<ellipse cx="{ccx}" cy="{pcy+9}" rx="{prx}" ry="{pry}" fill="url(#hO)" opacity=".55"/>'
             f'<ellipse cx="{ccx}" cy="{pcy}" rx="{prx}" ry="{pry}" fill="{PAPER}" stroke="{NAVY}" stroke-width="3"/>'
             f'<ellipse cx="{ccx}" cy="{pcy}" rx="{prx}" ry="{pry}" fill="url(#hO)" opacity=".28"/>'
             f'<ellipse cx="{ccx}" cy="{pcy}" rx="{prx-30}" ry="{pry-12}" fill="none" stroke="{NAVY}" stroke-width="1.5" opacity=".6"/>'
             f'<ellipse cx="{ccx}" cy="{bottom+2}" rx="{crx+14}" ry="{cry+7}" fill="{NAVY}" opacity=".2"/>')
    # frosting drips hang over the front rim, then the pink top with sprinkles
    drips = ''
    for dx, L in [(-80, 12), (-52, 18), (-22, 10), (10, 16), (44, 9), (74, 14)]:
        yy = CTOP + cry * math.sqrt(1 - (dx / crx) ** 2)
        drips += (f'<path d="M{ccx+dx-7} {yy:.1f} v{L} a7 7 0 0 0 14 0 v-{L}Z" fill="{GLAZE}" '
                  f'stroke="{NAVY}" stroke-width="2.5" stroke-linejoin="round"/>')
    drips += f'<ellipse cx="{ccx}" cy="{CTOP}" rx="{crx}" ry="{cry}" fill="{GLAZE}" stroke="{NAVY}" stroke-width="3.5"/>'
    rnd, n = random.Random(5), 0
    while n < 16:
        sx, sy = rnd.uniform(ccx - crx, ccx + crx), rnd.uniform(CTOP - cry, CTOP + cry)
        if ((sx - ccx) / (crx - 14)) ** 2 + ((sy - CTOP) / (cry - 8)) ** 2 > 1:
            continue
        n += 1
        drips += (f'<line x1="{sx-4:.1f}" y1="{sy:.1f}" x2="{sx+4:.1f}" y2="{sy:.1f}" stroke="{(OR, NAVY, PINK)[n % 3]}" '
                  f'stroke-width="3" stroke-linecap="round" transform="rotate({rnd.randint(-70, 70)} {sx:.1f} {sy:.1f})"/>')
    cx = ccx
    ct = CTOP + 4  # candle stands on the top face
    candle = (f'<rect x="{cx-7}" y="{ct-46}" width="14" height="46" fill="{OR}" stroke="{NAVY}" stroke-width="3"/>'
              f'<line x1="{cx}" y1="{ct-46}" x2="{cx}" y2="{ct-56}" stroke="{NAVY}" stroke-width="3"/>'
              f'<g class="fl"><path d="M{cx} {ct-86} C{cx+14} {ct-68} {cx+12} {ct-54} {cx} {ct-54} C{cx-12} {ct-54} {cx-14} {ct-68} {cx} {ct-86}Z" fill="{OR}"/>'
              f'<path d="M{cx} {ct-72} C{cx+6} {ct-64} {cx+6} {ct-57} {cx} {ct-57} C{cx-6} {ct-57} {cx-6} {ct-64} {cx} {ct-72}Z" fill="{PINK}"/></g>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>The scoreboard: {s["commits"]} commits this year, {s["contribs"]} contributions, {s["stars"]} stars. Languages shown as cake layers.</title>
<style>
@font-face{{font-family:SM;src:url(data:font/woff2;base64,{mono}) format("woff2")}}
@font-face{{font-family:SM;font-weight:700;src:url(data:font/woff2;base64,{monob}) format("woff2")}}
@font-face{{font-family:AB;src:url(data:font/woff2;base64,{black}) format("woff2")}}
text{{font-family:SM,ui-monospace,monospace;font-size:19px}}
.t{{font-family:AB,Impact,sans-serif;font-size:50px}} .n{{font-family:AB,Impact,sans-serif;font-size:34px}}
.ink{{mix-blend-mode:multiply}}
.fl{{transform-origin:{cx}px {ct-54}px;animation:fl .2s steps(1) infinite alternate}}
@keyframes fl{{0%{{transform:scale(1,1) rotate(-3deg)}}50%{{transform:scale(.9,1.1) rotate(2deg)}}100%{{transform:scale(1.05,.95) rotate(4deg)}}}}
</style>
<defs>
<pattern id="dP" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="4" cy="4" r="2" fill="{PINK}"/></pattern>
<pattern id="hO" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(75)"><circle cx="4" cy="4" r="2.4" fill="{OR}"/></pattern>
<pattern id="hP" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="4" cy="4" r="2.4" fill="{PINK}"/></pattern>
<pattern id="hN" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="3.5" cy="3.5" r="1.7" fill="{NAVY}"/></pattern>
</defs>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<g class="ink">
<text class="t" x="68" y="92" fill="url(#dP)">THE SCOREBOARD</text>
<text class="t" x="64" y="88" fill="{NAVY}">THE SCOREBOARD</text>
<rect x="64" y="104" width="496" height="5" fill="{PINK}"/>
{''.join(left)}
<text x="700" y="64" fill="{NAVY}" font-weight="700">WHAT WAS ON THE MENU</text>
<text x="700" y="88" fill="{NAVY}" opacity=".6" font-size="15">languages, sliced by bytes of code</text>
{''.join(legend)}
<text x="64" y="{H-14}" fill="{NAVY}" opacity=".55" font-size="13">REPRINTED NIGHTLY · LAST PRINT {today}</text>
</g>
<g>{plate}{''.join(cake)}{drips}{candle}</g>
<image class="ink" width="{W}" height="{H}" href="data:image/png;base64,{grain}" preserveAspectRatio="none"/>
</svg>'''

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='dist/stats.svg')
    ap.add_argument('--demo', action='store_true')
    a = ap.parse_args()
    data = DEMO if a.demo else fetch(os.environ.get('STATS_USER', 'Jenakonda'), os.environ['GITHUB_TOKEN'])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, 'w', encoding='utf-8').write(render(data))
    print('stats card ->', a.out, {k: v for k, v in data.items() if k != 'langs'})
