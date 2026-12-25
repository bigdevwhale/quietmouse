"""Cuts art/sheets into design/art (webp). The four frames of a pose are registered to the first one and share one crop,
so that a cross-fade between them moves only the paws. The night rooms are registered to the day room, whose window mask they all use.

    python tools/cut.py [sheet ...]
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

import board
import mama_bed
from left_plan import CELL, LEFT, place
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SHEETS, OUT = ROOT / "art" / "sheets", ROOT / "design" / "art"
OUT.mkdir(parents=True, exist_ok=True)
POSES = ["mama_knit", "mama_tea", "mama_cook", "mama_sew", "papa_read", "papa_make", "papa_paint", "kids_book", "kids_lessons", "kids_bed",
         "grandma_spin", "grandma_peas", "grandpa_jars", "grandpa_sweep", "grandpa_chess", "elders_bed", "parents_bed", "mama_wash", "kids_blocks",
         "kids_snow", "kids_boat", "post_mail", "cricket_violin", "mama_dough", "mama_water", "mama_berries", "papa_fire", "papa_accordion", "papa_shovel", "kids_dance", "kids_ride", "kids_paint", "kids_chair",
         "grandma_tale", "guest_tea", "grandpa_nap", "grandpa_bird", "family_dinner"]
ROOMS = ["room", "kitchen", "nursery", "bedroom", "attic", "workshop", "pantry"]
STREETS = ["street_winter", "street_spring", "street_summer", "street_autumn", "wall"]


def key(im):
    """Magenta -> alpha. The background is unmixed from the edge pixels: c = a*f + (1-a)*magenta."""
    a = np.array(im.convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.clip((np.minimum(r, b) - g) / 255, 0, 1)       # 1 on pure magenta, about 0 on any muted paint
    # nothing in the muted paint has red and blue both above green, so any such cast is the background showing through
    alpha = np.clip((0.86 - m) / 0.72, 0, 1)
    f = (a - (1 - alpha[..., None]) * np.array([255, 0, 255])) / np.maximum(alpha[..., None], 0.05)
    f = np.clip(f, 0, 255)
    for c in (0, 2):
        f[..., c] = np.where(m > 0.03, np.minimum(f[..., c], f[..., 1] + 8), f[..., c])
    return np.dstack([f, alpha * 255]).astype(np.uint8)


def shift_of(ref, img, reach=60):
    """The shift (dy, dx) that lays img over ref, by phase correlation."""
    A, B = np.fft.fft2(ref - ref.mean()), np.fft.fft2(img - img.mean())
    c = np.fft.ifft2(A * np.conj(B)).real
    h, w = c.shape
    yy, xx = np.fft.fftfreq(h, 1 / h), np.fft.fftfreq(w, 1 / w)
    c[np.abs(yy) > reach, :] = -np.inf
    c[:, np.abs(xx) > reach] = -np.inf
    y, x = np.unravel_index(np.argmax(c), c.shape)
    return int(yy[y]), int(xx[x])


def main_part(cell):
    """Drops crumbs of the neighbours that touch the cell's edge."""
    lab, n = ndimage.label(cell[..., 3] > 30)
    if n:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(n + 1))
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0, int(np.argmax(sizes[1:])) + 1}
        cell[np.isin(lab, list(edge))] = 0
    return cell


def cells(name, cols, rows):
    arr = key(Image.open(SHEETS / f"{name}.png"))
    h, w = arr.shape[0] // rows, arr.shape[1] // cols
    return [main_part(arr[j * h:(j + 1) * h, i * w:(i + 1) * w].copy()) for j in range(rows) for i in range(cols)]


def move(c, dy, dx):
    return ndimage.shift(c, (dy, dx, 0), order=0, cval=0)


