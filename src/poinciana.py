"""A flame tree (Delonix regia, the gulmohar) in full bloom for the about card's right side: pixel art, drawn as vectors.

After VfxSmith's pixel-art "Crimson poinciana tree", made from scratch here: every art pixel is a vector square, so it
stays crisp at any zoom, and the look comes from how the pixels are shaded rather than from any image.
- one light, from the upper left: each blossom clump, leaf clump and limb is shaded as a lit volume, quantised to a
  short pixel-art ramp with ordered dithering; creases between clumps fall into shade
- the crown casts its shadow onto the fern-green fringe, the limbs under it and the ground (offset away from the light)
- motion is pixel-stepped like a sprite: the crown and leaves shift a pixel in the wind and their edges shimmer, frame
  by frame; petals fall one pixel at a time, tumbling, and land on the carpet

The frames are stored as one base layer (pixels that never change) plus, per frame, only the pixels that differ; CSS
steps through them. Seeded, so the same source gives the same bytes. Reduced motion shows frame 0, still.

Shapes are in tree units (trunk base at 0,0; crown about 300 wide, 220 tall). g is the art-pixel size in tree units.
"""
import math, random
import numpy as np

SEED = 33
# ramps, shade to light
CROWN = ["#3F0C08", "#6A170E", "#951F14", "#BE321A", "#DD4F20", "#EF7432", "#F79A4C", "#FDC57E", "#FFE3B0"]
LEAF = ["#0C311C", "#174F2A", "#2E7434", "#4C9A42", "#79BF55", "#AEE07A"]
BARK = ["#21140D", "#352217", "#4F3423", "#6C4A33", "#8E6547", "#B48761"]
INK = "#1A1712"
SHADE = ["#DAD3C2", "#CBC3AF", "#BAB19B"]  # the plaster card, stepped into shadow
PAL = CROWN + LEAF + BARK + [INK] + SHADE
C0, L0, B0 = 0, len(CROWN), len(CROWN) + len(LEAF)
IK = B0 + len(BARK)
S0 = IK + 1

R = 150  # crown half-width
LIGHT = np.array([-0.55, -0.72, 0.42])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16 - .5
X0, X1, Y0, Y1 = -164, 164, -228, 10  # the drawing's extent, tree units

FRAMES, STEP = 6, .3  # shimmer frames and seconds each
TRUNK = [((0, 3), (1, -36), (0, -68), 26, 16)]
ROOTS = [((-5, -16), (-18, -2), (-40, 3), 13, 3), ((5, -16), (19, -2), (42, 3), 13, 3),
         ((-2, -9), (-7, 0), (-17, 4), 9, 3), ((3, -9), (9, 0), (20, 4), 9, 3)]
LIMBS = [((0, -66), (-34, -84), (-84, -116), 14, 6), ((0, -66), (-14, -102), (-34, -138), 11, 5),
         ((0, -66), (36, -86), (88, -114), 14, 6), ((0, -66), (14, -104), (30, -140), 11, 5),
         ((-50, -99), (-88, -105), (-124, -121), 7, 3), ((52, -99), (92, -103), (128, -119), 7, 3),
         ((-3, -80), (-2, -120), (4, -160), 7, 3)]
GRID = [2.5]  # art-pixel size in tree units, set by draw()


def top(x):  # crown silhouette, a broad flat-topped umbrella
    u = np.minimum(1, np.abs(x) / R)
    return -116 - 90 * (1 - u * u) ** .42


def bottom(x):  # the underside droops a little toward the rim
    return -110 + 12 * (x / R) ** 2


