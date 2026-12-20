"""The certifications section: an ink `ls ~/certifications` bar, then each certificate as a mini framed image,
linked to its verification page (the "Show credential" link on Boss's LinkedIn). No arrows: the whole card is the link.

Desktop: the bar, then mini certificates three to a row (Anthropic's four, Google's two, then IBM's), each on a plaster
mat with a caption (issuer · month). Phone: the bar, then one full-width plaster row per certificate:
the mini image on the left, its name, issuer and month on the right, so the name stays readable at phone size.
Cards open like the pinned rows (left to right), cascade 100ms apart; reduced motion shows the end state.
"""
import base64, io, json, math, os
from PIL import Image
from mix import DMW, UM, SOFT, RGREEN, GLOW, dm
from common import INK, PLASTER, FAMILY, esc, svg_doc, wrap_text

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "certs.json")
CMD = "ls ~/certifications"
# one glow at a time: it passes over the first certificate, then the next, and so on through all of them, rests, and
# starts again from the first. The sheen moves at an even speed from 1.2 card-widths left of a card to 1.2 right of it,
# so it is only on the card for the middle 1/2.4 of each SHEEN_PASS; the next card's pass starts SHEEN_STEP later, a
# moment before the glow leaves one card, so it is already arriving on the next and never seems to pause between them.
SHEEN_PASS, SHEEN_REST, SHEEN_START = 1.2, 1.6, 1.5
SHEEN_STEP = SHEEN_PASS / 2.4 - .04
TRIM = {"vertex-prompt-design.jpg": 4}  # rows of screenshot edge under the badge's colour bar


def load(path=None):
    path = path or DATA
    return json.load(open(path)) if os.path.exists(path) else []


def slug(i, c):
    return f"cert-{i + 1}-" + os.path.splitext(os.path.basename(c["img"]))[0]


def label(c):
    return f'{c["name"]}, {c["issuer"]} certificate, issued {c["date"]}. Opens the verification page.'


def caption(c):
    return f'{c["issuer"].lower()} · {c["date"].lower()}'


