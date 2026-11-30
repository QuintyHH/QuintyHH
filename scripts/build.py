"""Generate the profile SVGs in assets/, in the razvan-mocanu-site design system.

usage: python scripts/build.py

Writes a light and a dark version of the banner, stack, Iris, Lex and graph
images. Geist is embedded in each SVG, because GitHub shows them as images and
images cannot load web fonts.
"""
import base64, io, os, textwrap
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, '..', 'assets')
FONT = base64.b64encode(open(os.path.join(HERE, 'fonts', 'geist-latin-wght-normal.woff2'), 'rb').read()).decode()
DOT_X = 259.0  # centre of the wordmark's full stop, measured from Geist's "raz" at 124px

THEMES = {
    'light': dict(bg='#f6f9fc', surface='#ffffff', ink='#0a2540', ink2='#425466', muted='#5e6e85',
                  line='#e3e8ee', soft='#edf1f6', tile='#eef2f6', accent='#c2410c',
                  band=('#ffc35c', '#ff7a3d', '#ff4f81', '#9b6bff', '#ff9a4d'), dots='#0a2540', dots_a=0.2,
                  levels=('#eef2f6', '#ffd9a3', '#ffa94d', '#ff7a3d', '#ff4f81')),
    'dark': dict(bg='#070e1b', surface='#0e182b', ink='#e8eef7', ink2='#aab7c9', muted='#8b9bb1',
                 line='#1f2a3c', soft='#182336', tile='#16223a', accent='#ff9d6e',
                 band=('#93491a', '#9a3a1e', '#8f2350', '#4d2f9e', '#7a3518'), dots='#fff6ec', dots_a=0.2,
                 levels=('#16223a', '#5a2a14', '#93491a', '#ff7a3d', '#ff4f81')),
}
SANS = "Geist, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def head(w, h, label, t, extra_css=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}">\n<defs>\n<style>\n'
            f"@font-face{{font-family:Geist;font-weight:100 900;src:url(data:font/woff2;base64,{FONT}) format('woff2')}}\n"
            f'text{{font-family:{SANS};font-feature-settings:"tnum" 0}}\n{extra_css}</style>\n'
            '<linearGradient id="dot" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#ffc35c"/><stop offset=".45" stop-color="#ff7a3d"/>'
            '<stop offset="1" stop-color="#ff4f81"/></linearGradient>\n')


def card(w, h, t):
    return f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["surface"]}" stroke="{t["line"]}"/>\n'


def lines(x, y, text, width, size, lh, fill, weight=400):
    out = []
    for i, line in enumerate(textwrap.wrap(text, width, break_on_hyphens=False)):
        out.append(f'<text x="{x}" y="{y + i * lh}" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(line)}</text>')
    return '\n'.join(out) + '\n', len(out)


# ---------------------------------------------------------------- banner

