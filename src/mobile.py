"""The profile README, desktop and phone.

GitHub strips CSS from READMEs but keeps <picture>/<source media>. Every element is written twice:
the desktop version (floats, same look as before) and a phone version (full-width cards with larger type).
Below 1012px of viewport (GitHub's own breakpoint) the desktop pieces swap to a 2000x1 transparent sliver,
and the phone pieces swap in; above it, the reverse. Floats keep the hidden pieces from leaving blank lines.
"""
import os, re
import mix
import certs as C
import skills as S
import yearbook as Y
from mix import (mouse_fx, pin_icon, PINS, QUOTE, BIO, LINKEDIN, DMW, P2, UM, SOFT, RRED, RGREEN, GLOW, dm, traffic,
                 portrait, header, row, about, link_chip)
from common import (INK, PLASTER, FAMILY, GH, SITE, esc, svg_doc, engraving, ring, chip, arrow_ne, wrap_text)
from boot import glitch_css, cursor

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the repo root: writes readme.md and assets/
# Asset URLs are pinned to the commit that holds them (ASSET_REF), so a push shows up at once: a commit's files never
# change, so no browser or CDN can serve an older copy. Publish in two commits: the assets, then the readme pointing at
# that commit (see README.md here). Without ASSET_REF the URLs follow main.
REF = os.environ.get("ASSET_REF", "main")
RAW = f"https://raw.githubusercontent.com/MSreeGaneshNaik/MSreeGaneshNaik/{REF}/assets/"
MQ = "(max-width: 1011px)"
P_PCT, C_PCT = "36.5%", "26%"
CERT_PCT = "29.6%"  # three mini certificates and their 20px float padding fit down to the 563px column at 1012
CERT_HEAD_PCT = "93.8%"  # the bar spans a row of three (3 x 29.6% + 40px) at 1280; a few px short at 1012
CERTS_PAGE = LINKEDIN + "details/certifications/"
CERT_HEAD_GAP, CERT_GAP = 40, 24.4  # units above the bar, gutter above each card (20px at 1280)
M_CERT_HEAD_GAP = 24
# the yearbook runs the whole width like the about card: its bar and card are plain 100% images, one line apart
# (a <br>), each a single <picture> that swaps to its phone version, so no hidden piece leaves a blank line.
# Above the bar, the same 40 units as above the certifications bar (24 on a phone); between bar and card the
# certificates' gutter, less the few px GitHub's line box already leaves under an inline image (LINE_GAP)
LINE_GAP = 6  # px under an inline image in GitHub's 16px/1.5 paragraph, measured
YB_HEAD_GAP, M_YB_HEAD_GAP = 40, 24
# the desktop pinned column floats right, flush with the about card, beside the inline portrait; GitHub's 20px float
# padding is the gap between them. It is drawn three times, each sized so that gap is exactly 20px at the narrowest
# README column of a band of desktop widths (the column is c = min(viewport width - 449, 846) px); a browser shows
# one set and the others shrink to slivers. Widest first, so no sliver lands beside the portrait.
PINNED_SETS = [  # file suffix, width, narrowest column in its band, media queries that hide it
    ("", "61.1%", 846, ["(max-width: 1294.98px)"]),
    ("-1150", "60.6%", 701, ["(min-width: 1295px)", "(max-width: 1149.98px)"]),
    ("-1012", "59.8%", 563, ["(min-width: 1150px)", MQ]),
]
ROW_GAP = 4.715  # units above each desktop row


def pinned_w(pct):
    """Units wide to draw the pinned column at pct of the README column, so it (a 44-unit bar and four 91-unit rows)
    ends level with the 440x600 portrait."""
    return round((44 + 4 * (91 + ROW_GAP)) * float(pct[:-1]) / (600 / 440 * float(P_PCT[:-1])), 2)


def _vb(svg):
    m = re.search(r'width="([\d.]+)" height="([\d.]+)" viewBox="(-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+)"', svg)
    return m, float(m.group(1)), float(m.group(2)), float(m.group(4))