def thumb(c, width, q=80):
    """The certificate centre-cropped to 3:2 and resized to `width` px, as a webp data URI."""
    im = Image.open(os.path.join(HERE, c["img"])).convert("RGB")
    w, h = im.size
    h -= TRIM.get(os.path.basename(c["img"]), 0)
    if w / h > 1.5:
        tw = round(h * 1.5)
        box = ((w - tw) // 2, 0, (w - tw) // 2 + tw, h)
    else:
        th = round(w / 1.5)
        box = (0, (h - th) // 2, w, (h - th) // 2 + th)
    im = im.crop(box).resize((width, round(width / 1.5)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


# ------------------------------------------------------------------ the ink bar, typed like `ls --pinned`
def bar(W, H, fs, x0, cmd=CMD):
    cw = fs * DMW
    parts = [("msgn@github", RGREEN), (":", SOFT), ("~", PLASTER), ("$ ", SOFT)]
    spans, x = "", x0
    for s, col in parts:
        spans += f'<tspan fill="{col}">{esc(s)}</tspan>'
        x += len(s) * cw
    base = H / 2 + fs * 0.36
    css = (f"@keyframes ty{{0%{{transform:translateX(0)}}97%,100%{{transform:translateX({len(cmd) * cw:.2f}px)}}}}"
           f".ty{{transform:translateX({len(cmd) * cw:.2f}px);animation:ty .45s steps({len(cmd)},end) .05s both}}"
           f"@keyframes cur{{50%{{opacity:0}}}}.cur{{animation:cur 1.05s step-end .6s infinite}}")
    body = (f'<rect width="{W}" height="{H}" rx="10" fill="{INK}"/>'
            f'<text x="{x0}" y="{base:.1f}" font-family="{FAMILY["DM"]}" font-size="{fs}" xml:space="preserve">{spans}'
            f'<tspan fill="{PLASTER}">{esc(cmd)}</tspan></text>'
            f'<g class="ty"><rect x="{x:.2f}" y="{H / 2 - 11:.1f}" width="{len(cmd) * cw + 3:.2f}" height="22" fill="{INK}"/>'
            f'<rect class="cur" x="{x + 1:.2f}" y="{H / 2 - 7.5:.1f}" width="{1.8 if fs < 12 else 2}" height="{fs + 3:.1f}" fill="{RGREEN}" filter="url(#glow)"/></g>')
    return svg_doc(W, H, body, css, [], cmd, GLOW)


def header():
    return bar(800, 44, 11, 18)


def m_header():
    return bar(360, 40, 12.5, 16)


# ------------------------------------------------------------------ motion shared by both cards
def _open(i):
    t0 = 0.12 + i * 0.10
    clip_from, clip_to = "inset(0 100% 0 0 round 12px 0 0 12px)", "inset(0 0 0 0 round 12px 0 0 12px)"
    return t0, [f"@keyframes rv{{from{{clip-path:{clip_from};-webkit-clip-path:{clip_from}}}to{{clip-path:{clip_to};-webkit-clip-path:{clip_to}}}}}"
                f".rv{{animation:rv .3s cubic-bezier(.2,.8,.2,1) {t0:.2f}s both}}"
                f"@keyframes fi{{from{{opacity:0}}to{{opacity:1}}}}.fi{{animation:fi .2s ease-out {t0 + 0.18:.2f}s both}}"]


def _image(href, x, y, w, h, uid, t, n):
    """The certificate, clipped to soft corners, with a hairline edge so a white badge still reads on plaster.
    It arrives the way Claude Academy shows a badge on its verification page: it settles in from 94% scale while
    fading up (0.5s, ease-out-quart). A soft white sheen then sweeps across it (1.2s) in its turn: card `uid` of `n`
    takes the single glow that flows through all the certificates in order, then waits for the next round.
    Reduced motion shows the badge still, with no sheen. Returns (css, markup)."""
    cx, cy = x + w / 2, y + h / 2
    cycle = (n - 1) * SHEEN_STEP + SHEEN_PASS + SHEEN_REST
    a = math.radians(105)                    # CSS 105deg: to the right and a little down
    dx, dy = math.sin(a), -math.cos(a)
    L = (w * abs(dx) + h * abs(dy)) / 2      # half the CSS gradient line for this box
    css = (f"@keyframes be{{from{{transform:scale(.94);opacity:0}}to{{transform:none;opacity:1}}}}"
           f".be{{transform-origin:{cx:.1f}px {cy:.1f}px;animation:be .5s cubic-bezier(.165,.84,.44,1) {t:.2f}s both}}"
           f"@keyframes bs{{0%{{transform:translateX({-1.2 * w:.1f}px)}}"
           f"{100 * SHEEN_PASS / cycle:.2f}%,100%{{transform:translateX({1.2 * w:.1f}px)}}}}"
           f".bs{{transform:translateX({1.2 * w:.1f}px);animation:bs {cycle:.1f}s linear {SHEEN_START + uid * SHEEN_STEP:.2f}s infinite}}")
    sheen = ''.join(f'<stop offset="{o}" stop-color="#fff" stop-opacity="{op}"/>' for o, op in ((0, 0), (.42, 0), (.5, .5), (.58, 0), (1, 0)))
    return css, (f'<clipPath id="ci{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h:.2f}" rx="6"/></clipPath>'
                 f'<linearGradient id="sg{uid}" gradientUnits="userSpaceOnUse" x1="{cx - dx * L:.1f}" y1="{cy - dy * L:.1f}" '
                 f'x2="{cx + dx * L:.1f}" y2="{cy + dy * L:.1f}">{sheen}</linearGradient>'
                 f'<g class="be"><image x="{x}" y="{y}" width="{w}" height="{h:.2f}" href="{href}" clip-path="url(#ci{uid})" preserveAspectRatio="xMidYMid slice"/>'
                 f'<g clip-path="url(#ci{uid})"><rect class="bs" x="{x}" y="{y}" width="{w}" height="{h:.2f}" fill="url(#sg{uid})"/></g>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h:.2f}" rx="6" fill="none" stroke="rgba(26,23,18,.16)" stroke-width="1" vector-effect="non-scaling-stroke"/></g>')


# ------------------------------------------------------------------ desktop: a mini certificate on a plaster mat
def desk(i, c):
    W, mat = 300, 10
    iw = W - 2 * mat
    ih = iw / 1.5
    cap_y = mat + ih + 25
    H = round(cap_y + 14)
    t0, css = _open(i)
    icss, img = _image(thumb(c, 540), mat, mat, iw, ih, i, t0 + .15, len(load()))
    css.append(icss)
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>'
            + img +
            '<g class="fi">' + dm(mat + 3, f"{cap_y:.1f}", caption(c), size=12.5, fill=UM) + '</g></g>')
    return svg_doc(W, H, body, "".join(css), [], label(c))


# ------------------------------------------------------------------ phone: the mini certificate beside its name
def mobile(i, c):
    W, pad = 360, 12
    tw = 132
    th = tw / 1.5
    H = round(th + 2 * pad)
    fs, lh = 13.5, 19
    x = pad + tw + 16
    lines = wrap_text(c["name"], int((W - x - 16) / (fs * DMW)))
    assert len(lines) <= 3, c["name"]
    t0, css = _open(i)
    title, t = "", t0 + 0.12
    for j, line in enumerate(lines):
        y = pad + 20 + j * lh
        w = len(line) * fs * DMW
        dur = round(max(.1, len(line) * 0.006), 2)
        css.append(f"@keyframes ty{j}{{0%{{transform:scaleX(1)}}97%,100%{{transform:scaleX(0)}}}}"
                   f".ty{j}{{transform:scaleX(0);transform-origin:{x + w + 2:.1f}px 0;animation:ty{j} {dur:.2f}s steps({len(line)},end) {t:.2f}s both}}")
        title += (dm(x, f"{y:.1f}", line, size=fs, fill=INK) +
                  f'<rect class="ty{j}" x="{x - 1}" y="{y - fs * 0.95:.1f}" width="{w + 4:.1f}" height="{fs * 1.3:.1f}" fill="{PLASTER}"/>')
        t += dur + 0.02
    icss, img = _image(thumb(c, 400), pad, pad, tw, th, i, t0 + .15, len(load()))
    css.append(icss)
    # the caption on one line, or, when it is too long for the column (a long issuer), issuer above month
    cap = caption(c)
    caps = [cap] if len(cap) <= int((W - x - 16) / (12 * DMW)) else cap.split(" · ")
    assert len(caps) == 1 or len(lines) <= 2, c["name"]
    capt = "".join(dm(x, H - pad - 6 - 16 * (len(caps) - 1 - k), t_, size=12, fill=UM) for k, t_ in enumerate(caps))
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>'
            + img + title + '<g class="fi">' + capt + '</g></g>')
    return svg_doc(W, H, body, "".join(css), [], label(c))