def banner(t):
    w, h = 1200, 340
    a, b, c, d, base = t['band']
    band_pts = '0,0 1200,0 1200,171.4 0,340'  # bottom edge at the site's 8 degree slant
    css = ('.shine{animation:shine 7s cubic-bezier(.45,0,.2,1) infinite}'
           '@keyframes shine{from{transform:translateX(-700px)}to{transform:translateX(1500px)}}\n')
    s = head(w, h, "raz. Razvan Mocanu, principal engineer in London, 20+ years on the web. Agentic engineering, with the guardrails built in.", t, css)
    blobs = [(0.14, 0.42, 0.57, 0.82, a), (0.42, 0.28, 0.63, 0.9, b), (0.70, 0.46, 0.6, 0.82, c), (0.92, 0.22, 0.51, 0.75, d)]
    for i, (cx, cy, rx, ry, col) in enumerate(blobs):
        s += (f'<radialGradient id="b{i}" gradientUnits="userSpaceOnUse" cx="{cx * w}" cy="{cy * 340}" r="{rx * w}" '
              f'gradientTransform="translate({cx * w} {cy * 340}) scale(1 {ry * 340 / (rx * w):.3f}) translate({-cx * w} {-cy * 340})">'
              f'<stop offset="0" stop-color="{col}"/><stop offset=".7" stop-color="{col}" stop-opacity="0"/></radialGradient>\n')
    s += (f'<pattern id="lat" width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(-8)">'
          f'<circle cx="12" cy="12" r="1.25" fill="{t["dots"]}"/></pattern>\n'
          '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
          '<stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>\n'
          '<mask id="sweep"><rect class="shine" x="0" y="-100" width="420" height="560" fill="url(#beam)" transform="rotate(12)"/></mask>\n'
          f'<clipPath id="round"><rect width="{w}" height="{h}" rx="12"/></clipPath>\n'
          f'<clipPath id="bandclip"><polygon points="{band_pts}"/></clipPath>\n</defs>\n'
          f'<g clip-path="url(#round)">\n<rect width="{w}" height="{h}" fill="{t["bg"]}"/>\n'
          f'<g clip-path="url(#bandclip)">\n<rect width="{w}" height="{h}" fill="{base}"/>\n')
    for i in range(4):
        s += f'<rect width="{w}" height="{h}" fill="url(#b{i})"/>\n'
    s += (f'<rect width="{w}" height="{h}" fill="url(#lat)" opacity="{t["dots_a"]}"/>\n'
          f'<g mask="url(#sweep)"><rect width="{w}" height="{h}" fill="url(#lat)" opacity=".75"/></g>\n</g>\n'
          f'<text id="raz" x="62" y="150" font-size="124" font-weight="700" letter-spacing="-6.8" fill="{t["ink"]}">raz</text>\n'
          f'<circle cx="{DOT_X}" cy="{150 - 16.7}" r="16.7" fill="url(#dot)"/>\n'
          f'<text x="66" y="206" font-size="27" font-weight="600" letter-spacing="-.4" fill="{t["ink"]}">Agentic engineering, with the guardrails built in.</text>\n'
          f'<text x="66" y="242" font-size="20" font-weight="400" fill="{t["ink"]}">Razvan Mocanu · Principal engineer, London</text>\n'
          f'<text x="1136" y="284" text-anchor="end" font-size="16" fill="{t["ink2"]}">The Telegraph · Formula 1 · Shell · Pearson · Atos · Ladbrokes Coral</text>\n'
          f'<text x="1136" y="312" text-anchor="end" font-size="16" font-weight="600" fill="{t["accent"]}">raz.engineer</text>\n'
          '</g>\n'
          f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="none" stroke="{t["line"]}"/>\n</svg>\n')
    return s


# ----------------------------------------------------------------- stack

STACK = [
    ('Agentic engineering', 'Claude Code, Codex, Copilot and Cursor harnesses and hooks, MCP, classifiers and routing, agentic RAG, evals, sandboxed execution'),
    ('Full-stack', 'TypeScript, React, Next.js, Node.js, React Native, GraphQL, tRPC, PostgreSQL, Spanner, BigQuery'),
    ('Platform', 'GCP Cloud Run, AWS, Azure, Vercel, Terraform, Kubernetes, GitHub Actions, Turborepo, Akamai'),
    ('Quality and observability', 'Playwright, Cypress, Jest, Snyk, SonarQube, SBOM and provenance, OpenTelemetry, Dash0, Datadog'),
]


def stack(t):
    w, h = 1200, 236
    label = 'Stack. ' + ' '.join(f'{a}: {b}.' for a, b in STACK)
    s = head(w, h, label, t) + '</defs>\n' + card(w, h, t)
    col, gap, x0 = 254, 34, 40
    for i, (title, body) in enumerate(STACK):
        x = x0 + i * (col + gap)
        s += f'<rect x="{x}" y="40" width="{col}" height="1" fill="{t["line"]}"/>\n'
        s += f'<text x="{x}" y="76" font-size="18" font-weight="600" letter-spacing="-.2" fill="{t["ink"]}">{escape(title)}</text>\n'
        s += lines(x, 106, body, 30, 15.5, 24, t['ink2'])[0]
    return s + '</svg>\n'


# ----------------------------------------------------------- project cards

ICONS = {
    'iris': lambda t: (f'<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z" fill="none" stroke="{t["ink"]}" stroke-width="1.6" stroke-linejoin="round"/>'
                       '<circle cx="12" cy="12" r="3.4" fill="url(#dot)"/>'),
    'lex': lambda t: (f'<g fill="none" stroke="{t["ink"]}" stroke-width="1.6" stroke-linecap="round">'
                      '<path d="M7 12h10"/><path d="M7 11c4 0 5-6 10-6"/><path d="M7 13c4 0 5 6 10 6"/></g>'
                      f'<circle cx="5" cy="12" r="2.6" fill="url(#dot)"/>'
                      f'<circle cx="19" cy="5" r="2" fill="{t["ink"]}"/><circle cx="19" cy="12" r="2" fill="{t["ink"]}"/><circle cx="19" cy="19" r="2" fill="{t["ink"]}"/>'),
}


def project(t, key, title, meta, body, aside):
    w, h = 590, 286
    s = head(w, h, f'{title}. {meta}. {body} {aside}', t) + '</defs>\n' + card(w, h, t)
    s += f'<rect x="28" y="28" width="44" height="44" rx="8" fill="{t["tile"]}"/>\n'
    s += f'<g transform="translate(38 38)">{ICONS[key](t)}</g>\n'
    s += f'<text x="88" y="48" font-size="21" font-weight="600" letter-spacing="-.3" fill="{t["ink"]}">{escape(title)}</text>\n'
    s += f'<text x="88" y="69" font-size="14" fill="{t["muted"]}">{escape(meta)}</text>\n'
    s += f'<rect x="28" y="96" width="{w - 56}" height="1" fill="{t["soft"]}"/>\n'
    body_svg, n = lines(28, 132, body, 62, 16.5, 26, t['ink2'])
    s += body_svg
    s += f'<rect x="28" y="{h - 62}" width="{w - 56}" height="1" fill="{t["soft"]}"/>\n'
    s += f'<text x="28" y="{h - 28}" font-size="15" font-weight="500" fill="{t["ink"]}">{escape(aside)}</text>\n'
    return s + '</svg>\n'


# ----------------------------------------------------------------- graph

def graph(t, cells):
    w, h = 1200, 120
    css = '.c{animation:tw 3.2s ease-in-out infinite}@keyframes tw{0%,100%{opacity:1}50%{opacity:.6}}\n'
    s = head(w, h, 'A contribution graph. The squares are public. The work behind them is classified.', t, css) + '</defs>\n' + card(w, h, t)
    for i, level in enumerate(cells):
        col, row = divmod(i, 5)
        x, y = 40 + col * 16, 22 + row * 16
        anim = f' class="c" style="animation-delay:-{(i * 0.07) % 3.2:.2f}s"' if level else ''
        s += f'<rect x="{x}" y="{y}" width="12" height="12" rx="2.5" fill="{t["levels"][level]}"{anim}/>'
    tx = 40 + (len(cells) // 5) * 16 + 40  # the text starts one gap after the last column
    s += (f'\n<text x="{tx}" y="56" font-size="24" font-weight="600" letter-spacing="-.4" fill="{t["ink"]}">The squares are public.</text>\n'
          f'<text x="{tx}" y="86" font-size="18" fill="{t["ink2"]}">The work behind them is classified.</text>\n</svg>\n')
    return s


# the graph strip: 49 weeks of 5 days, column by column, each a level from 0 (empty) to 4
GRAPH = ('0332434240343444232244032402412232344333224021022344430102322401422431'
         '1430024044333243332442234114332302002024031442440234124400422443444330'
         '4423033224130243043322130403322224333310440344012303424242223403432242'
         '42333343433042203234444204434324023')
cells = [int(level) for level in GRAPH]

PROJECTS = {
    'iris': ('Iris', 'Creator and lead, The Telegraph',
             "The Telegraph's AI teammate: governed, provider-neutral, and at home in desktop, Slack, GitHub, the web and coding tools.",
             "It now has opinions. Some of them aren't mine."),
    'lex': ('Lex', 'Side project',
            'Routes work to specialist AI agents through structured workflows, with a policy engine, cost tracking and full observability.',
            'What a free weekend with no supervision gets you.'),
}

for name, t in THEMES.items():
    suffix = '' if name == 'dark' else '-light'
    files = {f'banner{suffix}.svg': banner(t), f'stack{suffix}.svg': stack(t), f'graph{suffix}.svg': graph(t, cells)}
    for key, args in PROJECTS.items():
        files[f'{key}{suffix}.svg'] = project(t, key, *args)
    for fname, content in files.items():
        io.open(os.path.join(OUT_DIR, fname), 'w', encoding='utf-8', newline='\n').write(content)
print('written', sorted(os.listdir(OUT_DIR)))