def pad_top(svg, g):
    """Add g units of transparent space above an svg document (viewBox shift, nothing inside moves)."""
    m, w, h, y0 = _vb(svg)
    return svg.replace(m.group(0), f'width="{w:g}" height="{h + g:g}" viewBox="0 {y0 - g:g} {w:g} {h + g:g}"', 1)


def pad_bottom(svg, g):
    m, w, h, y0 = _vb(svg)
    return svg.replace(m.group(0), f'width="{w:g}" height="{h + g:g}" viewBox="0 {y0:g} {w:g} {h + g:g}"', 1)


RULE = "#8b949e"


def hairline(svg, y, x0, x1, uid):
    """Insert a faint partition line at user-space y, from x0 to x1 (non-scaling 1px stroke, fades at both ends)."""
    g = (f'<linearGradient id="hl{uid}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">'
         f'<stop offset="0" stop-color="{RULE}" stop-opacity="0"/><stop offset=".18" stop-color="{RULE}" stop-opacity=".42"/>'
         f'<stop offset=".82" stop-color="{RULE}" stop-opacity=".42"/><stop offset="1" stop-color="{RULE}" stop-opacity="0"/></linearGradient>')
    line = (f'<line x1="{x0}" y1="{y:.2f}" x2="{x1}" y2="{y:.2f}" stroke="url(#hl{uid})" stroke-width="1" '
            f'vector-effect="non-scaling-stroke" shape-rendering="crispEdges"/>')
    svg = svg.replace("<defs>", "<defs>" + g, 1)
    return svg[: svg.rfind("</svg>")] + line + "</svg>"


NONE = '<svg xmlns="http://www.w3.org/2000/svg" width="2000" height="1" viewBox="0 0 2000 1"/>'