def joint(frames, register):
    if register:
        g = [f[..., 1] / 255.0 * (f[..., 3] / 255.0) + (1 - f[..., 3] / 255.0) * 0 for f in frames]
        out = [frames[0]]
        for k in range(1, len(frames)):
            dy, dx = shift_of(g[0], g[k])
            print("   shift", k, dy, dx)
            out.append(move(frames[k], dy, dx))
        frames = out
    box = Image.fromarray(np.max([f[..., 3] for f in frames], axis=0)).point(lambda v: 255 if v > 30 else 0).getbbox()
    return [Image.fromarray(f).crop(box) for f in frames]


def save(im, name, q=90):
    im.save(OUT / f"{name}.webp", "WEBP", quality=q, method=4)


def room(name):
    day = np.array(Image.open(SHEETS / f"{name.rsplit('_', 1)[0]}_day.png").convert("RGB"))
    im = Image.open(SHEETS / f"{name}.png").convert("RGB").resize((day.shape[1], day.shape[0]), Image.LANCZOS)
    a = np.array(im)
    if not name.endswith("_day"):
        edge = lambda x: ndimage.gaussian_gradient_magnitude(np.log1p(x.astype(float).mean(2)), 1.2)
        dy, dx = shift_of(edge(day), edge(a), 30)
        print("   room shift", name, dy, dx)
        a = ndimage.shift(a, (dy, dx, 0), order=0, mode="nearest")
    d = day.astype(int)
    pane = (np.minimum(d[..., 0], d[..., 2]) - d[..., 1]) > 90
    mask = ndimage.gaussian_filter(ndimage.binary_dilation(pane, iterations=2).astype(float), 0.8)
    # paint under the soft edge of the mask must not be pink
    f = a.astype(float)
    pink = np.minimum(f[..., 0], f[..., 2]) - f[..., 1] > 40
    near = ndimage.binary_dilation(pane, iterations=9)
    idx = ndimage.distance_transform_edt(pink & near, return_distances=False, return_indices=True)
    f = f[idx[0], idx[1]]
    save(Image.fromarray(np.dstack([f, 255 * (1 - mask)]).astype(np.uint8)), name, 92)


def walker(name, fr=None, first=0, tall=None):
    """Eight pictures on one canvas: feet on its lower edge, the body in the middle, the canvas 1.25 of the standing height."""
    fr = [c[np.ix_(*[np.arange(v.min(), v.max() + 1) for v in np.where(c[..., 3] > 60)])] for c in fr or cells(name, 4, 2)]
    tall = tall or np.median([f.shape[0] for f in fr[:5]])
    if first:
        tall = np.median([f.shape[0] for f in fr]) * .92       # on the ladder a paw is above the ears and the tail below the feet
    H = round(tall * 1.25)
    W = round(tall * 1.2)
    for i, f in enumerate(fr):
        band = f[round(f.shape[0] - tall * .62):round(f.shape[0] - tall * .3), :, 3] > 60      # the trunk: the widest run of paint, without the tail
        mid = []
        for row in band:
            lab, n = ndimage.label(row)
            if n:
                k = 1 + int(np.argmax(ndimage.sum(row, lab, range(1, n + 1))))
                q = np.where(lab == k)[0]
                mid.append((q[0] + q[-1]) / 2)
        o = Image.new("RGBA", (W, H))
        im = Image.fromarray(f)
        o.paste(im, (round(W / 2 - float(np.median(mid))), H - f.shape[0]))
        print("  ", name, i, "height", round(f.shape[0] / tall, 3))
        save(o, f"{name}_{i + first}")


