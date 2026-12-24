"""The plan the whole house is painted by. World units are room pixels; the picture covers BOX of the world (see OUT in prototype.html)."""
from PIL import Image, ImageDraw
from pathlib import Path
BOX = (-1393, -760, 2471, 6968); K = 1024 / (BOX[2] - BOX[0])
im = Image.new("RGB", (1024, 2048), "#b9c4cf"); d = ImageDraw.Draw(im)
P = lambda *p: [((x - BOX[0]) * K, (y - BOX[1]) * K) for x, y in p]
d.rectangle(P((-1393, 4640), (2471, 6968)), fill="#5a4432")                                   # earth
d.rectangle(P((1500, -480), (1760, 600)), fill="#8a4a3a")                                      # chimney
d.polygon(P((1051, -330), (2450, 1069), (2310, 1210), (1051, -50), (-208, 1210), (-348, 1069)), fill="#7a3f33")  # roof
d.polygon(P((1051, -60), (2156, 1045), (2156, 6360), (-54, 6360), (-54, 1045)), fill="#ff00ff")  # the opened inside
d.rectangle(P((-1078, 3180), (-54, 4640)), fill="#d9dee3")                                     # the yard
im.save(Path(__file__).resolve().parent.parent / "art/sheets/house_plan.png")
