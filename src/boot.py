"""Shared motion bits for the profile cards: the portrait's glitch timing and the line cursor."""
from common import INK

RGREEN = "#39FF14"  # radium green, as in mix.py (kept here so mix can import this module)


def glitch_css(C, delay, a=(-8, 5), b=(7, -4)):
    """The portrait's radium glitch, every C seconds; each burst keeps the original 0.2s shape whatever C is."""
    p = lambda d: f"{100 * (C - d) / C:.2f}%"
    return (f"@keyframes g1{{0%,{p(.63)},100%{{transform:translateX(0);visibility:hidden}}{p(.594)}{{transform:translateX({a[0]}px);visibility:visible}}"
            f"{p(.486)}{{transform:translateX({a[1]}px)}}{p(.396)}{{visibility:hidden}}}}"
            f"@keyframes g2{{0%,{p(.558)},100%{{transform:translateX(0);visibility:hidden}}{p(.522)}{{transform:translateX({b[0]}px);visibility:visible}}"
            f"{p(.414)}{{transform:translateX({b[1]}px)}}{p(.36)}{{visibility:hidden}}}}"
            f".g1{{visibility:hidden;animation:g1 {C}s steps(1,end) {delay:.2f}s infinite}}"
            f".g2{{visibility:hidden;animation:g2 {C}s steps(1,end) {delay:.2f}s infinite}}")


def cursor(x, y, fs, cls):
    """A line cursor: radium green with an ink edge so it reads on plaster."""
    return (f'<rect class="{cls}" x="{x:.2f}" y="{y - fs * 0.82:.2f}" width="2" height="{fs * 1.02:.2f}" '
            f'fill="{RGREEN}" stroke="{INK}" stroke-width=".7"/>')
