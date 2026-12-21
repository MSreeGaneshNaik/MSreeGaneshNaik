"""A flame tree (Delonix regia, the gulmohar) in full bloom, drawn as vectors for the about card's right side.

After VfxSmith's pixel-art "Crimson poinciana tree": an umbrella of scarlet blossom over a fringe of fern-green
leaves, a forked trunk on flared roots, petals drifting down onto a red carpet. Here every part is a vector shape and
all motion is CSS @keyframes, so it plays inside GitHub's <img>:
- the crown sways on the fork, two blossom layers rustle against it, sunlit flowers glint
- petals fall in the wind, tumbling, land and melt into the carpet
Seeded random, so the same source gives the same bytes. Reduced motion leaves it still, in bloom.

tree() draws in its own units: trunk base at (0, 0), the crown about 300 wide and 215 tall. place it with a
translate/scale; transform origins below are in these units.
"""
import math, random

SEED = 33  # VfxSmith's seed for the effect

# blossom, shade to sun; leaves, shade to sun; bark
BLOOM = ["#7A170E", "#9E2213", "#C0301A", "#DA4420", "#EE6128", "#F98536", "#FFA54C", "#FFC373"]
LEAF = ["#244D23", "#326A2C", "#478A36", "#67A843", "#8FC65A"]
BARK, BARK_DK, BARK_LT = "#6A4331", "#45291D", "#94684B"
STAMEN = "#FFE2A3"
FORK = (0, -66)  # the crown sways about the trunk's fork
R = 150  # crown half-width


def f(v):
    s = f"{v:.1f}"
    return "0" if s in ("0.0", "-0.0") else s.rstrip("0").rstrip(".") if "." in s else s


def pts(seq):
    return " ".join(f"{f(x)} {f(y)}" for x, y in seq)


def limb(p0, c, p1, w0, w1, n=12, off=0.0, scale=1.0):
    """A tapered limb along the quadratic curve p0-c-p1, as a closed path. off shifts it sideways (in widths) and
    scale narrows it: the bark's light and shade strips are thinner copies of the limb, set off to one side."""
    L, Rt = [], []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]
        dx = 2 * (1 - t) * (c[0] - p0[0]) + 2 * t * (p1[0] - c[0])
        dy = 2 * (1 - t) * (c[1] - p0[1]) + 2 * t * (p1[1] - c[1])
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        w = w0 + (w1 - w0) * t
        cx, cy = x + nx * w * off, y + ny * w * off
        h = w * scale / 2
        L.append((cx + nx * h, cy + ny * h))
        Rt.append((cx - nx * h, cy - ny * h))
    return "M" + pts(L) + " L" + pts(Rt[::-1]) + "Z"


# trunk and roots stay put; the limbs above the fork sway with the crown
TRUNK = [((0, 3), (1, -34), FORK, 27, 17)]
ROOTS = [((-5, -18), (-17, -3), (-38, 3), 13, 2), ((5, -18), (18, -3), (40, 3), 13, 2),
         ((-2, -10), (-8, 0), (-16, 4), 9, 2), ((3, -10), (9, 0), (19, 4), 9, 2)]
LIMBS = [(FORK, (-34, -84), (-82, -118), 15, 5), (FORK, (-14, -102), (-34, -138), 11, 4),
         (FORK, (36, -86), (86, -116), 15, 5), (FORK, (14, -104), (30, -140), 11, 4),
         ((-50, -100), (-86, -106), (-120, -124), 6, 2), ((52, -100), (90, -104), (124, -122), 6, 2),
         ((-22, -114), (-52, -128), (-66, -150), 5, 2), ((20, -116), (50, -128), (64, -152), 5, 2),
         ((-3, -80), (-2, -120), (4, -160), 7, 2.5)]


