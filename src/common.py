"""Shared helpers for the GitHub profile README samples.

Every SVG here is built to survive GitHub's README renderer:
- images and fonts are embedded as data URIs (GitHub serves SVGs as <img>, so nothing external loads)
- motion is CSS @keyframes inside the SVG (plays inside <img>), never hover or script
"""
import base64, html, io, math, os, random, re
from PIL import Image, ImageFilter, ImageDraw
from fontTools import subset as ftsubset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = HERE  # only the Departure Mono font and the engraving ship with this repo; the other faces live in the portfolio
ENGRAVING = f"{SRC}/img/engraving-ink.webp"

FONT_FILES = {
    "G": (f"{SRC}/fonts/ebgaramond-n-latin.woff2", "normal", "400 800"),
    "GI": (f"{SRC}/fonts/ebgaramond-i-latin.woff2", "italic", "400 800"),
    "IS": (f"{SRC}/fonts/instrumentsans-n-latin.woff2", "normal", "400 700"),
    "PM": (f"{SRC}/fonts/plexmono-n-500-latin.woff2", "normal", "400 600"),
    "IT": (f"{SRC}/fonts/italianno-n-400-latin.woff2", "normal", "400"),
    "DM": (f"{SRC}/fonts/DepartureMono-Regular.woff2", "normal", "400"),
}
FAMILY = {"DM": "'DM',monospace", "G": "'G',serif", "GI": "'GI',serif", "IS": "'IS',sans-serif", "PM": "'PM',monospace", "IT": "'IT',cursive"}

# Portfolio tokens
NIGHT, NIGHT2, NIGHT3 = "#0C0B0A", "#14120F", "#1E1B17"
PLASTER, PLASTER2, PLASTER3 = "#E7E2D5", "#DCD6C6", "#CDC6B3"
INK, INK2, UMBER = "#1A1712", "#3A352D", "#6E675A"
BONE = "#F3EEE3"
GOLD, GOLD2, GOLDD = "#D9B36C", "#F2D89E", "#9A7433"
LAPIS, LAPISLT = "#3551D6", "#9AAAFF"
VERM = "#C4452A"

GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789#%&*<>/\\"
RING_TEXT = "M · SREE · GANESH · NAIK · ANNO · MMXXVI · BENGALVRV · INGENIO · ET · ARTE · "

GH = "https://github.com/MSreeGaneshNaik"
SITE = "https://msreeganesh.netlify.app"

PROJECTS = {
    "showcase": dict(name="design-showcase", repo="design-showcase", lang="HTML · GLSL", it="LA MOSTRA", color="#e34c26",
                     fact="170+ UI patterns in one file. Zero dependencies.", tags="WEBGL · MOTION · DATA VIZ",
                     gh="A living spec-sheet of 170+ UI patterns in a single dependency-free HTML file."),
    "scraper": dict(name="web-scraper", repo="web-scraper", lang="Python · Flask", it="LA RETE", color="#3572A5",
                    fact="Parallel crawls, polite rate limits, a web UI.", tags="PLAYWRIGHT · SITEMAPS · ROBOTS.TXT",
                    gh="Fast whole-site web scraper with a web UI: parallel crawling, per-host rate limiting & backoff."),
    "share": dict(name="Share", repo="Share", lang="Python", it="IL DONO", color="#3572A5",
                  fact="LAN file sharing on the standard library alone.", tags="SOCKET · THREADING · LAN",
                  gh="A simple LAN file-sharing system. Sockets and threads, standard library only."),
    "cradlewell": dict(name="Cradlewell", repo="Cradlewell", lang="HTML", it="LA CULLA", color="#e34c26",
                       fact="A calmer website for newborn and new-mother care.", tags="HTML · CSS · CLIENT SITE",
                       gh="A better version of the company's website, for newborn and new-mother care."),
}
PINNED = ["showcase", "scraper", "share", "cradlewell"]  # the four repos pinned on github.com/MSreeGaneshNaik, in order
STATS = [("16", "", "public repositories on GitHub"),
         ("170", "+", "UI patterns living in one HTML file"),
         ("91", "%", "accuracy on the Voice2Mind and IDC models"),
         ("0", "", "third-party dependencies in StayAwake, Share and the showcase")]

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- fonts
_font_cache = {}