# ------------------------------------------------------------------ phone: the portrait card, re-set for a 300-400px column
def m_portrait():
    W = 360
    bar = 40
    r = 118
    rr, rfs = 141, 11.5
    cx, cy = W / 2, bar + 24 + rr + rfs
    FS = 14.5
    href, (iw, ih) = engraving(600, q=64, aq=70, keep=mix.ENG_KEEP)
    dw = 2 * r * 0.95
    k = dw / 720
    x0, y0 = cx - dw / 2, cy - r + 8 * r / 154
    dot_x, dot_y = round(x0 + 435 * k), round(y0 + 462 * k)
    rtext = "M. SREE GANESH · ANNO MMXXVI · BENGALVRV · IIT BHVBANESWAR · INGENIO ET ARTE · POLYMATH · DESIGNER · TOKENMAXXER · "
    rcss, rpath, rbody = ring(cx, cy, rr, text=rtext, repeat=1, fs=rfs, fam="DM", weight=400, fill=INK, spin=70)
    ccss, cbody = chip(dot_x, dot_y, a="@MSreeGanesh", fam="DM", adv=DMW, fs=13.5, pad=10, hpad=14, bg="rgba(26,23,18,.94)", fg=PLASTER,
                       dot_fill=PLASTER, dot_ring="rgba(26,23,18,.85)", ping_color=RRED, rx=3, left=70)
    css = (rcss + ccss +
           glitch_css(mix.GLITCH_EVERY, 0, (-7, 4), (6, -3)) +
           "@keyframes cur{0%{opacity:1}16.6%{opacity:0}33.3%{opacity:1}50%{opacity:0}66.6%{opacity:1}83.3%,100%{opacity:0}}"
           ".cur{opacity:0;animation:cur 2.1s step-end .1s forwards}")
    s = r / 154
    ty = cy + rr + rfs + 34
    lh = 23
    out_y = ty + 28
    H = out_y + 3 * lh + 26
    defs = (f'<radialGradient id="ov" cx="50%" cy="36%" r="64%"><stop offset=".3" stop-color="#EFE9DC"/><stop offset="1" stop-color="#DCD4C1"/></radialGradient>'
            f'<filter id="sh" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>'
            f'<filter id="rad" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 .22  0 0 0 0 1  0 0 0 0 .08  0 0 0 1 0"/></filter>'
            + GLOW +
            f'<image id="eimg" x="{x0:.1f}" y="{y0:.1f}" width="{dw:.1f}" height="{dw * ih / iw:.2f}" href="{href}"/>'
            f'<clipPath id="cc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
            f'<clipPath id="b1"><rect x="0" y="{cy - 62 * s:.1f}" width="{W}" height="{22 * s:.1f}"/></clipPath>'
            f'<clipPath id="b2"><rect x="0" y="{cy + 34 * s:.1f}" width="{W}" height="{13 * s:.1f}"/></clipPath>{rpath}')
    neon = f' stroke="{INK}" stroke-width="1.1" paint-order="stroke" stroke-linejoin="round"'
    tx = 22
    term = (f'<text x="{tx}" y="{ty:.1f}" font-family="{FAMILY["DM"]}" font-size="{FS}" fill="{RGREEN}"{neon}>$</text>'
            + dm(f"{tx + 2 * FS * DMW:.1f}", f"{ty:.1f}", "whoami", size=FS, fill=INK) +
            dm(tx, f"{out_y:.1f}", "M. Sree Ganesh", size=FS, fill=INK) +
            dm(tx, f"{out_y + lh:.1f}", "polymath, designer,", size=FS, fill=UM) +
            dm(tx, f"{out_y + 2 * lh:.1f}", "tokenmaxxer, homo prompter", size=FS, fill=UM) +
            dm(tx, f"{out_y + 3 * lh:.1f}", "iit bhubaneswar ’26 · bengaluru", size=FS, fill=UM) +
            cursor(tx + 31 * FS * DMW + 3, out_y + 3 * lh, FS, "cur"))
    body = (f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="{PLASTER}"/>'
            f'<rect width="{W}" height="{bar}" fill="{P2}"/></g>' + traffic(y=bar / 2, x=22, step=16, r=5)
            + dm(W / 2, bar / 2 + 4.5, "portrait.svg", size=13, fill=UM, anchor="middle") +
            f'<ellipse cx="{cx}" cy="{cy + r - 2:.1f}" rx="{108 * s:.1f}" ry="11" fill="rgba(26,23,18,.3)" filter="url(#sh)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 6}" fill="{PLASTER}" stroke="rgba(26,23,18,.5)" stroke-width="1.2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#ov)" stroke="rgba(26,23,18,.5)" stroke-width="1.2"/>'
            f'<g clip-path="url(#cc)"><use href="#eimg"/>'
            f'<g clip-path="url(#b1)"><use class="g1" href="#eimg" filter="url(#rad)"/></g>'
            f'<g clip-path="url(#b2)"><use class="g2" href="#eimg"/></g></g>'
            + rbody + cbody + term)
    return svg_doc(W, round(H), body, css, "M. Sree Ganesh, aka Mr.Robot: an engraved portrait in a round medallion", defs)


# ------------------------------------------------------------------ phone: the ink header
def m_header():
    W, H = 360, 40
    fs = 12.5
    cw = fs * DMW
    parts = [("msgn@github", RGREEN), (":", SOFT), ("~", PLASTER), ("$ ", SOFT)]
    cmd = "ls --pinned"
    spans, x = "", 16
    for s, c in parts:
        spans += f'<tspan fill="{c}">{esc(s)}</tspan>'
        x += len(s) * cw
    css = (f"@keyframes ty{{0%{{transform:translateX(0)}}97%,100%{{transform:translateX({len(cmd) * cw:.2f}px)}}}}"
           f".ty{{transform:translateX({len(cmd) * cw:.2f}px);animation:ty .35s steps({len(cmd)},end) .05s both}}"
           f"@keyframes cur{{50%{{opacity:0}}}}.cur{{animation:cur 1.05s step-end .5s infinite}}")
    body = (f'<rect width="{W}" height="{H}" rx="10" fill="{INK}"/>'
            f'<text x="16" y="24.5" font-family="{FAMILY["DM"]}" font-size="{fs}" xml:space="preserve">{spans}<tspan fill="{PLASTER}">{cmd}</tspan></text>'
            f'<g class="ty"><rect x="{x:.2f}" y="9" width="{len(cmd) * cw + 3:.2f}" height="22" fill="{INK}"/>'
            f'<rect class="cur" x="{x + 1:.2f}" y="13" width="2" height="15" fill="{RGREEN}" filter="url(#glow)"/></g>')
    return svg_doc(W, H, body, css, "ls --pinned", GLOW)