def noise(rnd, x, y, scale):
    """Smooth value noise in [-1, 1] on arrays x, y (tree units)."""
    n = 64
    lat = np.array([rnd.uniform(-1, 1) for _ in range(n * n)]).reshape(n, n)
    fx, fy = x / scale + 7.3, y / scale + 11.1
    ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = lat[iy % n, ix % n], lat[iy % n, (ix + 1) % n]
    c, d = lat[(iy + 1) % n, ix % n], lat[(iy + 1) % n, (ix + 1) % n]
    return (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty


def fbm(rnd, x, y, scale):
    return .6 * noise(rnd, x, y, scale) + .3 * noise(rnd, x, y, scale / 2.1) + .1 * noise(rnd, x, y, scale / 4.3)


def ramp(v, n, bay, amp=.9):
    """Quantise v in [0, 1] to n steps, dithered at the step edges."""
    return np.clip(np.floor(np.clip(v, 0, 1) * (n - 1) + .5 + bay * amp), 0, n - 1).astype(int)


def spheres(blobs, x, y):
    """Clumps as spheres: per pixel whether it is covered, the nearest surface's light, how close the next clump's
    surface is (a crease), and how deep inside the outline the pixel lies (tree units, negative outside)."""
    z1 = np.full(x.shape, -1e9)
    z2 = np.full(x.shape, -1e9)
    nx, ny, nz = np.zeros(x.shape), np.zeros(x.shape), np.zeros(x.shape)
    depth = np.full(x.shape, -1e9)
    for cx, cy, r, z0 in blobs:
        dx, dy = (x - cx) / r, (y - cy) / r
        d2 = dx * dx + dy * dy
        depth = np.maximum(depth, r * (1 - np.sqrt(d2)))
        h = np.sqrt(np.clip(1 - d2, 0, 1))
        z = np.where(d2 < 1, z0 + r * h, -1e9)
        win = z > z1
        z2 = np.where(win, z1, np.maximum(z2, z))
        z1 = np.where(win, z, z1)
        nx, ny, nz = np.where(win, dx, nx), np.where(win, dy, ny), np.where(win, h, nz)
    lam = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    crease = np.where(z2 > -1e8, np.clip(1 - (z1 - z2) / 7, 0, 1), 0)
    return z1 > -1e8, lam, crease, depth


def limb_field(parts, x, y):
    """Tapered limbs: per pixel inside a limb its cylinder shading, plus the outline ring on the limbs' shadow side."""
    inside = np.zeros(x.shape, bool)
    lam = np.zeros(x.shape)
    ring = np.zeros(x.shape, bool)
    best = np.full(x.shape, 1e9)
    L2 = LIGHT[:2] / np.linalg.norm(LIGHT[:2])
    for p0, c, p1, w0, w1 in parts:
        ts = np.linspace(0, 1, 48)
        px = (1 - ts) ** 2 * p0[0] + 2 * (1 - ts) * ts * c[0] + ts * ts * p1[0]
        py = (1 - ts) ** 2 * p0[1] + 2 * (1 - ts) * ts * c[1] + ts * ts * p1[1]
        tx = 2 * (1 - ts) * (c[0] - p0[0]) + 2 * ts * (p1[0] - c[0])
        ty = 2 * (1 - ts) * (c[1] - p0[1]) + 2 * ts * (p1[1] - c[1])
        tl = np.hypot(tx, ty)
        tx, ty = tx / tl, ty / tl
        d = np.full(x.shape, 1e9)
        k = np.zeros(x.shape, int)
        for i in range(len(ts)):
            di = np.hypot(x - px[i], y - py[i])
            m = di < d
            d, k = np.where(m, di, d), np.where(m, i, k)
        hw = (w0 + (w1 - w0) * ts[k]) / 2
        ox, oy = -ty[k], tx[k]  # across the limb
        s = ((x - px[k]) * ox + (y - py[k]) * oy) / hw
        rel = d / hw
        here = (rel < 1) & (rel < best)
        sc = np.clip(s, -1, 1)
        nzz = np.sqrt(np.clip(1 - sc * sc, 0, 1))
        l = np.clip(ox * sc * LIGHT[0] + oy * sc * LIGHT[1] + nzz * LIGHT[2], 0, 1)
        lam = np.where(here, l, lam)
        inside |= here
        best = np.where(here, rel, best)
        shadow_side = (np.sign(s) * (ox * L2[0] + oy * L2[1])) < .25
        ring |= (rel >= 1) & (d < hw + 1.15 * GRID[0]) & shadow_side
    return inside, lam, ring & ~inside


def draw(g, frames=FRAMES):
    """The tree as pixel layers on a grid (palette indices, -1 transparent): the static ground, trunk and limbs; the
    leaves; the crown in three height bands. Leaves and crown come as a stack of shimmer frames. Returns the layers
    and the grid's origin and size."""
    GRID[0] = g
    W, H = int(math.ceil((X1 - X0) / g)), int(math.ceil((Y1 - Y0) / g))
    ox, oy = -W * g / 2, Y0
    I, J = np.meshgrid(np.arange(W), np.arange(H))
    x, y = ox + (I + .5) * g, oy + (J + .5) * g
    bay = BAYER[J % 4, I % 4]
    rnd = random.Random(SEED)
    grid = lambda: np.array([rnd.random() for _ in range(W * H)]).reshape(H, W)
    hsh, flick, speck = grid(), grid(), grid()
    phase = grid() * math.tau

    # the crown: many small flower clumps filling the umbrella, smaller toward the rim, then bumps along the top edge
    crown = []
    for row in range(7):
        xx = -R + 8 + rnd.uniform(0, 6)
        while xx < R - 6:
            th = bottom(xx) - top(xx)
            r = float(np.clip(.2 * th, 6.5, 13)) * rnd.uniform(.8, 1.2)
            yy = top(xx) + 4 + (th - 10) * row / 6 + rnd.uniform(-3, 3)
            crown.append((xx + rnd.uniform(-4, 4), float(yy), r, row * 2.5 + rnd.uniform(0, 7)))
            xx += r * rnd.uniform(.95, 1.35)
    xx = -R + 4
    while xx < R - 4:
        crown.append((xx, float(top(xx)) + rnd.uniform(2, 6), rnd.uniform(5, 8.5), rnd.uniform(-4, 2)))
        xx += rnd.uniform(6, 11)
    leaves = []
    xx = -R + 2
    while xx < R - 2:
        leaves.append((xx + rnd.uniform(-3, 3), float(bottom(xx)) + rnd.uniform(5, 12), rnd.uniform(7.5, 12), rnd.uniform(0, 10)))
        xx += rnd.uniform(5, 9)

    tex_c = fbm(rnd, x, y, 6)
    fine = noise(rnd, x, y, 2.2)  # flower-by-flower speckle
    pock = noise(rnd, x, y, 5.5)
    tex_l = fbm(rnd, x * 2.2, y * .5, 6)  # leaves: streaked downward, like hanging fronds
    tex_b = noise(rnd, x * .5, y * .5, 2.5)

    static = np.full((H, W), -1)
    # the ground: the crown's cast shadow, offset away from the light, darkest at the trunk, and fallen petals
    q = ((x - 22) / 132) ** 2 + ((y - 3) / 7.5) ** 2
    qc = ((x - 6) / 34) ** 2 + ((y - 3) / 4) ** 2
    sh = np.clip(1 - q, 0, 1) * 1.15 + np.clip(1 - qc, 0, 1) * .9
    si = ramp(sh / 1.6, 4, bay, .95)
    static = np.where(si > 0, S0 + si - 1, static)
    for _ in range(150):
        cx = rnd.triangular(-146, 152, 24)
        cy = rnd.uniform(-2, 6) * (1 - abs(cx - 20) / 200)
        ci = rnd.choice((2, 3, 3, 4, 4, 5, 6))
        i, j = int((cx - ox) / g), int((cy - oy) / g)
        if 0 <= j < H and 0 <= i < W:
            static[j, i] = ci
            if rnd.random() < .5 and i + 1 < W:
                static[j, i + 1] = max(1, ci - 1)  # a petal two pixels long, its far end in shade
    # trunk and roots: cylinders, darker where they meet the ground
    for parts, ao_h in ((ROOTS, 10), (TRUNK, 26)):
        inside, lam, ring = limb_field(parts, x, y)
        v = .1 + .78 * lam + .1 * tex_b - .28 * np.clip(1 - (-y) / ao_h, 0, 1)
        static = np.where(ring, IK, static)
        static = np.where(inside, B0 + ramp(v, len(BARK), bay), static)
    # the limbs, in the crown's shadow where they run up under it, outlined in ink on their shadow side
    inside, lam, ring = limb_field(LIMBS, x, y)
    under = np.clip(1 - (y - bottom(x)) / 26, 0, 1)
    limbs = np.full((H, W), -1)
    limbs = np.where(ring, IK, limbs)
    limbs = np.where(inside, B0 + ramp(.12 + .76 * lam + .1 * tex_b - .42 * under, len(BARK), bay), limbs)

    # leaves: lit clumps, darkest right under the crown where its shadow falls; a few fallen petals caught in them
    on, lam, crease, depth = spheres(leaves, x, y)
    lv = .36 + .6 * lam - .34 * np.clip(1 - (y - bottom(x)) / 9, 0, 1) - .18 * crease + .17 * tex_l
    ledge = depth / g
    # crown: sunlit on top and to the left, creases and the underside in shade, pockets of deep red between the heads
    con, clam, ccrease, cdepth = spheres(crown, x, y)
    hc = np.clip((y - top(x)) / (bottom(x) - top(x)), 0, 1)
    cv = .14 + .66 * clam + .34 * (1 - hc) ** 1.5 - .34 * ccrease + .12 * tex_c + .16 * fine - .2 * hc ** 2
    cv = np.where(pock < -.6, cv - .3, cv)
    cedge = cdepth / g
    con &= y < bottom(x) - 1
    # how far inside the crown's overall outline a pixel is (pixels); gaps between clumps deeper than the rim look
    # into the shaded heart of the crown rather than through it
    env = np.minimum(np.minimum(y - top(x), bottom(x) - 1 - y), R - np.abs(x)) / g
    heart = ~con & (env > 2.5) & (cv > -9)
    hv = .02 + .1 * (1 - hc) + .06 * fine

    def frame(f):
        ph = math.tau * f / frames
        w = np.sin(ph + phase)  # each shimmering pixel on its own beat
        lf = np.full((H, W), -1)
        keep = on & ~((ledge < 1.6) & (hsh > .6 + .16 * (w > 0)))
        li = L0 + ramp(lv + .1 * (flick < .12) * w, len(LEAF), bay)
        li = np.where(speck < .03, C0 + 3 + (speck * 100).astype(int) % 3, li)
        lf = np.where(keep, li, lf)
        cf = np.full((H, W), -1)
        # the rim breaks up into loose flowers that come and go; a sprinkle of flowers inside catch the light in turn
        rim = (cedge < 2.4) & (env < 4)
        keep = con & ~(rim & (hsh > .64 - .12 * (flick < .3) * w))
        stray = (cedge > -1.3) & (cedge < 0) & (env < 4) & (hsh > .93 - .05 * (flick < .5) * w) & (y < bottom(x) - 2)
        ci = C0 + ramp(cv + .16 * (flick < .1) * w, len(CROWN), bay)
        cf = np.where(heart, C0 + ramp(hv, 3, bay), cf)
        cf = np.where(keep | stray, ci, cf)
        return lf, cf

    fr = [frame(f) for f in range(frames)]
    band = np.where(hc < .34, 0, np.where(hc < .64, 1, 2))
    crowns = np.array([c for _, c in fr])
    masks = [band == b for b in range(3)]
    for b in (1, 2):  # each lower band also holds a pixel of the band above along their seam, under it, so a band
        near = np.zeros_like(masks[b])  # shifted a pixel by the wind never opens a gap onto the card
        near[:, 1:] |= masks[b][:, :-1]
        near[:, :-1] |= masks[b][:, 1:]
        masks[b] = masks[b] | (near & (band == b - 1))
    bands = [np.where(m[None], crowns, -1) for m in masks]
    return dict(static=static, limbs=limbs, leaves=np.array([l for l, _ in fr]), bands=bands), (ox, oy, W, H)


def runs(mask, col):
    """Each colour's pixels as one path of row runs: a 1-unit stroke along each run, relative moves between them."""
    out = {}
    H, W = mask.shape
    for j in range(H):
        row, m = col[j], mask[j]
        i = 0
        while i < W:
            if m[i]:
                c = row[i]
                k = i + 1
                while k < W and m[k] and row[k] == c:
                    k += 1
                out.setdefault(int(c), []).append((i, j, k - i))
                i = k
            else:
                i += 1
    paths = []
    for c in sorted(out):
        d, px, py = [], 0, 0
        for i, j, n in out[c]:
            d.append(f"m{i - px} {j - py}h{n}")
            px, py = i + n, j
        paths.append(f'<path stroke="{PAL[c]}" d="M0 .5{"".join(d)}"/>')
    return "".join(paths)


def frames_svg(stack, cls):
    """A stack of frames as one base layer (pixels that never change, in their commonest colour) plus, per frame,
    only the pixels that differ, shown one frame at a time."""
    F = len(stack)
    present = (stack >= 0).all(0)
    counts = np.stack([(stack == stack[k]).sum(0) for k in range(F)])
    common = np.take_along_axis(stack, counts.argmax(0)[None], 0)[0]
    out = runs(present, common)
    for k in range(F):
        diff = (stack[k] >= 0) & ~(present & (stack[k] == common))
        out += f'<g class="kf{" k0" if k == 0 else ""}" style="animation-delay:-{((F - k) % F) * STEP:.2f}s">{runs(diff, stack[k])}</g>'
    return f'<g class="{cls}">{out}</g>' if cls else out


def petals(rnd, g, ox, oy, n):
    """Falling petals, two pixels each: they fall a pixel per step, drift on the wind a pixel at a time, tumble (flat,
    then on edge), land on the carpet and are gone."""
    css, svg = "", ""
    for k in range(n):
        x0 = rnd.uniform(-128, 100)
        y0 = float(bottom(x0)) + rnd.uniform(4, 10)
        i0, j0 = int((x0 - ox) / g), int((y0 - oy) / g)
        fall = int((rnd.uniform(0, 5) - oy) / g) - j0
        dur, land = rnd.uniform(6.5, 10), .86
        drift, amp = rnd.uniform(10, 30) / g, rnd.uniform(3, 7) / g
        wav, p0 = rnd.uniform(1.2, 2.2), rnd.uniform(0, math.tau)
        xs, last = [], None
        for s in range(201):
            u = s / 200
            xv = round(drift * u + amp * math.sin(p0 + math.tau * wav * u) - amp * math.sin(p0))
            if xv != last:
                xs.append((u * land * 100, xv))
                last = xv
        kx = "".join(f"{p:.1f}%{{transform:translateX({v}px)}}" for p, v in xs)
        css += (f"@keyframes x{k}{{{kx}}}"
                f"@keyframes y{k}{{0%{{transform:translateY(0);opacity:1;animation-timing-function:steps({fall},end)}}"
                f"{land * 100:.0f}%{{transform:translateY({fall}px);opacity:1}}97%{{opacity:1}}"
                f"100%{{transform:translateY({fall}px);opacity:0}}}}"
                f".y{k},.x{k}{{animation:y{k} {dur:.1f}s step-end infinite}}.x{k}{{animation-name:x{k}}}")
        c1, c2 = rnd.choice(((5, 3), (6, 4), (4, 2), (7, 4)))
        flat = f'<path stroke="{PAL[c1]}" d="M0 .5h1"/><path stroke="{PAL[c2]}" d="M1 .5h1"/>'
        edge = f'<path stroke="{PAL[c1]}" d="M0 .5h1"/><path stroke="{PAL[c2]}" d="M0 1.5h1"/>'
        tb, dl = rnd.uniform(.45, .9), f"-{rnd.uniform(0, dur):.1f}s"
        svg += (f'<g transform="translate({i0} {j0})"><g class="y{k}" style="animation-delay:{dl}">'
                f'<g class="x{k}" style="animation-delay:{dl}"><g class="ta" style="animation-duration:{tb:.2f}s">{flat}</g>'
                f'<g class="tb" style="animation-duration:{tb:.2f}s">{edge}</g></g></g></g>')
    css += ("@keyframes ta{0%{opacity:1}50%{opacity:0}}@keyframes tb{0%{opacity:0}50%{opacity:1}}"
            ".ta{animation:ta 1s step-end infinite}.tb{opacity:0;animation:tb 1s step-end infinite}")
    return css, svg


def placed(cx, base, s, g=2.5, n_petals=10):
    """The tree with its trunk base at (cx, base) on the card, s card units per tree unit, art pixels g tree units
    wide. Returns (css, defs, svg)."""
    L, (ox, oy, W, H) = draw(g)
    F = FRAMES
    # shimmer: frame k shows during its own slot of the loop. Wind: the crown's top band, then its middle, then the
    # leaves shift a whole pixel downwind and back, each a beat behind the one above; the underside holds still
    css = (f"@keyframes kf{{0%{{opacity:1}}{100 / F:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
           f".kf{{opacity:0;animation:kf {F * STEP:.2f}s step-end infinite}}.k0{{opacity:1}}"
           "@keyframes sw{0%{transform:translateX(0)}18%{transform:translateX(1px)}46%{transform:translateX(0)}"
           "64%{transform:translateX(-1px)}86%{transform:translateX(0)}}"
           ".s0{animation:sw 4.2s step-end infinite}.s1{animation:sw 4.2s step-end -3.6s infinite}"
           ".s2{animation:sw 4.2s step-end -3s infinite}")
    body = (runs(L["static"] >= 0, L["static"]) + frames_svg(L["leaves"], "s2") + runs(L["limbs"] >= 0, L["limbs"])
            + frames_svg(L["bands"][2], "") + frames_svg(L["bands"][1], "s1") + frames_svg(L["bands"][0], "s0"))
    pcss, psvg = petals(random.Random(SEED + 1), g, ox, oy, n_petals)
    svg = (f'<g aria-hidden="true" transform="translate({cx + ox * s:.2f} {base + oy * s:.2f}) scale({g * s:g})" '
           f'shape-rendering="crispEdges" fill="none">{body}{psvg}</g>')
    return css + pcss, "", svg


if __name__ == "__main__":  # a standalone preview: python3 src/poinciana.py > tree.svg
    css, defs, svg = placed(170, 236, 1)
    print(f'<svg xmlns="http://www.w3.org/2000/svg" width="340" height="250" viewBox="0 0 340 250"><style>{css}</style>'
          f'<rect width="340" height="250" fill="#E7E2D5"/>{svg}</svg>')
