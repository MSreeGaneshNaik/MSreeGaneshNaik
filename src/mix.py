"""The desktop cards: plaster-and-ink palette, the round medallion and a terminal structure, set in Departure Mono,
with radium red and radium green as the only accents. mobile.py assembles them into the README."""
from common import *
from boot import glitch_css, cursor

DMW = 350 / 550                     # Departure Mono advance, in em
P2, P3 = "#DCD6C6", "#CDC6B3"       # plaster tone steps (look 1)
UM = "#5E584C"                      # umber that holds 4.5:1 on plaster
SOFT = "#A9A294"                    # secondary text on ink (6.9:1)
RRED, RGREEN = "#FF2D2D", "#39FF14"  # radium red, radium green
LINKEDIN = "https://www.linkedin.com/in/m-sree-ganesh/"  # from the portfolio's Send word section

PINS = [  # the four repos Boss chose for his pinned rows (18 Nov 2026; MouseMood replaced voice-to-mind 19 Dec), descriptions from each repo's About and README
    dict(icon="wheel", icon_at=((432, 62), (305, 42)), key="convmog", name="convmog", lang="Swift", color=RRED,
         desc="Shift-drag any file on your Mac and a glass wheel of formats appears. Drop to convert, locally."),
    dict(icon="bloom", icon_at=((432, 62), (305, 42)), key="bloomtype", name="BloomType", lang="HTML", color=RRED,
         desc="Type a word. A garden grows around it, then export it as a looping video, PNGs or an embed."),
    dict(icon="moon", icon_at=((432, 62), (316, 42)), key="chandrayaan", name="chandrayaan-anatomy", lang="three.js", color=RGREEN,
         desc="Chandrayaan 1, 2 and 3 and their rockets in 3D: take them apart, fire the engines, land Vikram."),
    dict(key="mousemood", name="MouseMood", lang="TypeScript", color=RGREEN,
         desc="An 8 KB model reads the mouse and says, live, when someone looks frustrated, confused, lost or stuck.",
         # a small copy of MouseMood's own pointer wanders the card's empty space: start, glide, rage-press spot,
         # circling centre with its radii, exit (card units, desktop then phone)
         mouse=dict(desk=((430, 72), (300, 42), (330, 27), (380, 30), 9, 14, (452, 64)),
                    phone=((322, 64), (228, 42), (250, 27), (300, 30), 9, 14, (332, 52)))),
]