# ------------------------------------------------------------------ phone: a pinned repo, same reveal, type sized for a phone
def m_row(i, p):
    import random as _r
    W, H = 360, 144
    t0 = 0.12 + i * 0.10
    nx, NS, DS = 20, 21, 13.5
    cw = DS * DMW
    rng = _r.Random(40 + i)
    ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    css = []
    clip_from, clip_to = "inset(0 100% 0 0 round 12px 0 0 12px)", "inset(0 0 0 0 round 12px 0 0 12px)"
    css.append(f"@keyframes rv{{from{{clip-path:{clip_from};-webkit-clip-path:{clip_from}}}to{{clip-path:{clip_to};-webkit-clip-path:{clip_to}}}}}"
               f".rv{{animation:rv .3s cubic-bezier(.2,.8,.2,1) {t0:.2f}s both}}")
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
        names += f'<g class="n{k}">' + dm(nx, 38, f, size=NS, fill=INK) + '</g>'
    lines = wrap_text(p["desc"], int((W - 2 * nx) / cw))[:3]
    desc, t = "", t0 + 0.2
    for j, line in enumerate(lines):
        y = 88 + j * 19.5
        w = len(line) * cw
        dur = round(max(.08, len(line) * 0.0035), 2)
        css.append(f"@keyframes ty{j}{{0%{{transform:scaleX(1)}}97%,100%{{transform:scaleX(0)}}}}"
                   f".ty{j}{{transform:scaleX(0);transform-origin:{nx + w + 2:.1f}px 0;animation:ty{j} {dur:.2f}s steps({len(line)},end) {t:.2f}s both}}")
        desc += (dm(nx, f"{y:.1f}", line, size=DS, fill=UM) +
                 f'<rect class="ty{j}" x="{nx - 1}" y="{y - 13:.1f}" width="{w + 3:.1f}" height="18" fill="{PLASTER}"/>')
        t += dur + 0.02
    css.append(f"@keyframes dg{{from{{opacity:0}}to{{opacity:1}}}}.dg{{animation:dg .03s linear {t0 + 0.19:.2f}s both}}")
    css.append(f"@keyframes fi{{from{{opacity:0}}to{{opacity:1}}}}.fi{{animation:fi .2s ease-out {t0 + 0.15:.2f}s both}}")
    meta = f'{p["lang"]} · pinned'
    fx = ""
    if p.get("mouse"):
        fcss, fx = mouse_fx(W, H, p["mouse"]["phone"], delay=t0 + 0.5)
        css.append(fcss)
    elif p.get("icon"):
        fcss, fx = pin_icon(p["icon"], *p["icon_at"][1], delay=t0 + 0.88)
        css.append(fcss)
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>' + fx
            + names +
            f'<g class="fi">' + dm(nx, 61, meta, size=12.5, fill=UM) + '</g>'
            + f'<g class="dg">{desc}</g></g>')
    return svg_doc(W, H, body, "".join(css), f'{p["name"]}: {p["desc"]}')


