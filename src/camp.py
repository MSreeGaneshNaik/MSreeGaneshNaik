"""Two paper lanterns in the about card's top corners, clouds drifting over a small camp in its bottom right with a
wisteria in bloom spread over the tent: pixel art drawn as vector
squares, so it stays crisp at any zoom.

The camp is laid out as one scene on one ground line, at one scale (about 30 art pixels to a metre): the canvas tent
at the back right with its door facing the fire; the fire in a stone ring in front of it, a tripod standing over it and
the kettle hanging on its chain right under the tripod's crown; the supply barrels to the left, clear of the flames.
Daylight comes from the upper right and shapes everything; the fire adds a flickering warm light to whatever faces it,
and shadows fall away from it. (The camp is drawn with the tent on the left and mirrored into place, so the code's
left/right read reversed on the card.)

A trail signpost stands in the background beyond the tent's far corner. Golden wheat stands behind the tent's far corner and lavender in front of it; a fern grows at the tent's front
corner, hiding its guy-rope stake, and another peeks out behind the barrels. One slow breeze rolls across all of
them; the wheat's heavy heads nod furthest. Motion is stepped like a sprite: the flames cycle, firelight flickers on the tent, kettle, legs and barrels, the
tent's tied-back flap lifts a pixel in gusts, embers and smoke rise and steam leaves the spout a pixel at a time; the
lanterns swing on their cords, glow brighter and dimmer, and their tassels trail the swing. Frames are stored as one
base layer of pixels that never change plus, per frame, only the pixels that differ. Seeded, so the same source gives
the same bytes. Reduced motion shows frame 0, still.
"""
import math, random
import numpy as np

PX = 2  # card units per art pixel
TICK = .0275  # the moving dots' shared clock: the fire steps every 4 ticks, each dot every 2, 3, 4 or 6
INK = "#2A1C14"  # warm near-black outline
SHADE = ["#D9D2C1", "#CBC3AF"]  # the plaster card stepped into shadow
GLOW = ["#EEDDBD", "#F2D19C", "#F5C27E"]  # the plaster card in warm light, faint to strong
CANVAS = ["#5D5138", "#7D704E", "#9E9068", "#BCAE82", "#D6C99C"]
CANVAS_WARM = ["#C98B4E", "#E8AE6A"]
WOOD = ["#2E1A10", "#4B2D1B", "#6C4429", "#8E5E39", "#B07C4D", "#CB9A66"]
WOOD_WARM = ["#C4703A", "#E4924C"]
IRON = ["#1C1B20", "#2F2E36", "#47464F", "#686771", "#9796A0"]
IRON_WARM = ["#A2441F", "#E07A30"]
STONE = ["#4E4840", "#6E675B", "#8F877A", "#B2AA9A"]
FIRE = ["#6A120A", "#B3240E", "#E6511A", "#FA9420", "#FFD24E", "#FFF3C2"]
ROPE = ["#6E5536", "#A2865C"]
GRASS = ["#2E5A2A", "#4E8A3C", "#7DB352"]
BEDROLL = ["#6E2A20", "#9E4536"]
INSIDE = ["#2B201A", "#4E3424"]
SMOKE = ["#8F8A80", "#ABA69B", "#C4BFB4"]
STEAM = ["#F7F4EC", "#FFFFFF"]
PAPER = ["#4F0E0C", "#7E1512", "#AE2116", "#D63A1C", "#EE5E24", "#F98A34", "#FFB54E", "#FFDB86"]
GOLD = ["#8C5E1C", "#D2A040", "#F3D27A"]
TASSEL = ["#7A1410", "#B8261A"]

PAL = []


def c(hexcol):
    """Palette index of a colour (the palette grows as colours are first used, in a fixed order)."""
    if hexcol not in PAL:
        PAL.append(hexcol)
    return PAL.index(hexcol)


BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16 - .5


class Grid:
    def __init__(g, W, H):
        g.W, g.H = W, H
        J, I = np.mgrid[0:H, 0:W]
        g.x, g.y = I + .5, J + .5
        g.bay = BAYER[J % 4, I % 4]
        g.px = np.full((H, W), -1)

    def put(g, mask, col):
        g.px = np.where(mask, col, g.px)

    def dot(g, i, j, col):
        if 0 <= j < g.H and 0 <= i < g.W:
            g.px[j, i] = col


def ramp(colors, v, bay=0, amp=.6):
    """Palette indices for values v in [0, 1] on a colour ramp, dithered a little at the steps."""
    n = len(colors)
    k = np.clip(np.floor(np.clip(v, 0, 1) * (n - 1) + .5 + bay * amp), 0, n - 1).astype(int)
    return np.array([c(h) for h in colors])[k]


def poly(x, y, pts):
    """Pixels whose centres lie inside a polygon."""
    inside = np.zeros(x.shape, bool)
    for k in range(len(pts)):
        (x1, y1), (x2, y2) = pts[k], pts[(k + 1) % len(pts)]
        if y1 == y2:
            continue
        cross = (y1 > y) != (y2 > y)
        inside ^= cross & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return inside