def cut(want):
    todo = lambda n: (not want or n in want) and (SHEETS / f"{n}.png").exists()
    for r in ROOMS:
        for n in (f"{r}_day", f"{r}_night", f"{r}_lit"):
            if todo(n):
                room(n)
    for n in STREETS:
        if todo(n):
            im = Image.open(SHEETS / f"{n}.png").convert("RGB")
            save(im.resize((512, 512), Image.LANCZOS) if n == "wall" else im.resize((1024, 1536), Image.LANCZOS), n, 90)
    for n in ("house_winter", "house_spring", "house_summer", "house_autumn"):
        if todo(n):
            a = np.array(Image.open(SHEETS / f"{n}.png").convert("RGB").resize((1024, 2048), Image.LANCZOS)).astype(int)
            hole = ndimage.binary_dilation(np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > 25, iterations=3)   # the inside is drawn by the page
            idx = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
            save(Image.fromarray(a[idx[0], idx[1]].astype(np.uint8)), n, 90)
    for n in POSES:
        if todo(n):
            print(n)
            for i, f in enumerate(joint(cells(n, 2, 2), n != "kids_dance")):
                save(f, f"{n}_{i}")
    if todo("critters"):
        c = cells("critters", 4, 4)
        for r, w in enumerate(("sparrow", "moth", "snail", "ladybird")):
            for i, f in enumerate(joint(c[r * 4:r * 4 + 4], False)):
                f.thumbnail((260, 260), Image.LANCZOS)
                save(f, f"{w}_{i}")
    if todo("works"):
        c = cells("works", 4, 4)
        for r, w in enumerate(("dress", "chair", "picture", "lantern")):
            for i, f in enumerate(joint(c[r * 4:r * 4 + 4], False)):
                save(f, f"{w}_{i}")
    for n, cols, rows, names in (("things", 3, 2, ["rocker", "armchair", "table", "frame", "wool", "candle"]),
                                 ("dock", 4, 1, ["d_craft", "d_weather", "d_ground", "d_sleep"]), ("settings", 3, 2, ["d_cog", "d_patch", "d_idea", "d_news", "d_chat", "d_nut"]), ("paper", 1, 1, ["paper"]), ("cauldron", 1, 1, ["cauldron"]), ("holiday", 2, 2, ["fir", "gifts", "pumpkin", "eggs"]),
                                 ("traces", 4, 4, ["pie", "letter", "berries", "vase_snowdrop", "vase_daisy", "vase_leaves", "vase_twig", "boots", "books", "scarf", "boat", "bucket", "fallen", "drawing", "loaf", "snowmouse"])):
        if todo(n):
            for f, nm in zip(cells(n, cols, rows), names):
                save(joint([f], False)[0], nm)
    for n in ("walk_mama", "walk_papa", "walk_girl", "walk_boy", "walk_grandma", "walk_grandpa", "walk_scarf"):
        if todo(n):
            walker(n)
    for n in (1, 2):
        if todo(f"left_{n}"):
            sheet = Image.open(SHEETS / f"left_{n}.png")
            k = sheet.width / (CELL * 3)
            for i, nm in enumerate(LEFT[n]):
                x, y, w, h = place(nm, i)
                save(Image.fromarray(key(sheet.crop([round(v * k) for v in (x, y, x + w, y + h)]))), f"left_{nm}")
    for n, who in (("climb_a", ("mama", "papa", "girl", "boy")), ("climb_b", ("grandma", "grandpa", "")), ("climb_scarf", ("scarf",))):
        if todo(n):
            c = cells(n, len(who), 2)
            for i, w in enumerate(who):
                if w:
                    walker(f"walk_{w}", [c[i], c[i + len(who)]], 8)
    if todo("stairs"):
        for f, nm, thin in zip(cells("stairs", 4, 1), ("ladder", "hatch", "hatch_up", "doorway"), (.6, 1, 1, .44)):
            f = joint([f], False)[0]
            f = f.resize((round(f.width * thin), f.height), Image.LANCZOS)
            a = np.array(f).astype(float)      # as faded as the rest of the house
            grey = a[..., :3].mean(2, keepdims=True)
            a[..., :3] = (grey + (a[..., :3] - grey) * .68) * .93
            save(Image.fromarray(a.astype(np.uint8)), nm)
    if todo("story"):
        c = cells("story", 4, 4)
        for group in ((0, 1, 2, 3), (4, 5, 6, 7), (8,), (9, 10), (11,), (12,), (13,), (14,), (15,)):
            for i, f in zip(group, joint([c[i] for i in group], False)):
                if 12 <= i <= 14:      # between the red threads the magenta leaves blue
                    a = np.array(f).astype(int)
                    blue = a[..., 2] > a[..., 1] + 12
                    a[..., 2] = np.where(blue, a[..., 1], a[..., 2])
                    a[..., 0] = np.where(blue, np.maximum(a[..., 0], a[..., 1] * 2), a[..., 0]).clip(0, 255)
                    f = Image.fromarray(a.astype(np.uint8))
                f.thumbnail((420, 420), Image.LANCZOS)
                save(f, f"story_{i}")
    if todo("meet"):
        c = cells("meet", 4, 2)
        for i in range(4):
            for j, f in enumerate(joint([c[i], c[i + 4]], False)):
                save(f, f"meet_{i}_{j}")
    if todo("views"):
        im = np.array(Image.open(SHEETS / "views.png").convert("RGB")).astype(int)
        ink = (np.minimum(im[..., 0], im[..., 2]) - im[..., 1]) < 60
        lab, n = ndimage.label(ndimage.binary_opening(ink, iterations=4))
        boxes = sorted(ndimage.find_objects(lab), key=lambda s: -(s[0].stop - s[0].start) * (s[1].stop - s[1].start))[:4]
        boxes.sort(key=lambda s: (s[0].start // 200, s[1].start))
        for s, nm in zip(boxes, ("spring", "summer", "autumn", "winter")):
            save(Image.fromarray(im[s[0].start + 5:s[0].stop - 5, s[1].start + 5:s[1].stop - 5].astype(np.uint8)), f"view_{nm}")


def feet():
    """Where a figure touches the ground: centre and width, as parts of the picture's width."""
    out = {}
    for f in OUT.glob("*.webp"):
        im = Image.open(f)
        if im.mode == "RGBA" and not f.stem.endswith(("_day", "_night", "_lit")):
            a = np.array(im)[..., 3] > 60
            xs = np.where(a[int(a.shape[0] * .9):].any(0))[0]
            if len(xs):
                out[f.stem] = [round(float(xs.min() + xs.max()) / 2 / a.shape[1], 3), round(float(xs.max() - xs.min()) / a.shape[1], 3)]
    return out


def panes():
    """Where the glass of each room is: x0, y0, x1, y1."""
    out = {}
    for r in ROOMS:
        f = OUT / f"{r}_day.webp"
        if f.exists():
            im = Image.open(f)
            glass = ndimage.binary_opening(np.array(im)[..., 3] < 60, iterations=3)
            ys, xs = np.where(glass)
            if len(xs):
                k = 1024 / im.width
                out[r] = [int((xs.min() - 8) * k), int((ys.min() - 8) * k), int((xs.max() + 8) * k), int((ys.max() + 8) * k)]
    return out


def main():
    names = sys.argv[1:] or [f.stem for f in SHEETS.glob("*.png") if f.stem not in ("family", "elders", "icon", "house_plan")]
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(cut, [[n] for n in names]))
    if {"grandpa_chess", "left_2"} & set(names):
        board.main()      # the draughts board is drawn exactly, not painted
    if {"parents_bed", "mama_bed"} & set(names):
        mama_bed.main()   # Mama alone, put together from the frames of the two
    sizes = {f.stem: Image.open(f).size for f in sorted(OUT.glob("*.webp"))}
    (ROOT / "design" / "art.js").write_text("window.ART=" + json.dumps(sizes) + ";\nwindow.FOOT=" + json.dumps(feet()) + ";\nwindow.PANE=" + json.dumps(panes()) + ";\n", encoding="utf-8")


if __name__ == "__main__":
    main()
