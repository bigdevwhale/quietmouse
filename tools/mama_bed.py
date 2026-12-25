"""Mama alone in the parents' bed, for the hours when Papa sits up by the fire: her side of parents_bed_0..2, his side of the
empty bed (parents_bed_3). The four frames are registered to each other, so the two halves meet without a step.
tools/cut.py calls it after cutting parents_bed."""
from pathlib import Path
import numpy as np
from PIL import Image
OUT = Path(__file__).resolve().parent.parent / "design/art"
SEAM = {0: (318, 346), 1: (318, 346), 2: (312, 338)}      # from her side to his; between her whiskers and his cheek

BREATH = ([0, 170, 189, 218, 300, 401], [0, 170, 196, 236, 300, 401])      # frame 1, the raised quilt: height at the seam, height in the empty bed


def raised(bed, x0, x1):
    """The empty bed with its quilt lifted at x0 as high as Mama's, flat again at x1."""
    h, w = bed.shape[:2]
    y = np.arange(h).astype(float)
    lift = np.interp(y, *BREATH) - y
    out = bed.copy()
    for x in range(w):
        q = np.clip((x1 - x) / (x1 - x0), 0, 1)
        src = y + lift * q * q * (3 - 2 * q)
        for c in range(4):
            out[:, x, c] = np.interp(src, y, bed[:, x, c])
    return out


def main():
    load = lambda i: np.array(Image.open(OUT / f"parents_bed_{i}.webp").convert("RGBA")).astype(float)
    bed = load(3)
    for i, (a, b) in SEAM.items():
        f, empty = load(i), raised(bed, 346, 620) if i == 1 else bed
        k = np.clip((np.arange(f.shape[1]) - a) / (b - a), 0, 1)
        k = (k * k * (3 - 2 * k))[None, :, None]
        al = f[..., 3:] * (1 - k) + empty[..., 3:] * k
        rgb = (f[..., :3] * f[..., 3:] * (1 - k) + empty[..., :3] * empty[..., 3:] * k) / np.maximum(al, 1)
        Image.fromarray(np.dstack([rgb, al]).round().clip(0, 255).astype(np.uint8)).save(OUT / f"mama_bed_{i}.webp", "WEBP", quality=90, method=4)


if __name__ == "__main__":
    main()