def bark(parts, shade=True):
    base = "".join(limb(*p) for p in parts)
    out = f'<path d="{base}" fill="{BARK}"/>'
    if shade:
        out += f'<path d="{"".join(limb(*p, off=.26, scale=.42) for p in parts)}" fill="{BARK_DK}" opacity=".6"/>'
        out += f'<path d="{"".join(limb(*p, off=-.24, scale=.3) for p in parts)}" fill="{BARK_LT}" opacity=".55"/>'
    return out


def top(x):  # crown silhouette: a broad umbrella, flatter on top
    u = min(1, abs(x) / R)
    return -116 - 90 * (1 - u * u) ** .42


def bottom(x):  # the underside droops a little toward the rim
    u = x / R
    return -112 + 12 * u * u


def circle(x, y, r):
    return f"M{f(x - r)} {f(y)}a{f(r)} {f(r)} 0 1 0 {f(2 * r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2 * r)} 0"


def flower(rnd, x, y, r):
    """Five round petals about a centre: reads as one poinciana flower at this size."""
    a0 = rnd.uniform(0, math.tau)
    return "".join(circle(x + r * .55 * math.cos(a0 + k * math.tau / 5), y + r * .55 * math.sin(a0 + k * math.tau / 5), r * .52)
                   for k in range(5))


def symbols(rnd):
    d = []
    # blossom clusters: petals take the group's fill, stamens its color, so one symbol serves every tone
    for v in range(4):
        petals, stam = "", ""
        for _ in range(rnd.randint(6, 8)):
            a, rr = rnd.uniform(0, math.tau), 6.5 * math.sqrt(rnd.random())
            x, y, r = rr * math.cos(a), rr * math.sin(a) * .8, rnd.uniform(2.3, 3.3)
            petals += flower(rnd, x, y, r)
            if rnd.random() < .45:
                stam += circle(x, y, .7)
        d.append(f'<symbol id="b{v}" overflow="visible"><path d="{petals}"/><path d="{stam}" fill="currentColor"/></symbol>')
    d.append(f'<symbol id="fl" overflow="visible"><path d="{flower(rnd, 0, 0, 3.2)}"/>'
             f'<path d="{circle(0, 0, .9)}" fill="{STAMEN}"/></symbol>')
    # fern fronds hanging from the crown's rim: a feathered blade, six angles
    blade = [(0, 0)]
    for i in range(7):
        y = 1.4 + i * 2.3
        w = 3.6 * (1 - i / 9)
        blade += [(w, y + .5), (w * .25, y + 1.5)]
    blade += [(0, 19)]
    shape = blade + [(-x, y) for x, y in blade[::-1][1:-1]]
    for v, ang in enumerate((-58, -32, -10, 12, 34, 60)):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d.append(f'<symbol id="n{v}" overflow="visible"><path d="M{pts((x * c - y * s, x * s + y * c) for x, y in shape)}Z"/></symbol>')
    # a petal
    d.append('<symbol id="pt" overflow="visible"><path d="M0-2.7c2.3 0 3.5 2 2.4 3.7S-1.3 3.6-2.5 1.8-1.7-2.7 0-2.7z"/></symbol>')
    return "".join(d)