def seg(x, y, a, b):
    """Distance from each pixel centre to the segment a-b, and the position along it (0 at a, 1 at b)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(x - a[0] - t * dx, y - a[1] - t * dy), t


def line(a, b):
    """Bresenham: the single-pixel line from a to b, as integer pixels."""
    (x0, y0), (x1, y1) = (int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1])))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err, out = dx + dy, []
    while True:
        out.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return out
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def ring(mask):
    """The pixels just outside a mask (4-neighbours): an outline."""
    n = np.zeros_like(mask)
    n[1:] |= mask[:-1]
    n[:-1] |= mask[1:]
    n[:, 1:] |= mask[:, :-1]
    n[:, :-1] |= mask[:, 1:]
    return n & ~mask


def noise(rnd, x, y, scale, period=None):
    """Value noise in [-1, 1]; with period, it repeats every period units along y (for a seamless loop)."""
    n = 32
    lat = np.array([rnd.uniform(-1, 1) for _ in range(n * n)]).reshape(n, n)
    py = n if period is None else int(round(period / scale))
    fx, fy = x / scale + 3.7, y / scale
    ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = lat[iy % py, ix % n], lat[iy % py, (ix + 1) % n]
    cc, d = lat[(iy + 1) % py, ix % n], lat[(iy + 1) % py, (ix + 1) % n]
    return (a + (b - a) * tx) * (1 - ty) + (cc + (d - cc) * tx) * ty


# ---------------------------------------------------------------- the camp
CW, CH = 160, 90  # the camp's grid, art pixels
FIRE_AT = (100, 80)  # centre of the fire's base on the ground
APEX = (101, 37)  # the tripod's crown
CAMP_FRAMES, CAMP_STEP = 8, 4 * TICK  # .11 s, on the dots' clock
# the tent: front apex, near and far front corners on the ground, and its back end (front moved up-left by DEPTH)
DEPTH = (-26, -6)
RF, FL, FR = (48, 26), (32, 75), (64, 75)
RB, BL = (RF[0] + DEPTH[0], RF[1] + DEPTH[1]), (FL[0] + DEPTH[0], FL[1] + DEPTH[1])


def camp_frames():
    rnd = random.Random(7)
    g0 = Grid(CW, CH)
    x, y, bay = g0.x, g0.y, g0.bay
    fx, fy = FIRE_AT
    tufts = [(27, 76), (72, 78), (86, 85), (117, 85), (121, 77), (158, 85)]
    stones = [(fx + 12.5 * math.cos(a), fy - 1 + 3.6 * math.sin(a), rnd.uniform(1.9, 2.6))
              for a in np.linspace(0, math.tau, 10, endpoint=False) + .2]
    embers_on_logs = [(rnd.randint(92, 108), rnd.randint(76, 80)) for _ in range(6)]
    out = []
    for f in range(CAMP_FRAMES):
        ph = math.tau * f / CAMP_FRAMES
        lit = 1 + .22 * math.sin(ph * 2) + .12 * math.sin(ph * 3 + 1)  # the fire's brightness this frame
        g = Grid(CW, CH)

        # --- ground: a warm pool of firelight, then shadows cast away from the fire, then contact shadows
        q = ((x - fx) / (24 * lit ** .5)) ** 2 + ((y - fy) / (4.4 * lit ** .5)) ** 2
        g.put((q < 1) & (bay < .5 - q * .9), c(GLOW[0]))
        g.put((q < .45) & (bay < .3 - q), c(GLOW[1]))
        tent_sh = poly(x, y, [(FL[0] - 30, FL[1] - 3), (FL[0] + 2, FL[1] - 1), (FL[0] + 2, FL[1] + 3), (FL[0] - 36, FL[1] + 1)])
        g.put(tent_sh & (bay < .25), c(SHADE[0]))
        g.put(poly(x, y, [(BL[0] - 2, BL[1]), (FL[0], FL[1]), (FR[0] + 2, FR[1]), (FR[0] + 2, FR[1] + 2), (FL[0], FL[1] + 2), (BL[0] - 2, BL[1] + 2)]),
              c(SHADE[0]))
        for bx, by, bw in ((141, 74, 8), (131, 81, 8), (150, 84, 10)):
            sh = ((x - bx - 6) / (bw + 5)) ** 2 + ((y - by - .5) / 2.2) ** 2 < 1
            g.put(sh & (bay < .25 + .25 * (x < bx + bw)), c(SHADE[0]))
            g.put(((x - bx) / bw) ** 2 + ((y - by - .5) / 1.6) ** 2 < 1, c(SHADE[1]))
        # ash ring under the stones
        g.put((((x - fx) / 14) ** 2 + ((y - fy + .5) / 4.2) ** 2 < 1) & (bay < 0), c(SHADE[0]))

        # --- the tent is drawn at twice the resolution by tent_frames(); here only its guy ropes and stakes
        for a_, b_ in ((RF, (67, 80)), (RB, (2, 60))):
            for p in line((a_[0] + (1 if a_ is RF else -1), a_[1] + 1), b_)[1:]:
                g.dot(*p, c(ROPE[1]))
            g.dot(b_[0], b_[1], c(WOOD[1]))
            g.dot(b_[0], b_[1] - 1, c(WOOD[3]))
        for sx, sy in (FL, FR, BL):
            g.dot(int(sx), int(sy), c(WOOD[1]))

        # --- the barrels, standing to the right of the fire
        def barrel(cx, base, w, h):
            t = (y - (base - h)) / h
            hw = w / 2 * (.84 + .16 * np.sin(math.pi * np.clip(t, 0, 1)))
            u = (x - cx) / hw
            body = (t >= 0) & (t <= 1) & (np.abs(u) <= 1)
            day = np.clip(-u * .55 + .45, 0, 1)
            v = .22 + .58 * day * (1 - .25 * t)
            stave = np.abs(((u + 1) * 3.5) % 1 - .5) > .38
            v = np.where(stave & (np.abs(u) < .92), v - .14, v)
            hoop = np.zeros(x.shape, bool)
            for ht in (.1, .3, .7, .9):
                hy = (base - h) + ht * h + 1.2 * (1 - u * u)  # hoops bow toward us: we look down on them
                hoop |= np.abs(y - hy) < .55
            g.put(body, ramp(WOOD, v, bay, .4))
            g.put(body & hoop, ramp(IRON, .3 + .5 * day, bay, .4))
            fire_side = body & (u < -.35) & ((-u - .35) * lit * (1.25 - abs(cx - fx) / 70) + .03 * bay > .32)
            g.put(fire_side & ~hoop, c(WOOD_WARM[0]))
            g.put(fire_side & hoop, c(IRON_WARM[0]))
            lid_m = ((x - cx) / (hw * .98)) ** 2 + ((y - (base - h)) / 2.4) ** 2 < 1
            g.put(lid_m, c(WOOD[4]))
            g.put(lid_m & (np.abs(x - cx) < 1), c(WOOD[3]))  # a plank seam
            g.put(lid_m & ring(~lid_m), c(WOOD[2]))
            g.put(lid_m & (y < base - h - 1) & (x < cx - 1), c(WOOD[5]))
            g.put(ring(body | lid_m), c(INK))
            return body

        barrel(141, 74, 14, 22)
        barrel(131, 81, 15, 21)
        g.dot(127, 70, c(INK))  # the bung
        # a keg lying on its side at the front, chocked with a stone
        t = (x - 141) / 17
        hh = 4.6 * (.84 + .16 * np.sin(math.pi * np.clip(t, 0, 1)))
        u = (y - 79.5) / hh
        keg = (t >= 0) & (t <= 1) & (np.abs(u) <= 1)
        v = .24 + .6 * np.clip(-u * .5 + .5, 0, 1)
        stave = np.abs(((u + 1) * 2.5) % 1 - .5) > .38
        v = np.where(stave & (np.abs(u) < .9), v - .14, v)
        hoop = np.zeros(x.shape, bool)
        for ht in (.12, .88):
            hoop |= np.abs(x - (141 + ht * 17) + .8 * (1 - u * u)) < .55
        g.put(keg, ramp(WOOD, v, bay, .4))
        g.put(keg & hoop, ramp(IRON, .3 + .45 * np.clip(-u * .5 + .5, 0, 1), bay, .4))
        end = ((x - 141) / 1.6) ** 2 + ((y - 79.5) / 3.9) ** 2 < 1  # its end, turned to the fire
        g.put(end, c(WOOD_WARM[0] if lit > .95 else WOOD[4]))
        g.put(end & (np.abs(y - 79.5) < .6), c(WOOD[3]))
        g.put(ring(keg | end), c(INK))
        g.put((((x - 148) / 2.2) ** 2 + ((y - 84.6) / 1.2) ** 2 < 1), c(STONE[1]))

        # --- the fire: the back of the stone ring, the tripod's back leg, logs, flames, kettle, then the front
        def stone(sx, sy, r):
            m = ((x - sx) / r) ** 2 + ((y - sy) / (r * .7)) ** 2 < 1
            v = .55 - .5 * (y - sy) / r + .1 * bay
            g.put(m, ramp(STONE, v, bay, .5))
            near = m & (sy < fy - 1) & (y > sy)  # the back stones' faces catch the fire
            g.put(near & (lit > .9), c(WOOD_WARM[0]))
            g.put(ring(m) & (g.px < 0), c(INK))
        for sx, sy, r in stones:
            if sy < fy - 1:
                stone(sx, sy, r)

        def leg(foot, warm_side):
            tip = (APEX[0] + (APEX[0] - foot[0]) * .12, APEX[1] + (APEX[1] - foot[1]) * .12)
            d, tt = seg(x, y, foot, tip)
            m = d < 1.05
            sgn = (x - (foot[0] + tt * (tip[0] - foot[0]))) * (1 if foot[0] < APEX[0] else -1)
            col = np.where(sgn < 0, c(WOOD[4]), c(WOOD[2]))
            near = (np.hypot(x - fx, y - (fy - 8)) < 15 * lit) & (sgn * warm_side > 0)
            col = np.where(near, c(WOOD_WARM[1]), col)
            g.put(ring(m) & (g.px < 0) & (y < foot[1]), c(INK))
            g.put(m, col)

        leg((104, 73), 1)
        for (ax, ay), (bx, by) in (((92, 80), (100, 68)), ((109, 80), (101, 68)), ((96, 81), (106, 71))):
            d, tt = seg(x, y, (ax, ay), (bx, by))
            g.put(d < 1.1, ramp(WOOD[:3], .2 + .5 * (y < (ay + by) / 2), bay, .5))
        for ex, ey in embers_on_logs:
            g.dot(ex, ey, c(FIRE[3] if (ex + f) % 3 else FIRE[2]))
        # flames: a tapering body broken into tongues by noise that scrolls upward and loops every 8 frames
        hgt = fy + .5 - y
        Hf = 23 * (.9 + .1 * lit)
        sway = 1.1 * math.sin(ph + .3) * np.clip(hgt / Hf, 0, 1)
        hw = 8 * np.clip(1 - hgt / Hf, 0, 1) ** .85
        core = np.where(hw > 0, np.clip(1 - np.abs(x - fx - sway) / np.maximum(hw, 1e-6), 0, 1), 0)
        scroll = 24 * f / CAMP_FRAMES
        n = .65 * noise(random.Random(11), x - fx, y + scroll, 3, period=24) + .35 * noise(random.Random(12), x - fx, y + scroll, 1.6, period=24)
        inten = core ** .8 * (1.05 - .7 * hgt / Hf) + .62 * n * (.3 + hgt / Hf) - .08
        inten = np.where((hgt > -1) & (hgt < Hf + 4) & (np.abs(x - fx) < 11) & (y > 57), inten, 0)  # none above the lid
        body_f = inten > .2
        g.put(ring(body_f) & (inten > .02) & (hgt > 0), c(FIRE[0]))  # a dark-red lick only round the flames' edge
        for k, th in enumerate((.2, .36, .52, .7, .86)):
            g.put(inten > th, c(FIRE[k + 1]))
        # the kettle on its chain, right under the crown: domed lid and knob, a rim, a bellied body, a spout
        for j in range(APEX[1] + 2, 51):
            g.dot(APEX[0], j, c(IRON[3] if j % 2 else IRON[1]))
        for p in ((100, 51), (100, 52), (101, 53)):  # the S-hook
            g.dot(*p, c(IRON[2]))
        bail = [(94, 58), (94, 57), (95, 56), (96, 55), (97, 54), (98, 54), (99, 53), (100, 53), (102, 53), (103, 54),
                (104, 54), (105, 55), (106, 56), (107, 57), (107, 58)]
        for p in bail:
            g.dot(*p, c(IRON[1]))
        kx = 100.5
        rows = {56: 3.2, 57: 4.6, 58: 6.5, 59: 7, 60: 7.4, 61: 7.5, 62: 7.4, 63: 7, 64: 6.3, 65: 5.2, 66: 3.4}
        khw = np.zeros(x.shape)
        for j, w in rows.items():
            khw = np.where(np.floor(y) == j, w, khw)
        ku = (x - kx) / np.maximum(khw, 1e-6)
        kettle = (khw > 0) & (np.abs(ku) <= 1)
        v = .18 + .5 * np.clip(-ku * .55 + .45, 0, 1)
        g.put(kettle, ramp(IRON, v, bay, .3))
        lid = kettle & (y < 58)
        g.put(lid, ramp(IRON, .45 + .3 * np.clip(-ku, 0, 1), bay, .3))
        g.put(kettle & (np.floor(y) == 58), c(IRON[3]))  # the rim catches the sky
        g.put(kettle & (np.floor(y) == 58) & (ku > .3), c(IRON[2]))
        g.put(kettle & (y > 59) & (y < 63) & (np.abs(ku + .58) < .1), c(IRON[4]))  # a streak of cool light
        g.put(kettle & (y > 59) & (y < 64) & (np.abs(ku + .42) < .08), c(IRON[3]))
        warm = kettle & (y >= 66 - (lit > 1.05)) & (ku > -.75)
        g.put(warm, c(IRON_WARM[0]))  # firelight on its underside
        g.put(warm & (y >= 66) & (np.abs(ku) < .45) & (lit > 1.12), c(IRON_WARM[1]))
        g.dot(100, 55, c(IRON[3]))  # the knob
        g.dot(101, 55, c(IRON[2]))
        for p in ((108, 61), (109, 60), (110, 59), (111, 58)):  # the spout
            g.dot(*p, c(IRON[3]))
            g.dot(p[0], p[1] + 1, c(IRON[1]))
        g.put(ring(kettle) & ~np.isin(g.px, [c(h) for h in IRON]), c(INK))
        for sx, sy, r in stones:
            if sy >= fy - 1:
                stone(sx, sy, r)
        leg((85, 83), 1)
        leg((118, 83), -1)
        # rope lashing round the crown
        for i in range(APEX[0] - 1, APEX[0] + 2):
            for j in range(APEX[1] - 1, APEX[1] + 2):
                g.dot(i, j, c(ROPE[(i + j) % 2]))

        # --- grass tufts
        for tx, ty in tufts:
            for (dx, dy), k in (((0, 0), 1), ((-1, 0), 0), ((1, 0), 0), ((0, -1), 2), ((-1, -1), 1), ((1, -2), 1)):
                if g.px[ty + dy, tx + dx] < 0 or g.px[ty + dy, tx + dx] in (c(SHADE[0]), c(SHADE[1]), c(GLOW[0])):
                    g.dot(tx + dx, ty + dy, c(GRASS[k]))
        out.append(g.px)
    return np.array(out)


# ---------------------------------------------------------------- the tent, at twice the resolution
TENT_AT, TENT_W, TENT_H = (0, 12), 140, 136  # its grid's corner in camp pixels; size in half-pixels
CANVAS8 = ["#4F4430", "#625639", "#776A47", "#8B7E55", "#9E9163", "#B1A472", "#C4B784", "#D8CC9C"]
WARM3 = ["#B47A45", "#C98B4E", "#E8AE6A"]


def tent_frames():
    """The canvas tent drawn in half-size pixels for finer detail, in the scene's light and palette: an eight-tone
    canvas billowing between stitched seams, a lit ridge, a hem with grommets; the doorway with its flaps rolled and
    tied back, a dark interior, a striped bedroll and the front pole; the wisteria's dappled shade on the roof and the
    fire's light flickering up the near edge. Its outline is two half-pixels, as heavy as every other outline."""
    g0 = Grid(TENT_W, TENT_H)
    x, y, bay = TENT_AT[0] + g0.x / 2, TENT_AT[1] + g0.y / 2, g0.bay  # camp coordinates of each half-pixel
    side = poly(x, y, [BL, RB, RF, FL])
    front = poly(x, y, [RF, FL, FR])
    e1 = np.array([FL[0] - BL[0], FL[1] - BL[1]], float)
    e2 = np.array([RB[0] - BL[0], RB[1] - BL[1]], float)
    det = e1[0] * e2[1] - e1[1] * e2[0]
    a = ((x - BL[0]) * e2[1] - (y - BL[1]) * e2[0]) / det  # back (0) to front (1)
    b = (e1[0] * (y - BL[1]) - e1[1] * (x - BL[0])) / det  # hem (0) to ridge (1)
    q = (a * 3) % 1  # across each of the three canvas panels
    dapple_n = noise(random.Random(21), x * 1.4, y, 3.2)
    out = []
    for f in range(CAMP_FRAMES):
        ph = math.tau * f / CAMP_FRAMES
        lit = 1 + .22 * math.sin(ph * 2) + .12 * math.sin(ph * 3 + 1)  # the fire's brightness, as in camp_frames
        gust = f in (2, 3)
        g = Grid(TENT_W, TENT_H)
        # the side panel: lit toward the ridge, billowing between seams, a fold of shade beside each seam
        v = .5 + .36 * b - .25 * (1 - b) ** 4 - .05 * a + .07 * np.sin(math.pi * q) - .1 * np.clip(1 - q / .1, 0, 1)
        v = np.where(b > .975, v + .14, v)  # the ridge catches the light
        v = np.where(b < .035, v - .28, v)  # the hem
        seam = (np.abs(a - 1 / 3) < .011) | (np.abs(a - 2 / 3) < .011)
        v = np.where(seam & (b > .035) & (b < .975), v - .2, v)
        v = np.where((dapple_n > .15) & (y < 46 - 8 * dapple_n), v - .14, v)  # the wisteria's shade
        g.put(side, ramp(CANVAS8, v, bay, .2))
        stitch = seam & (np.floor(g0.y) % 3 == 0) & (b > .05) & (b < .96)
        g.put(side & stitch, c(CANVAS8[6]))
        for t in (.03, .34, .66, .97):  # grommets along the hem
            gx, gy = BL[0] + t * e1[0] + .012 * e2[0], BL[1] + t * e1[1] + .012 * e2[1] + .6
            gm = (np.abs(x - gx) < .55) & (np.abs(y - gy) < .55)
            g.put(gm & side, c(IRON[2]))
        # the front: in the daylight's lee, warmed by the fire along its near edge
        v = .34 + .14 * (1 - (y - RF[1]) / 49) + .06 * (x > 48)
        v = np.where((dapple_n > .15) & (y < 46 - 8 * dapple_n), v - .12, v)
        g.put(front, ramp(CANVAS8, v, bay, .2))
        edge_d = (FR[0] - x) - (FR[1] - y) * (FR[0] - RF[0]) / (FR[1] - RF[1])
        heat = np.clip(1 - edge_d / (3.6 * lit), 0, 1) * (y > 40)
        g.put(front & (heat + .25 * bay > .35), c(WARM3[0]))
        g.put(front & (heat + .25 * bay > .62), c(WARM3[1]))
        g.put(front & (heat + .25 * bay > .86) & (y > 52), c(WARM3[2]))
        g.put(front & (np.abs(edge_d - .25) < .3) & (y > 30), c(CANVAS8[2]))  # the hem of the front edge
        # the doorway: dark and deeper toward the peak, firelight on the floor, a striped bedroll, the front pole
        door = poly(x, y, [(48, 34), (41.5, 75), (55.5 + gust, 75)])
        g.put(door, ramp(INSIDE + ["#5E3F2A"], .15 + .35 * np.clip((y - 40) / 35, 0, 1), bay, .15))
        g.put(door & (y > 66) & (x > 47.5 - lit), c(INSIDE[1]))
        bed = ((x - 46.5) / 4.6) ** 2 + ((y - 72.2) / 2.1) ** 2 < 1
        g.put(bed & door, c(BEDROLL[0]))
        g.put(bed & door & (y < 71.7), c(BEDROLL[1]))
        g.put(bed & door & (np.abs(x - 45) < .5), c("#C8A07A"))  # a stripe round the roll
        g.put(bed & door & (np.abs(x - 49) < .5), c("#C8A07A"))
        pole = door & (x > 46.9) & (x < 48) & (y > 34) & (y < 69)
        g.put(pole, c(WOOD[3]))
        g.put(pole & (x < 47.4), c(WOOD[4]))
        # the flaps rolled back along the doorway: cylinders of canvas, lit on top, tied with rope halfway down
        dd = np.zeros(x.shape)
        for (x0, y0), (x1, y1) in (((48, 34), (41.5, 75)), ((48, 34), (55.5 + gust, 75))):
            d_, _ = seg(x, y, (x0, y0), (x1, y1))
            dd = np.where(d_ < 1.5, d_, dd)
            roll = front & ~door & (d_ < 1.5)
            g.put(roll, c(CANVAS8[4]))
            g.put(roll & (d_ < .6), c(CANVAS8[6] if x0 >= x1 else (WARM3[2] if lit > 1 else CANVAS8[5])))
            g.put(roll & (d_ > 1.1), c(CANVAS8[2]))
        for tx in (43.6, 52.6 + gust / 2):
            tie = front & (np.abs(y - 58) < .6) & (np.abs(x - tx) < 1.6)
            g.put(tie, c(ROPE[0]))
            g.put(tie & (y < 58), c(ROPE[1]))
        # the seam between side and front, the ridge pole's ends, then the outline round the whole tent
        d_, _ = seg(x, y, RF, FL)
        g.put((side | front) & (d_ < .35), c(CANVAS8[1]))
        body = side | front
        for (px, py), (qx, qy) in ((RF, (RF[0], RF[1] - 2.4)), (RB, (RB[0] - .8, RB[1] - 2.2))):
            d_, _ = seg(x, y, (px, py), (qx, qy))
            g.put(d_ < .55, c(WOOD[3]))
            g.put((d_ < .55) & (x < (px + qx) / 2), c(WOOD[4]))
            body = body | (d_ < .55)
        o1 = ring(body)
        g.put(o1 | ring(body | o1), c(INK))
        out.append(g.px)
    return np.array(out)