GLITCH_EVERY = 6  # seconds between the portrait's glitches (was 9)
ENG_KEEP = 0.82  # the round frame shows the top 80.4% of the engraving; the rest is clipped away, so it isn't shipped
GLOW = ('<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.2" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


MM_INK, MM_RED, MM_AMBER = "#26251e", "#c2361f", "#b7791f"  # MouseMood's own neutral, frustrated and confused


def mouse_fx(W, H, way, s=0.6, delay=0.6, loop=12):
    """MouseMood's pointer from its README banner, small, for a card's background: it glides, rage-presses a spot
    (the ring tightens red and throws sparks), circles a spot without pressing (a wide dashed amber ring), then
    drifts back; crosshair hairlines and ruler ticks follow it. Returns (css, svg). Reduced motion leaves it parked
    at the start, calm."""
    A, B, P, C, rc, rx, E = way
    j = lambda q, dx, dy: (q[0] + dx, q[1] + dy)
    keys = [(0, A), (18, B), (26, P), (30, j(P, 1.5, .8)), (32, j(P, -1.5, -.8)), (34, j(P, .8, 0)),
            (48, j(C, 0, rc)), (52, j(C, rx, 0)), (56, j(C, 0, -rc)), (60, j(C, -rx, 0)), (64, j(C, 0, rc + 1)),
            (78, E), (100, A)]
    ease, timing = "cubic-bezier(.45,0,.2,1)", f"{loop}s {delay:.2f}s infinite"
    kf = lambda name, f: f"@keyframes {name}{{" + "".join(f"{k}%{{transform:{f(q)}}}" for k, q in keys) + "}"
    css = (kf("mmp", lambda q: f"translate({q[0]}px,{q[1]}px)") + kf("mmy", lambda q: f"translateY({q[1]}px)") +
           kf("mmx", lambda q: f"translateX({q[0]}px)") +
           f".mmp{{transform:translate({A[0]}px,{A[1]}px);animation:mmp {timing} {ease}}}"
           f".mmy{{transform:translateY({A[1]}px);animation:mmy {timing} {ease}}}"
           f".mmx{{transform:translateX({A[0]}px);animation:mmx {timing} {ease}}}"
           f"@keyframes mmr{{0%,25%{{stroke:{MM_INK};transform:scale(1)}}28%,42%{{stroke:{MM_RED};transform:scale(.77)}}"
           f"50%,68%{{stroke:{MM_AMBER};transform:scale(1.38)}}74%,100%{{stroke:{MM_INK};transform:scale(1)}}}}"
           f".mmr{{animation:mmr {loop}s linear {delay:.2f}s infinite}}"
           "@keyframes mm1{0%,26%{opacity:0}28%,44%{opacity:1}46%,100%{opacity:0}}"
           "@keyframes mm2{0%,48%{opacity:0}50%,70%{opacity:1}72%,100%{opacity:0}}"
           f".mms{{opacity:0;animation:mm1 {loop}s linear {delay:.2f}s infinite}}"
           f".mmc{{opacity:0;animation:mm2 {loop}s linear {delay:.2f}s infinite}}"
           "@keyframes mmk{from{opacity:1;transform:scale(1)}to{opacity:0;transform:scale(1.8)}}"
           ".mmk{animation:mmk .42s linear infinite}"
           f"@keyframes mmd{{to{{stroke-dashoffset:{-18 * s:.1f}}}}}.mmd{{animation:mmd 1s linear infinite}}")
    t = lambda v: f"{v * s:.2f}"
    ticks = "".join(f"M{t(a)} {t(-h)}v{t(2 * h)}" for a, h in ((-40, 3), (-30, 5), (-20, 3), (20, 3), (30, 5), (40, 3))) + \
            "".join(f"M{t(-h)} {t(a)}h{t(2 * h)}" for a, h in ((-30, 3), (-20, 5), (20, 3), (30, 5)))
    arrow = "M0 0l12 9-5.2 1.1L10 17l-2.6 1.2-3.2-6.9L0 15z"
    svg = (f'<g aria-hidden="true">'
           f'<g class="mmy"><line x1="0" y1="0" x2="{W}" y2="0" stroke="{MM_INK}" stroke-opacity=".13"/></g>'
           f'<g class="mmx"><line x1="0" y1="0" x2="0" y2="{H}" stroke="{MM_INK}" stroke-opacity=".13"/></g>'
           f'<g class="mmp"><path d="{ticks}" stroke="{MM_INK}" stroke-opacity=".35" stroke-width="{t(1)}"/>'
           f'<circle class="mmr" r="{t(13)}" fill="none" stroke="{MM_INK}" stroke-width="{t(2)}"/>'
           f'<g class="mms"><g class="mmk" stroke="{MM_RED}" stroke-width="{t(2)}" stroke-linecap="round">'
           f'<path d="M{t(14)} 0h{t(6)}M{t(-14)} 0h{t(-6)}M0 {t(14)}v{t(6)}M0 {t(-14)}v{t(-6)}M{t(10)} {t(10)}l{t(4)} {t(4)}M{t(-10)} {t(-10)}l{t(-4)} {t(-4)}"/></g></g>'
           f'<g class="mmc"><circle class="mmd" r="{t(23)}" fill="none" stroke="{MM_AMBER}" stroke-width="{t(1.6)}" stroke-dasharray="{t(4)} {t(5)}"/></g>'
           f'<path d="{arrow}" transform="scale({s})" fill="{MM_INK}" stroke="{PLASTER}" stroke-width="1.2"/>'
           '</g></g>')
    return css, svg


# an original robot for the desktop about card, drawn in vector so it stays smooth and sharp at any size: black
# armour, a silver wraparound visor, a gold twin-booster jet pack with flames. Local units, about 170 long, flying right.
RB_DEFS = (
    '<linearGradient id="rbB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a443c"/>'
    '<stop offset=".45" stop-color="#191714"/><stop offset="1" stop-color="#0b0a09"/></linearGradient>'
    '<linearGradient id="rbV" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/>'
    '<stop offset=".35" stop-color="#d9dde2"/><stop offset="1" stop-color="#868d97"/></linearGradient>'
    '<linearGradient id="rbG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe7a1"/>'
    '<stop offset=".45" stop-color="#e0aa3c"/><stop offset="1" stop-color="#8a5f12"/></linearGradient>'
    '<linearGradient id="rbF" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fffbe8"/>'
    '<stop offset=".3" stop-color="#ffd56e"/><stop offset=".7" stop-color="#f39a28" stop-opacity=".85"/>'
    '<stop offset="1" stop-color="#f39a28" stop-opacity="0"/></linearGradient>')
RB_DK, RB_HL = "#15130f", "#4d463d"
def _rb_booster(y):
    return (f'<rect x="-48" y="{y - 6}" width="30" height="12" rx="5" fill="url(#rbG)"/>'
            f'<rect x="-40" y="{y - 6}" width="2.2" height="12" fill="#8a5f12" opacity=".8"/>'
            f'<rect x="-31" y="{y - 6}" width="2.2" height="12" fill="#8a5f12" opacity=".8"/>'
            f'<rect x="-53" y="{y - 5}" width="7" height="10" rx="2" fill="#6b4a0f"/>')
def _rb_flame(y):
    return (f'<path d="M-52 {y - 4.5}C-64 {y - 8} -86 {y - 3.5} -100 {y}C-86 {y + 3.5} -64 {y + 8} -52 {y + 4.5}Z" fill="url(#rbF)"/>'
            f'<path d="M-52 {y - 2}C-60 {y - 3} -70 {y - 1} -76 {y}C-70 {y + 1} -60 {y + 3} -52 {y + 2}Z" fill="#fffdf2" opacity=".9"/>')
RB_ROBOT = (
    # back leg and boot, back arm
    f'<path d="M-14 10Q-40 15 -58 23" fill="none" stroke="#0e0d0b" stroke-width="11" stroke-linecap="round"/>'
    f'<ellipse cx="-63" cy="25" rx="9" ry="6" transform="rotate(18 -63 25)" fill="#0e0d0b"/>'
    f'<path d="M14 9Q26 17 37 19" fill="none" stroke="#0e0d0b" stroke-width="9" stroke-linecap="round"/>'
    # flames, boosters and the jet pack
    f'<g class="rbfl">{_rb_flame(-23)}{_rb_flame(-9)}</g>'
    + _rb_booster(-23) + _rb_booster(-9) +
    f'<rect x="-30" y="-35" width="40" height="31" rx="8" fill="url(#rbG)"/>'
    f'<path d="M-25 -31H5" stroke="#fff3c7" stroke-width="2" stroke-linecap="round" opacity=".75"/>'
    f'<path d="M-24 -18H4" stroke="#a87a22" stroke-width="1.2" opacity=".8"/>'
    # front leg and boot
    f'<path d="M-12 4Q-38 4 -62 8" fill="none" stroke="{RB_DK}" stroke-width="12" stroke-linecap="round"/>'
    f'<path d="M-16 0Q-38 0 -58 3" fill="none" stroke="{RB_HL}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>'
    f'<ellipse cx="-68" cy="8" rx="10.5" ry="6.5" transform="rotate(-6 -68 8)" fill="{RB_DK}"/>'
    f'<path d="M-76 4.5Q-70 2.5 -62 3.5" stroke="{RB_HL}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
    # torso
    f'<path d="M-26 -6C-26 -16 8 -18 28 -12C40 -8 40 14 26 18C6 22 -26 20 -26 6Z" fill="url(#rbB)"/>'
    f'<path d="M-20 -10C0 -14 18 -13 30 -9" stroke="{RB_HL}" stroke-width="1.4" fill="none" stroke-linecap="round" opacity=".8"/>'
    f'<path d="M-24 8C-2 12 16 12 32 8" stroke="#2c2823" stroke-width="1.2" fill="none"/>'
    # front arm and fist
    f'<path d="M20 -3Q44 5 63 1" fill="none" stroke="{RB_DK}" stroke-width="10" stroke-linecap="round"/>'
    f'<path d="M24 -6Q44 1 60 -2" fill="none" stroke="{RB_HL}" stroke-width="1.4" stroke-linecap="round" opacity=".7"/>'
    f'<circle cx="68" cy="1" r="6.8" fill="url(#rbB)"/>'
    # head, antenna fin, visor
    f'<path d="M30 -34L23 -43L27.5 -43.5L35.5 -35Z" fill="{RB_DK}"/><circle cx="23.5" cy="-43" r="1.7" fill="#d9dde2"/>'
    f'<ellipse cx="40" cy="-22" rx="17" ry="15" fill="url(#rbB)"/>'
    f'<path d="M27 -31C33 -37 45 -38 51 -33" stroke="#6a6257" stroke-width="1.5" fill="none" stroke-linecap="round"/>'
    f'<path d="M43 -32C54 -32 59.5 -25 59.5 -18.5C59.5 -13 54.5 -9.5 47 -10.5C49.5 -17 48.5 -25 43 -32Z" fill="url(#rbV)" stroke="#2a2622" stroke-width=".8"/>'
    f'<path d="M48 -28.5C53 -27.5 55.5 -24.5 56.5 -21" stroke="#ffffff" stroke-width="1.5" fill="none" stroke-linecap="round" opacity=".9"/>')


ABOUT_ROBOT = False  # off while its design is settled


def robot_fx(scale=.42, loop=16, delay=.8):
    """The robot's flight through the about card's open sky, on a 16s loop: it hovers on the right, kicks its
    boosters and dashes up and left along the top, throws a full loop, turns round, barrel-rolls back to the right,
    swoops low, pulls up and settles into a hover again. Flames stretch on every dash and flicker throughout.
    Plain CSS keyframes (they play inside GitHub's <img>); reduced motion leaves it hovering still. Returns
    (css, defs, svg)."""
    # (percent, x, y, angle, facing, roll): facing -1 is left; roll -1 is upside down mid barrel roll;
    # a left-facing robot points its nose up with a positive angle, a right-facing one with a negative angle
    keys = [(0, 790, 112, 0, -1, 1), (7, 790, 100, -4, -1, 1), (13, 700, 62, 14, -1, 1), (22, 420, 34, 0, -1, 1),
            (28, 300, 24, 0, -1, 1), (31, 264, 60, -90, -1, 1), (34, 300, 96, -180, -1, 1), (37, 336, 60, -270, -1, 1),
            (40, 300, 24, -360, -1, 1), (44, 236, 30, -360, -1, 1), (48, 230, 34, -360, 1, 1), (55, 470, 30, -360, 1, -1),
            (60, 600, 34, -360, 1, 1), (66, 790, 140, -340, 1, 1), (72, 840, 118, -385, 1, 1), (78, 800, 100, -360, 1, 1),
            (83, 800, 104, -360, -1, 1), (100, 790, 112, -360, -1, 1)]
    linear = {28, 31, 34, 37}  # the loop itself runs at an even speed
    tf = lambda x, y, a, f, r: f"translate({x}px,{y}px) rotate({a}deg) scale({f * scale},{r * scale})"
    fly = "".join(f"{k}%{{transform:{tf(x, y, a, f, r)}" + (";animation-timing-function:linear" if k in linear else "") + "}"
                  for k, x, y, a, f, r in keys)
    css = (f"@keyframes rbfly{{{fly}}}"
           f".rbfly{{transform:{tf(*keys[0][1:])};animation:rbfly {loop}s cubic-bezier(.45,0,.55,1) {delay:.1f}s infinite both}}"
           "@keyframes rbbob{from{transform:translateY(-4px)}to{transform:translateY(4px)}}"
           ".rbbob{animation:rbbob .9s ease-in-out infinite alternate}"
           # flames stretch on the dashes (13-28%, 48-66%) and flicker all the time
           "@keyframes rbboost{0%,10%{transform:scaleX(1)}14%,27%{transform:scaleX(1.7)}31%,45%{transform:scaleX(1.1)}"
           "50%,65%{transform:scaleX(1.7)}70%,100%{transform:scaleX(1)}}"
           f".rbboost{{transform-origin:-52px -16px;animation:rbboost {loop}s ease-in-out {delay:.1f}s infinite both}}"
           "@keyframes rbfl{50%{opacity:.55}}.rbfl{animation:rbfl .16s steps(1,end) infinite}")
    svg = (f'<g aria-hidden="true"><g class="rbfly"><g class="rbbob">'
           + RB_ROBOT.replace('<g class="rbfl">', '<g class="rbboost"><g class="rbfl">').replace('</g>' + _rb_booster(-23), '</g></g>' + _rb_booster(-23), 1)
           + '</g></g></g>')
    return css, RB_DEFS, svg


def pin_icon(kind, x, y, delay):
    """The small vector loop in the empty corner of a pinned card, in the MouseMood pointer's ink, red and amber, kept
    simple: convmog's format wheel steps round a file, BloomType's flower grows and blooms, Chandrayaan's dot orbits the
    moon. Returns (css, svg); reduced motion leaves each still and whole."""
    ink, red, amber = MM_INK, MM_RED, MM_AMBER
    g = f'<g aria-hidden="true" transform="translate({x} {y})">'
    if kind == "wheel":
        css = (f".cwh{{transform-box:fill-box;transform-origin:center;animation:cwh 8s steps(8,end) {delay:.2f}s infinite}}"
               "@keyframes cwh{to{transform:rotate(360deg)}}")
        svg = (g + '<g class="cwh"><circle r="19" fill="none"/>'  # the empty circle centres the turn on the file
               f'<path d="M0 14v5M-19 0h5M14 0h5M-13.4 -13.4l3.5 3.5M9.9 9.9l3.5 3.5M13.4 -13.4l-3.5 3.5M-9.9 9.9l-3.5 3.5" '
               f'stroke="{ink}" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/>'
               f'<circle cy="-16.5" r="2" fill="{red}"/></g>'
               f'<path d="M-4.5 -6h6l3 3v9h-9zM1.5 -6v3h3" fill="{PLASTER}" stroke="{ink}" stroke-opacity=".7" '
               'stroke-width="1.1" stroke-linejoin="round"/></g>')
    elif kind == "bloom":
        css = ("@keyframes bst{0%{stroke-dashoffset:1;opacity:1}22%,86%{stroke-dashoffset:0;opacity:1}96%,100%{stroke-dashoffset:0;opacity:0}}"
               "@keyframes blf{0%,18%{transform:scale(0);opacity:1}30%,86%{transform:scale(1);opacity:1}96%,100%{transform:scale(1);opacity:0}}"
               "@keyframes bfl{0%,26%{transform:scale(0) rotate(-60deg);opacity:1}42%,86%{transform:none;opacity:1}96%,100%{transform:none;opacity:0}}"
               f".bst{{animation:bst 7s ease-in-out {delay:.2f}s infinite both}}"
               f".blf{{transform-box:fill-box;transform-origin:100% 100%;animation:blf 7s cubic-bezier(.2,.8,.2,1) {delay:.2f}s infinite both}}"
               f".bfl{{transform-box:fill-box;transform-origin:center;animation:bfl 7s cubic-bezier(.2,.8,.2,1) {delay:.2f}s infinite both}}")
        petals = "".join(f'<circle cx="{cx}" cy="{cy}" r="3.2"/>' for cx, cy in
                         ((0, -4), (3.8, -1.24), (2.35, 3.24), (-2.35, 3.24), (-3.8, -1.24))).replace(' cx="0"', '')
        svg = (g + f'<path d="M-14 18h28" stroke="{ink}" stroke-opacity=".3" stroke-width="1"/>'
               f'<path class="bst" d="M0 18C0 10 -1 4 0 -4" fill="none" stroke="{ink}" stroke-opacity=".55" stroke-width="1.2" '
               'stroke-linecap="round" pathLength="1" stroke-dasharray="1"/>'
               f'<path class="blf" d="M0 9c-5 -1 -8 -4 -8 -7 4 0 7 2 8 7z" fill="{ink}" fill-opacity=".35"/>'
               f'<g transform="translate(0 -9)"><g class="bfl"><g fill="none" stroke="{ink}" stroke-opacity=".55" stroke-width="1">'
               f'{petals}</g><circle r="1.8" fill="{amber}"/></g></g></g>')
    else:  # moon: the two halves of an orbit a quarter turn apart make the dot go round
        css = ("@keyframes cox{from{transform:translateX(-24px)}to{transform:translateX(24px)}}"
               "@keyframes coy{from{transform:translateY(-10px)}to{transform:translateY(10px)}}"
               f".cox{{animation:cox 2.5s ease-in-out {delay:.2f}s infinite alternate both}}"
               f".coy{{animation:coy 2.5s ease-in-out {delay - 1.25:.2f}s infinite alternate both}}")
        svg = (g + f'<g transform="rotate(-14)"><ellipse rx="24" ry="10" fill="none" stroke="{ink}" stroke-opacity=".3" '
               f'stroke-width="1" stroke-dasharray="2 3"/><g class="cox"><g class="coy"><circle r="2" fill="{red}"/></g></g></g>'
               f'<circle r="8" fill="{PLASTER}" stroke="{ink}" stroke-opacity=".6" stroke-width="1.1"/>'
               f'<circle cx="-2.5" cy="-2" r="1.6" fill="{ink}" fill-opacity=".22"/>'
               f'<circle cx="3" cy="2.5" r="1.1" fill="{ink}" fill-opacity=".22"/></g>')
    return css, svg


def dm(x, y, s, size=11, fill=INK, anchor="start"):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x}" y="{y}" font-family="{FAMILY["DM"]}" font-size="{size}" fill="{fill}"{a} xml:space="preserve">{esc(s)}</text>'


