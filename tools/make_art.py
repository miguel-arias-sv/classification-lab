"""Draw the illustrations in assets/art/ as small SVG files.

The character is Miguel Arias's own cartoon (assets/art/miguel.svg); everything around it is drawn here.

    python tools/make_art.py
"""

from math import cos, exp, pi, sin
from pathlib import Path
from random import Random
import re

ART = Path(__file__).resolve().parents[1] / "assets" / "art"
W, H = 760, 420

RED, RUST, DEEP = "#8d1216", "#ac4d36", "#821119"
RAIN, SNOW, INK, PAPER = "#2a78d6", "#b3262b", "#211a1a", "#ffffff"
SKY_RAIN, SKY_SNOW, CREAM, GROUND = "#d6e6f8", "#f9e4e0", "#faf6f4", "#eadfdb"


TOQUE = (
    f'<g stroke="{INK}" stroke-width="13" stroke-linejoin="round"><path d="M470 640C470 330 1150 330 1150 640Z" fill="{RED}"/>'
    f'<path d="M640 600C650 480 700 430 740 412M980 600C970 480 920 430 880 412M810 600V405" fill="none" stroke="{DEEP}"/>'
    '<rect x="436" y="600" width="748" height="112" rx="52" fill="#fff"/>'
    f'<path d="M520 610V702M610 610V702M700 610V702M790 610V702M880 610V702M970 610V702M1060 610V702" stroke="#d9cfcc" stroke-width="10"/>'
    '<circle cx="810" cy="372" r="66" fill="#fff"/></g>'
)


def face(x=14, y=-46, s=0.30, flip=False, toque=False):
    """Miguel's bust, standing on the bottom edge of the panel, with an optional winter hat."""
    inner = re.search(r"<svg[^>]*>(.*)</svg>", (ART / "miguel.svg").read_text(encoding="utf-8"), re.S).group(1)
    inner += TOQUE if toque else ""
    turn = f"translate({x + 1330 * s} {y}) scale({-s} {s})" if flip else f"translate({x - 200 * s} {y}) scale({s})"
    return f'<g transform="{turn}">{inner}</g>'


def drop(x, y, r=12, fill=RAIN, o=1):
    return (f'<path d="M{x} {y - 1.5 * r}C{x + .4 * r} {y - .7 * r} {x + r} {y - .2 * r} {x + r} {y + .35 * r}'
            f'A{r} {r} 0 0 1 {x - r} {y + .35 * r}C{x - r} {y - .2 * r} {x - .4 * r} {y - .7 * r} {x} {y - 1.5 * r}Z" '
            f'fill="{fill}" opacity="{o}"/>')


def flake(x, y, r=14, color=SNOW, w=2.6, o=1):
    arms = []
    for k in range(6):
        a = k * pi / 3 + pi / 6
        arms.append(f"M{x} {y}L{x + r * cos(a):.1f} {y + r * sin(a):.1f}")
        bx, by = x + .62 * r * cos(a), y + .62 * r * sin(a)
        for d in (-.7, .7):
            arms.append(f"M{bx:.1f} {by:.1f}L{bx + .36 * r * cos(a + d):.1f} {by + .36 * r * sin(a + d):.1f}")
    return f'<path d="{"".join(arms)}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none" opacity="{o}"/>'


def line(pts, color=INK, w=4, dash="", fill="none", o=1):
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    dash = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"{dash}/>'