# ------------------------------------------------------------------ phone: cat about.md
def m_about():
    W = 360
    FS, lh = 14, 22
    per = int((W - 44) / (FS * DMW))
    qlines = ["A jack of all trades", "is a master of none,", "but oftentimes better", "than a master of one."]
    blines = wrap_text(BIO, per)
    neon = f' stroke="{INK}" stroke-width="1.1" paint-order="stroke" stroke-linejoin="round"'
    x = 22
    y_cmd, y_h = 40, 80
    y = y_h + 36
    body = (f'<text x="{x}" y="{y_cmd}" font-family="{FAMILY["DM"]}" font-size="{FS}" fill="{RGREEN}"{neon}>$</text>'
            + dm(f"{x + 2 * FS * DMW:.1f}", y_cmd, "cat about.md", size=FS, fill=UM) +
            dm(x, y_h, "A polymath.", size=21, fill=INK))
    for l in qlines:
        body += dm(x, y, ">", size=FS, fill=UM) + dm(f"{x + 2 * FS * DMW:.1f}", y, l, size=FS, fill=INK)
        y += lh
    y += 12
    for l in blines:
        body += dm(x, y, l, size=FS, fill=INK)
        y += lh
    H = y - lh + 30
    body = f'<rect width="{W}" height="{H}" rx="16" fill="{PLASTER}"/>' + body
    return svg_doc(W, H, body, "", "A polymath. " + QUOTE + " " + BIO)


def m_chip(label):
    W, H = 360, 52
    FS = 16
    tw = len(label) * FS * DMW
    x = (W - tw - 20) / 2
    body = (f'<rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>'
            + dm(f"{x:.1f}", 32, label, size=FS, fill=INK) +
            arrow_ne(x + tw + 9, 20, 11, RRED, 1.7))
    return svg_doc(W, H, body, "", label)


# ------------------------------------------------------------------ the README
def pic(desk_src, mob_src, width, align, alt):
    """One element: desktop image by default, swapped below the breakpoint."""
    a = f' align="{align}"' if align else ""
    return (f'<picture><source media="{MQ}" srcset="{RAW}{mob_src}">'
            f'<img{a} width="{width}" src="{RAW}{desk_src}" alt="{alt}"></picture>')


def pic_hidden(src, hide, width, align, alt):
    """A desktop image that shrinks to a sliver wherever one of the hide media queries matches."""
    srcs = "".join(f'<source media="{q}" srcset="{RAW}none.svg">' for q in hide)
    return f'<picture>{srcs}<img align="{align}" width="{width}" src="{RAW}{src}" alt="{alt}"></picture>'