def traffic(y=22, x=24, step=17, r=5.5):
    cols = [(RRED, INK), (P3, None), (RGREEN, INK)]
    return "".join(f'<circle cx="{x + i * step}" cy="{y}" r="{r}" fill="{c}"' + (f' stroke="{s}" stroke-width=".8"' if s else "") + "/>"
                   for i, (c, s) in enumerate(cols))


# ------------------------------------------------------------------ the portrait: look 1's card, round, in a terminal window
def portrait():
    W, H = 440, 600
    cx, cy, r = 220, 257, 154
    FS = 15  # renders near 11px once GitHub scales the card to 38% of the README
    href, (iw, ih) = engraving(460, q=64, aq=70, keep=ENG_KEEP)
    dw = 2 * r * 0.95
    k = dw / 720
    x0, y0 = cx - dw / 2, cy - r + 8
    dot_x, dot_y = round(x0 + 435 * k), round(y0 + 462 * k)
    rtext = "M. SREE GANESH · ANNO MMXXVI · BENGALVRV · IIT BHVBANESWAR · INGENIO ET ARTE · POLYMATH · DESIGNER · TOKENMAXXER · "
    rcss, rpath, rbody = ring(cx, cy, 182, text=rtext, repeat=1, fs=14, fam="DM", weight=400, fill=INK, spin=70)
    ccss, cbody = chip(dot_x, dot_y, a="@MSreeGanesh", fam="DM", adv=DMW, fs=FS, pad=11, hpad=16, bg="rgba(26,23,18,.94)", fg=PLASTER,
                       dot_fill=PLASTER, dot_ring="rgba(26,23,18,.85)", ping_color=RRED, rx=3, left=86)
    css = (rcss + ccss +
           glitch_css(GLITCH_EVERY, 0, (-8, 5), (7, -4)) +
           "@keyframes cur{0%{opacity:1}16.6%{opacity:0}33.3%{opacity:1}50%{opacity:0}66.6%{opacity:1}83.3%,100%{opacity:0}}"
           ".cur{opacity:0;animation:cur 2.1s step-end .1s forwards}")
    defs = (f'<radialGradient id="ov" cx="50%" cy="36%" r="64%"><stop offset=".3" stop-color="#EFE9DC"/><stop offset="1" stop-color="#DCD4C1"/></radialGradient>'
            f'<filter id="sh" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>'
            f'<filter id="rad" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 .22  0 0 0 0 1  0 0 0 0 .08  0 0 0 1 0"/></filter>'
            + GLOW +
            f'<image id="eimg" x="{x0:.1f}" y="{y0:.1f}" width="{dw:.1f}" height="{dw * ih / iw:.2f}" href="{href}"/>'
            f'<clipPath id="cc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
            f'<clipPath id="b1"><rect x="0" y="{cy - 62}" width="{W}" height="22"/></clipPath>'
            f'<clipPath id="b2"><rect x="0" y="{cy + 34}" width="{W}" height="13"/></clipPath>{rpath}')
    # the card stays 600 tall so it ends level with the pinned column; four output lines fit with an even ~22px rhythm:
    # under the title bar, under the ring and at the foot, and the output sits a breath below its prompt
    lh, ty = 23, 482
    out_y = ty + 26
    neon = f' stroke="{INK}" stroke-width="1.1" paint-order="stroke" stroke-linejoin="round"'
    term = (f'<text x="28" y="{ty}" font-family="{FAMILY["DM"]}" font-size="{FS}" fill="{RGREEN}"{neon}>$</text>'
            + dm(28 + 2 * FS * DMW, ty, "whoami", size=FS, fill=INK) +
            dm(28, out_y, "M. Sree Ganesh", size=FS, fill=INK) +
            dm(28, out_y + lh, "polymath, designer,", size=FS, fill=UM) +
            dm(28, out_y + 2 * lh, "tokenmaxxer, homo prompter", size=FS, fill=UM) +
            dm(28, out_y + 3 * lh, "iit bhubaneswar ’26 · bengaluru", size=FS, fill=UM) +
            cursor(28 + 31 * FS * DMW + 3, out_y + 3 * lh, FS, "cur"))
    body = (f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="{PLASTER}"/>'
            f'<rect width="{W}" height="44" fill="{P2}"/></g>' + traffic()
            + dm(W / 2, 27, "portrait.svg", size=FS, fill=UM, anchor="middle") +
            f'<ellipse cx="{cx}" cy="{cy + r - 2}" rx="108" ry="13" fill="rgba(26,23,18,.3)" filter="url(#sh)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="{PLASTER}" stroke="rgba(26,23,18,.5)" stroke-width="1.3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#ov)" stroke="rgba(26,23,18,.5)" stroke-width="1.3"/>'
            f'<g clip-path="url(#cc)"><use href="#eimg"/>'
            f'<g clip-path="url(#b1)"><use class="g1" href="#eimg" filter="url(#rad)"/></g>'
            f'<g clip-path="url(#b2)"><use class="g2" href="#eimg"/></g></g>'
            + rbody + cbody + term)
    return svg_doc(W, H, body, css, [], "M. Sree Ganesh, aka Mr.Robot: an engraved portrait in a round medallion", defs)


