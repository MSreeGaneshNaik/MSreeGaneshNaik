"""The Claude skills section, between the certifications and the yearbook: an ink `ls "claude skills i have built"` bar,
then one full-width card per skill, in the pinned rows' plaster, type and reveal (the card opens left to right, the
name resolves out of letters, the words type themselves), linked to the skill's repo.

Crawlfire's loop is its own README banner redrawn small in the pinned icons' ink, red and amber: the fire starts at one
page and runs along its links, each page it reaches flares amber and settles to ink, and it leaves the page that is
closed to crawlers alone. Reduced motion shows the finished crawl, still.
Desktop: the words on the left, the crawl on the right. Phone: the crawl under the words.
"""
import random
import certs as C
from common import GH, INK, PLASTER, esc, svg_doc, wrap_text
from mix import DMW, UM, MM_INK, MM_RED, MM_AMBER, dm

CMD = 'ls "claude skills i have built"'
SKILLS = [  # words from the skill's own README
    dict(key="crawlfire", name="crawlfire", meta="Claude skill · Python", url=f"{GH}/crawlfire",
         desc="Claude reads the web for free first, and pays only for the rest. It reads pages, crawls sites, "
              "finds jobs and does research.",
         ask="use crawlfire to find remote product designer jobs"),
]
LOOP = 8  # seconds from one crawl to the next
ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"


def label(s):
    return f'{s["name"]}, a Claude skill: {s["desc"]}'


def header():
    return C.bar(853, 44, 11, 18, CMD)


def m_header():
    return C.bar(360, 40, 12.5, 16, CMD, user="msgn")  # the short prompt leaves room for the whole name