def readme():
    L = ["<!-- built from the Portrait section of https://msreeganesh.netlify.app -->",
         "<!-- desktop and phone: each piece is a <picture>; below 1012px the desktop pieces become a 1px sliver and the phone pieces appear -->",
         "", "<p>"]
    port_alt = "M. Sree Ganesh, an engraved portrait tagged @MSreeGanesh, aka Mr.Robot"
    # phone: full-width floats, invisible on desktop; first, so on a desktop they sit as slivers above everything
    L.append(f'<a href="{SITE}">' + pic("none.svg", "m-portrait.svg", "100%", "right", port_alt) + '</a>')
    L.append(f'<a href="{GH}?tab=repositories">' + pic("none.svg", "m-header.svg", "100%", "right", "ls --pinned") + '</a>')
    for i, p in enumerate(PINS):
        L.append(f'<a href="{GH}/{p["name"]}">' + pic("none.svg", f"m-{i + 1}-{p['key']}.svg", "100%", "right",
                                                                  f'{esc(p["name"])}: {esc(p["desc"])}') + '</a>')
    # desktop: the pinned column floats right, flush with the about card's right edge (a right float's 20px padding
    # sits on its left, in the gutter), and the portrait is inline beside it, flush left with no padding
    for sfx, pct, _, hide in PINNED_SETS:
        L.append(f'<a href="{GH}?tab=repositories">' + pic_hidden(f"header{sfx}.svg", hide, pct, "right", "ls --pinned") + '</a>')
        for i, p in enumerate(PINS):
            L.append(f'<a href="{GH}/{p["name"]}">' + pic_hidden(f"{i + 1}-{p['key']}{sfx}.svg", hide, pct, "right",
                                                                             f'{esc(p["name"])}: {esc(p["desc"])}') + '</a>')
    L.append(f'<a href="{SITE}">' + pic("portrait.svg", "none.svg", P_PCT, None, port_alt) + '</a><br>')
    # the about card starts the next line, one line gap under the portrait; the links follow it in the same paragraph
    L.append(f'<a href="{SITE}">' + pic("about.svg", "m-about.svg", "100%", None, f"A polymath. {esc(QUOTE)} {esc(BIO)}") + '</a>')
    chips = [("Portfolio", SITE, "link-portfolio.svg", "m-link-portfolio.svg"),
             ("LinkedIn", LINKEDIN, "link-linkedin.svg", "m-link-linkedin.svg"),
             ("All repositories", f"{GH}?tab=repositories", "link-repos.svg", "m-link-repos.svg")]
    for label, href, d, m in chips:
        L.append(f'<a href="{href}">' + pic(d, "none.svg", C_PCT, "left", label) + '</a>')
    for label, href, d, m in chips:
        L.append(f'<a href="{href}">' + pic("none.svg", m, "100%", "right", label) + '</a>')
    L += ["</p>", ""]
    certs = C.load()
    if certs:
        # one block, like the hero: desktop floats (bar, then cards two to a row), then the phone's full-width floats
        L.append("<p>")
        L.append(f'<a href="{CERTS_PAGE}">' + pic("cert-header.svg", "none.svg", CERT_HEAD_PCT, "left", C.CMD) + '</a>')
        for i, c in enumerate(certs):
            L.append(f'<a href="{c["url"]}">' + pic(f"{C.slug(i, c)}.svg", "none.svg", CERT_PCT, "left", esc(C.label(c))) + '</a>')
        L.append(f'<a href="{CERTS_PAGE}">' + pic("none.svg", "m-cert-header.svg", "100%", "right", C.CMD) + '</a>')
        for i, c in enumerate(certs):
            L.append(f'<a href="{c["url"]}">' + pic("none.svg", f"m-{C.slug(i, c)}.svg", "100%", "right", esc(C.label(c))) + '</a>')
        L += ["</p>", ""]
    # the Claude skills: full-width pieces one line apart, like the yearbook; the bar and each card open the repo
    L.append("<p>" + f'<a href="{S.SKILLS[0]["url"]}">' + pic("skills-header.svg", "m-skills-header.svg", "100%", None, esc(S.CMD)) + '</a>')
    for s in S.SKILLS:
        L[-1] += "<br>"  # one paragraph down to the yearbook, so the gap above both bars is the same
        L.append(f'<a href="{s["url"]}">' + pic(f"skill-{s['key']}.svg", f"m-skill-{s['key']}.svg", "100%", None, esc(S.label(s))) + '</a>')
    L[-1] += "<br>"
    # the yearbook: its bar opens the repo, its card opens the live site
    L += [f'<a href="{Y.REPO}">' + pic("yb-header.svg", "m-yb-header.svg", "100%", None, Y.CMD) + '</a><br>',
          f'<a href="{Y.SITE}">' + pic("yearbook.svg", "m-yearbook.svg", "100%", None, esc(Y.ALT)) + '</a></p>', ""]
    return "\n".join(L)


def check_fits(col=563):
    """GitHub's narrowest desktop README column is 563px (a 1012px window). A row of floats wider than that wraps
    and breaks the layout without any error, so refuse to build instead. Each float carries 20px of padding."""
    pct = lambda p: float(p.rstrip("%")) / 100
    rows = {"links": [C_PCT] * 3, "certificates": [CERT_PCT] * 3, "certifications bar": [CERT_HEAD_PCT]}
    for name, widths in rows.items():
        need = sum(pct(w) * col + 20 for w in widths)
        assert need <= col, f"{name}: {need:.0f}px of floats in a {col}px column"
    # the portrait is inline (no padding) beside the pinned column, which floats right with 20px of padding on its left
    widths = [pct(w) for _, w, _, _ in PINNED_SETS]
    assert widths == sorted(widths, reverse=True), "pinned sets must run widest first"
    for sfx, w, c, _ in PINNED_SETS:
        need = pct(P_PCT) * c + pct(w) * c + 20
        assert need <= c, f"portrait and pinned{sfx}: {need:.1f}px in a {c}px column"