# ------------------------------------------------------------------ the header: ink line, the command types itself
def header():
    W, H = 480, 44
    cw = 11 * DMW
    parts = [("msgn@github", RGREEN), (":", SOFT), ("~", PLASTER), ("$ ", SOFT)]
    cmd = "ls --pinned"
    spans, x = "", 18
    for s, c in parts:
        spans += f'<tspan fill="{c}">{esc(s)}</tspan>'
        x += len(s) * cw
    css = (f"@keyframes ty{{0%{{transform:translateX(0)}}97%,100%{{transform:translateX({len(cmd) * cw:.2f}px)}}}}"
           f".ty{{transform:translateX({len(cmd) * cw:.2f}px);animation:ty .35s steps({len(cmd)},end) .05s both}}"
           f"@keyframes cur{{50%{{opacity:0}}}}.cur{{animation:cur 1.05s step-end .5s infinite}}")
    body = (f'<rect width="{W}" height="{H}" rx="10" fill="{INK}"/>'
            f'<text x="18" y="26.5" font-family="{FAMILY["DM"]}" font-size="11" xml:space="preserve">{spans}<tspan fill="{PLASTER}">{cmd}</tspan></text>'
            f'<g class="ty"><rect x="{x:.2f}" y="11" width="{len(cmd) * cw + 3:.2f}" height="22" fill="{INK}"/>'
            f'<rect class="cur" x="{x + 1:.2f}" y="15" width="1.8" height="14" fill="{RGREEN}" filter="url(#glow)"/></g>')
    return svg_doc(W, H, body, css, [], "ls --pinned", GLOW)