def font_face(fam, text, weight=400):
    path, style, wrange = FONT_FILES[fam]
    chars = "".join(sorted(set(text + " ")))
    key = (fam, chars, weight)
    if key not in _font_cache:
        from fontTools.varLib import instancer
        f = TTFont(path)
        if "fvar" in f:
            axes = {a.axisTag: a.defaultValue for a in f["fvar"].axes}
            axes["wght"] = weight
            f = instancer.instantiateVariableFont(f, axes)
        opts = ftsubset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "lnum", "tnum"]
        opts.name_IDs = []
        opts.hinting = False
        opts.notdef_outline = True
        sub = ftsubset.Subsetter(opts)
        sub.populate(text=chars)
        sub.subset(f)
        f.flavor = "woff2"
        buf = io.BytesIO()
        f.save(buf)
        _font_cache[key] = base64.b64encode(buf.getvalue()).decode()
    b64 = _font_cache[key]
    w = weight if "fvar" in TTFont(path) else wrange
    return (f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{w};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")


def font_uses(body):
    """Which (family, weight) pairs the markup asks for."""
    uses = set()
    for tag in re.findall(r"<(?:text|tspan)\b[^>]*>", body):
        m = re.search(r"font-family=\"'(\w+)'", tag)
        if not m:
            continue
        w = re.search(r'font-weight="(\d+)"', tag)
        uses.add((m.group(1), int(w.group(1)) if w else 400))
    return uses


def visible_text(body):
    t = re.sub(r"<[^>]+>", "", body)
    return html.unescape(t)


def svg_doc(w, h, body, css="", fonts=(), title="", defs=""):
    text = visible_text(body)
    faces = "".join(font_face(f, text, wt) for f, wt in sorted(font_uses(body)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f"<title>{esc(title)}</title><style>{faces}{css}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
            f"</style><defs>{defs}</defs>{body}</svg>")


# ---------------------------------------------------------------- images
def _b64img(im, q=80, fmt="WEBP", aq=88):
    buf = io.BytesIO()
    if fmt == "WEBP":
        im.save(buf, "WEBP", quality=q, method=6, alpha_quality=aq)
        mime = "image/webp"
    else:
        im.save(buf, "PNG", optimize=True)
        mime = "image/png"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def engraving(width=420, top=None, bottom=None, q=70, aq=74, keep=1.0):
    """The portfolio engraving (transparent ink lines). top/bottom recolour the ink as a vertical gradient.
    keep: the fraction of the height to keep from the top (rows a round frame never shows are dropped)."""
    im = Image.open(ENGRAVING).convert("RGBA")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if keep < 1:
        im = im.crop((0, 0, im.width, round(im.height * keep)))
    top = top or "#1A1712"
    if top:
        a = im.getchannel("A")
        bottom = bottom or top
        t, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (top, bottom)]
        grad = Image.new("RGB", im.size)
        d = ImageDraw.Draw(grad)
        for y in range(im.height):
            k = y / (im.height - 1)
            d.line([(0, y), (im.width, y)], fill=tuple(round(t[i] + (b[i] - t[i]) * k) for i in range(3)))
        im = Image.merge("RGBA", (*grad.split(), a))
    return _b64img(im, q, aq=aq), im.size


def parchment(w, h, seed=3, base=(234, 219, 188)):
    rng = random.Random(seed)
    im = Image.new("RGB", (w, h), base)
    px = im.load()
    for y in range(h):
        for x in range(w):
            n = rng.gauss(0, 6)
            px[x, y] = tuple(max(0, min(255, int(c + n))) for c in base)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    # stains and vignette
    over = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(over)
    for _ in range(9):
        cx, cy, r = rng.randint(0, w), rng.randint(0, h), rng.randint(30, 110)
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=rng.randint(10, 26))
    over = over.filter(ImageFilter.GaussianBlur(24))
    vig = Image.new("L", (w, h), 0)
    dv = ImageDraw.Draw(vig)
    n = max(4, min(40, h // 4))
    for i in range(n):
        a = int(70 * (1 - i / n) ** 2.2)
        dv.rectangle([i * 2, i * 2, w - i * 2, h - i * 2], outline=a, width=2)
    vig = vig.filter(ImageFilter.GaussianBlur(10))
    dark = Image.new("RGB", (w, h), (150, 112, 62))
    im = Image.composite(dark, im, over)
    im = Image.composite(Image.new("RGB", (w, h), (120, 86, 46)), im, vig)
    return _b64img(im, 70)


# ---------------------------------------------------------------- motion helpers
def frame_keyframes(name, start, end, total):
    """Visible only between start and end (seconds) of a looping timeline of length total (use with step-end)."""
    s, e = 100 * start / total, 100 * end / total
    if s <= 1e-9:
        return f"@keyframes {name}{{0%{{opacity:1}}{e:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
    if e >= 100 - 1e-6:
        return f"@keyframes {name}{{0%{{opacity:0}}{s:.3f}%{{opacity:1}}100%{{opacity:1}}}}"
    return f"@keyframes {name}{{0%{{opacity:0}}{s:.3f}%{{opacity:1}}{e:.3f}%{{opacity:0}}100%{{opacity:0}}}}"


def scramble_frames(a, b, n, rng):
    L = max(len(a), len(b))
    out = []
    for k in range(1, n):
        fixed = int(k / n * L)
        s = ""
        for i in range(L):
            if i < fixed:
                s += b[i] if i < len(b) else ""
            elif i < len(b):
                s += " " if b[i] == " " else rng.choice(GLYPHS)
        out.append(s)
    return out


def chip(dot_x, dot_y, a="@MSreeGaneshNaik", b="aka Mr.Robot", *, bg="rgba(12,11,10,.92)", fg=BONE,
         dot_fill=BONE, dot_ring="rgba(26,23,18,.8)", border=None, fs=12, prefix="c", seed=7,
         hold_a=2.8, hold_b=2.4, ping=True, ping_color=None, rx=4, fam="PM", adv=0.6, pad=11, hpad=18, left=16):
    """The phototag: a dot with a chip under it that decrypts a <-> b on its own (GitHub has no hover)."""
    rng = random.Random(seed)
    cw = adv * fs  # monospace advance
    h = fs + hpad
    x0, y0 = dot_x - left, dot_y + 18
    timeline = [(a, hold_a)] + [(f, 0.05) for f in scramble_frames(a, b, 13, rng)] + \
               [(b, hold_b)] + [(f, 0.05) for f in scramble_frames(b, a, 13, rng)]
    total = sum(d for _, d in timeline)
    css, els, t = [], [], 0.0
    for i, (txt, d) in enumerate(timeline):
        name = f"{prefix}k{i}"
        css.append(frame_keyframes(name, t, t + d, total))
        css.append(f".{prefix}{i}{{opacity:0;animation:{name} {total:.2f}s step-end infinite}}")
        w = max(len(txt), 1) * cw + pad * 2
        stroke = f' stroke="{border}" stroke-width="1"' if border else ""
        els.append(f'<g class="{prefix}{i}"><rect x="{x0}" y="{y0}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{bg}"{stroke}/>'
                   f'<text x="{x0 + pad}" y="{y0 + h / 2 + fs * 0.36:.1f}" font-family="{FAMILY[fam]}" font-size="{fs}" '
                   f'fill="{fg}" xml:space="preserve">{esc(txt)}</text></g>')
        t += d
    # first frame visible by default for renderers without animation
    css.append(f".{prefix}0{{opacity:1}}")
    ax = dot_x + 4
    arrow = f'<path d="M{ax - 6} {y0 + 0.5} L{ax} {y0 - 6} L{ax + 6} {y0 + 0.5}Z" fill="{bg}"/>'
    pc = ping_color or dot_fill
    pingel = ""
    if ping:
        css.append(f"@keyframes {prefix}ping{{0%{{transform:scale(1);opacity:.7}}70%,100%{{transform:scale(2.8);opacity:0}}}}"
                   f".{prefix}p{{transform-origin:{dot_x}px {dot_y}px;animation:{prefix}ping 2.4s ease-out infinite}}")
        pingel = f'<circle class="{prefix}p" cx="{dot_x}" cy="{dot_y}" r="7" fill="none" stroke="{pc}" stroke-width="1.5"/>'
    dot = (f'{pingel}<circle cx="{dot_x}" cy="{dot_y}" r="7.5" fill="none" stroke="{dot_ring}" stroke-width="3"/>'
           f'<circle cx="{dot_x}" cy="{dot_y}" r="6" fill="{dot_fill}"/>')
    return "".join(css), dot + arrow + "".join(els)


def ring(cx, cy, r, text=RING_TEXT, *, repeat=2, fam="G", fs=13, weight=500, fill=INK, spin=60, pid="ring",
         spacing=None, reverse=False):
    circ = 2 * math.pi * r
    path = f'<path id="{pid}" d="M{cx} {cy - r} a{r} {r} 0 1 1 0 {2 * r} a{r} {r} 0 1 1 0 {-2 * r}" fill="none"/>'
    direction = "reverse" if reverse else "normal"
    css = (f"@keyframes {pid}spin{{to{{transform:rotate(360deg)}}}}"
           f".{pid}{{transform-origin:{cx}px {cy}px;animation:{pid}spin {spin}s linear infinite {direction}}}")
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    body = (f'<g class="{pid}"><text xml:space="preserve" font-family="{FAMILY[fam]}" font-size="{fs}" font-weight="{weight}" fill="{fill}"{ls}>'
            f'<textPath href="#{pid}" xlink:href="#{pid}" textLength="{circ - 2:.1f}" lengthAdjust="spacing">{esc(text * repeat)}</textPath></text></g>')
    return css, path, body


def countup(x, y, final, suffix, *, fam="IS", fs=44, weight=600, fill=INK, sfill=None, prefix="n", dur=1.4, delay=0.3,
            anchor="start", ls="-0.04em", down_from=None):
    """Numbers that count up once on load (count down to 0 when final is 0)."""
    final_i = int(final)
    if final_i == 0:
        seq = list(range(down_from or 9, -1, -1))
    else:
        n = 14
        seq = sorted(set([round(final_i * (1 - (1 - k / n) ** 2.4)) for k in range(n + 1)]))
    total = delay + dur
    step = dur / len(seq)
    css, els = [], []
    for i, v in enumerate(seq):
        s = 0 if i == 0 else delay + i * step
        e = delay + (i + 1) * step if i < len(seq) - 1 else total
        name = f"{prefix}{i}"
        if i == len(seq) - 1:
            css.append(f"@keyframes {name}k{{0%{{opacity:0}}{100 * s / total:.2f}%{{opacity:1}}100%{{opacity:1}}}}")
        elif i == 0:
            css.append(f"@keyframes {name}k{{0%{{opacity:1}}{100 * e / total:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
        else:
            css.append(f"@keyframes {name}k{{0%{{opacity:0}}{100 * s / total:.2f}%{{opacity:1}}{100 * e / total:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
        css.append(f".{name}{{animation:{name}k {total:.2f}s step-end 1 both}}")
        sup = ""
        if suffix:
            sup = f'<tspan font-size="{fs * 0.42:.1f}" dy="{-fs * 0.42:.1f}" letter-spacing="0" fill="{sfill or fill}">{esc(suffix)}</tspan>'
        els.append(f'<text class="{name}" x="{x}" y="{y}" font-family="{FAMILY[fam]}" font-size="{fs}" font-weight="{weight}" '
                   f'fill="{fill}" letter-spacing="{ls}" text-anchor="{anchor}" style="font-variant-numeric:tabular-nums">{v}{sup}</text>')
    return "".join(css), "".join(els)


def arrow_ne(x, y, s=9, color=INK, sw=1.4, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c}><path d="M{x} {y + s} L{x + s} {y} M{x + 2.5} {y} L{x + s} {y} L{x + s} {y + s - 2.5}" '
            f'fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/></g>')


def wrap_text(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > max_chars and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


_metrics = {}


def measure(fam, size, text, weight=400):
    """Advance width of text in px using the font's default-instance metrics (weight > 500 widened slightly)."""
    if fam not in _metrics:
        f = TTFont(FONT_FILES[fam][0])
        _metrics[fam] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[fam]
    w = 0
    for ch in text:
        g = cmap.get(ord(ch))
        w += hmtx[g][0] if g else upm * 0.5
    k = 1 + max(0, weight - 400) / 200 * 0.045
    return w / upm * size * k
