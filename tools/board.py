"""Draws the draughts board exactly: 8 by 8, a dark corner at each player's left hand, men on dark squares only,
Papa's dark on the left, Grandpa's light on the right, and each holds a man of his own. The paws stay as painted.
Works on design/art/grandpa_chess_0..3 and left_grandpa_chess; tools/cut.py calls it after cutting them."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = Path(__file__).resolve().parent.parent / "design/art"
Z = 8
QUAD = [(281, 221), (408, 221), (430.5, 278), (260.5, 278)]           # far left, far right, near right, near left
LEFT = [(153, 121), (227, 121), (237.6, 152.8), (144.4, 152.8)]
# (column from Papa's side, row from the far side)
DARK = [(0, 0), (0, 2), (0, 4), (0, 6), (1, 1), (1, 5), (1, 7), (2, 0), (2, 4), (3, 7)]
LIGHT = [(7, 1), (7, 3), (7, 5), (7, 7), (6, 0), (6, 4), (6, 6), (5, 1), (5, 7), (4, 2)]
PAW = {1: [(200, 200), (290, 200), (305.5, 216.5), (310, 221), (313, 226), (315, 232), (315, 237), (313.5, 240.2), (311.2, 240.5), (310.5, 242.5), (308.5, 245.3), (305.5, 245.8), (303.5, 245), (301.8, 243),
           (301, 245), (298.5, 247.3), (295.5, 246.5), (292, 243), (288, 239.5), (284, 238), (276, 237.3), (269, 236), (264, 233.5), (258, 231.5), (200, 236)],
       3: [(370, 200), (356, 216), (353, 221), (350.5, 226), (350, 232), (351, 237), (353.5, 240.5), (354.3, 243.5), (356.5, 246.3), (359, 246.3), (360.8, 244), (362.5, 239), (365, 234.5), (369, 231.2), (372, 230.8),
           (375.5, 231), (375.5, 233), (371, 237), (368.8, 241.5), (369.5, 245.5), (372.5, 247.2), (376, 246.5), (379.5, 243), (384, 239.5), (390, 235.5), (393.5, 230.5), (396, 227.5), (398, 230), (402, 233), (408, 234),
           (414, 233.2), (421, 232), (450, 231), (450, 200)]}
HELD = {1: ((2, 4), 1, (306, 247.5)), 3: ((4, 2), 0, (362.5, 247))}   # the man that is off its square, whose, where


def plane(q):
    a, b = [], []
    for (u, v), (x, y) in zip(((0, 0), (8, 0), (8, 8), (0, 8)), q):
        a += [[u, v, 1, 0, 0, 0, -u * x, -v * x], [0, 0, 0, u, v, 1, -u * y, -v * y]]; b += [x, y]
    h = np.linalg.solve(np.array(a, float), np.array(b, float))
    return lambda u, v: ((h[0] * u + h[1] * v + h[2]) / (h[6] * u + h[7] * v + 1) * Z, (h[3] * u + h[4] * v + h[5]) / (h[6] * u + h[7] * v + 1) * Z)


def paint(name, q, frame=None):
    f = OUT / f"{name}.webp"; im = Image.open(f).convert("RGBA"); W, H = im.size; at = plane(q)
    k = (q[1][0] - q[0][0]) / 127                                     # the empty table is a smaller picture
    big = im.resize((W * Z, H * Z), Image.LANCZOS); new = big.copy(); d = ImageDraw.Draw(new); ink = (66, 36, 20, 255)
    # the far rim, where the old men stood over it
    (x0, y0), (x1, _) = at(0, 0), at(8, 0)
    d.polygon([(x0 - 2 * k * Z, y0 - 2.9 * k * Z), (x1 + 2 * k * Z, y0 - 2.9 * k * Z), (x1 + 1 * k * Z, y0), (x0 - 1 * k * Z, y0)], fill=(176, 112, 74, 255))
    rnd = np.random.default_rng(5)
    for c in range(8):
        for r in range(8):
            t = rnd.integers(-7, 8); col = (146, 98, 62) if (c + r) % 2 == 0 else (240, 206, 158)
            d.polygon([at(c, r), at(c + 1, r), at(c + 1, r + 1), at(c, r + 1)], fill=tuple(int(v + t) for v in col) + (255,))
    for i in range(9):
        w = round((1.3 if i in (0, 8) else .55) * k * Z)
        d.line([at(i, 0), at(i, 8)], fill=ink, width=w); d.line([at(0, i), at(8, i)], fill=ink, width=w)

    def man(x, y, scale, light):
        rx, ry, th = .4 * scale, .4 * scale * .42, .15 * scale; o = .5 * k * Z
        top, side = ((250, 236, 202), (214, 190, 146)) if light else ((134, 80, 54), (88, 48, 32))
        y -= th / 2
        for dx, c in ((o, ink[:3]), (0, side)):
            d.ellipse((x - rx - dx, y - ry + th - dx, x + rx + dx, y + ry + th + dx), fill=c); d.rectangle((x - rx - dx, y, x + rx + dx, y + th), fill=c)
        d.ellipse((x - rx - o, y - ry - o, x + rx + o, y + ry + o), fill=ink[:3]); d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=top)
        d.ellipse((x - rx * .55, y - ry * .55, x + rx * .55, y + ry * .55), outline=side, width=max(1, round(.4 * k * Z)))
    held = HELD.get(frame)
    men = [(r, c, 0) for c, r in DARK] + [(r, c, 1) for c, r in LIGHT]
    for r, c, light in sorted(men):
        if held and (c, r) == held[0]:
            continue
        x, y = at(c + .5, r + .5); man(x, y, at(c + 1, r + .5)[0] - at(c, r + .5)[0], light)
    if held:
        x, y = held[2]; man(x * Z, y * Z, 20 * Z, held[0] in LIGHT)
    # paper grain, as on the rest of the picture
    a = np.array(new).astype(float); g = np.array(Image.fromarray((rnd.random((H * 2, W * 2)) * 255).astype(np.uint8)).resize(new.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))).astype(float)
    a[..., :3] = np.clip(a[..., :3] * (1 + (g[..., None] - g.mean()) / 255 * .32), 0, 255); new = Image.fromarray(a.astype(np.uint8))
    # only the board itself is changed, and nothing of a paw
    m = Image.new("L", new.size, 0); e = ImageDraw.Draw(m); p = [at(0, 0), at(8, 0), at(8, 8), at(0, 8)]; b = .6 * k * Z
    e.polygon([(p[0][0] - 2 * b, p[0][1] - 2.9 * k * Z), (p[1][0] + 2 * b, p[1][1] - 2.9 * k * Z), (p[2][0] + b, p[2][1] + b), (p[3][0] - b, p[3][1] + b)], fill=255)
    if frame in PAW:
        e.polygon([(x * Z, y * Z) for x, y in PAW[frame]], fill=0)
    m = m.resize((W, H), Image.BOX); small = new.resize((W, H), Image.LANCZOS); small.putalpha(im.getchannel("A"))
    Image.composite(small, im, m).save(f, "WEBP", quality=94, method=4)


def main():
    for i in range(4):
        paint(f"grandpa_chess_{i}", QUAD, i)
    paint("left_grandpa_chess", LEFT)


if __name__ == "__main__":
    main()