# ------------------------------------------------------------------ a pinned repo: look 5's row in look 1's plaster
def row(i, p):
    """Reveal, once, done inside ~1s: the card opens left to right (clip, so corners stay round), the name resolves
    from letters into place, the description types itself; rows cascade 100ms apart. Reduced motion shows the end state."""
    import random as _r
    W, H = 480, 91
    t0 = 0.12 + i * 0.10
    nx = 22
    cw = 11 * DMW
    rng = _r.Random(40 + i)
    ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    css = []
    # 1. the whole row opens left to right; everything inside is clipped to it, so nothing shows outside the card
    clip_from, clip_to = "inset(0 100% 0 0 round 12px 0 0 12px)", "inset(0 0 0 0 round 12px 0 0 12px)"  # square leading edge
    css.append(f"@keyframes rv{{from{{clip-path:{clip_from};-webkit-clip-path:{clip_from}}}to{{clip-path:{clip_to};-webkit-clip-path:{clip_to}}}}}"
               f".rv{{animation:rv .3s cubic-bezier(.2,.8,.2,1) {t0:.2f}s both}}")
    # 2. the name resolves left to right out of plain letters
    name = p["name"]
    n = 7
    frames = []
    for k in range(n):
        fixed = int(k / n * len(name))
        frames.append(name[:fixed] + "".join(c if c in "- " else rng.choice(ALNUM) for c in name[fixed:]))
    frames.append(name)
    fstart, step = t0 + 0.08, 0.035
    total = fstart + len(frames) * step + 0.01
    names = ""
    for k, f in enumerate(frames):
        s_, e_ = fstart + k * step, fstart + (k + 1) * step
        last = k == len(frames) - 1
        if last:
            kf = f"0%{{opacity:0}}{100 * s_ / total:.2f}%{{opacity:1}}100%{{opacity:1}}"
        elif k == 0:
            kf = f"0%{{opacity:1}}{100 * e_ / total:.2f}%{{opacity:0}}100%{{opacity:0}}"
        else:
            kf = f"0%{{opacity:0}}{100 * s_ / total:.2f}%{{opacity:1}}{100 * e_ / total:.2f}%{{opacity:0}}100%{{opacity:0}}"
        css.append(f"@keyframes n{k}{{{kf}}}.n{k}{{opacity:{1 if last else 0};animation:n{k} {total:.2f}s step-end both}}")
        names += f'<g class="n{k}">' + dm(nx, 37, f, size=22, fill=INK) + '</g>'
    # 3. the description types itself, line after line (no cursor: at this speed it only flickers)
    lines = wrap_text(p["desc"], 54)[:2]
    desc, t = "", t0 + 0.2
    for j, line in enumerate(lines):
        y = 61 + j * 17
        w = len(line) * cw
        dur = round(max(.08, len(line) * 0.0035), 2)
        # end state reached at 97% so frame rounding can never leave the last letter covered
        css.append(f"@keyframes ty{j}{{0%{{transform:scaleX(1)}}97%,100%{{transform:scaleX(0)}}}}"
                   f".ty{j}{{transform:scaleX(0);transform-origin:{nx + w + 2:.1f}px 0;animation:ty{j} {dur:.2f}s steps({len(line)},end) {t:.2f}s both}}")
        desc += (dm(nx, y, line, fill=UM) +
                 f'<rect class="ty{j}" x="{nx - 1}" y="{y - 12}" width="{w + 3:.1f}" height="16" fill="{PLASTER}"/>')
        t += dur + 0.02
    # 4. the labels settle with the text
    css.append(f"@keyframes dg{{from{{opacity:0}}to{{opacity:1}}}}.dg{{animation:dg .03s linear {t0 + 0.19:.2f}s both}}")
    css.append(f"@keyframes fi{{from{{opacity:0}}to{{opacity:1}}}}.fi{{animation:fi .2s ease-out {t0 + 0.15:.2f}s both}}")
    lang_x = nx + len(name) * 22 * DMW + 12
    fx = ""
    if p.get("mouse"):
        fcss, fx = mouse_fx(W, H, p["mouse"]["desk"], delay=t0 + 0.5)
        css.append(fcss)
    elif p.get("icon"):
        fcss, fx = pin_icon(p["icon"], *p["icon_at"][0], delay=t0 + 0.88)
        css.append(fcss)
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>' + fx
            + names +
            f'<g class="fi">' + dm(f"{lang_x:.1f}", 36, p["lang"], fill=UM) + dm(W - 18, 32, "pinned", fill=UM, anchor="end") + '</g>'
            + f'<g class="dg">{desc}</g></g>')
    return svg_doc(W, H, body, "".join(css), [], f'{p["name"]}: {p["desc"]}')