# ---------------------------------------------------------------- wheat and lavender by the tent's far corner
BREEZE_FRAMES, BREEZE_STEP = 8, .25
LAVENDER = ["#4B2F7E", "#6B49A8", "#8E6CCB", "#B49BE2", "#D8CBF5"]
LAV_LEAF = ["#4F6A47", "#71906A", "#9AB48E"]
STEM = ["#4F6A3A", "#6E8B52"]
WHEAT = ["#8C6A2C", "#B8913E", "#D9AE4E", "#F2D27A", "#EBDDA8"]


def breeze(f, x0):
    """How far (pixels) the breeze pushes a stem tip at column x0 in frame f: a wave rolling across the patch."""
    return 1.6 * math.sin(math.tau * f / BREEZE_FRAMES - x0 * .32)


def stem_px(bx, by, h, lean, push, bend=1.6):
    """The pixel column of a stem at each height: rooted at (bx, by), leaning, its tip pushed by the breeze."""
    return [(int(round(bx + lean * r + push * (r / h) ** bend)), by - r) for r in range(h + 1)]


FERN = ["#163D22", "#245A2D", "#3A7D39", "#5FA347", "#93CF6A"]


def fern(g, f, bx, by, fronds):
    """A fern: fronds arching out from one crown and drooping at their tips, with leaflets either side that shorten
    toward the tip, lit on top; the back fronds darker. fronds: (angle from upright in degrees, length) pairs."""
    for k, (ang, L) in enumerate(sorted(fronds, key=lambda a: -a[1])):  # longest (back) first
        a = math.radians(ang)
        tone = 1 if k < len(fronds) // 2 else 2
        push = breeze(f, bx + math.sin(a) * L) * .8
        prev = None
        for i in range(1, 2 * L + 1):
            t = i / (2 * L)
            px = bx + L * math.sin(a) * t + push * t * t
            py = by - L * math.cos(a) * t + .55 * L * abs(math.sin(a)) * t * t  # outer fronds arch over and droop
            if prev is not None and i % 2 == 0 and .15 < t < .95:
                dx, dy = px - prev[0], py - prev[1]
                n = math.hypot(dx, dy) or 1
                nx, ny = -dy / n, dx / n
                for j in range(1, 1 + max(1, round(2.4 * (1 - t) + .4))):
                    up = (nx, ny) if ny < 0 else (-nx, -ny)
                    down = (-up[0], -up[1])
                    g.dot(int(round(px + up[0] * j)), int(round(py + up[1] * j)), c(FERN[tone + 1]))
                    g.dot(int(round(px + down[0] * j)), int(round(py + down[1] * j)), c(FERN[tone - 1]))
            g.dot(int(round(px)), int(round(py)), c(FERN[tone]))
            prev = (px, py)
    for dx in (-1, 0, 1):
        g.dot(bx + dx, by, c(FERN[0]))  # the crown, in its own shade
        g.dot(bx + dx, by + 1, c(SHADE[1]))


