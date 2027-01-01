"""Draws the commonplate mark and wordmark and exports every logo file.

    python brand/build.py          (needs Pillow)

The mark is one plate shared in three equal parts: kitchens, riders, workers.
Everything is geometry, so the logo never depends on an installed font. The same
shapes produce the SVG and the PNG files, which keeps them identical.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

BRAND = Path(__file__).resolve().parent
STATIC = BRAND.parent / "app" / "static"

INK, PAPER, RED, BLUE, GOLD = "#17120D", "#EFE6D2", "#C8321E", "#1F3FA8", "#F0B21B"


# ---- geometry: a shape is (colour, [outer contour, hole, ...]) ----

def arc(cx, cy, r, a0, a1, n=48):
    """Points from angle a0 to a1 in degrees (0 = right, 90 = down)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def rounded(x0, y0, x1, y1, r):
    return (arc(x1 - r, y0 + r, r, -90, 0, 12) + arc(x1 - r, y1 - r, r, 0, 90, 12)
            + arc(x0 + r, y1 - r, r, 90, 180, 12) + arc(x0 + r, y0 + r, r, 180, 270, 12))


def sector(cx, cy, r, mid, gap):
    """A third of a disc centred on angle `mid`, with parallel-sided gaps."""
    trim = math.degrees(math.asin(gap / 2 / r))
    d = gap / 2 / math.sin(math.radians(60))
    tip = (cx + d * math.cos(math.radians(mid)), cy + d * math.sin(math.radians(mid)))
    return [tip] + arc(cx, cy, r, mid - 60 + trim, mid + 60 - trim)


def mark(rim=INK, parts=(RED, BLUE, GOLD)):
    """In a 100 x 100 box. Top = kitchens, lower right = riders, lower left = workers."""
    shapes = [(rim, [arc(50, 50, 49, 0, 360, 180), arc(50, 50, 41, 0, 360, 180)])]
    shapes += [(c, [sector(50, 50, 35, a, 4.5)]) for c, a in zip(parts, (-90, 30, 150))]
    return shapes


def favicon():
    """No rim, fatter gaps: still reads at 16px."""
    return [(c, [sector(50, 50, 49, a, 8)]) for c, a in zip((RED, BLUE, GOLD), (-90, 30, 150))]


# Condensed heavy capitals, cap height 100.
def _C(w=48, s=18):
    outer = ([(w, 37)] + arc(w - 21, 21, 21, 0, -90, 12) + arc(21, 21, 21, 270, 180, 12)
             + arc(21, 79, 21, 180, 90, 12) + arc(w - 21, 79, 21, 90, 0, 12) + [(w, 63), (w - s, 63)])
    inner = (arc(w - s - 6, 77, 6, 0, 90, 8) + arc(s + 6, 77, 6, 90, 180, 8)
             + arc(s + 6, 23, 6, 180, 270, 8) + arc(w - s - 6, 23, 6, 270, 360, 8) + [(w - s, 37)])
    return w, [outer + inner]


def _O(w=50, s=18):
    return w, [rounded(0, 0, w, 100, 21), rounded(s, 17, w - s, 83, 6)]


def _P(w=48, s=18):
    outer = [(0, 100), (0, 0)] + arc(w - 20, 20, 20, -90, 0, 12) + arc(w - 20, 44, 20, 0, 90, 12) + [(s, 64), (s, 100)]
    return w, [outer, rounded(s, 17, w - s, 47, 5)]


LETTERS = {
    "C": _C(),
    "O": _O(),
    "P": _P(),
    "M": (66, [[(0, 100), (0, 0), (23, 0), (33, 40), (43, 0), (66, 0), (66, 100), (49, 100), (49, 38),
                (40, 74), (26, 74), (17, 38), (17, 100)]]),
    "N": (51, [[(0, 100), (0, 0), (19, 0), (34, 52), (34, 0), (51, 0), (51, 100), (32, 100), (17, 48), (17, 100)]]),
    "L": (40, [[(0, 0), (18, 0), (18, 81), (40, 81), (40, 100), (0, 100)]]),
    "A": (54, [[(0, 100), (13, 0), (41, 0), (54, 100), (36, 100), (34, 81), (20, 81), (18, 100)],
               [(22, 64), (32, 64), (28.5, 22), (25.5, 22)]]),
    "T": (46, [[(0, 0), (46, 0), (46, 19), (32, 19), (32, 100), (14, 100), (14, 19), (0, 19)]]),
    "E": (40, [[(0, 0), (40, 0), (40, 18), (18, 18), (18, 41), (36, 41), (36, 59), (18, 59), (18, 82), (40, 82),
                (40, 100), (0, 100)]]),
}