# ------------------------------------------------------------------ the bio, on the same plaster
QUOTE = "A jack of all trades is a master of none, but oftentimes better than a master of one."
BIO = ("I design the interface, build the engine underneath, train the model that makes it think "
       "and wire the circuit it runs on. IIT Bhubaneswar, class of ’26. Based in Bengaluru, always mid-build.")


def about():
    W = 880
    FS, lh = 15, 25
    per = int((W - 56) / (FS * DMW))
    qlines = ["A jack of all trades is a master of none,", "but oftentimes better than a master of one."]  # break at the comma, no widow
    blines = wrap_text(BIO, per)
    neon = f' stroke="{INK}" stroke-width="1.1" paint-order="stroke" stroke-linejoin="round"'
    y_cmd, y_h = 46, 92
    y = y_h + 40
    body = (f'<text x="28" y="{y_cmd}" font-family="{FAMILY["DM"]}" font-size="{FS}" fill="{RGREEN}"{neon}>$</text>'
            + dm(28 + 2 * FS * DMW, y_cmd, "cat about.md", size=FS, fill=UM) +
            dm(28, y_h, "A polymath.", size=22, fill=INK))
    # the quote, set as a markdown blockquote
    for k, l in enumerate(qlines):
        body += dm(28, y, ">", size=FS, fill=UM) + dm(28 + 2 * FS * DMW, y, l, size=FS, fill=INK)
        y += lh
    y += 12
    for l in blines:
        body += dm(28, y, l, size=FS, fill=INK)
        y += lh
    H = y - lh + 34
    # desktop only: the robot flies through the open sky right of the heading and the two quote lines
    bcss, bdefs, bot = robot_fx() if ABOUT_ROBOT else ("", "", "")
    body = f'<rect width="{W}" height="{H}" rx="18" fill="{PLASTER}"/>' + body + bot
    return svg_doc(W, H, body, bcss, [], "A polymath. " + QUOTE + " " + BIO, bdefs)


def link_chip(label):
    W, H = 220, 48
    FS = 15
    tw = len(label) * FS * DMW
    x = (W - tw - 18) / 2
    body = (f'<rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>'
            + dm(f"{x:.1f}", 29.5, label, size=FS, fill=INK) +
            arrow_ne(x + tw + 8, 18, 10, RRED, 1.6))
    return svg_doc(W, H, body, "", [], label)