def _resolve(x, y, name, size, t0, seed=40):
    """The pinned rows' name: seven frames of letters, resolving left to right. Returns (css, svg)."""
    rng, n, step, start = random.Random(seed), 7, .035, t0 + .08
    frames = [name[:k * len(name) // n] + "".join(rng.choice(ALNUM) for _ in name[k * len(name) // n:]) for k in range(n)] + [name]
    total = start + len(frames) * step + .01
    css = svg = ""
    for k, f in enumerate(frames):
        on, off = (0 if k == 0 else 100 * (start + k * step) / total), 100 * (start + (k + 1) * step) / total
        last = k == n
        kf = ("" if k == 0 else "0%{opacity:0}") + f"{on:.2f}%{{opacity:1}}" + ("100%{opacity:1}" if last else f"{off:.2f}%,100%{{opacity:0}}")
        css += f"@keyframes n{k}{{{kf}}}.n{k}{{opacity:{int(last)};animation:n{k} {total:.2f}s step-end both}}"
        svg += f'<g class="n{k}">' + dm(x, y, f, size=size) + "</g>"
    return css, svg


def _type(rows, x, size, t):
    """Lines that type themselves one after another; rows are (baseline, text, fill). Returns (css, svg)."""
    css = svg = ""
    for j, (y, line, fill) in enumerate(rows):
        w, dur = len(line) * size * DMW, round(max(.08, len(line) * .0035), 2)
        css += (f".ty{j}{{transform:scaleX(0);transform-origin:{x + w + 2:.1f}px 0;"
                f"animation:ty {dur:.2f}s steps({len(line)},end) {t:.2f}s both}}")
        svg += dm(x, f"{y:.1f}", line, size=size, fill=fill) + (
            f'<rect class="ty{j}" x="{x - 1}" y="{y - size * 1.05:.1f}" width="{w + 3:.1f}" height="{size * 1.45:.1f}" fill="{PLASTER}"/>')
        t += dur + .02
    return "@keyframes ty{0%{transform:scaleX(1)}97%,100%{transform:scaleX(0)}}" + css, svg


# ------------------------------------------------------------------ the crawl
def _sheet(cx, cy, w, h):
    """A page with a folded corner, centred on cx, cy."""
    f = w * .32
    return f"M{cx - w / 2:.1f} {cy - h / 2:.1f}h{w - f:.1f}l{f:.1f} {f:.1f}v{h - f:.1f}h{-w:.1f}z"


def crawl(x0, x1, top, bottom, delay, big=1.0):
    """One page at x0, three it links to, and two more from each, filling x0..x1 by top..bottom. Returns (css, svg)."""
    size = [(24 * big, 30 * big), (17 * big, 21 * big), (12 * big, 15 * big)]
    xs = [x0 + size[0][0] / 2, (x0 + x1) / 2 + 2, x1 - size[2][0] / 2]
    gap = (bottom - top - size[2][1]) / 5
    leaf = [top + size[2][1] / 2 + gap * k for k in range(6)]
    mid = [(leaf[2 * k] + leaf[2 * k + 1]) / 2 for k in range(3)]
    closed = 3                                     # the page robots.txt keeps shut: the fire never takes it
    # nodes: (depth, y, when the fire reaches it in seconds, edge from (depth, y), when that edge starts)
    nodes = [(0, mid[1], .2, None, 0)]
    for k, y in enumerate(mid):
        start = .55 + .22 * (1, 0, 2)[k]
        nodes.append((1, y, start + .5, (0, mid[1]), start))
        for m in (0, 1):
            s = start + .75 + .16 * m
            nodes.append((2, leaf[2 * k + m], s + .5, (1, y), s))
    p = lambda sec: f"{100 * sec / LOOP:.2f}%"
    css = (".ce{stroke-dasharray:1;animation-timing-function:cubic-bezier(.45,0,.2,1)}"
           ".cp{transform-box:fill-box;transform-origin:center}")
    ghost = ember = pages = lit = ""
    for i, (d, y, at, src, es) in enumerate(nodes):
        w, h = size[d]
        sheet, shut = _sheet(xs[d], y, w, h), d == 2 and y == leaf[closed]
        if src:
            a, b = xs[src[0]] + size[src[0]][0] / 2 + 2, xs[d] - w / 2 - 2
            path = f"M{a:.1f} {src[1]:.1f}C{(a + b) / 2:.1f} {src[1]:.1f} {(a + b) / 2:.1f} {y:.1f} {b:.1f} {y:.1f}"
            ghost += f'<path d="{path}"' + (' stroke-dasharray="2 3"' if shut else "") + "/>"
        if shut:
            r = w * .2
            pages += (f'<path d="{sheet}" stroke-dasharray="2 2"/>'
                      f'<path d="M{xs[d] - r:.1f} {y - r + 1:.1f}l{2 * r:.1f} {2 * r:.1f}m0 {-2 * r:.1f}l{-2 * r:.1f} {2 * r:.1f}"/>')
            continue
        if src:  # the burning link: runs red to the page, then cools to ink
            css += (f"@keyframes e{i}{{0%,{p(es)}{{stroke-dashoffset:1;stroke:{MM_RED};opacity:1}}{p(at)}{{stroke-dashoffset:0;stroke:{MM_RED}}}"
                    f"{p(at + .7)},92%{{stroke-dashoffset:0;stroke:{MM_INK};opacity:1}}98%,100%{{stroke-dashoffset:0;stroke:{MM_INK};opacity:0}}}}"
                    f".e{i}{{animation:e{i} {LOOP}s {delay:.2f}s infinite both}}")
            ember += f'<path class="ce e{i}" d="{path}" pathLength="1"/>'
        css += (f"@keyframes p{i}{{0%,{p(at)}{{opacity:0;transform:scale(.7);fill:{MM_RED}}}{p(at + .18)}{{opacity:1;transform:scale(1.14);fill:{MM_AMBER}}}"
                f"{p(at + .45)}{{opacity:1;transform:scale(1);fill:{MM_AMBER}}}{p(at + 1.1)},92%{{opacity:1;transform:scale(1);fill:{MM_INK}}}"
                f"98%,100%{{opacity:0;transform:scale(1);fill:{MM_INK}}}}}"
                f".p{i}{{animation:p{i} {LOOP}s {delay:.2f}s infinite both}}")
        pages += f'<path d="{sheet}"/>'
        rules = "".join(f"M{xs[d] - w * .27:.1f} {y + h * q:.1f}h{w * (.54 if q < .25 else .32):.1f}" for q in ((-.06, .1, .26) if d < 2 else (.02, .26)))
        lit += (f'<g class="cp p{i}" fill="{MM_INK}"><path d="{sheet}"/>'
                f'<path d="{rules}" stroke="{PLASTER}" stroke-width="{(1.5, 1.2, 1)[d] * big:.1f}" stroke-linecap="round"/></g>')
    svg = (f'<g aria-hidden="true" stroke-linejoin="round"><g fill="none" stroke="{MM_INK}" stroke-opacity=".28" stroke-width="1.1">{ghost}</g>'
           f'<g fill="none" stroke="{MM_INK}" stroke-width="1.5" stroke-linecap="butt">{ember}</g>'
           f'<g fill="{PLASTER}" stroke="{MM_INK}" stroke-opacity=".45" stroke-width="1.1">{pages}</g>{lit}</g>')
    return css, svg


# ------------------------------------------------------------------ the cards
def desk(s):
    W, H, nx, fs = 853, 146, 22, 11  # the pinned rows' scale across the whole column
    t0, css = C._open(0)
    ncss, name = _resolve(nx, 42, s["name"], 22, t0)
    lines = wrap_text(s["desc"], 66)
    assert len(lines) <= 2, s["name"]
    tcss, text = _type([(68 + 17 * j, l, UM) for j, l in enumerate(lines)] + [(H - 22, "> " + s["ask"], INK)], nx, fs, t0 + .2)
    ccss, art = crawl(570, W - 24, 16, H - 16, t0 + .6)
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>' + art + name +
            '<g class="fi">' + dm(f'{nx + len(s["name"]) * 22 * DMW + 12:.1f}', 41, s["meta"], size=fs, fill=UM) + "</g>" + text + "</g>")
    return svg_doc(W, H, body, "".join(css) + ncss + tcss + ccss, label(s))


def mobile(s):
    W, nx, fs, lh = 360, 20, 13.5, 19.5  # the phone rows' sizes
    t0, css = C._open(0)
    ncss, name = _resolve(nx, 38, s["name"], 21, t0)
    lines = wrap_text(s["desc"], int((W - 2 * nx) / (fs * DMW)))
    tcss, text = _type([(88 + lh * j, l, UM) for j, l in enumerate(lines)], nx, fs, t0 + .2)
    top = 88 + lh * (len(lines) - 1) + 24
    H = round(top + 132 + 20)
    ccss, art = crawl(nx, W - nx, top, H - 20, t0 + .6, big=1.15)
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>' + art + name +
            '<g class="fi">' + dm(nx, 61, s["meta"], size=12.5, fill=UM) + "</g>" + text + "</g>")
    return svg_doc(W, H, body, "".join(css) + ncss + tcss + ccss, label(s))