def falls(rnd, n):
    """Falling petals: each drifts on the wind and tumbles as it falls about 110 units, lands, then fades into the
    carpet. Returns css and the petals, each started at its own spot under the crown."""
    css, svg = "", ""
    for i in range(n):
        x0 = rnd.uniform(-128, 104)
        y0 = bottom(x0) + rnd.uniform(-4, 3)
        fall = rnd.uniform(-3, 5) - y0
        drift, amp, wav = rnd.uniform(14, 34), rnd.uniform(5, 10), rnd.uniform(1.6, 2.6)
        spin = rnd.choice((-1, 1)) * rnd.uniform(300, 640)
        ph = rnd.uniform(0, math.tau)
        stops = []
        for k in range(9):
            t = k / 8
            fy = fall * (.82 * t + .18 * t * t)
            fx = drift * t + amp * math.sin(ph + math.tau * wav * t) - amp * math.sin(ph)
            stops.append((round(t * 84), fx, fy, spin * t, 1 if 0 < k else 0))
        css += f"@keyframes q{i}{{" + "".join(
            f"{p}%{{transform:translate({f(x)}px,{f(y)}px) rotate({round(a)}deg);opacity:{o}}}" for p, x, y, a, o in stops)
        lx, ly, la = stops[-1][1:4]
        css += (f"92%{{opacity:1}}100%{{transform:translate({f(lx)}px,{f(ly)}px) rotate({round(la)}deg);opacity:0}}}}"
                f".q{i}{{opacity:0;animation:q{i} {rnd.uniform(6.5, 10):.1f}s linear -{rnd.uniform(0, 10):.1f}s infinite}}")
        fl = rnd.uniform(.5, 1.1)
        svg += (f'<g transform="translate({f(x0)} {f(y0)})"><g class="q{i}"><g class="fp" style="animation-duration:{fl:.2f}s">'
                f'<use href="#pt" fill="{rnd.choice(BLOOM[2:6])}"/></g></g></g>')
    css += "@keyframes fp{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.2)}}.fp{animation:fp 1s ease-in-out infinite}"
    return css, svg