def move(shapes, dx=0, dy=0, k=1.0):
    return [(c, [[(x * k + dx, y * k + dy) for x, y in ring] for ring in rings]) for c, rings in shapes]


def wordmark(colour=INK):
    shapes, x = [], 0
    for ch in "COMMONPLATE":
        w, rings = LETTERS[ch]
        shapes += move([(colour, rings)], x)
        x += w + 6
    return shapes, x - 6


def lockup(colour=INK, rim=INK):
    word, w = wordmark(colour)
    return move(mark(rim), k=1.4) + move(word, 160, 20), 160 + w, 140


def stacked(colour=INK, rim=INK):
    word, w = wordmark(colour)
    k = w * 0.5 / 100
    return move(mark(rim), dx=w * 0.25, k=k) + move(word, 0, 100 * k + 44), w, 100 * k + 144


# ---- export ----

def svg(shapes, w, h, pad=0, bg=None):
    box = f"{-pad:g} {-pad:g} {w + 2 * pad:g} {h + 2 * pad:g}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" role="img" aria-label="commonplate">']
    if bg:
        out.append(f'<rect x="{-pad:g}" y="{-pad:g}" width="{w + 2 * pad:g}" height="{h + 2 * pad:g}" fill="{bg}"/>')
    for colour, rings in shapes:
        d = "".join("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in ring) + "Z" for ring in rings)
        out.append(f'<path fill="{colour}" fill-rule="evenodd" d="{d}"/>')
    return "".join(out) + "</svg>\n"


def png(shapes, w, h, width, height=None, fill=1.0, bg=None, radius=0):
    """Centre the artwork on a width x height canvas, filling `fill` of it."""
    height = height or round(width * h / w)
    ss = 4
    img = Image.new("RGBA", (width * ss, height * ss), (0, 0, 0, 0))
    if bg:
        ImageDraw.Draw(img).rounded_rectangle([0, 0, width * ss, height * ss], radius * ss, fill=bg)
    k = min(width / w, height / h) * fill * ss
    dx, dy = (width * ss - w * k) / 2, (height * ss - h * k) / 2
    for colour, rings in move(shapes, dx, dy, k):
        mask = Image.new("L", img.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.polygon(rings[0], fill=255)
        for hole in rings[1:]:
            draw.polygon(hole, fill=0)
        img.paste(Image.new("RGBA", img.size, colour), (0, 0), mask)
    return img.resize((width, height), Image.LANCZOS)


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8")
    else:
        data.save(path, optimize=True)


def main():
    logo, out = BRAND / "logo", BRAND / "png"
    word, ww = wordmark()
    variants = {
        "mark": (mark(), 100, 100),
        "mark-on-dark": (mark(PAPER), 100, 100),
        "mark-mono-ink": (mark(INK, (INK,) * 3), 100, 100),
        "mark-mono-paper": (mark(PAPER, (PAPER,) * 3), 100, 100),
        "favicon": (favicon(), 100, 100),
        "wordmark": (word, ww, 100),
        "wordmark-on-dark": (wordmark(PAPER)[0], ww, 100),
        "lockup": lockup(),
        "lockup-on-dark": lockup(PAPER, PAPER),
        "stacked": stacked(),
        "stacked-on-dark": stacked(PAPER, PAPER),
    }
    for name, (shapes, w, h) in variants.items():
        write(logo / f"{name}.svg", svg(shapes, w, h))
        size = 1024 if w == h else 2000
        write(out / f"{name}.png", png(shapes, w, h, size))

    write(out / "avatar-1024.png", png(mark(), 100, 100, 1024, 1024, fill=0.74, bg=PAPER))
    write(out / "avatar-dark-1024.png", png(mark(PAPER), 100, 100, 1024, 1024, fill=0.74, bg=INK))

    # files the app serves
    write(STATIC / "favicon.svg", svg(favicon(), 100, 100))
    write(STATIC / "commonplate-lockup.svg", svg(*variants["lockup"]))
    write(STATIC / "logo.png", png(mark(), 100, 100, 512, 512))
    for size in (192, 512):
        write(STATIC / "icons" / f"icon-{size}.png", png(mark(), 100, 100, size, size, fill=0.82, bg=PAPER))
    # Android crops maskable icons to a circle: keep the art inside the safe area
    write(STATIC / "icons" / "maskable-512.png", png(mark(), 100, 100, 512, 512, fill=0.66, bg=PAPER))
    write(STATIC / "icons" / "apple-touch-icon.png", png(mark(), 100, 100, 180, 180, fill=0.78, bg=PAPER))


if __name__ == "__main__":
    main()
