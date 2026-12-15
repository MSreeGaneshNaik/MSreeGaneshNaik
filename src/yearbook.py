"""The yearbook section, under the certifications: an ink `open 2026-Yearbook-IITBBS` bar (it opens the repo),
then the yearbook's hero, the animated card at the top of its own README, on a plaster mat like a certificate's
(it opens the live site), with a caption under it.

The hero (`yearbook/hero.svg`, from the yearbook repo's docs/readme/) is placed inside the card as a nested SVG, so
its own motion plays: the words rise, the leather book rises out of the mist, the icons float. Its corners are
rounded to the certificates' 6 units so the two sections match. Desktop: the card spans two certificate columns,
at the certificates' scale (624 units for 300), so its caption reads at the same size as theirs.
Phone: a full-width card with the title and a wrapped caption, sized like the phone certificates.
The card opens left to right like the certificates; reduced motion shows everything still.
"""
import os, re
import certs as C
from common import HERE, INK, PLASTER, wrap_text, svg_doc
from mix import DMW, UM, dm

REPO = "https://github.com/MSreeGaneshNaik/2026-Yearbook-IITBBS"
SITE = "https://msreeganeshnaik.github.io/2026-Yearbook-IITBBS/"
CMD = "open 2026-Yearbook-IITBBS"
HERO = os.path.join(HERE, "yearbook", "hero.svg")
TITLE = "yearbook 2026"
LINE = "the b.tech yearbook of iit bhubaneswar’s class of 2022, bound as a website"
ALT = "Yearbook 2026: the B.Tech yearbook of IIT Bhubaneswar's Class of 2022, bound as a website. Opens the yearbook."
HW, HH = 1280, 720  # the hero's own size


def header():
    return C.bar(800, 44, 11, 18, CMD)


def m_header():
    return C.bar(360, 40, 12.5, 16, CMD)


def _hero(x, y, w, r):
    """The hero as (css, markup) at x, y, w units wide, its corners rounded to r units (36 of its own at 1280)."""
    s = open(HERO).read()
    css = re.search(r"<style>(.*?)</style>", s, re.S).group(1)
    s = s.replace(f"<style>{css}</style>", "", 1)
    k = HW / w
    for old, new in (('<rect width="1280" height="720" rx="36"/>', f'<rect width="1280" height="720" rx="{r * k:.1f}"/>'),
                     ('width="1279" height="719" rx="35.5"', f'width="1279" height="719" rx="{r * k - .5:.1f}"')):
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    s = re.sub(r"^<svg[^>]*>", f'<svg x="{x}" y="{y}" width="{w}" height="{w * HH / HW:.2f}" viewBox="0 0 {HW} {HH}">', s)
    return css, s


def desk():
    W, mat = 624, 10
    iw = W - 2 * mat
    ih = iw * HH / HW
    cap_y = mat + ih + 25  # the certificates' caption sits 25 units under the image, in 12.5-unit type
    fs, lh = 12.5, 18
    lines = wrap_text(LINE, int((iw - 6) / (fs * DMW)))
    H = round(cap_y + lh * len(lines) + 14)
    t0, css = C._open(0)
    hcss, hero = _hero(mat, mat, iw, 6)
    text = dm(mat + 3, f"{cap_y:.1f}", TITLE, size=fs, fill=INK)
    for j, line in enumerate(lines):
        text += dm(mat + 3, f"{cap_y + lh * (j + 1):.1f}", line, size=fs, fill=UM)
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>' + hero +
            '<g class="fi">' + text + '</g></g>')
    return svg_doc(W, H, body, "".join(css) + hcss, [], ALT)


def mobile():
    W, mat = 360, 12
    iw = W - 2 * mat
    ih = iw * HH / HW
    lines = wrap_text(LINE, int((W - 2 * (mat + 3)) / (12 * DMW)))
    y0 = mat + ih + 26
    H = round(y0 + 19 * len(lines) + 16)
    t0, css = C._open(0)
    hcss, hero = _hero(mat, mat, iw, 6)
    text = dm(mat + 3, f"{y0:.1f}", TITLE, size=13.5, fill=INK)
    for j, line in enumerate(lines):
        text += dm(mat + 3, f"{y0 + 19 * (j + 1):.1f}", line, size=12, fill=UM)
    body = (f'<g class="rv"><rect width="{W}" height="{H}" rx="12" fill="{PLASTER}"/>' + hero +
            '<g class="fi">' + text + '</g></g>')
    return svg_doc(W, H, body, "".join(css) + hcss, [], ALT)
