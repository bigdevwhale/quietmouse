"""Small repairs of cut pictures, after cut.py: python tools/retouch.py
The boy's third ear in kids_snow, the cat's second tail on the nursery wall, the raised foot on the ladder (it showed its sole, toes up).
Always starts from the pictures of 1.0.2 in git, so it can be run again."""
import io, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROOT = Path(__file__).resolve().parent.parent
ART, FROM = ROOT / "design/art", "6072d5c"


def load(n, mode="RGBA"):
    return Image.open(io.BytesIO(subprocess.run(["git", "show", f"{FROM}:design/art/{n}.webp"], cwd=ROOT, capture_output=True, check=True).stdout)).convert(mode)


def save(a, n):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(ART / f"{n}.webp", quality=92, method=6)


def mask(size, draw, k=8):
    """Antialiased mask, 0..1; draw(d, k) paints on a k times larger picture."""
    m = Image.new("L", (size[0] * k, size[1] * k)); draw(ImageDraw.Draw(m), k)
    return np.asarray(m.resize(size, Image.BOX)) / 255


def line(d, k, pts, w):
    d.line([(x * k, y * k) for x, y in pts], fill=255, width=round(w * k), joint="curve")
    for x, y in pts:
        d.ellipse([(x - w / 2) * k, (y - w / 2) * k, (x + w / 2) * k, (y + w / 2) * k], fill=255)


# the top of the head from ear to ear, then the edge of the near ear
EAR = {1: [(515, 77), (523, 78), (533, 79), (541, 82), (545, 79.5), (550, 75.5), (556, 73), (564, 71.5)],
       2: [(535, 67), (543, 68.5), (552, 70), (561, 73), (565, 70.5), (570, 66.5), (576, 64), (583, 62.5)],
       3: [(526, 72), (535, 74), (544, 75), (553, 78), (557, 75.5), (562, 71.5), (568, 69), (576, 67.5)]}


def ear(i):
    im = load(f"kids_snow_{i}"); a, P = np.asarray(im).astype(float), EAR[i]
    off = mask(im.size, lambda d, k: d.polygon([(x * k, y * k) for x, y in P + [(P[-1][0] + 6, P[-1][1] - 2), (P[-1][0] + 6, 20), (P[0][0], 20)]], fill=255))
    a[..., 3] *= 1 - off
    ink = mask(im.size, lambda d, k: line(d, k, P, 1.8))[..., None]
    a[..., :3] = a[..., :3] * (1 - ink) + np.array([28, 20, 18]) * ink
    a[..., 3] = np.maximum(a[..., 3], ink[..., 0] * 255)
    save(a, f"kids_snow_{i}")


def cat(v):
    im = load(f"nursery_{v}"); full = np.asarray(im).astype(float); a = full[..., :3]          # the window panes are transparent
    side = [(824, 449), (822, 455), (819, 461), (814, 467), (810, 469)]
    m = mask(im.size, lambda d, k: d.polygon([(x * k, y * k) for x, y in side + [(810, 472), (839, 472), (841, 462), (839, 451)]], fill=255))[..., None]
    paper = np.roll(a, (28, -14), (0, 1))                    # clean paper from above, as bright as the paper around the tail
    paper = paper + a[452:470, 841:850].mean((0, 1)) - a[424:442, 841:850].mean((0, 1))
    out = a * (1 - m) + paper * m
    ink = mask(im.size, lambda d, k: line(d, k, side, 1.6))[..., None] * .8
    save(np.dstack([out * (1 - ink) + np.percentile(a[420:460, 785:820].reshape(-1, 3), 12, 0) * ink, full[..., 3]]), f"nursery_{v}")


def skin(a, seed, top, grow):
    """The foot at seed (x, y): pale skin in one piece, and the ink around it."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    s = (r > 165) & (g > 105) & (r - g < 95) & (b > 75) & (a[..., 3] > 200); s[:top] = False
    s = nd.binary_opening(s, iterations=1)
    n, _ = nd.label(s); assert n[seed[1], seed[0]], seed
    m = nd.binary_fill_holes(nd.binary_closing(n == n[seed[1], seed[0]], iterations=3))
    return nd.binary_dilation(m, iterations=grow)


# frame, a point on the old foot, where it begins, how far Grandma's foot is moved
FOOT = {("mama", 8): ((200, 375), 336, (6, 10)), ("mama", 9): ((335, 370), 326, (12, -6)),
        ("girl", 8): ((195, 375), 340, (3, 14)), ("girl", 9): ((340, 370), 328, (16, -7)),
        ("boy", 8): ((190, 380), 350, (-9, 8)), ("boy", 9): ((347, 370), 336, (18, -6)),
        ("papa", 8): ((200, 385), 350, (5, 19)), ("papa", 9): ((335, 370), 334, (10, -2))}


def foot(who, i, src=None, k=1):
    a = np.array(load(f"walk_{src or who}_{i}")).astype(np.uint8); (sx, sy), top, (dx, dy) = FOOT[who, i]
    j = 17 - i; G = np.array(load(f"walk_grandma_{j}"))
    g = skin(G, (195, 375) if j == 9 else (322, 375), 332, 3)
    old = skin(a, (sx * k, sy * k), top * k, 6 * k)
    # behind the old foot: whatever is nearest
    idx = nd.distance_transform_edt(old, return_distances=False, return_indices=True)
    alpha = np.where(old, a[..., 3][tuple(idx)], a[..., 3]); alpha = np.where(old, nd.median_filter(alpha, 5 * k), alpha)
    rgb = cv2.inpaint(a[..., :3].copy(), old.astype(np.uint8), 4 * k, cv2.INPAINT_TELEA).astype(float)
    # Grandma's foot in the colour of the old one
    core = lambda p, m: np.median(p[..., :3][nd.binary_erosion(m, iterations=6)], 0)
    paint = G[..., :3] * (core(a, old) / core(G, g))
    M = np.float32([[k, 0, dx * k], [0, k, dy * k]]); size = (a.shape[1], a.shape[0])
    m = cv2.warpAffine(nd.gaussian_filter(g.astype(np.float32), .6) * (G[..., 3] / 255).astype(np.float32), M, size, flags=cv2.INTER_CUBIC).clip(0, 1)[..., None]
    paint = cv2.warpAffine(paint.astype(np.float32), M, size, flags=cv2.INTER_CUBIC)
    save(np.dstack([rgb * (1 - m) + paint * m, np.maximum(alpha, m[..., 0] * 255)]), f"walk_{src or who}_{i}")


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as ex:
        L = [ex.submit(ear, i) for i in EAR] + [ex.submit(cat, v) for v in ("day", "lit", "night")] + [ex.submit(foot, *q) for q in FOOT]
        L += [ex.submit(foot, "boy", i, "scarf", 2) for i in (8, 9)]
        for q in L:
            q.result()
