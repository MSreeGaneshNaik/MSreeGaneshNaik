"""Shared helpers for the profile README's SVG cards.

Every SVG is built to survive GitHub's README renderer:
- images and fonts are embedded as data URIs (GitHub serves SVGs as <img>, so nothing external loads)
- motion is CSS @keyframes inside the SVG (plays inside <img>), never hover or script
"""
import base64, html, io, math, os, random, re
from PIL import Image
from fontTools import subset as ftsubset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENGRAVING = f"{HERE}/img/engraving-ink.webp"
FONT = f"{HERE}/fonts/DepartureMono-Regular.woff2"
FAMILY = {"DM": "'DM',monospace"}

PLASTER, INK, BONE = "#E7E2D5", "#1A1712", "#F3EEE3"
GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789#%&*<>/\\"

GH = "https://github.com/MSreeGaneshNaik"
SITE = "https://msreeganesh.netlify.app"


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- fonts
_font_cache = {}


def font_face(text):
    """Departure Mono, cut down to the characters this card shows.
    Kept small and repeatable: no layout tables (a monospace pixel face needs no kerning or ligatures, and the
    lnum/tnum it carries are off unless asked for) and no fresh timestamp, so the same text gives the same bytes."""
    chars = "".join(sorted(set(text + " ")))
    if chars not in _font_cache:
        f = TTFont(FONT, recalcTimestamp=False)
        opts = ftsubset.Options()
        opts.flavor = "woff2"
        opts.layout_features = []
        opts.drop_tables += ["GDEF", "GPOS", "GSUB"]
        opts.name_IDs = []
        opts.hinting = False
        opts.notdef_outline = True
        sub = ftsubset.Subsetter(opts)
        sub.populate(text=chars)
        sub.subset(f)
        buf = io.BytesIO()
        f.save(buf)
        _font_cache[chars] = base64.b64encode(buf.getvalue()).decode()
    return ("@font-face{font-family:'DM';font-style:normal;font-weight:400;"
            f"src:url(data:font/woff2;base64,{_font_cache[chars]}) format('woff2')}}")


def svg_doc(w, h, body, css="", fonts=(), title="", defs=""):
    text = html.unescape(re.sub(r"<[^>]+>", "", body))
    face = font_face(text) if "font-family=\"'DM'" in body else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f"<title>{esc(title)}</title><style>{face}{css}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
            f"</style><defs>{defs}</defs>{body}</svg>")


# ---------------------------------------------------------------- images
def engraving(width=420, q=70, aq=74, keep=1.0):
    """The portfolio engraving (transparent ink lines), inked in INK.
    keep: the fraction of the height to keep from the top (rows a round frame never shows are dropped)."""
    im = Image.open(ENGRAVING).convert("RGBA")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if keep < 1:
        im = im.crop((0, 0, im.width, round(im.height * keep)))
    ink = Image.new("RGB", im.size, tuple(int(INK[i:i + 2], 16) for i in (1, 3, 5)))
    im = Image.merge("RGBA", (*ink.split(), im.getchannel("A")))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=q, method=6, alpha_quality=aq)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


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
         hold_a=2.8, hold_b=2.4, ping=True, ping_color=None, rx=4, fam="DM", adv=0.6, pad=11, hpad=18, left=16):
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


def ring(cx, cy, r, text, *, repeat=2, fam="DM", fs=13, weight=500, fill=INK, spin=60, pid="ring",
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