def signpost(g):
    """A trail signpost in the background behind the tent's far corner: a weathered post with a cap and two arrow
    boards, one pointing on along the trail and one back to the camp, carved with lettering, nailed on. Smaller than
    the tent, as it stands further off; the tent hides part of it and the wheat grows in front of its foot."""
    px, top, ground = 7, 25, 66
    x, y = g.x, g.y
    post = (x > px) & (x < px + 2) & (y > top) & (y < ground)
    boards = []
    for y0, x0, x1, tip_left in ((28, 0, 15, True), (34, 2, 14, False)):
        m = np.zeros(x.shape, bool)
        for r in range(4):
            inset = (2, 0, 0, 2)[r]  # the point: the outer rows stop two pixels short of the tip
            a, b = (x0 + inset, x1) if tip_left else (x0, x1 - inset)
            m |= (y > y0 + r) & (y < y0 + r + 1) & (x > a) & (x < b + 1)
        boards.append((m, y0, x0, x1))
    allm = post | np.any([m for m, *_ in boards], 0)
    g.put(ring(allm), c(INK))
    g.put(post, c(WOOD[3]))
    g.put(post & (x > px + 1), c(WOOD[2]))  # the post's shaded side
    for j in (37, 44, 52, 59):  # grain
        g.dot(px + 1, j, c(WOOD[1]))
    for i, (j, col) in enumerate(((top - 1, WOOD[2]), (top - 2, WOOD[3]))):  # a little pyramid cap
        for k in range(px - 1 + i, px + 3 - i):
            g.dot(k, j, c(col if k < px + 1 else WOOD[2]))
    for m, y0, x0, x1 in boards:
        g.put(m, c(WOOD[4]))
        g.put(m & (y < y0 + 1), c(WOOD[5]))  # the lit top edge
        g.put(m & (y > y0 + 3), c(WOOD[3]))
        for i in range(x0 + 3, x1 - 2):  # carved lettering
            if (i * 7) % 5 in (0, 1, 3):
                g.dot(i, y0 + 1 + (i % 2), c(WOOD[1]))
        g.dot(px + 1, y0 + 2, c(IRON[3]))  # the nail
    g.put((((x - px - 1) / 3.5) ** 2 + ((y - ground) / 1.2) ** 2 < 1) & ~allm & (g.px < 0), c(SHADE[0]))


