"""The mix: look 1's plaster-and-ink palette and round medallion, look 5's terminal structure,
set in Departure Mono, with radium red and radium green as the only accents. No stats."""
import os
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "mix")  # the first, desktop-only take
DMW = 350 / 550                     # Departure Mono advance, in em
P2, P3 = "#DCD6C6", "#CDC6B3"       # plaster tone steps (look 1)
UM = "#5E584C"                      # umber that holds 4.5:1 on plaster
SOFT = "#A9A294"                    # secondary text on ink (6.9:1)
RRED, RGREEN = "#FF2D2D", "#39FF14"  # radium red, radium green
LINKEDIN = "https://www.linkedin.com/in/m-sree-ganesh/"  # from the portfolio's Send word section

PINS = [  # the four repos Boss chose for his pinned rows (18 Nov 2026), descriptions from each repo's About and README
    dict(key="convmog", name="convmog", lang="Swift", color=RRED,
         desc="Shift-drag any file on your Mac and a glass wheel of formats appears. Drop to convert, locally."),
    dict(key="bloomtype", name="BloomType", lang="HTML", color=RRED,
         desc="Type a word. A garden grows around it, then export it as a looping video, PNGs or an embed."),
    dict(key="chandrayaan", name="chandrayaan-anatomy", lang="three.js", color=RGREEN,
         desc="Chandrayaan 1, 2 and 3 and their rockets in 3D: take them apart, fire the engines, land Vikram."),
    dict(key="voicetomind", name="voice-to-mind", repo="voice-to-mind-end-to-end-speech-analysis", lang="Python", color=RGREEN,
         desc="Speak. Whisper transcribes, T5 fixes the grammar, DistilBERT reads your mental state, and it talks back."),
]

from boot import glitch_css, cursor

GLITCH_EVERY = 6  # seconds between the portrait's glitches (was 9)
ENG_KEEP = 0.82  # the round frame shows the top 80.4% of the engraving; the rest is clipped away, so it isn't shipped
GLOW = ('<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.2" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def dm(x, y, s, size=11, fill=INK, anchor="start"):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x}" y="{y}" font-family="{FAMILY["DM"]}" font-size="{size}" fill="{fill}"{a} xml:space="preserve">{esc(s)}</text>'


def nudge(cls, delay):
    return (f"@keyframes {cls}{{0%,84%,100%{{transform:translate(0,0)}}88%{{transform:translate(3px,-3px)}}92%{{transform:translate(0,0)}}}}"
            f".{cls}{{animation:{cls} 6s ease-in-out {delay:.1f}s infinite}}")


def traffic(y=22, x=24, step=17, r=5.5):
    cols = [(RRED, INK), (P3, None), (RGREEN, INK)]
    return "".join(f'<circle cx="{x + i * step}" cy="{y}" r="{r}" fill="{c}"' + (f' stroke="{s}" stroke-width=".8"' if s else "") + "/>"
                   for i, (c, s) in enumerate(cols))


# ------------------------------------------------------------------ the portrait: look 1's card, round, in a terminal window
def portrait():
    W, H = 440, 600
    cx, cy, r = 220, 263, 154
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
    # 28px rhythm: 28 under the title bar, 28 under the ring, 28 at the foot; the output sits a breath below its prompt
    lh, ty = 24, 494
    out_y = ty + 30
    neon = f' stroke="{INK}" stroke-width="1.1" paint-order="stroke" stroke-linejoin="round"'
    term = (f'<text x="28" y="{ty}" font-family="{FAMILY["DM"]}" font-size="{FS}" fill="{RGREEN}"{neon}>$</text>'
            + dm(28 + 2 * FS * DMW, ty, "whoami", size=FS, fill=INK) +
            dm(28, out_y, "M. Sree Ganesh", size=FS, fill=INK) +
            dm(28, out_y + lh, "polymath, designer, tokenmaxxer", size=FS, fill=UM) +
            dm(28, out_y + 2 * lh, "iit bhubaneswar ’26 · bengaluru", size=FS, fill=UM) +
            cursor(28 + 31 * FS * DMW + 3, out_y + 2 * lh, FS, "cur"))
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
    # 4. the labels and the arrow settle with the text; the arrow nudges now and then afterwards
    css.append(f"@keyframes dg{{from{{opacity:0}}to{{opacity:1}}}}.dg{{animation:dg .03s linear {t0 + 0.19:.2f}s both}}")
    css.append(f"@keyframes fi{{from{{opacity:0}}to{{opacity:1}}}}.fi{{animation:fi .2s ease-out {t0 + 0.15:.2f}s both}}")
    lang_x = nx + len(name) * 22 * DMW + 12
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>'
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
    body = f'<rect width="{W}" height="{H}" rx="18" fill="{PLASTER}"/>' + body
    return svg_doc(W, H, body, "", [], "A polymath. " + QUOTE + " " + BIO)


def link_chip(label):
    W, H = 220, 48
    FS = 15
    tw = len(label) * FS * DMW
    x = (W - tw - 18) / 2
    body = (f'<rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>'
            + dm(f"{x:.1f}", 29.5, label, size=FS, fill=INK) +
            arrow_ne(x + tw + 8, 18, 10, RRED, 1.6))
    return svg_doc(W, H, body, "", [], label)


def readme():
    lines = ["<!-- built from the Portrait section of https://msreeganesh.netlify.app -->", "", "<p>",
             f'<a href="{SITE}"><img align="left" width="38%" src="assets/portrait.svg" '
             f'alt="M. Sree Ganesh, an engraved portrait tagged @MSreeGanesh, aka Mr.Robot"></a>',
             f'<a href="{GH}?tab=repositories"><img width="58%" src="assets/header.svg" alt="ls --pinned"></a><br>']
    for i, p in enumerate(PINS):
        br = "<br>" if i < len(PINS) - 1 else ""
        lines.append(f'<a href="{GH}/{p["name"]}"><img width="58%" src="assets/{i + 1}-{p["key"]}.svg" '
                     f'alt="{esc(p["name"])}: {esc(p["desc"])}"></a>{br}')
    lines += ["</p>", "",
              f'<p><a href="{SITE}"><img width="100%" src="assets/about.svg" alt="A polymath. {esc(QUOTE)} {esc(BIO)}"></a></p>', "",
              f'<p><a href="{SITE}"><img width="26%" src="assets/link-portfolio.svg" alt="Portfolio"></a> '
              f'<a href="{LINKEDIN}"><img width="26%" src="assets/link-linkedin.svg" alt="LinkedIn"></a> '
              f'<a href="{GH}?tab=repositories"><img width="26%" src="assets/link-repos.svg" alt="All repositories"></a></p>', ""]
    return "\n".join(lines)


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    files = {"portrait.svg": portrait(), "header.svg": header()}
    for i, p in enumerate(PINS):
        files[f"{i + 1}-{p['key']}.svg"] = row(i, p)
    files["about.svg"] = about()
    files["link-portfolio.svg"] = link_chip("Portfolio")
    files["link-linkedin.svg"] = link_chip("LinkedIn")
    files["link-repos.svg"] = link_chip("All repositories")
    total = 0
    for n, s in files.items():
        open(f"{OUT}/assets/{n}", "w").write(s)
        total += len(s.encode())
    open(f"{OUT}/README.md", "w").write(readme())
    print(len(files), "svgs", total // 1024, "KB")


if __name__ == "__main__":
    main()
