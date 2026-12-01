"""Generate the profile SVGs in assets/, in the raz.engineer design system.

usage: python scripts/build.py

Writes a light and a dark version of the banner, stack, Iris, Lex and graph
images. Geist is embedded in each SVG, because GitHub shows them as images and
images cannot load web fonts.
"""
import base64, io, os, re, textwrap
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, '..', 'assets')
FONT = base64.b64encode(open(os.path.join(HERE, 'fonts', 'geist-latin-wght-normal.woff2'), 'rb').read()).decode()
DOT_X = 259.0  # centre of the wordmark's full stop, measured from Geist's "raz" at 124px
DOT_R = 16.7 * 0.82  # the full stop drawn a touch smaller than the site's, as the ink dot reads heavier here
# the front-sweep mark, kept exactly as drawn in scripts/front-sweep.svg
SWEEP = ''.join(re.findall(r'<path[^>]*/>', open(os.path.join(HERE, 'front-sweep.svg'), encoding='utf-8').read(), re.S))


def sweep(x, top, height, ink):
    """The mark at a given height, set beside the wordmark as on raz.engineer."""
    return (f'<g transform="translate({x:.1f} {top:.1f}) scale({height / 228:.4f}) translate(-14 -14)" '
            f'fill="{ink}" color="{ink}">{SWEEP}</g>\n')