def text(x, y, s, size=20, color=INK, weight=700, anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-family="system-ui,Segoe UI,Roboto,sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{s}</text>')


def card(x, y, w, h, fill=PAPER, stroke=GROUND, r=16):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def scene(name, title, *parts, bg=CREAM, w=W, h=H):
    body = "".join(parts)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
           f'<title>{title}</title><defs><clipPath id="p"><rect width="{w}" height="{h}" rx="26"/></clipPath></defs>'
           f'<g clip-path="url(#p)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</g></svg>\n')
    (ART / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print(f"{name}.svg {len(svg) / 1024:.0f} KB")


def umbrella(cx, cy, r):
    ribs = "".join(f'<path d="M{cx} {cy - r * .78}Q{cx + k * r * .42} {cy - r * .5} {cx + k * r * .5} {cy}" stroke="{DEEP}" stroke-width="3" fill="none"/>' for k in (-1, 1))
    n, step = 4, 2 * r / 4
    scallop = "".join(f"q{-step / 2} {-r * .13} {-step} 0" for _ in range(n))
    return (f'<path d="M{cx} {cy - r * .78}V{cy + r * .95}q0 22 -20 22q-18 0 -18 -18" stroke="{INK}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<path d="M{cx - r} {cy}C{cx - r * .9} {cy - r * 1.05} {cx + r * .9} {cy - r * 1.05} {cx + r} {cy}{scallop}Z" fill="{RED}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'{ribs}<circle cx="{cx}" cy="{cy - r * .8}" r="6" fill="{INK}"/>')


def bridge(y, w, color):
    """A suspension bridge on the river: a nod to Windsor, Ontario."""
    a, b, top = w * .30, w * .78, y - 118
    cable = f"M0 {y - 30}Q{a * .6} {y - 34} {a} {top}Q{(a + b) / 2} {y + 34} {b} {top}Q{b + (w - b) * .4} {y - 34} {w} {y - 30}"
    hang = "".join(f"M{x:.0f} {y - 12}V{y - 12 - 100 * ((x - (a + b) / 2) / ((b - a) / 2)) ** 2 * .98:.0f}" for x in [a + (b - a) * k / 18 for k in range(1, 18)])
    towers = "".join(f"M{x - 9} {y + 30}V{top}M{x + 9} {y + 30}V{top}M{x - 9} {top + 34}H{x + 9}M{x - 9} {top + 68}H{x + 9}" for x in (a, b))
    return (f'<g fill="none" stroke="{color}" stroke-linecap="round"><path d="{cable}" stroke-width="4"/><path d="{hang}" stroke-width="1.6"/>'
            f'<path d="{towers}" stroke-width="5"/><path d="M0 {y - 10}H{w}" stroke-width="7"/></g>')


def weather(rng, n, x0, x1, y0, y1, kind, color, o=.55, size=(6, 11)):
    out = []
    for _ in range(n):
        x, y, r = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(*size)
        out.append(drop(round(x), round(y), round(r, 1), color, o) if kind == "rain" else flake(round(x), round(y), round(r * 1.35, 1), color, 2, o))
    return "".join(out)


def axes(x, y, w, h):
    return line([(x, y), (x, y + h), (x + w, y + h)], "#8a7d7a", 3)


def right(*parts):
    """Put the board on the left and Miguel on the right, looking at it."""
    return f'<g transform="translate(-334 0)">{"".join(parts)}</g>'


def hero(name="hero", w=1200, h=460):
    rng = Random(4)
    mid = w * .5
    parts = [
        f'<rect width="{mid}" height="{h}" fill="{SKY_RAIN}"/><rect x="{mid}" width="{w - mid}" height="{h}" fill="{SKY_SNOW}"/>',
        bridge(h - 92, w, "#b9aeb4"),
        f'<path d="M0 {h - 62}Q{w * .25} {h - 78} {w * .5} {h - 62}T{w} {h - 62}V{h}H0Z" fill="#8fb4de"/>',
        f'<path d="M{mid} {h - 50}Q{w * .75} {h - 92} {w} {h - 46}V{h}H{mid}Z" fill="#fff"/>',
        weather(rng, 46, 10, mid - 20, 10, h - 90, "rain", RAIN),
        weather(rng, 40, mid + 20, w - 10, 10, h - 90, "snow", SNOW, .6),
        umbrella(mid + 10, 176, 204),
        face(mid - 165, 4, .295),
    ]
    scene(name, "Miguel's cartoon under an umbrella in front of a bridge: rain on the left, snow on the right", *parts, w=w, h=h)


def scatter(rng, x, y, w, h, n=26, tilt=.12):
    out = []
    for _ in range(n):
        u, v = rng.random(), rng.random()
        snowy = u + (v - .5) * tilt * 2 < .5
        if abs(u + (v - .5) * tilt * 2 - .5) < .05:
            continue
        px, py = round(x + 14 + u * (w - 28)), round(y + 16 + v * (h - 34))
        out.append(flake(px, py, 11) if snowy else drop(px, py, 8))
    return "".join(out)


def lessons():
    r = Random(7)
    board = card(372, 52, 350, 300)
    scene("lesson-1", "A line separates snowflakes from raindrops", board, axes(402, 78, 296, 244), scatter(r, 402, 78, 296, 244, 34),
          line([(584, 84), (516, 318)], INK, 5, "2 12"), face(), bg=SKY_RAIN)

    s_curve = [(402 + 296 * t / 40, 96 + 208 / (1 + exp(-(t - 20) / 3.2))) for t in range(41)]
    scene("lesson-2", "An S-shaped curve turns temperature into a probability of snow", right(board, axes(402, 78, 296, 244),
          "".join(flake(420 + 22 * k, 98 + (k % 2) * 6, 10) for k in range(6)), "".join(drop(584 + 22 * k, 306 - (k % 2) * 6, 8) for k in range(5)),
          line(s_curve, RED, 7), f'<circle cx="550" cy="200" r="10" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>', text(590, 190, "50%", 22)), face(400, flip=True), bg=SKY_SNOW)

    near = [(-46, -30, 1), (34, -50, 1), (58, 14, 0), (-20, 52, 1), (-64, 22, 1)]
    far = [(-128, -84, 1), (-110, 88, 1), (122, -82, 0), (126, 70, 0), (20, 112, 0), (30, -116, 1), (-140, 6, 1), (140, -10, 0)]
    marks = "".join((flake if s else drop)(547 + dx, 202 + dy, 14 if s else 10) for dx, dy, s in near + far)
    links = "".join(line([(547, 202), (547 + dx * .74, 202 + dy * .74)], "#b9aeb4", 2.5) for dx, dy, _ in near)
    scene("lesson-3", "A new point asks its five nearest neighbours", board, f'<circle cx="547" cy="202" r="88" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-dasharray="4 9"/>',
          links, marks, f'<circle cx="547" cy="202" r="19" fill="{INK}"/>', text(547, 210, "?", 24, PAPER), face(), bg=CREAM)

    def bell(cx, s, hgt):
        return [(cx + dx, 300 - hgt * exp(-(dx / s) ** 2 / 2)) for dx in range(-int(3 * s), int(3 * s) + 1, 4)]
    scene("lesson-4", "Two bell curves, one for snow and one for rain", right(board, line(bell(486, 27, 190), SNOW, 6, fill="#f3cdc8", o=.95), line(bell(594, 36, 146), RAIN, 6, fill="#bfd8f5", o=.85),
          line([(398, 301), (698, 301)], "#8a7d7a", 3), flake(486, 84, 16), drop(594, 128, 12), line([(540, 100), (540, 300)], INK, 4, "2 10")), face(400, flip=True), bg=SKY_RAIN)

    def node(x, y, s, w=104):
        return card(x - w / 2, y - 21, w, 42, RED, RED, 21) + text(x, y + 7, s, 20, PAPER)
    trunk = "".join(line(p, RUST, 7) for p in ([(547, 102), (462, 184)], [(547, 102), (632, 184)], [(462, 184), (420, 276)], [(462, 184), (504, 276)], [(632, 184), (590, 276)], [(632, 184), (674, 276)]))
    leaves = flake(420, 300, 20, w=3.4) + flake(504, 300, 20, w=3.4) + flake(590, 300, 20, w=3.4) + drop(674, 304, 15)
    scene("lesson-5", "A decision tree whose leaves are snowflakes and raindrops", board, trunk, node(547, 100, "cold?"), node(462, 186, "dry?", 84), node(632, 186, "dry?", 84), leaves, face(), bg=SKY_SNOW)

    road = f'<path d="M500 52H640L566 352H426Z" fill="#8a7d7a" opacity=".28"/>'
    scene("lesson-6", "A wide road between the snow side and the rain side", right(board, road, line([(570, 58), (496, 346)], PAPER, 6, "20 18"), line([(500, 54), (426, 350)], INK, 4), line([(640, 54), (566, 350)], INK, 4),
          "".join(flake(x, y, 14) for x, y in ((414, 92), (456, 130), (404, 176), (440, 222), (402, 270))), "".join(drop(x, y, 10) for x, y in ((682, 96), (648, 152), (694, 190), (640, 240), (684, 282), (616, 310)))), face(400, flip=True, toque=True), bg=CREAM)

    cells = []
    for i, (kind, ok) in enumerate((("snow", 1), ("rain", 0), ("snow", 0), ("rain", 1))):
        x, y = 388 + (i % 2) * 164, 66 + (i // 2) * 140
        cells.append(card(x, y, 154, 130, "#eef5ec" if ok else "#fbe9e6"))
        cells.append(flake(x + 52, y + 66, 26, w=4) if kind == "snow" else drop(x + 52, y + 70, 20))
        cells.append(line([(x + 94, y + 66), (x + 108, y + 82), (x + 134, y + 48)], "#1f7a3d", 8) if ok else line([(x + 98, y + 50), (x + 128, y + 82)], INK, 8) + line([(x + 128, y + 50), (x + 98, y + 82)], INK, 8))
    scene("lesson-7", "Four boxes: snow and rain called right or wrong", *cells, face(), bg=SKY_RAIN)

    def page(x, label, kind, new):
        rows = "".join((flake(x + 32 + 38 * c, 186 + 40 * q, 11) if (c + q + kind) % 3 else drop(x + 32 + 38 * c, 188 + 40 * q, 8)) for c in range(3) for q in range(4))
        return card(x, 92, 140, 250) + f'<path d="M{x} 108a16 16 0 0 1 16 -16h108a16 16 0 0 1 16 16v34h-140z" fill="{RED if new else "#8a7d7a"}"/>' + text(x + 70, 125, label, 18, PAPER) + rows
    scene("lesson-8", "Two calendars kept apart: old winters for learning, new winters for testing", right(page(380, "learn", 0, 0), page(580, "test", 1, 1),
          line([(550, 60), (550, 366)], INK, 5, "2 13")), face(400, flip=True, toque=True), bg=SKY_SNOW)


def head(name="miguel-head"):
    """Small round portrait for the speech bubbles."""
    inner = re.search(r"<svg[^>]*>(.*)</svg>", (ART / "miguel.svg").read_text(encoding="utf-8"), re.S).group(1)
    (ART / f"{name}.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="210 382 1100 1100" width="96" height="96"><defs><clipPath id="c"><circle cx="760" cy="932" r="550"/></clipPath></defs>'
        f'<g clip-path="url(#c)"><rect x="210" y="382" width="1100" height="1100" fill="{RED}"/>{inner}</g></svg>\n', encoding="utf-8", newline="\n")


def social():
    """The card shown when someone shares the link. Open it in a browser at 1200 x 630 and save it as figures/social-card.png."""
    rng, w, h = Random(11), 1200, 630
    scene("social-card", "Rain or snow? Classification algorithms you can move",
          f'<rect width="{w // 2}" height="{h}" fill="{SKY_RAIN}"/><rect x="{w // 2}" width="{w // 2}" height="{h}" fill="{SKY_SNOW}"/>',
          weather(rng, 34, 10, 590, 10, h - 20, "rain", RAIN, .35), weather(rng, 34, 610, 1190, 10, h - 20, "snow", SNOW, .4),
          card(560, 120, 580, 390), umbrella(300, 230, 240), face(96, 20, .37),
          text(600, 222, "Rain or snow?", 64, RED, 800, "start"), text(600, 292, "Classification algorithms", 36, INK, 600, "start"),
          text(600, 338, "you can move", 36, INK, 600, "start"), text(600, 412, "8 short lessons · live graphs", 25, "#625856", 500, "start"),
          text(600, 450, "with Canadian open data", 25, "#625856", 500, "start"), w=w, h=h)


if __name__ == "__main__":
    hero()
    social()
    lessons()
    head()
