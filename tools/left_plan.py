"""Poses on a sheet, for the picture of the same things without the mice (gen_art.py left_1 left_2)."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
CELL = 418
LEFT = {1: ["grandma_spin", "grandma_peas", "kids_paint", "kids_lessons", "kids_book", "kids_blocks", "mama_dough", "mama_wash", "mama_water"],
        2: ["grandpa_chess", "family_dinner", "kids_snow", "kids_boat", "mama_berries", "kids_ride"]}


def place(name, i):
    """Where the pose lies on the sheet: x, y, w, h."""
    w, h = Image.open(ROOT / "design" / "art" / f"{name}_0.webp").size
    k = min(380 / w, 380 / h)
    w, h = round(w * k), round(h * k)
    return i % 3 * CELL + (CELL - w) // 2, i // 3 * CELL + (CELL - h) // 2, w, h


if __name__ == "__main__":
    for n, names in LEFT.items():
        o = Image.new("RGB", (CELL * 3, CELL * 3), (255, 0, 255))
        for i, nm in enumerate(names):
            x, y, w, h = place(nm, i)
            im = Image.open(ROOT / "design" / "art" / f"{nm}_0.webp").convert("RGBA").resize((w, h), Image.LANCZOS)
            o.paste(im, (x, y), im)
        o.save(ROOT / "art" / "sheets" / f"leftplan_{n}.png")
