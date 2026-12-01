"""Generate the profile SVGs in assets/, in the raz.engineer design system.

usage: python scripts/build.py

Writes a light and a dark version of the banner, stack, projects and graph
images, each at desktop width and as a one-column phone version that the README
picks with a <picture> source for screens up to 640px wide. Geist is embedded in
each SVG, because GitHub shows them as images and images cannot load web fonts.
The boxes have no fill, so GitHub's own background shows through them.
"""
import base64, io, os, re, textwrap
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, '..', 'assets')
FONT = base64.b64encode(open(os.path.join(HERE, 'fonts', 'geist-latin-wght-normal.woff2'), 'rb').read()).decode()
DOT_X = 259.0  # centre of the wordmark's full stop, measured from Geist's "raz" at 124px set at x 62
DOT_R = 16.7 * 0.82  # the full stop drawn a touch smaller than the site's, as the ink dot reads heavier here
# the front-sweep mark, kept exactly as drawn in scripts/front-sweep.svg
SWEEP = ''.join(re.findall(r'<path[^>]*/>', open(os.path.join(HERE, 'front-sweep.svg'), encoding='utf-8').read(), re.S))


def sweep(x, top, height, ink):
    """The mark at a given height, set beside the wordmark as on raz.engineer."""
    return (f'<g transform="translate({x:.1f} {top:.1f}) scale({height / 228:.4f}) translate(-14 -14)" '
            f'fill="{ink}" color="{ink}">{SWEEP}</g>\n')

# border and rule are tuned to GitHub's own light and dark page, which shows through the boxes
THEMES = {
    'light': dict(ink='#22221f', ink2='#4a4a45', muted='#65655f', border='#d1d9e0', rule='#e5e9ee', accent='#c2410c',
                  band=('#ffc35c', '#ff7a3d', '#ff4f81', '#9b6bff', '#ff9a4d'), dots='#22221f', dots_a=0.2,
                  levels=('#eff2f5', '#ffd9a3', '#ffa94d', '#ff7a3d', '#ff4f81')),
    'dark': dict(ink='#ecece9', ink2='#bcbcb6', muted='#9b9b94', border='#3d444d', rule='#262c34', accent='#ff9d6e',
                 band=('#93491a', '#9a3a1e', '#8f2350', '#4d2f9e', '#7a3518'), dots='#fff6ec', dots_a=0.2,
                 levels=('#1f242c', '#5a2a14', '#93491a', '#ff7a3d', '#ff4f81')),
}
SANS = "Geist, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def head(w, h, label, t, extra_css=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}">\n<defs>\n<style>\n'
            f"@font-face{{font-family:Geist;font-weight:100 900;src:url(data:font/woff2;base64,{FONT}) format('woff2')}}\n"
            f'text{{font-family:{SANS};font-feature-settings:"tnum" 0}}\n{extra_css}</style>\n')


# GitHub rounds its own boxes at 6px. A desktop image shows at about 847px of its 1200 units and a
# phone image at 308 to 400px of its 600, so these radii land near 6px on screen
RX_DESKTOP, RX_PHONE = 8.5, 11


def card(w, h, t, x=0, y=0, rx=RX_DESKTOP):
    return f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{t["border"]}"/>\n'


def rule(x, y, w, t):
    return f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{t["rule"]}"/>\n'


def lines(x, y, text, width, size, lh, fill, weight=400):
    out = []
    for i, line in enumerate(textwrap.wrap(text, width, break_on_hyphens=False)):
        out.append(f'<text x="{x}" y="{y + i * lh}" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(line)}</text>')
    return '\n'.join(out) + '\n', len(out)


def n_wrapped(text, width):
    return len(textwrap.wrap(text, width, break_on_hyphens=False))


# GitHub shows a full-width desktop image at about 70% of its 1200 units, so its text is drawn
# at about 1.4 times the size it should read at. A phone shows the 600-unit phone images at
# 330 to 400px, so their text is drawn near 1.75 times: body 25 reads near 14px.

# ---------------------------------------------------------------- banner

HEAD = ('Agentic engineering,', 'from the first sketch', 'right into production.')