THEMES = {
    'light': dict(bg='#f7f7f5', surface='#ffffff', ink='#22221f', ink2='#4a4a45', muted='#65655f',
                  line='#e6e6e2', soft='#efeeea', accent='#c2410c',
                  band=('#ffc35c', '#ff7a3d', '#ff4f81', '#9b6bff', '#ff9a4d'), dots='#22221f', dots_a=0.2,
                  levels=('#efeeea', '#ffd9a3', '#ffa94d', '#ff7a3d', '#ff4f81')),
    'dark': dict(bg='#171716', surface='#1d1d1b', ink='#ecece9', ink2='#bcbcb6', muted='#9b9b94',
                 line='#2f2f2c', soft='#262624', accent='#ff9d6e',
                 band=('#93491a', '#9a3a1e', '#8f2350', '#4d2f9e', '#7a3518'), dots='#fff6ec', dots_a=0.2,
                 levels=('#272725', '#5a2a14', '#93491a', '#ff7a3d', '#ff4f81')),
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

HEAD_X = 734  # the headline block's left edge, so its longest line ends at x 1136


def banner(t):
    w, h = 1200, 420
    mark_h = 1.4 * 124
    shift = mark_h * 216 / 228 + 0.18 * 124  # the mark's width plus a 0.18em gap
    a, b, c, d, base = t['band']
    band_pts = f'0,0 1200,0 1200,{h - 168.6} 0,{h}'  # bottom edge at the site's 8 degree slant
    css = ('.shine{animation:shine 7s cubic-bezier(.45,0,.2,1) infinite}'
           '@keyframes shine{from{transform:translateX(-700px)}to{transform:translateX(1500px)}}\n')
    s = head(w, h, "raz. Razvan Mocanu, principal engineer in London, 20+ years on the web. Agentic engineering, from the first sketch right into production.", t, css)
    blobs = [(0.14, 0.42, 0.57, 0.82, a), (0.42, 0.28, 0.63, 0.9, b), (0.70, 0.46, 0.6, 0.82, c), (0.92, 0.22, 0.51, 0.75, d)]
    for i, (cx, cy, rx, ry, col) in enumerate(blobs):
        s += (f'<radialGradient id="b{i}" gradientUnits="userSpaceOnUse" cx="{cx * w}" cy="{cy * h}" r="{rx * w}" '
              f'gradientTransform="translate({cx * w} {cy * h}) scale(1 {ry * h / (rx * w):.3f}) translate({-cx * w} {-cy * h})">'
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
          + sweep(62, 150 - 0.27 * 124 - mark_h / 2, mark_h, t["ink"]) +
          f'<text id="raz" x="{62 + shift:.1f}" y="150" font-size="124" font-weight="700" letter-spacing="-6.8" fill="{t["ink"]}">raz</text>\n'
          f'<circle cx="{DOT_X + shift - 16.7 + DOT_R:.1f}" cy="{150 - DOT_R:.1f}" r="{DOT_R:.1f}" fill="{t["ink"]}"/>\n'  # the gradient dot would vanish into the band
          # the name under the mark; the headline as a three-line block on the right, its last
          # row on the name's baseline and clear of the band's rising edge
          f'<text x="66" y="236" font-size="30" font-weight="600" letter-spacing="-.6" fill="{t["ink"]}">Razvan Mocanu</text>\n'
          f'<text x="66" y="272" font-size="24" font-weight="400" fill="{t["ink"]}">Principal engineer, London</text>\n'
          + ''.join(f'<text x="{HEAD_X}" y="{y}" font-size="44" font-weight="650" letter-spacing="-1.98" fill="{t["ink"]}">{line}</text>\n'
                    for y, line in ((142, 'Agentic engineering,'), (189, 'from the first sketch'), (236, 'right into production.'))) +
          f'<text x="1136" y="{h - 36}" text-anchor="end" font-size="24" font-weight="600" fill="{t["accent"]}">https://raz.engineer</text>\n'
          '</g>\n'
          f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="none" stroke="{t["line"]}"/>\n</svg>\n')
    return s


# ----------------------------------------------------------------- stack

STACK = [
    ('Agentic engineering', 'Claude Code, Codex, Copilot and Cursor harnesses and hooks, MCP, classifiers and routing, agentic RAG, evals, sandboxed execution'),
    ('Full-stack', 'TypeScript, React, Next.js, Node.js, React Native, GraphQL, tRPC, PostgreSQL, distributed databases, data warehouses'),
    ('Platform', 'Google Cloud, AWS, Azure, Vercel, Kubernetes, serverless containers, Terraform, GitHub Actions, Turborepo, CDNs and edge caching'),
    ('Quality and observability', 'Playwright, Cypress, Jest, security scanning, static analysis, SBOM and provenance, OpenTelemetry, tracing and alerting'),
]


# GitHub shows a full-width image at about 70% of its 1200 units, so text is drawn at about
# 1.4 times the size it should read at: body 21 reads near 15px, labels 19 near 13px.

def stack(t):
    w = 1200
    label = 'Stack. ' + ' '.join(f'{a}: {b}.' for a, b in STACK)
    col, gap, x0, lh = 540, 40, 40, 31
    wrap = [textwrap.wrap(body, 48, break_on_hyphens=False) for _, body in STACK]
    n = [max(len(wrap[i]), len(wrap[i + 1])) for i in (0, 2)]
    # Spacing comes from where the text is drawn. y is a row's title baseline: the title's box
    # starts 24 above it, and the last body line ends 46 + (lines - 1) * lh below it. The rules
    # between the rows sit with the same gap above and below, and the card has the same padding
    # top and bottom.
    pad, rule_gap = 34, 36
    y1 = pad + 24
    rule = y1 + 46 + (n[0] - 1) * lh + rule_gap
    y2 = rule + rule_gap + 24
    h = y2 + 46 + (n[1] - 1) * lh + pad
    s = head(w, h, label, t) + '</defs>\n' + card(w, h, t)
    for i, (title, body) in enumerate(STACK):
        x = x0 + (i % 2) * (col + gap)
        y = y1 if i < 2 else y2
        if i >= 2:
            s += f'<rect x="{x}" y="{rule}" width="{col}" height="1" fill="{t["line"]}"/>\n'
        s += f'<text x="{x}" y="{y}" font-size="24" font-weight="600" letter-spacing="-.3" fill="{t["ink"]}">{escape(title)}</text>\n'
        s += lines(x, y + 40, body, 48, 21, lh, t['ink2'])[0]
    return s + '</svg>\n'


# ----------------------------------------------------------- project cards

BODY_WRAP, BODY_LH = 48, 32


def project(t, title, meta, body, aside, n_lines):
    # both cards sit side by side, so they share the height of the one with more lines
    w = 590
    rule2 = 154 + (n_lines - 1) * BODY_LH + 32
    h = rule2 + 70
    s = head(w, h, f'{title}. {meta}. {body} {aside}', t) + '</defs>\n' + card(w, h, t)
    s += f'<text x="28" y="54" font-size="28" font-weight="600" letter-spacing="-.4" fill="{t["ink"]}">{escape(title)}</text>\n'
    s += f'<text x="28" y="83" font-size="19" fill="{t["muted"]}">{escape(meta)}</text>\n'
    s += f'<rect x="28" y="114" width="{w - 56}" height="1" fill="{t["soft"]}"/>\n'
    s += lines(28, 154, body, BODY_WRAP, 21, BODY_LH, t['ink2'])[0]
    s += f'<rect x="28" y="{rule2}" width="{w - 56}" height="1" fill="{t["soft"]}"/>\n'
    s += f'<text x="28" y="{rule2 + 42}" font-size="20" font-weight="500" fill="{t["ink"]}">{escape(aside)}</text>\n'
    return s + '</svg>\n'


# ----------------------------------------------------------------- graph

def graph(t, cells):
    w, h = 1200, 120
    css = '.c{animation:tw 3.2s ease-in-out infinite}@keyframes tw{0%,100%{opacity:1}50%{opacity:.6}}\n'
    s = head(w, h, 'A contribution graph. The squares are public. The work behind them stays private.', t, css) + '</defs>\n' + card(w, h, t)
    for i, level in enumerate(cells):
        col, row = divmod(i, 5)
        x, y = 40 + col * 16, 22 + row * 16
        anim = f' class="c" style="animation-delay:-{(i * 0.07) % 3.2:.2f}s"' if level else ''
        s += f'<rect x="{x}" y="{y}" width="12" height="12" rx="2.5" fill="{t["levels"][level]}"{anim}/>'
    tx = 40 + (len(cells) // 5) * 16 + 40  # the text starts one gap after the last column
    s += (f'\n<text x="{tx}" y="54" font-size="29" font-weight="600" letter-spacing="-.5" fill="{t["ink"]}">The squares are public.</text>\n'
          f'<text x="{tx}" y="90" font-size="22" fill="{t["ink2"]}">The work behind them stays private.</text>\n</svg>\n')
    return s


# the graph strip: weeks of 5 days, column by column, each a level from 0 (empty) to 4.
# The first 40 weeks are drawn, which leaves room for the line beside them.
GRAPH = ('0332434240343444232244032402412232344333224021022344430102322401422431'
         '1430024044333243332442234114332302002024031442440234124400422443444330'
         '4423033224130243043322130403322224333310440344012303424242223403432242'
         '42333343433042203234444204434324023')
cells = [int(level) for level in GRAPH[:40 * 5]]

PROJECTS = {
    'iris': ('Iris', 'Creator and lead, The Telegraph',
             "The Telegraph's AI teammate: governed, provider-neutral, and at home in desktop, Slack, GitHub, the web and coding tools.",
             "It now has opinions. Some of them aren't mine."),
    'lex': ('Lex', 'Founding engineer',
            'Routes work to specialist AI agents through structured workflows, with a policy engine, cost tracking and full observability.',
            'Every agent has a job. Every token has a receipt.'),
}
n_lines = max(len(textwrap.wrap(body, BODY_WRAP, break_on_hyphens=False)) for _, _, body, _ in PROJECTS.values())

for name, t in THEMES.items():
    suffix = '' if name == 'dark' else '-light'
    files = {f'banner{suffix}.svg': banner(t), f'stack{suffix}.svg': stack(t), f'graph{suffix}.svg': graph(t, cells)}
    for key, args in PROJECTS.items():
        files[f'{key}{suffix}.svg'] = project(t, *args, n_lines=n_lines)
    for fname, content in files.items():
        io.open(os.path.join(OUT_DIR, fname), 'w', encoding='utf-8', newline='\n').write(content)
print('written', sorted(os.listdir(OUT_DIR)))