def main():
    check_fits()
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    files = {"portrait.svg": portrait()}
    for sfx, w, _, _ in PINNED_SETS:
        files[f"header{sfx}.svg"] = header(pinned_w(w))
        for i, p in enumerate(PINS):
            files[f"{i + 1}-{p['key']}{sfx}.svg"] = pad_top(row(i, p, pinned_w(w)), ROW_GAP)
    # desktop: no partition line around the about card; it starts a line under the portrait, so it sits one line gap
    # (6px) below the portrait and the pinned column, and the links sit one line gap below it
    files["about.svg"] = about()
    files["link-portfolio.svg"] = link_chip("Portfolio")
    files["link-linkedin.svg"] = link_chip("LinkedIn")
    files["link-repos.svg"] = link_chip("All repositories")
    files["none.svg"] = NONE
    files["m-portrait.svg"] = pad_bottom(m_portrait(), 10)
    files["m-header.svg"] = hairline(pad_top(pad_bottom(m_header(), 10), 24), -17, 0, 360, "t")
    for i, p in enumerate(PINS):
        # the last row needs no gutter: the hero's hidden desktop portrait leaves a line (about 21px) under it
        files[f"m-{i + 1}-{p['key']}.svg"] = pad_bottom(m_row(i, p), 10 if i + 1 < len(PINS) else 0)
    # phone: like desktop, no line above or below the about card, and a tighter gap there
    files["m-about.svg"] = m_about()
    for lab, n in [("Portfolio", "portfolio"), ("LinkedIn", "linkedin"), ("All repositories", "repos")]:
        files[f"m-link-{n}.svg"] = pad_bottom(m_chip(lab), 8)
    # the links share the about card's paragraph; this keeps the phone's old paragraph gap (16px) above the first one
    files["m-link-portfolio.svg"] = pad_top(files["m-link-portfolio.svg"], 17)
    certs = C.load()
    if certs:
        # no partition line under the links: the about card, its links and the certifications read as one run
        files["cert-header.svg"] = hairline(pad_top(C.header(), CERT_HEAD_GAP), -21, 0, 800, "t")  # a partition opens each section
        files["m-cert-header.svg"] = hairline(pad_top(pad_bottom(C.m_header(), 10), M_CERT_HEAD_GAP), -17, 0, 360, "t")
        for i, c in enumerate(certs):
            files[f"{C.slug(i, c)}.svg"] = pad_top(C.desk(i, c), CERT_GAP)  # same gutter under the bar and between rows
            files[f"m-{C.slug(i, c)}.svg"] = pad_bottom(C.mobile(i, c), 10)
    # gutters in each card's own units: 20px on desktop (a 1014-unit card at 846px), 8.6px on a phone (360 at 308px)
    files["skills-header.svg"] = hairline(pad_top(S.header(), YB_HEAD_GAP), -21, 0, 853, "t")
    files["m-skills-header.svg"] = hairline(pad_top(S.m_header(), M_YB_HEAD_GAP), -17, 0, 360, "t")
    for s in S.SKILLS:
        files[f"skill-{s['key']}.svg"] = pad_top(S.desk(s), (20 - LINE_GAP) * 853 / 846)
        files[f"m-skill-{s['key']}.svg"] = pad_top(S.mobile(s), max(0, (8.6 - LINE_GAP) * 360 / 308))
    files["yb-header.svg"] = hairline(pad_top(Y.header(), YB_HEAD_GAP), -21, 0, 853, "t")
    files["yearbook.svg"] = pad_top(Y.desk(), (20 - LINE_GAP) * 1014 / 846)
    files["m-yb-header.svg"] = hairline(pad_top(Y.m_header(), M_YB_HEAD_GAP), -17, 0, 360, "t")
    files["m-yearbook.svg"] = pad_top(Y.mobile(), max(0, (8.6 - LINE_GAP) * 360 / 308))
    total = 0
    for n, s in files.items():
        open(f"{OUT}/assets/{n}", "w").write(s)
        total += len(s.encode())
    open(f"{OUT}/readme.md", "w").write(readme())
    print(len(files), "files", total // 1024, "KB")


if __name__ == "__main__":
    main()
