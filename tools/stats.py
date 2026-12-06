"""Risograph 'THE SCOREBOARD' card with real GitHub stats.

Runs inside GitHub Actions (see .github/workflows/snake.yml):
    GITHUB_TOKEN=... STATS_USER=Jenakonda python tools/stats.py --out dist/stats.svg
Local test without network:
    python tools/stats.py --demo --out assets/stats_demo.svg
"""
import argparse, base64, datetime, html, json, os, urllib.request
from riso import INKS, PAPER, FONTS, BUILD, paper_grain

PINK, OR, NAVY = INKS['pink'], INKS['orange'], INKS['navy']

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
            ('STARS EARNED', s['stars'], PINK), ('PUBLIC REPOS', s['repos'], NAVY), ('GUESTS AT THE PARTY', 0, PINK)]
    left = []
    for i, (k, v, c) in enumerate(rows):
        y = 168 + i * 42
        left.append(f'<text x="64" y="{y}" fill="{NAVY}" opacity=".6">{k} {"." * (26 - len(k))}</text>'
                    f'<text x="560" y="{y+4}" text-anchor="end" class="n" fill="{c}">{v:,}</text>'.replace(',', ' '))

    # ---- right: languages as cake layers ----
    langs = sorted(s['langs'].items(), key=lambda kv: -kv[1])[:6]
    total = sum(v for _, v in langs) or 1
    fills = [PINK, 'url(#hO)', NAVY, OR, 'url(#hP)', 'url(#hN)']
    CX0, CX1, CTOP, CH = 700, 930, 214, 202
    cake, legend = [], []
    y = CTOP   # layers fill the cake from the very top; the frosting drips are drawn over them
    MIN_H = 10
    spare = CH - MIN_H * len(langs)
    for i, (name, v) in enumerate(langs):
        h = MIN_H + round(spare * v / total)
        cake.append(f'<rect x="{CX0}" y="{y}" width="{CX1-CX0}" height="{h}" fill="{fills[i]}"/>'
                    f'<polygon points="{CX1},{y} {CX1+46},{y-28} {CX1+46},{y-28+h} {CX1},{y+h}" fill="{fills[i]}"/>')
        ly = 196 + i * 40
        pct = round(100 * v / total)
        legend.append(f'<rect x="1010" y="{ly-16}" width="20" height="20" fill="{fills[i]}" stroke="{NAVY}" stroke-width="2"/>'
                      f'<text x="1042" y="{ly}" fill="{NAVY}" font-weight="700">{html.escape(name)}</text>'
                      f'<text x="1226" y="{ly}" text-anchor="end" fill="{NAVY}" opacity=".7">{pct}%</text>')
        y += h
    bottom = y
    cake.append(f'<polygon points="{CX0},{CTOP} {CX1},{CTOP} {CX1+46},{CTOP-28} {CX0+46},{CTOP-28}" fill="{PINK}"/>')
    cake.append(f'<polygon points="{CX1},{CTOP} {CX1+46},{CTOP-28} {CX1+46},{CTOP-10} {CX1},{CTOP+18}" fill="{PINK}"/>')
    for k, dx in enumerate(range(CX0 + 14, CX1, 34)):
        cake.append(f'<path d="M{dx-11} {CTOP} q0 {16 + (k % 3) * 7} 11 {16 + (k % 3) * 7} q11 0 11 -{16 + (k % 3) * 7}Z" fill="{PINK}" stroke="{NAVY}" stroke-width="2"/>')
    outline = (f'<g fill="none" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round">'
               f'<rect x="{CX0}" y="{CTOP}" width="{CX1-CX0}" height="{bottom-CTOP}"/>'
               f'<polygon points="{CX1},{CTOP} {CX1+46},{CTOP-28} {CX1+46},{bottom-28} {CX1},{bottom}"/>'
               f'<polygon points="{CX0},{CTOP} {CX1},{CTOP} {CX1+46},{CTOP-28} {CX0+46},{CTOP-28}"/></g>'
               f'<ellipse cx="{(CX0+CX1)//2+20}" cy="{bottom+14}" rx="170" ry="18" fill="none" stroke="{NAVY}" stroke-width="3"/>')
    cx = (CX0 + CX1) // 2 + 20
    ct = CTOP - 14  # candle stands on the top face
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
.fl{{transform-origin:{cx}px {CTOP-68}px;animation:fl .2s steps(1) infinite alternate}}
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
{''.join(cake)}{outline}{candle}
{''.join(legend)}
<text x="64" y="{H-14}" fill="{NAVY}" opacity=".55" font-size="13">REPRINTED NIGHTLY · LAST PRINT {today}</text>
</g>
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
