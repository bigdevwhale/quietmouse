"""The wide garden: art/sheets/wide_<season>.png -> design/art/wide_<season>.webp, moved so that its house lies under house_<season>.webp."""
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent
W, H, HW = 2220, 1024, 512                                  # the house picture is 512 x 1024 in the middle
for s in ("winter", "spring", "summer", "autumn"):
    im = Image.open(R / f"art/sheets/wide_{s}.png").convert("RGB")
    ref = np.asarray(Image.open(R / f"design/art/house_{s}.webp").convert("L").resize((HW // 2, H // 2)), float)
    best = None
    for sc in np.arange(.97, 1.04, .005):
        w, h = round(W / 2 * sc), round(H / 2 * sc); a = np.asarray(im.convert("L").resize((w, h)), float)
        pad = 40; a = np.pad(a, pad, mode="edge"); cx = pad + (w - HW // 2) // 2; cy = pad + (h - H // 2) // 2
        for dx in range(-16, 17, 2):
            for dy in range(-16, 17, 2):
                e = np.abs(a[cy + dy:cy + dy + H // 2:4, cx + dx:cx + dx + HW // 2:4] - ref[::4, ::4]).mean()
                if best is None or e < best[0]: best = (e, sc, dx, dy, w, h)
    e, sc, dx, dy, w, h = best
    x0, y0 = (w - W // 2) / 2 + dx, (h - H // 2) / 2 + dy; kx, ky = im.width / w, im.height / h
    out = im.transform((W, H), Image.AFFINE, (kx / 2, 0, x0 * kx, 0, ky / 2, y0 * ky), Image.BICUBIC)
    A = np.asarray(out).copy(); t = max(0, int(np.ceil(-y0 * 2))); b = min(H, int((h - y0) * 2)); l = max(0, int(np.ceil(-x0 * 2))); r = min(W, int((w - x0) * 2))
    if t: A[:t + 2] = A[t + 2]
    if b < H: A[b - 2:] = A[b - 3]
    if l: A[:, :l + 2] = A[:, l + 2:l + 3]
    if r < W: A[:, r - 2:] = A[:, r - 3:r - 2]
    # the house picture itself melts in over its outer 9 %; the page draws only what is further inside
    big = np.asarray(Image.open(R / f"design/art/house_{s}.webp").convert("RGB").resize((HW, H), Image.LANCZOS), float)
    m = np.clip(np.minimum(np.arange(HW), np.arange(HW)[::-1]) / (HW * .085), 0, 1)[None, :, None]; m = m * m * (3 - 2 * m)
    c = (W - HW) // 2; A[:, c:c + HW] = (A[:, c:c + HW] * (1 - m) + big * m).round()
    Image.fromarray(A).save(R / f"design/art/wide_{s}.webp", quality=86)
    print(s, "difference %.1f scale %.3f move %d %d" % (e, sc, dx * 2, dy * 2), "edges", t, H - b, l, W - r)