def wheat_frames():
    """Golden wheat behind the tent's far corner: stalks with a leaf blade, heads of kernels in a herringbone, awns;
    the heavy heads nod further than their stems."""
    rnd = random.Random(5)
    stalks = [(bx, rnd.randint(67, 69), rnd.randint(14, 18), rnd.uniform(-.08, .08)) for bx in (1, 3, 5, 7, 10)]
    out = []
    for f in range(BREEZE_FRAMES):
        g = Grid(CW, CH)
        signpost(g)
        for bx, by, h, lean in stalks:
            pts = stem_px(bx, by, h, lean, breeze(f, bx) * 1.3)
            for r, (px, py) in enumerate(pts[:h - 4]):
                g.dot(px, py, c(WHEAT[0] if r < h * .45 else WHEAT[1]))
            lx, ly = pts[h // 3]
            g.dot(lx - 1, ly - 1, c(STEM[1]))  # a leaf blade
            g.dot(lx - 2, ly - 2, c(STEM[1]))
            for r in range(h - 5, h + 1):  # the head: kernels either side of the spine on alternate rows
                px, py = pts[r]
                g.dot(px, py, c(WHEAT[2]))
                if (r - h) % 2 == 0:
                    g.dot(px - 1, py, c(WHEAT[3]))
                    g.dot(px + 1, py, c(WHEAT[0]))
            tx, ty = pts[h]
            for k in (1, 2, 3):  # awns, swept further by the wind
                g.dot(tx + round(breeze(f, bx) * .4 * k / 3), ty - k, c(WHEAT[4]))
        fern(g, f, 153, 71, [(-70, 7), (-35, 9), (5, 10), (40, 9), (75, 7)])  # peeking out behind the barrels
        out.append(g.px)
    return np.array(out)


def lavender_frames():
    """Lavender in front of the tent's far corner: a cushion of grey-green leaves, slim stems, flower spikes in
    whorls, lit on the daylight side."""
    rnd = random.Random(6)
    plants = [(3, 77), (9, 75), (15, 78)]
    stems = {p: [(dx0, rnd.randint(8, 12), dx0 * .11 + rnd.uniform(-.04, .04)) for dx0 in (-2, 0, 2)] for p in plants}
    out = []
    for f in range(BREEZE_FRAMES):
        g = Grid(CW, CH)
        for bx, by in plants:
            g.dot(bx, by + 1, c(SHADE[0]))
            g.dot(bx + 1, by + 1, c(SHADE[0]))
            for dx0, h, lean in stems[(bx, by)]:
                x0 = bx + dx0
                pts = stem_px(x0, by - 1, h, lean, breeze(f, x0))
                for px, py in pts[:h - 3]:
                    g.dot(px, py, c(STEM[1]))
                for r in range(h - 4, h + 1):
                    px, py = pts[r]
                    g.dot(px, py, c(LAVENDER[2]))
                    if (h - r) % 2 == 1:
                        g.dot(px - 1, py, c(LAVENDER[3]))
                        g.dot(px + 1, py, c(LAVENDER[1]))
                tx, ty = pts[h]
                g.dot(tx, ty, c(LAVENDER[4]))
                g.dot(tx, ty - 1, c(LAVENDER[3]))
            for dx, dy, k in ((-2, 0, 0), (-1, 0, 1), (0, 0, 1), (1, 0, 1), (2, 0, 0), (-1, -1, 2), (0, -1, 1),
                              (1, -1, 0), (0, -2, 2)):  # the leafy cushion at the base
                g.dot(bx + dx, by + dy, c(LAV_LEAF[k]))
        fern(g, f, 71, 80, [(-78, 9), (-50, 11), (-22, 12), (8, 12), (34, 11), (62, 9), (84, 7)])  # by the tent's door
        out.append(g.px)
    return np.array(out)


# ---------------------------------------------------------------- the wisteria the tent stands under
TREE_AT = (-2, -52)  # the tree's grid origin in camp pixels: its crown rises above the camp's own grid
TW, TH = 108, 77  # the grid stops at camp row 25: below it every tree pixel is behind the tent, so none is stored
WBARK = ["#2B221C", "#45372D", "#64513F", "#857059", "#A8927A"]
WLEAF = ["#23401F", "#335E2A", "#4A7F35", "#679F43", "#8EC05A"]
BLOOM = ["#3E2A68", "#5C4192", "#7E62BC", "#A68CDB", "#CDBDF0", "#EDE6FB"]
LIGHT = np.array([-.55, -.72, .42]) / np.linalg.norm([-.55, -.72, .42])  # the camp's daylight, in camp coordinates
# the trunk and limbs as tapering curves (start, bend, end, width at start, width at end), in camp pixels. The tree
# stands behind the tent: its foot is hidden by the canvas and the trunk shows above the ridge
TREE_LIMBS = [((41, 72), (40, 40), (44, 6), 8, 5),  # the trunk
              ((44, 8), (34, 0), (20, -8), 3.8, 1.8),
              ((44, 6), (38, -8), (34, -22), 3.4, 1.8),
              ((45, 6), (52, -8), (58, -24), 3.4, 1.8),
              ((45, 8), (60, 2), (74, -6), 3.2, 1.6),
              ((34, -10), (28, -20), (26, -28), 2, 1.2),  # twigs
              ((58, -20), (66, -26), (70, -30), 1.8, 1)]
# the crown: masses of foliage at different heights and depths (centre, radii, depth); top ones sit behind
CROWN = [((56, -30), (16, 11), 0), ((40, -35), (14, 9), 0), ((24, -28), (14, 9), 1), ((36, -17), (22, 12), 2),
         ((15, -8), (13, 8), 3), ((72, -12), (14, 10), 3), ((62, -14), (12, 8), 4), ((46, -6), (14, 8), 5)]


def curve(a, b, cc, n=24):
    ts = np.linspace(0, 1, n)
    return ((1 - ts) ** 2 * a[0] + 2 * (1 - ts) * ts * b[0] + ts * ts * cc[0],
            (1 - ts) ** 2 * a[1] + 2 * (1 - ts) * ts * b[1] + ts * ts * cc[1], ts)


def wisteria_frames():
    """A wisteria in bloom standing behind the tent and spreading over it: one thick trunk rising from behind the
    canvas, forking into limbs that fan out under an irregular crown of foliage masses at different heights. Each mass
    is shaded as one lit volume, bumpy with leaf clumps at its edge, green on top and purple with blossom underneath;
    racemes hang from each mass in bunches, longest in the middle, and sway in the breeze."""
    rnd = random.Random(9)
    g0 = Grid(TW, TH)
    x, y = g0.x + TREE_AT[0], g0.y + TREE_AT[1]  # camp coordinates
    bay = g0.bay
    L2 = LIGHT[:2] / np.linalg.norm(LIGHT[:2])

    # --- wood: trunk, roots and limbs as tapering cylinders, lit on the daylight side, outlined on the shadow side
    wood = np.full(x.shape, -1)
    inside_any = np.zeros(x.shape, bool)
    ring_any = np.zeros(x.shape, bool)
    grain = noise(random.Random(31), x * .5, y * 1.4, 2.2)
    for k, (a, b, cc, w0, w1) in enumerate(TREE_LIMBS):
        px, py, ts = curve(a, b, cc)
        d = np.full(x.shape, 1e9)
        kk = np.zeros(x.shape, int)
        for i in range(len(ts)):
            di = np.hypot(x - px[i], y - py[i])
            m = di < d
            d, kk = np.where(m, di, d), np.where(m, i, kk)
        tx, ty = np.gradient(px), np.gradient(py)
        tl = np.hypot(tx, ty)
        ox, oy = -ty[kk] / tl[kk], tx[kk] / tl[kk]
        hw = (w0 + (w1 - w0) * ts[kk]) / 2
        sgn = ((x - px[kk]) * ox + (y - py[kk]) * oy) / hw
        inside = d < hw
        lam = np.clip(-np.sign(ox * L2[0] + oy * L2[1]) * -sgn * .7 + .45, 0, 1)
        v = .1 + .7 * lam + .12 * grain
        wood = np.where(inside & ~inside_any, ramp(WBARK, v, bay, .35), wood)
        shadow_side = (np.sign(sgn) * (ox * L2[0] + oy * L2[1])) > -.2
        ring_any |= (d >= hw) & (d < hw + 1) & shadow_side
        inside_any |= inside

    # --- the crown: leaf clumps filling each mass, the mass shading the whole, the clump giving the leafy edge
    clumps = []
    for mi, ((mx, my), (rx, ry), depth) in enumerate(CROWN):
        for _ in range(int(rx * ry / 4.5)):
            a = rnd.uniform(0, math.tau)
            rr = math.sqrt(rnd.random())
            clumps.append((mx + rx * .84 * rr * math.cos(a), my + ry * .9 * rr * math.sin(a), rnd.uniform(2.8, 4.6), mi))
    best = np.full(x.shape, -1e9)
    owner = np.full(x.shape, -1)
    clam = np.zeros(x.shape)
    for cx, cy, r, mi in clumps:
        dx, dy = (x - cx) / r, (y - cy) / r
        d2 = dx * dx + dy * dy
        h = np.sqrt(np.clip(1 - d2, 0, 1))
        z = np.where(d2 < 1, CROWN[mi][2] * 20 + r * h + (cy - CROWN[mi][0][1]) * .4, -1e9)
        win = z > best
        best, owner = np.where(win, z, best), np.where(win, mi, owner)
        clam = np.where(win, np.clip(dx * LIGHT[0] + dy * LIGHT[1] + h * LIGHT[2], 0, 1), clam)
    crown = owner >= 0
    mx_ = np.array([m[0][0] for m in CROWN])[np.maximum(owner, 0)]
    my_ = np.array([m[0][1] for m in CROWN])[np.maximum(owner, 0)]
    rx_ = np.array([m[1][0] for m in CROWN])[np.maximum(owner, 0)]
    ry_ = np.array([m[1][1] for m in CROWN])[np.maximum(owner, 0)]
    ex, ey = np.clip((x - mx_) / rx_, -1, 1), np.clip((y - my_) / ry_, -1, 1)
    ez = np.sqrt(np.clip(1 - ex * ex - ey * ey, 0, 1))
    mlam = np.clip(ex * LIGHT[0] + ey * LIGHT[1] + ez * LIGHT[2], 0, 1)
    v = .06 + .5 * mlam + .34 * clam - .22 * np.clip(ey, 0, 1)
    patch = noise(random.Random(41), x, y, 3.5)
    bloom = ey + .55 * patch > .15  # blossom gathers on the lower half of each mass, in patches
    crown_px = np.where(bloom, ramp(BLOOM[:5], v + .04, bay, .35), ramp(WLEAF, v, bay, .35))

    # racemes: bunches hanging from the underside of each mass, longest under its middle
    racemes = []
    for (mx, my), (rx, ry), depth in CROWN:
        for _ in range(max(2, int(rx / 5))):  # a few bunches under each mass, with gaps between them
            e0 = rnd.uniform(-.75, .75)
            for _ in range(rnd.randint(3, 5)):
                e = e0 + rnd.uniform(-.12, .12)
                xx = int(round(mx + e * rx))
                top_y = my + ry * .86 * math.sqrt(max(0, 1 - e * e)) - 1.5
                L = int(round((3 + 10 * (1 - abs(e)) ** .8) * rnd.uniform(.5, 1.2)))
                racemes.append((xx, int(round(top_y)), max(2, L), depth))
    racemes.sort(key=lambda r: (r[3], -r[2]))

    out = []
    for f in range(BREEZE_FRAMES):
        g = Grid(TW, TH)
        g.put(ring_any & ~inside_any, c(INK))
        g.put(inside_any, wood)
        g.put(crown, crown_px)
        for rx, ry, L, depth in racemes:
            push = breeze(f, rx)
            for r in range(L + 1):
                t = r / L
                cx = int(round(rx + push * t ** 1.5)) - TREE_AT[0]
                w = 1 if t > .6 else 2
                tone = 3 if t < .3 else 2 if t < .65 else 1 if t < .9 else 0
                for dx in range(w):
                    g.dot(cx + dx, ry + r - TREE_AT[1], c(BLOOM[tone + 1] if dx == 0 and w == 2 else BLOOM[tone]))
        out.append(g.px)
    return np.array(out)


# ---------------------------------------------------------------- the lantern
LW, LH = 26, 42
PIVOT = (13, 0)
LANTERN_FRAMES, LANTERN_STEP = 8, .3
SWING = 7  # degrees each way


def lantern_frames():
    out = []
    for f in range(LANTERN_FRAMES):
        ph = math.tau * f / LANTERN_FRAMES
        th = math.radians(SWING * math.sin(ph))
        tl = math.radians(SWING * 1.6 * math.sin(ph - .9))  # the tassel trails the swing
        glow = 1 + .1 * math.sin(2 * ph + .6) + .05 * math.sin(5 * ph)
        g = Grid(LW, LH)
        x, y, bay = g.x - PIVOT[0], g.y - PIVOT[1], g.bay
        # into the lantern's own frame: undo the swing about the pivot
        lx = x * math.cos(th) + y * math.sin(th)
        ly = -x * math.sin(th) + y * math.cos(th)
        body = ((lx / 7.2) ** 2 + ((ly - 19) / 8.6) ** 2) < 1
        # a halo of warm light on the card round the paper
        d = np.sqrt((lx / 7.2) ** 2 + ((ly - 19) / 8.6) ** 2)
        g.put((d < 1.55 * glow) & (bay < -.05), c(GLOW[0]))
        g.put((d < 1.3 * glow) & (bay < .2), c(GLOW[0]))
        g.put((d < 1.18 * glow) & (bay < .1), c(GLOW[1]))
        cord = (np.abs(lx) < .55) & (ly >= 0) & (ly < 9)
        g.put(cord, c(WOOD[1]))
        # paper lit from within: brightest at the heart, darker toward the rim; bamboo ribs ring it
        r2 = (lx / 7.2) ** 2 + ((ly - 19) / 8.6) ** 2
        v = (1 - .7 * r2) * glow - .12
        rib = ((ly - 11.2) % 2.6) < .9
        v = np.where(rib, v - .22, v)
        g.put(body, ramp(PAPER, v, bay, .3))
        g.put(ring(body) & (ly > 11) & (ly < 27), c(INK))
        for y0, w in ((9, 4.6), (26.6, 4.2)):  # lacquered caps with a gilt edge
            cap = (np.abs(lx) <= w) & (ly >= y0) & (ly < y0 + 2.4)
            gilt = cap & (np.abs(ly - (y0 + (1.9 if y0 < 20 else .5))) < .6)
            g.put(cap, c(INK))
            g.put(gilt, c(GOLD[1]))
            g.put(gilt & (np.abs(lx) < 1.5), c(GOLD[2]))
        hook = (np.abs(lx) < 1.2) & (ly >= 7.6) & (ly < 9)
        g.put(hook, c(GOLD[0]))
        # the tassel, hung from the bottom cap and swinging on its own
        tx, ty = x + 29 * math.sin(th), y - 29 * math.cos(th)  # from the swung bottom cap
        ux = tx * math.cos(tl) + ty * math.sin(tl)
        uy = -tx * math.sin(tl) + ty * math.cos(tl)
        knot = (np.abs(ux) < 1.3) & (uy >= 0) & (uy < 2)
        strands = (np.abs(ux) < 1.6 - uy * .08) & (uy >= 2) & (uy < 9)
        g.put(strands, np.where(np.abs(ux) < .5, c(TASSEL[1]), c(TASSEL[0])))
        g.put(knot, c(GOLD[1]))
        g.put(knot & (np.abs(ux) < .5), c(GOLD[2]))
        out.append(g.px)
    return np.array(out)


# ---------------------------------------------------------------- clouds over the camp
CLOUD = ["#B9B3C6", "#D3CEDD", "#F2F0F5", "#FFFFFF"]  # cool lavender-grey underside to a white crown
SUN = np.array([.55, -.72, .42]) / np.linalg.norm([.55, -.72, .42])  # on the card the camp's daylight comes from the upper right
CLOUDS = [  # (x, y) on the card, width and height in art pixels, pixels drifted per loop, seconds per loop
    # a loose diagonal stepping down toward the tree, clear of the top edge, the text, the smoke and the crown
    (444, 18, 15, 6, 8, 26), (510, 32, 36, 13, 10, 34), (606, 58, 24, 9, 10, 30)]


def cloud(rnd, w, h):
    """A pixel cloud: round puffs on a flat base, the biggest in the middle; lit from the upper right, a cool shadow
    gathering under the belly."""
    g = Grid(w, h)
    x, y = g.x, g.y
    base = h - 1
    puffs = [(w / 2 + rnd.uniform(-1, 1), base - h * .25, h * .62)]
    for side in (-1, 1):
        px, r = w / 2, h * .62
        while True:
            r *= rnd.uniform(.62, .8)
            px += side * (r * 1.45 + rnd.uniform(0, 1))
            if r < 2 or abs(px - w / 2) + r > w / 2:
                break
            puffs.append((px, base - r * .55, r))
    z1 = np.full(x.shape, -1e9)
    nx = ny = nz = np.zeros(x.shape)
    for cx, cy, r in puffs:
        dx, dy = (x - cx) / r, (y - cy) / r
        d2 = dx * dx + dy * dy
        z = np.where((d2 < 1) & (y <= base + .5), r * np.sqrt(np.clip(1 - d2, 0, 1)), -1e9)
        win = z > z1
        z1, nx, ny, nz = np.where(win, z, z1), np.where(win, dx, nx), np.where(win, dy, ny), np.where(win, np.sqrt(np.clip(1 - d2, 0, 1)), nz)
    on = z1 > -1e8
    lam = np.clip(nx * SUN[0] + ny * SUN[1] + nz * SUN[2], 0, 1)
    v = .2 + .8 * lam - .4 * (y > base - 1.5) - .15 * (y > base - 3)
    g.put(on, ramp(CLOUD, v, g.bay, .35))
    return g.px


def clouds_svg(rnd):
    """The clouds, each drifting downwind (leftward on the card, with the smoke and the breeze) a pixel at a time,
    fading in and out at the ends of its loop. Returns (css, svg)."""
    css = ("@keyframes cg{0%{opacity:0}2%{opacity:.5}4%{opacity:1}96%{opacity:.5}98%{opacity:0}100%{opacity:0}}"
           ".cg{animation:cg 1s step-end infinite;animation-duration:inherit;animation-delay:inherit}")
    svg = ""
    for k, (cx, cy, w, h, drift, dur) in enumerate(CLOUDS):
        px = cloud(rnd, w, h)
        css += (f"@keyframes cd{k}{{0%{{transform:translateX(0)}}100%{{transform:translateX(-{drift}px)}}}}"
                f".cd{k}{{animation:cd{k} {dur}s steps({drift},end) -{rnd.uniform(0, dur):.1f}s infinite}}")
        svg += (f'<g transform="translate({cx} {cy}) scale({PX})"><g class="cd{k}"><g class="cg">'
                f'{runs(px >= 0, px)}</g></g></g>')
    return css, svg


# ---------------------------------------------------------------- particles: embers, smoke, steam
DOT_TICKS = (2, 3, 4, 6)  # all of them land on even ticks or every third, so the card is redrawn on few moments


def particles(rnd, kind, n, start, spread, rise, dur, drift, stages):
    """n particles of one kind rising `rise` pixels (falling if negative) a pixel per step from around `start`,
    drifting downwind in pixel steps; each changes colour (and size) through `stages`, then is gone. Every step,
    drift and colour change lands on a tick of one shared clock: dots stepping on their own random beats made the
    browser redraw the whole card almost every screen frame. Keyframes are shared per kind."""
    steps = abs(rise)
    css = (f"@keyframes {kind}y{{0%{{transform:translateY(0);animation-timing-function:steps({steps},end)}}"
           f"100%{{transform:translateY({-rise}px)}}}}")
    for v in range(3):  # three drift paths per kind, sampled on the dot's own steps
        pts, last, amp, wav = [], None, rnd.uniform(.8, 2.2), rnd.uniform(1, 2)
        for i in range(steps + 1):
            u = i / steps
            xv = round(drift * u ** 1.3 + amp * math.sin(math.tau * wav * u + v))
            if xv != last:
                pts.append((u * 100, xv))
                last = xv
        css += f"@keyframes {kind}x{v}{{" + "".join(f"{p:.3f}%{{transform:translateX({xv}px)}}" for p, xv in pts) + "}"
    ends = [round(e / 100 * steps) / steps * 100 for e, _ in stages]  # colour changes on step boundaries too
    for k, e in enumerate(ends):
        s0 = ends[k - 1] if k else 0
        css += (f"@keyframes {kind}s{k}{{0%{{opacity:{1 if s0 == 0 else 0}}}" + (f"{s0:.3f}%{{opacity:1}}" if s0 else "")
                + f"{e:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
                # hidden unless animating: with reduced motion no dot freezes in mid-air
                f".{kind}s{k}{{opacity:0;animation:{kind}s{k} 1s step-end infinite;animation-duration:inherit;"
                f"animation-delay:inherit}}")
    svg = ""
    for i in range(n):
        d0 = rnd.uniform(*dur)  # the dot's natural pace; its step is the nearest whole number of ticks
        step = min(DOT_TICKS, key=lambda t: abs(t * TICK * steps - d0)) * TICK
        d = steps * step
        dl = f"-{(int(rnd.uniform(0, d0) / step) % steps) * step:.4f}s"
        sx, sy = start[0] + rnd.randint(-spread, spread), start[1] + rnd.randint(-1, 1)
        kids = "".join(f'<g class="{kind}s{k}">{shape}</g>' for k, (_, shape) in enumerate(stages))
        svg += (f'<g transform="translate({sx} {sy})"><g style="animation:{kind}y {d:.4f}s {dl} infinite">'
                f'<g style="animation:{kind}x{rnd.randrange(3)} {d:.4f}s step-end {dl} infinite">{kids}</g></g></g>')
    return css, svg


def dots(pix):
    """A few pixels as stroked runs: pix is a list of (x, y, colour)."""
    return "".join(f'<path stroke="{col}" d="M{x} {y + .5}h1"/>' for x, y, col in pix)


# ---------------------------------------------------------------- frames to SVG
def runs(mask, col):
    """Each colour's pixels as one path of row runs: a 1-unit stroke along each run, relative moves between runs."""
    out = {}
    H, W = mask.shape
    for j in range(H):
        row, m = col[j], mask[j]
        i = 0
        while i < W:
            if m[i]:
                cc = row[i]
                k = i + 1
                while k < W and m[k] and row[k] == cc:
                    k += 1
                out.setdefault(int(cc), []).append((i, j, k - i))
                i = k
            else:
                i += 1
    paths = []
    for cc in sorted(out):
        d, px, py = [], 0, 0
        for i, j, n in out[cc]:
            d.append(f"m{i - px} {j - py}h{n}")
            px, py = i + n, j
        paths.append(f'<path stroke="{PAL[cc]}" d="M0 .5{"".join(d)}"/>')
    return "".join(paths)


def frames_svg(stack, name, step):
    """A stack of frames as a base layer (pixels that never change, in their commonest colour) plus, per frame, only
    the pixels that differ, each frame shown in its own slot of the loop. Returns (css, svg)."""
    F = len(stack)
    present = (stack >= 0).all(0)
    counts = np.stack([(stack == stack[k]).sum(0) for k in range(F)])
    common = np.take_along_axis(stack, counts.argmax(0)[None], 0)[0]
    svg = runs(present, common)
    for k in range(F):
        diff = (stack[k] >= 0) & ~(present & (stack[k] == common))
        shown = np.where(diff, stack[k], np.where(present, common, -1))  # what frame k shows: its changes over the base
        assert (shown == stack[k]).all(), f"frame {k} of {name} would not rebuild"
        svg += f'<g class="{name}{" {}0".format(name) if k == 0 else ""}" style="animation-delay:-{((F - k) % F) * step:.2f}s">{runs(diff, stack[k])}</g>'
    css = (f"@keyframes {name}{{0%{{opacity:1}}{100 / F:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
           f".{name}{{opacity:0;animation:{name} {F * step:.2f}s step-end infinite}}.{name}0{{opacity:1}}")
    return css, svg


def scene(W, H):
    """The lanterns and the camp placed on a W x H card. Returns (css, svg)."""
    rnd = random.Random(33)
    lcss, lsvg = frames_svg(lantern_frames(), "lf", LANTERN_STEP)
    ccss, csvg = frames_svg(camp_frames(), "cf", CAMP_STEP)
    wcss, wsvg = frames_svg(wheat_frames(), "wf", BREEZE_STEP)
    vcss, vsvg = frames_svg(lavender_frames(), "vf", BREEZE_STEP)
    tcss_, tsvg_ = frames_svg(wisteria_frames(), "tf", BREEZE_STEP)
    ncss, nsvg = frames_svg(tent_frames(), "nf", CAMP_STEP)
    fx, fy = FIRE_AT
    ecss, esvg = particles(rnd, "e", 7, (fx, fy - 10), 8, 38, (1.6, 2.6), 6,
                           [(35, dots([(0, 0, FIRE[5])])), (70, dots([(0, 0, FIRE[3])])), (95, dots([(0, 0, FIRE[1])]))])
    scss, ssvg = particles(rnd, "s", 6, (fx, 48), 3, 46, (3.2, 4.6), 16,
                           [(30, dots([(0, 0, SMOKE[0])])),
                            (65, dots([(0, 0, SMOKE[1]), (1, 0, SMOKE[1]), (0, 1, SMOKE[1]), (1, 1, SMOKE[0])])),
                            (95, dots([(0, 0, SMOKE[2]), (1, 1, SMOKE[2]), (2, 0, SMOKE[2]), (1, -1, SMOKE[2])]))])
    tcss, tsvg = particles(rnd, "t", 3, (111, 56), 0, 14, (1.8, 2.6), 3,
                           [(35, dots([(0, 0, STEAM[1])])), (75, dots([(0, 0, STEAM[1]), (1, 0, STEAM[0]), (0, -1, STEAM[0])])),
                            (95, dots([(0, 0, STEAM[0]), (2, -1, STEAM[0])]))])
    kcss, ksvg = clouds_svg(rnd)
    pcss, psvg = particles(rnd, "w", 5, (44, 4), 30, -48, (5.5, 8), 14,  # wisteria petals drifting down
                           [(55, dots([(0, 0, BLOOM[4])])), (85, dots([(0, 0, BLOOM[3])])), (97, dots([(0, 0, BLOOM[2])]))])
    css = kcss + lcss + ccss + ncss + wcss + vcss + tcss_ + ecss + scss + tcss + pcss
    s = PX
    lx = 30  # the lanterns' pivots, in from each top corner
    lift = -12  # cords shortened (their tops run off the card's edge) so the tassels clear the heading below
    lant = (f'<g transform="translate({lx - PIVOT[0] * s} {lift}) scale({s})">{lsvg}</g>'
            f'<g transform="translate({W - lx + PIVOT[0] * s} {lift}) scale(-{s} {s})">{lsvg}</g>')
    cx0, cy0 = W - 28 - CW * s, H - 8 - CH * s  # 28 in from the right: the text's left margin
    camp = (f'<g transform="translate({cx0 + CW * s} {cy0}) scale(-{s} {s})">'  # mirrored: tent on the right
            f'<g transform="translate({TREE_AT[0]} {TREE_AT[1]})">{tsvg_}</g>'  # the wisteria, in the background
            f'{wsvg}{ssvg}{esvg}{csvg}'
            f'<g transform="translate({TENT_AT[0]} {TENT_AT[1]}) scale(.5)">{nsvg}</g>'  # the tent, in half-size pixels
            f'{vsvg}{tsvg}{psvg}</g>')  # wheat behind the tent, lavender in front of it
    return css, f'<g aria-hidden="true" shape-rendering="crispEdges" fill="none">{ksvg}{lant}{camp}</g>'


if __name__ == "__main__":  # a standalone preview: python3 src/camp.py > camp.svg
    css, svg = scene(420, 200)
    print(f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="200" viewBox="0 0 420 200"><style>{css}</style>'
          f'<rect width="420" height="200" fill="#E7E2D5"/>{svg}</svg>')