def tree():
    """(css, defs, svg) of the tree in its own units, trunk base at the origin."""
    rnd = random.Random(SEED)
    defs = symbols(rnd)

    # the ground: a soft shadow and a carpet of fallen petals, thickest under the crown
    ground = '<ellipse cy="3" rx="138" ry="8" fill="#1A1712" opacity=".09"/>'
    carpet = {}
    for _ in range(95):
        x = rnd.triangular(-140, 140, rnd.uniform(-20, 40))
        y = rnd.uniform(-1.5, 6) * (1 - abs(x) / 190)
        carpet.setdefault(rnd.choice(BLOOM[1:7]), []).append(
            f'<ellipse cx="{f(x)}" cy="{f(y + 1)}" rx="{f(rnd.uniform(1.6, 3))}" ry="{f(rnd.uniform(.8, 1.3))}"/>')
    ground += "".join(f'<g fill="{c}">{"".join(v)}</g>' for c, v in sorted(carpet.items()))

    # the crown, back to front: shade, rear leaves, limbs, front leaves, blossom clusters (shade first, sun last)
    def lump(x):  # a lumpy crown edge
        return 7 * math.sin(x / 17 + 1.3) + 4 * math.sin(x / 7.3)

    xs = [-R + 8 + i * (2 * R - 16) / 40 for i in range(41)]
    mass = "M" + pts((x, top(x) + 9 - lump(x) * .6) for x in xs[2:-2]) + " L" + pts((x, bottom(x) - 4) for x in xs[::-1][2:-2]) + "Z"
    shade = f'<path d="{mass}" fill="{BLOOM[1]}"/>'
    deep = ""
    for _ in range(12):  # darker hollows inside the crown, for depth
        x = rnd.uniform(-R + 30, R - 30)
        deep += circle(x, rnd.uniform(top(x) + 26, bottom(x) - 12), rnd.uniform(7, 12))
    shade += f'<path d="{deep}" fill="{BLOOM[0]}"/>'

    def ferns(count, ylo, yhi):
        g = {}
        for _ in range(count):
            x = rnd.uniform(-R + 6, R - 6)
            y = bottom(x) + rnd.uniform(ylo, yhi)
            v = min(5, max(0, int(3 + x / R * 2.4 + rnd.uniform(-1.6, 1.6))))  # fronds lean outward
            c = LEAF[min(4, max(0, int(rnd.triangular(0, 5, 2.6))))]
            g.setdefault(c, []).append(f'<use href="#n{v}" x="{f(x)}" y="{f(y)}"/>')
        return "".join(f'<g fill="{c}">{"".join(v)}</g>' for c, v in sorted(g.items(), key=lambda kv: LEAF.index(kv[0])))

    back_ferns = ferns(120, -14, 1)
    front_ferns = ferns(46, -8, 4)

    clusters = []
    while len(clusters) < 380:
        x = rnd.uniform(-R, R)
        if len(clusters) < 70:  # first the outline, so the crown's edge is all blossom
            y = top(x) - lump(x) * .6 + rnd.uniform(0, 10)
        else:
            y = rnd.uniform(top(x) - lump(x) * .6 - 2, bottom(x) - 3)
        h = (y - (top(x) - 6)) / (bottom(x) - top(x) + 6)  # 0 at the crown, 1 underneath
        light = (1 - h) * .78 + (-x / R) * .16 + rnd.uniform(-.12, .12) + .1  # sun from the upper left
        tone = min(7, max(1, round(light * 7.4)))
        clusters.append((tone, y, x, rnd.randrange(4)))
    clusters.sort()
    layers = {"": [], "r1": [], "r2": []}  # most clusters move with the crown; two sets rustle on top of it
    for tone, y, x, v in clusters:
        key = "" if tone < 4 or rnd.random() < .4 else rnd.choice(("r1", "r2"))
        layers[key].append((tone, f'<use href="#b{v}" x="{f(x)}" y="{f(y)}"/>'))

    def by_tone(items):
        out, cur = "", None
        for tone, u in items:
            if tone != cur:
                out += ("</g>" if cur is not None else "") + f'<g fill="{BLOOM[tone]}" color="{STAMEN if tone > 3 else BLOOM[min(7, tone + 3)]}">'
                cur = tone
            out += u
        return out + ("</g>" if cur is not None else "")

    # glints: single sunlit flowers along the crown that brighten and dim out of step
    glints = ""
    for i in range(16):
        x = rnd.uniform(-R + 20, R - 30)
        y = top(x) + rnd.uniform(4, 22)
        glints += (f'<use class="tw" href="#fl" x="{f(x)}" y="{f(y)}" fill="{rnd.choice(BLOOM[6:])}" '
                   f'style="animation-duration:{rnd.uniform(2.4, 4.2):.1f}s;animation-delay:-{rnd.uniform(0, 4):.1f}s"/>')

    fall_css, petals = falls(rnd, 16)

    css = (f"@keyframes sw{{from{{transform:rotate(-.9deg)}}to{{transform:rotate(.9deg)}}}}"
           f".sw{{transform-origin:{FORK[0]}px {FORK[1]}px;animation:sw 6s ease-in-out infinite alternate}}"
           "@keyframes r1{from{transform:translate(-1.4px,.4px)}to{transform:translate(1.2px,-.6px)}}"
           "@keyframes r2{from{transform:translate(1.1px,-.5px)}to{transform:translate(-1.3px,.5px)}}"
           ".r1{animation:r1 2.7s ease-in-out infinite alternate}.r2{animation:r2 3.4s ease-in-out -1.2s infinite alternate}"
           "@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}.tw{animation:tw 3s ease-in-out infinite}"
           + fall_css)
    svg = (ground + bark(ROOTS) + bark(TRUNK)
           + '<g class="sw">' + shade + back_ferns + bark(LIMBS) + front_ferns
           + by_tone(layers[""]) + f'<g class="r1">{by_tone(layers["r1"])}</g><g class="r2">{by_tone(layers["r2"])}</g>'
           + glints + '</g>' + petals)
    return css, defs, svg


def placed(cx, base, s):
    """The tree with its trunk base at (cx, base), s card units to one tree unit. Returns (css, defs, svg)."""
    css, defs, svg = tree()
    return css, defs, f'<g aria-hidden="true" transform="translate({f(cx)} {f(base)}) scale({s})">{svg}</g>'


if __name__ == "__main__":  # a standalone preview: python3 src/poinciana.py > tree.svg
    css, defs, svg = placed(170, 236, 1)
    print(f'<svg xmlns="http://www.w3.org/2000/svg" width="340" height="250" viewBox="0 0 340 250"><style>{css}</style>'
          f'<defs>{defs}</defs><rect width="340" height="250" fill="#E7E2D5"/>{svg}</svg>')