# where each part sits: the wordmark's left edge, baseline and size; the name's left edge,
# baseline and size; the role's baseline and size; the headline's left edge, first baseline,
# size and line pitch; the band's bottom edge, at the site's 8 degree slant, given by its
# heights at the left and right; the web address's right edge, baseline and size
BANNERS = {
    # the headline as a block on the right, the top of its first row level with the top of
    # "raz" and its longest line ending at x 1136, clear of the band's rising edge
    'desktop': dict(w=1200, h=420, word=(62, 150, 124), name=(66, 236, 30), role=(272, 24),
                    headline=(734, 114, 44, 47), band=(420, 251.4), url=(1136, 384, 24), rx=RX_DESKTOP),
    # one column: the wordmark, the name, then the headline across the full width
    'phone': dict(w=600, h=640, word=(36, 150, 96), name=(38, 214, 32), role=(252, 26),
                  headline=(36, 340, 57, 61), band=(580, 495.7), url=(564, 606, 26), rx=RX_PHONE),
}


def banner(t, w, h, word, name, role, headline, band, url, rx):
    corner = rx  # the gradient loop below reuses the name rx
    wx, base, size = word
    k = size / 124
    mark_h = 1.4 * size
    shift = mark_h * 216 / 228 + 0.18 * size  # the mark's width plus a 0.18em gap
    a, b, c, d, fill = t['band']
    band_pts = f'0,0 {w},0 {w},{band[1]} 0,{band[0]}'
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
          f'<mask id="sweep"><rect class="shine" x="0" y="-100" width="420" height="{h + 140}" fill="url(#beam)" transform="rotate(12)"/></mask>\n'
          f'<clipPath id="round"><rect width="{w}" height="{h}" rx="{corner}"/></clipPath>\n'
          f'<clipPath id="bandclip"><polygon points="{band_pts}"/></clipPath>\n</defs>\n'
          # no page colour under the band: GitHub's own background shows in the corner
          f'<g clip-path="url(#round)">\n<g clip-path="url(#bandclip)">\n<rect width="{w}" height="{h}" fill="{fill}"/>\n')
    for i in range(4):
        s += f'<rect width="{w}" height="{h}" fill="url(#b{i})"/>\n'
    hx, hy, hs, hl = headline
    s += (f'<rect width="{w}" height="{h}" fill="url(#lat)" opacity="{t["dots_a"]}"/>\n'
          f'<g mask="url(#sweep)"><rect width="{w}" height="{h}" fill="url(#lat)" opacity=".75"/></g>\n</g>\n'
          + sweep(wx, base - 0.27 * size - mark_h / 2, mark_h, t["ink"]) +
          f'<text id="raz" x="{wx + shift:.1f}" y="{base}" font-size="{size}" font-weight="700" letter-spacing="{-6.8 * k:.2f}" fill="{t["ink"]}">raz</text>\n'
          # an ink dot: the site's gradient dot would vanish into the band
          f'<circle cx="{wx + shift + (DOT_X - 62 - 16.7 + DOT_R) * k:.1f}" cy="{base - DOT_R * k:.1f}" r="{DOT_R * k:.1f}" fill="{t["ink"]}"/>\n'
          f'<text x="{name[0]}" y="{name[1]}" font-size="{name[2]}" font-weight="600" letter-spacing="{-0.02 * name[2]:.2f}" fill="{t["ink"]}">Razvan Mocanu</text>\n'
          f'<text x="{name[0]}" y="{role[0]}" font-size="{role[1]}" font-weight="400" fill="{t["ink"]}">Principal engineer, London</text>\n'
          + ''.join(f'<text x="{hx}" y="{hy + i * hl}" font-size="{hs}" font-weight="650" letter-spacing="{-0.045 * hs:.2f}" fill="{t["ink"]}">{line}</text>\n'
                    for i, line in enumerate(HEAD)) +
          f'<text x="{url[0]}" y="{url[1]}" text-anchor="end" font-size="{url[2]}" font-weight="600" fill="{t["accent"]}">https://raz.engineer</text>\n'
          '</g>\n'
          f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{corner}" fill="none" stroke="{t["border"]}"/>\n</svg>\n')
    return s


# ----------------------------------------------------------------- stack

STACK = [
    ('Agentic engineering', 'Claude Code, Codex, Copilot and Cursor harnesses and hooks, MCP, classifiers and routing, agentic RAG, evals, sandboxed execution'),
    ('Full-stack', 'TypeScript, React, Next.js, Node.js, React Native, GraphQL, tRPC, PostgreSQL, distributed databases, data warehouses'),
    ('Platform', 'Google Cloud, AWS, Azure, Vercel, Kubernetes, serverless containers, Terraform, GitHub Actions, Turborepo, CDNs and edge caching'),
    ('Quality and observability', 'Playwright, Cypress, Jest, security scanning, static analysis, SBOM and provenance, OpenTelemetry, tracing and alerting'),
]
STACK_LABEL = 'Stack. ' + ' '.join(f'{a}: {b}.' for a, b in STACK)


def stack(t):
    w = 1200
    col, gap, x0, lh = 540, 40, 40, 31
    n = [max(n_wrapped(STACK[i][1], 48), n_wrapped(STACK[i + 1][1], 48)) for i in (0, 2)]
    # Spacing comes from where the text is drawn. y is a row's title baseline: the title's box
    # starts 24 above it, and the last body line ends 46 + (lines - 1) * lh below it. The rules
    # between the rows sit with the same gap above and below, and the card has the same padding
    # top and bottom.
    pad, rule_gap = 34, 36
    y1 = pad + 24
    rule_y = y1 + 46 + (n[0] - 1) * lh + rule_gap
    y2 = rule_y + rule_gap + 24
    h = y2 + 46 + (n[1] - 1) * lh + pad
    s = head(w, h, STACK_LABEL, t) + '</defs>\n' + card(w, h, t)
    for i, (title, body) in enumerate(STACK):
        x = x0 + (i % 2) * (col + gap)
        y = y1 if i < 2 else y2
        if i >= 2:
            s += rule(x, rule_y, col, t)
        s += f'<text x="{x}" y="{y}" font-size="24" font-weight="600" letter-spacing="-.3" fill="{t["ink"]}">{escape(title)}</text>\n'
        s += lines(x, y + 40, body, 48, 21, lh, t['ink2'])[0]
    return s + '</svg>\n'


def stack_phone(t):
    """The four groups one under another, with the same spacing rules as the desktop card."""
    w, x0, wrap, lh = 600, 32, 46, 36
    pad, rule_gap = 34, 32
    s, y = '', pad + 30  # a 30px title's box starts about 30 above its baseline
    for i, (title, body) in enumerate(STACK):
        if i:
            s += rule(x0, y, w - 2 * x0, t)
            y += rule_gap + 30
        s += f'<text x="{x0}" y="{y}" font-size="30" font-weight="600" letter-spacing="-.4" fill="{t["ink"]}">{escape(title)}</text>\n'
        text, n = lines(x0, y + 46, body, wrap, 25, lh, t['ink2'])
        s += text
        y += 46 + (n - 1) * lh + 8 + rule_gap  # 8: the last line's descenders
    h = y - rule_gap + pad
    return head(w, h, STACK_LABEL, t) + '</defs>\n' + card(w, h, t, rx=RX_PHONE) + s + '</svg>\n'


# ----------------------------------------------------------- project cards

PROJECTS = [
    ('Iris', 'Creator and lead, The Telegraph',
     "The Telegraph's AI teammate: governed, provider-neutral, and at home in desktop, Slack, GitHub, the web and coding tools.",
     "It now has opinions. Some of them aren't mine."),
    ('Lex', 'Founding engineer',
     'Routes work to specialist AI agents through structured workflows, with a policy engine, cost tracking and full observability.',
     'Every agent has a job. Every token has a receipt.'),
]
PROJECTS_LABEL = ' '.join(f'{a}. {b}. {c} {d}' for a, b, c, d in PROJECTS)

# the sizes of one card: padding, title size and baseline, role size and baseline, the first
# rule, body size, first baseline, line pitch and wrap, then the closing line's size, pitch and wrap
CARD = {
    'desktop': dict(w=590, rx=RX_DESKTOP, pad=28, title=(28, 54), meta=(19, 83), rule1=114, body=(21, 154, 32, 48), aside=(20, 30, 60)),
    'phone': dict(w=600, rx=RX_PHONE, pad=32, title=(34, 64), meta=(24, 102), rule1=136, body=(25, 186, 36, 47), aside=(22, 30, 52)),
}


def project(t, c, x, y, title, meta, body, aside, n_body, n_aside):
    """One card at (x, y). Cards that sit side by side share n_body and n_aside, so their
    rules and closing lines line up."""
    pad, w = c['pad'], c['w']
    bs, by, blh, bwrap = c['body']
    a_size, a_lh, a_wrap = c['aside']
    rule2 = by + (n_body - 1) * blh + 32 + 8
    a_y = rule2 + 12 + a_size * 1.5
    h = round(a_y + (n_aside - 1) * a_lh + pad + 6)
    s = card(w, h, t, x, y, c['rx'])
    s += f'<text x="{x + pad}" y="{y + c["title"][1]}" font-size="{c["title"][0]}" font-weight="600" letter-spacing="-.4" fill="{t["ink"]}">{escape(title)}</text>\n'
    s += f'<text x="{x + pad}" y="{y + c["meta"][1]}" font-size="{c["meta"][0]}" fill="{t["muted"]}">{escape(meta)}</text>\n'
    s += rule(x + pad, y + c['rule1'], w - 2 * pad, t)
    s += lines(x + pad, y + by, body, bwrap, bs, blh, t['ink2'])[0]
    s += rule(x + pad, y + rule2, w - 2 * pad, t)
    s += lines(x + pad, round(y + a_y), aside, a_wrap, a_size, a_lh, t['ink'], 500)[0]
    return s, h


def projects(t):
    """Iris and Lex side by side, together as wide as the stack card above them."""
    c = CARD['desktop']
    n_body = max(n_wrapped(p[2], c['body'][3]) for p in PROJECTS)
    n_aside = max(n_wrapped(p[3], c['aside'][2]) for p in PROJECTS)
    body, h = '', 0
    for i, p in enumerate(PROJECTS):
        part, h = project(t, c, i * (c['w'] + 20), 0, *p, n_body, n_aside)
        body += part
    return head(1200, h, PROJECTS_LABEL, t) + '</defs>\n' + body + '</svg>\n'


def projects_phone(t):
    """Iris above Lex, 20 apart."""
    c = CARD['phone']
    body, y = '', 0
    for p in PROJECTS:
        part, h = project(t, c, 0, y, *p, n_wrapped(p[2], c['body'][3]), n_wrapped(p[3], c['aside'][2]))
        body += part
        y += h + 20
    return head(c['w'], y - 20, PROJECTS_LABEL, t) + '</defs>\n' + body + '</svg>\n'


# ----------------------------------------------------------------- graph

GRAPH_LABEL = 'A contribution graph. The squares are public. The work behind them stays private.'
GRAPH_CSS = '.c{animation:tw 3.2s ease-in-out infinite}@keyframes tw{0%,100%{opacity:1}50%{opacity:.6}}\n'


def squares(t, cells, x0, y0, size, pitch):
    s = ''
    for i, level in enumerate(cells):
        col, row = divmod(i, 5)
        anim = f' class="c" style="animation-delay:-{(i * 0.07) % 3.2:.2f}s"' if level else ''
        s += f'<rect x="{x0 + col * pitch}" y="{y0 + row * pitch}" width="{size}" height="{size}" rx="{size * 0.21:.1f}" fill="{t["levels"][level]}"{anim}/>'
    return s


def graph(t, cells):
    w, h = 1200, 120
    s = head(w, h, GRAPH_LABEL, t, GRAPH_CSS) + '</defs>\n' + card(w, h, t) + squares(t, cells, 40, 22, 12, 16)
    tx = 40 + (len(cells) // 5) * 16 + 40  # the text starts one gap after the last column
    s += (f'\n<text x="{tx}" y="54" font-size="29" font-weight="600" letter-spacing="-.5" fill="{t["ink"]}">The squares are public.</text>\n'
          f'<text x="{tx}" y="90" font-size="22" fill="{t["ink2"]}">The work behind them stays private.</text>\n</svg>\n')
    return s


def graph_phone(t, cells):
    """Fewer, larger weeks across the top, the two lines under them."""
    w, pitch, size = 600, 24, 18
    cols = (w - 2 * 32 + pitch - size) // pitch
    x0 = (w - (cols * pitch - (pitch - size))) / 2
    grid_bottom = 32 + 5 * pitch - (pitch - size)
    h = grid_bottom + 34 + 30 + 42 + 32
    s = head(w, h, GRAPH_LABEL, t, GRAPH_CSS) + '</defs>\n' + card(w, h, t, rx=RX_PHONE) + squares(t, cells[:cols * 5], x0, 32, size, pitch)
    s += (f'\n<text x="{x0}" y="{grid_bottom + 34 + 30}" font-size="32" font-weight="600" letter-spacing="-.5" fill="{t["ink"]}">The squares are public.</text>\n'
          f'<text x="{x0}" y="{grid_bottom + 34 + 30 + 42}" font-size="25" fill="{t["ink2"]}">The work behind them stays private.</text>\n</svg>\n')
    return s


# the graph strip: weeks of 5 days, column by column, each a level from 0 (empty) to 4.
# The first 40 weeks are drawn, which leaves room for the line beside them.
GRAPH = ('0332434240343444232244032402412232344333224021022344430102322401422431'
         '1430024044333243332442234114332302002024031442440234124400422443444330'
         '4423033224130243043322130403322224333310440344012303424242223403432242'
         '42333343433042203234444204434324023')
cells = [int(level) for level in GRAPH[:40 * 5]]

HEX = re.compile(r'#[0-9a-f]{6}')
COLOUR_ATTR = re.compile(r' (fill|stroke|stop-color|color)="var\((--c\d+)\)"')


def both_themes(light, dark):
    """One SVG that draws in the light colours, and in the dark ones where the device prefers
    dark. GitHub's page script rewrites any <picture> source that names a colour scheme to follow
    the GitHub theme setting, which drops a width condition beside it, so the phone images are
    picked by width alone and choose their colours themselves. The two drafts differ only in
    their colours, so each colour that differs becomes a custom property."""
    lp, dp = HEX.split(light), HEX.split(dark)
    assert lp == dp, 'the light and dark drafts differ in more than colour'
    pairs, out = {}, [lp[0]]
    for lc, dc, rest in zip(HEX.findall(light), HEX.findall(dark), lp[1:]):
        if lc == dc:
            out.append(lc)
        else:
            out.append(f'var({pairs.setdefault((lc, dc), f"--c{len(pairs)}")})')
        out.append(rest)
    s = ''.join(out)

    # presentation attributes cannot hold var(), so those move into a style attribute
    def restyle(tag):
        tag = tag.group(0)
        props = [f'{p}:var({v})' for p, v in COLOUR_ATTR.findall(tag)]
        if not props:
            return tag
        tag = COLOUR_ATTR.sub('', tag)
        if ' style="' in tag:
            return tag.replace(' style="', f' style="{";".join(props)};', 1)
        end = -2 if tag.endswith('/>') else -1
        return f'{tag[:end]} style="{";".join(props)}"{tag[end:]}'
    s = re.sub(r'<[a-zA-Z][^>]*>', restyle, s)
    light_vars = ';'.join(f'{v}:{lc}' for (lc, _), v in pairs.items())
    dark_vars = ';'.join(f'{v}:{dc}' for (_, dc), v in pairs.items())
    return s.replace('</style>', f'svg{{{light_vars}}}@media (prefers-color-scheme:dark){{svg{{{dark_vars}}}}}\n</style>', 1)


PHONE = {
    'banner-phone.svg': lambda t: banner(t, **BANNERS['phone']),
    'stack-phone.svg': stack_phone,
    'projects-phone.svg': projects_phone,
    'graph-phone.svg': lambda t: graph_phone(t, cells),
}

files = {}
for name, t in THEMES.items():
    suffix = '' if name == 'dark' else '-light'
    files |= {
        f'banner{suffix}.svg': banner(t, **BANNERS['desktop']),
        f'stack{suffix}.svg': stack(t),
        f'projects{suffix}.svg': projects(t),
        f'graph{suffix}.svg': graph(t, cells),
    }
for fname, draw in PHONE.items():
    files[fname] = both_themes(draw(THEMES['light']), draw(THEMES['dark']))
for fname, content in files.items():
    io.open(os.path.join(OUT_DIR, fname), 'w', encoding='utf-8', newline='\n').write(content)
print('written', sorted(files))
