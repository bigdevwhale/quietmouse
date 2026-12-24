"""Draws the art of «Тише мыши» (Quiet as Mice) with the Codex CLI image tool.

Each job is (prompt, [reference sheets]). References are passed with -i, so the family and the room stay the same
from sheet to sheet. The newest image of the run's session is copied to art/sheets/<id>.png. Present sheets are skipped.

    python tools/gen_art.py               # everything missing, in the order of the references
    python tools/gen_art.py family room   # only these
"""
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art" / "sheets"
GEN = Path.home() / ".codex" / "generated_images"

HEAD = "Use your image generation tool to create ONE image. Do nothing else (no file copying, no code).\n\n"

STYLE = (
    "Style: a hand-painted illustration from a fine old English or Czech children's picture book of the 1960s: ink line and gouache over watercolour, "
    "visible paper grain and brush, small loving details, believable light. MUTED warm palette: oatmeal, tea brown, faded brick, moss, dusty blue, cream, "
    "a little ochre. Never neon, never candy-bright, never glossy 3D, no decorative swirls, not every surface decorated. "
    "Drawn by a skilled human illustrator; not a generated-looking picture."
)

FAMILY = (
    "THE MOUSE FAMILY (real small mice with natural proportions, standing on hind legs, round ears, long thin tails, small black eyes, "
    "quiet kind faces; not cartoon mascots, no huge eyes):\n"
    "MAMA: warm grey-brown fur, cream belly, a long dusty-blue linen dress and an oatmeal apron, a small moss-green shawl.\n"
    "PAPA: darker brown fur, a little stouter, greying muzzle, tiny round wire glasses, a faded brick-red waistcoat over a cream shirt with rolled sleeves.\n"
    "DAUGHTER (small child): light fawn fur, an ochre pinafore dress, one ear with a tiny blue ribbon.\n"
    "SON (smaller child): grey fur, a striped cream-and-moss jumper and short brown trousers.\n"
    "Every mouse has exactly two arms, two legs, two ears and one tail."
)

CUT = (
    "IMPORTANT for cutting out: every figure has a clean continuous dark ink outline and the paint stays strictly inside it; "
    "no glow, no cast shadow, no floor, no background texture. No pink or magenta in the figures themselves."
)


def grid(cols, rows, pct=80):
    return (f"Layout: {cols} columns x {rows} rows of equal cells on ONE flat, solid, perfectly uniform pure magenta (#FF00FF) background. "
            f"One figure per cell, centred, about {pct}% of the cell, clear margin; nothing touches or crosses the cell borders. "
            "No text, no letters, no numbers, no grid lines, no cell frames, nothing else in the picture.")


JOBS = {}

JOBS["family"] = (HEAD + f"""Image: a character reference sheet for a quiet, cosy app about a family of house mice.
{FAMILY}
{STYLE}
{CUT}
{grid(4, 1, 85)}
Cells left to right: MAMA, PAPA, DAUGHTER, SON, each standing calmly in three-quarter view, full body with tail, true relative sizes (children about 60% of the parents' height), feet on one common line.""", [])

ROOM = """The room: the one big living room of a mouse family who live inside the wall of an old human house. Everything is made of small lost human things, used sensibly.
Portrait picture 2:3, eye level of a mouse, straight-on view like a stage set, filling the whole image edge to edge.
- Back wall: old warm plaster with a few faded scraps of floral wallpaper, wooden beams (they are rulers and matchwood) across the ceiling. Bunches of dried herbs on one beam.
- Centre of the back wall, upper middle: ONE large window with rounded top and a simple wooden cross bar (four panes), deep sill, thin linen curtains tied open. The four glass panes are filled with FLAT PURE MAGENTA (#FF00FF), nothing painted on the glass.
- Left: a brick fireplace with a wide dark opening, neatly stacked UNLIT logs in it, an empty black hearth; a mantel shelf with two unlit candle stubs in brass thimbles.
- Above the mantel: a big old pocket watch hung as the wall clock, its white dial facing us, perfectly round and COMPLETELY BLANK (no hands, no numerals).
- Right: a small iron cooking stove with a thimble pot and a kettle on it, a shelf with acorn cups and jars above it.
- Right of the window: a small unlit paper-shaded lamp hanging from the beam.
- On the back wall left of the window: ONE empty wooden peg rail; right of the window: ONE plain empty wall space for a picture.
- Low in the back, under the window: a wooden bench.
- The lower 40% of the picture is open wide plank floor with ONE large round faded woven rug in the middle, completely EMPTY and clear: no chairs, no table, no toys. Characters and furniture will be added there later.
No mice, no people, no faces on any object, no text, no letters, no numbers."""

JOBS["room_day"] = (HEAD + f"""Image: the background of a quiet, cosy app.
{ROOM}
Light: soft, even late-morning daylight from the window; nothing is lit: fire, stove, candles and lamp are all out.
{STYLE}""", [])

KEEP = ("Repaint the attached picture of the room with ONLY the light changed. Keep EXACTLY the same picture: the same framing, the same size, every object at the "
        "same place with the same shape and outline, nothing added, nothing removed, nothing moved. The four window panes stay FLAT PURE MAGENTA (#FF00FF). The clock dial stays blank. Same ink and gouache style.\n")

JOBS["room_night"] = (HEAD + KEEP + "New light: deep night, everything is out: no fire, no candles, no lamp. Only a faint cool blue moonlight from the window falls on the sill, the floor and the rug. "
                      "The room is dark, soft slate blue and brown, but all shapes are still readable. Peaceful, not scary.", ["room_day"])
JOBS["room_lit"] = (HEAD + KEEP + "New light: a dark winter evening and every light in the room burns: a low glowing fire of embers and small flames in the fireplace, both candle stubs on the mantel, "
                    "the paper lamp hanging by the window, a red glow in the stove's little door. Deep warm amber light pools around each of them on the wall, beams, floor and rug, with soft brown shadows in the corners.", ["room_day"])


def pose(text):
    return (HEAD + f"""Image: a sprite sheet of 4 animation frames for a very calm, slow loop in a cosy app. The attached picture is the reference of the characters: keep exactly these mice, their fur and clothes.
{FAMILY}
{STYLE}
{CUT}
{grid(2, 2, 82)}
All four cells show the SAME drawing at the same size, same position, same camera: straight-on eye level view, matching a room seen from the front. Only the small things named below change from cell to cell; everything else is identical.
{text}""", ["family"])


JOBS["mama_knit"] = pose("""MAMA sits in a wooden rocking chair (made of clothes-peg wood) turned three-quarters to the right, knitting a long moss-green scarf with two pins; the ball of wool lies by the chair.
Frame 1: needles together, eyes down on the knitting. Frame 2: right paw lifted, needles apart. Frame 3: left paw pulls the thread a little. Frame 4: she pauses, paws in the lap, eyes closed, smiling faintly.""")
JOBS["mama_tea"] = pose("""MAMA sits in a wooden rocking chair (made of clothes-peg wood) turned three-quarters to the right, a patchwork blanket over her knees, with an acorn cup of tea.
Frame 1: holds the cup in both paws at her chest, looking ahead. Frame 2: cup at her mouth, sipping, eyes closed. Frame 3: cup lowered to the lap, looking to the side towards a window. Frame 4: she is asleep, head bowed to the shoulder, cup gone, paws under the blanket.""")
JOBS["mama_cook"] = pose("""MAMA stands turned three-quarters to the right (we see her chest, both shoulders and BOTH ARMS), cooking with a long wooden spoon; no stove and no pot in the picture.
Correct simple anatomy matters most here: in EVERY frame exactly TWO arms are clearly visible, each with a sleeve, one elbow, one wrist and one small paw, and they do different things.
Arm A (further from us, on the right side of the picture) holds the spoon by the end of its handle. Arm B (nearer to us, on the left side of the picture) is bent and holds a small acorn-cup bowl against her apron at the waist, the paw and the bowl plainly seen in front of the apron.
Frame 1: arm A stretched forward to the right at waist height, the spoon hangs down from the paw, stirring, spoon to the left. Frame 2: the same, spoon a little to the right.
Frame 3: arm A bent, the paw in front of her chest, the spoon points up so that its bowl is just before her mouth; she blows on it; arm B still holds the bowl at the waist. Frame 4: the same, the bowl of the spoon touches her lips, eyes closed; arm B still holds the bowl.""")
JOBS["mama_sew"] = pose("""MAMA stands facing left in profile with a needle and a long thread, sewing something in front of her that is NOT drawn (no dress, no mannequin, no table in the picture); a small pincushion on her wrist.
Frame 1: needle close in front of her. Frame 2: arm pulled back, the thread stretched. Frame 3: she leans closer to look. Frame 4: she steps back a little and looks at the work, paws folded.""")
JOBS["papa_read"] = pose("""PAPA sits in a low armchair made from half a leather glasses case turned three-quarters to the left, reading a big book (it is the size of a postage booklet, no letters on it), a pipe-less peaceful evening.
Frame 1: reading. Frame 2: turning a page. Frame 3: looks up over his glasses, smiling. Frame 4: asleep, chin on his chest, the open book on his lap.""")
JOBS["papa_make"] = pose("""PAPA kneels on one knee facing right, in profile, working with a small plane and hammer on something in front of him that is NOT drawn (no wood, no stool, no bench in the picture); a leather tool apron over his waistcoat.
Frame 1: pushes the plane forward with both paws. Frame 2: pulls it back. Frame 3: a small hammer raised in the right paw. Frame 4: hammer down on the knee, he wipes his brow with the other paw.""")
JOBS["papa_paint"] = pose("""PAPA stands facing right in profile with a thin brush and a palette (a button) painting on something in front of him that is NOT drawn (no easel, no canvas in the picture).
Frame 1: brush stretched forward. Frame 2: brush a little lower. Frame 3: dips the brush into the palette. Frame 4: leans back, head tilted, looking at the picture.""")
JOBS["kids_book"] = pose("""DAUGHTER and SON lie side by side on their bellies facing us, propped on elbows, over ONE open picture book (no letters on it), tails up behind them. This pair is one figure in each cell.
Frame 1: both look at the book. Frame 2: the daughter turns a page. Frame 3: they look at each other and laugh quietly. Frame 4: the son is asleep with his cheek on the page, the daughter still reads.""")
JOBS["kids_lessons"] = pose("""DAUGHTER and SON sit on two buttons-stools at a low round table made of a big wooden thread spool, facing us, doing homework with tiny pencils on scraps of paper (no letters). This group with the spool table is one figure in each cell.
Frame 1: both write. Frame 2: the daughter thinks, pencil at her cheek, the son writes. Frame 3: the daughter shows the son something on his paper. Frame 4: the son yawns, the daughter writes.""")
JOBS["kids_bed"] = pose("""DAUGHTER and SON asleep together in a bed made of an open plain matchbox drawer with a patchwork quilt and one pillow, bed seen from its long side; only heads and paws show. This bed is one figure in each cell.
Frame 1: both asleep, quilt low. Frame 2: both asleep, the quilt slightly raised by a breath. Frame 3: the son has turned to his side. Frame 4: the bed is EMPTY and neatly made, no mice.""")

JOBS["works"] = (HEAD + f"""Image: a sheet of things that a mouse family makes by hand, each in four stages of work. Objects only: no mice, no faces and no eyes on anything.
{STYLE}
{CUT}
{grid(4, 4, 80)}
In every row the SAME object stands at the same place and size and gets finished from left to right.
Row 1, a child's dress on a small wooden tailor's stand: 1) bare stand; 2) pieces of dusty-blue cloth pinned on it; 3) dress sewn, no sleeves yet, threads hanging; 4) finished dusty-blue dress with sleeves, a cream collar and three small buttons.
Row 2, a small wooden stool with a back (a child's chair): 1) four matchwood sticks and a board lying in a neat pile; 2) the seat with two legs; 3) all legs, no back yet; 4) finished little chair with a back with a cut-out heart shape, oiled wood.
Row 3, a painting on a wooden easel: 1) blank canvas; 2) thin pencil outline of a seashore with a lighthouse; 3) half painted; 4) finished small painting of a calm grey-blue sea and a lighthouse.
Row 4, a paper lantern in the shape of a house, standing on the floor: 1) a sheet of paper, scissors, paste pot; 2) cut walls standing; 3) walls and roof without windows' colour; 4) finished lantern-house with yellow paper windows.""", [])

JOBS["things"] = (HEAD + f"""Image: a sheet of separate things for a mouse family's living room, made of small human things. Objects only: no mice, no faces and no eyes on anything.
{STYLE}
{CUT}
{grid(3, 2, 80)}
1) an EMPTY wooden rocking chair made of clothes-peg wood, turned three-quarters to the right, a folded moss-green shawl over its back; 2) an EMPTY low armchair made from half a leather glasses case, turned three-quarters to the left; 3) a low round table made of a big wooden thread spool with an acorn-cup tea set on it; 4) the same finished seashore-with-lighthouse picture in a simple wooden frame made of matches, straight front view, landscape format; 5) a basket (half a walnut shell) with balls of wool; 6) a burning candle stub in a brass thimble with a small flame.""", [])


JOBS["views"] = (HEAD + f"""Image: four views from the SAME small window of a mouse house, low near the ground, over an old overgrown garden towards a wood, one for each season, in daylight.
{STYLE}
Layout: 2 columns x 2 rows of equal portrait pictures filling their cells edge to edge, separated by a straight flat pure magenta (#FF00FF) gutter about 3% wide, the same magenta border around. No window frames, no curtains.
The same trees, the same leaning fence and the same path at the same places in all four; quiet, hazy distance, the upper half is sky seen between branches. No animals, no people, no falling snow, no falling rain, no sun disc, no text.
Top left: spring, thin fresh leaves, snowdrops, pale sky. Top right: summer, sunlit wood, tall grass, daisies. Bottom left: autumn, ochre and rust leaves, soft grey sky. Bottom right: winter, deep clean snow on everything, pale blue-grey sky.""", [])


JOBS["dock"] = (HEAD + f"""Image: four small objects used as the buttons of a quiet, cosy app about a family of house mice. Objects only: NO faces, NO eyes on anything. Each is simple, one clear silhouette, readable at a small size.
{STYLE}
{CUT}
{grid(4, 1, 78)}
1) a brass sewing thimble with a needle and a short dusty-blue thread stuck in it; 2) a small round brass aneroid barometer, plain blank cream dial with one hand, no numerals; 3) three smooth grey-blue sea pebbles stacked in a little tower; 4) a brass candle snuffer (small cone on a handle) resting on a candle stub that has just gone out, no smoke.""", [])

JOBS["paper"] = (HEAD + f"""Image: ONE blank sheet of old writing paper for the panels of a quiet, cosy app, seen straight from the front, perfectly upright and symmetric, portrait 3:4, filling about 92% of the image.
Warm cream laid paper, slightly uneven deckled edges, one thin faded-brick hand-stitched running-stitch line all around a little inside the edge, a small plain round button sewn at the top centre. The whole inside is EVEN, clean and empty (text will be put there; the sheet will be stretched).
{STYLE}
Background: ONE flat, solid, perfectly uniform pure magenta (#FF00FF). No shadow, no text, no letters, no ornaments.""", [])


# ---------- the rest of the house ----------

ELDERS = (
    "THE OTHER RESIDENTS (same kind of real small mice, natural proportions, small black eyes, quiet kind faces, not cartoon mascots):\n"
    "GRANDMA: silver-grey fur, thin, a little bent, a plum-brown long dress, a cream knitted shawl, a small white cap, no glasses.\n"
    "GRANDPA: light grey fur with white eyebrows and whiskers, a long dark-green knitted cardigan, a brown flat cap, a slight paunch.\n"
    "POSTMAN: a slim sandy-brown mouse in a navy-blue jacket and a navy cap, a canvas bag over the shoulder with letters (no writing on them).\n"
    "CRICKET: a small old brown field cricket standing upright, tiny black waistcoat, with a violin; half the height of a mouse.\n"
    "Every mouse has exactly two arms, two legs, two ears and one tail."
)
JOBS["elders"] = (HEAD + f"""Image: a character reference sheet. The attached picture shows the rest of the family: keep exactly its drawing style and proportions.
{ELDERS}
{STYLE}
{CUT}
{grid(4, 1, 85)}
Cells left to right: GRANDMA, GRANDPA, POSTMAN, CRICKET, each standing calmly in three-quarter view, full body, feet on one common line.""", ["family"])

ROOMS = {
    "kitchen": """the family KITCHEN. Left: a big whitewashed brick cooking range with a wide firebox door, a large thimble cauldron and a small copper pan on it, a hood above. Centre of the back wall: a rather small square window with a wooden cross bar, short checked curtains, a pot of chives on its sill. Right: a tall open cupboard with acorn cups, button plates and jars. Above: a rack with ladles, strings of onions and mushrooms. A small unlit paper-shaded lamp hangs from a beam in the middle right. Terracotta tile floor.""",
    "nursery": """the CHILDREN'S ROOM on the upper floor. Sloping beam on the left. Left: a low shelf with a wooden button-wheeled horse, spinning top, three picture books. Centre of the back wall: a round-topped window with a wooden cross bar, light curtains with a small print. Right: a chest of drawers made of three matchboxes with an unlit small candle lantern on top; above it a garland of paper flags and two children's crayon drawings of a cat's silhouette and a sun. Pale mint-grey wallpaper, worn plank floor with a small round rag rug.""",
    "bedroom": """the PARENTS' BEDROOM on the upper floor. Left: a wardrobe made of an old playing-card box in plain faded green (no symbols), its door closed. Centre of the back wall: a tall window with a wooden cross bar and long dusty-rose curtains tied open, a deep sill. Right: a dressing table with a round pocket mirror (the mirror is plain grey, reflects nothing) and an unlit candle in a brass thimble. On the wall two oval frames with pressed leaves. Faded blue striped wallpaper, plank floor with a long narrow woven rug.""",
    "attic": """the ATTIC under the roof: big rafters meet at the top in the middle, tiles and laths visible between them. Centre of the back wall: ONE large round window with a wooden cross bar. Left: trunks (an old tin tea box with no writing, a suitcase), rolled maps, an empty birdcage. Right: a brick chimney stack going up through the roof, a shelf with skeins of wool and dried lavender. From a rafter on the right hangs an unlit storm lantern. Dust-coloured wide boards on the floor, a small patched carpet.""",
    "workshop": """the WORKSHOP in the basement: rough stone and brick walls, low heavy beams. Left: a sturdy workbench against the wall with a vice, chisels, saws and small hammers on a tool board above it, curls of shavings below. Centre of the back wall, high up: a small wide basement window with one vertical bar, at the level of the ground outside. Right: a little pot-bellied iron stove with a pipe, a stack of matchwood planks, pots of paint on a shelf. An unlit tin-shaded lamp hangs over the middle. Stone slab floor with some sawdust.""",
    "pantry": """the PANTRY in the basement: a low vaulted brick cellar. Left: tall wooden shelves with jars of jam and pickles, cheese under a glass thimble, cloth-covered pots. Centre of the back wall: a rounded alcove with two small barrels and, high above it, a tiny half-round window with one vertical bar. Right: heaps of hazelnuts, wheat ears, three big apples, one red and two yellow, and sacks. An unlit candle lantern hangs from a hook in the vault on the right. Earthen floor with flat stones.""",
}
for _n, _t in ROOMS.items():
    JOBS[f"{_n}_day"] = (HEAD + f"""Image: a background of a quiet, cosy app: another room of the same mouse house. The attached picture is the living room of this house: keep exactly the same drawing style, ink line, paper grain, muted palette, camera (straight-on, like a stage set) and scale of the furniture.
The room: {_t}
Everything is made of small lost human things, used sensibly. Portrait picture 2:3 filling the whole image edge to edge. The window panes are filled with FLAT PURE MAGENTA (#FF00FF), nothing painted on the glass; curtains and pots do not turn pink.
The lower 40% of the picture is open floor, completely EMPTY and clear: no chairs, no bed, no table. Characters and furniture will be added there later. No clock.
Light: soft, even daylight; every fire, stove, candle and lamp is out.
No mice, no animals, no faces on any object, no text, no letters, no numbers.
{STYLE}""", ["room_day"])
    JOBS[f"{_n}_night"] = (HEAD + KEEP.replace(" The clock dial stays blank.", "") + "New light: deep night, everything is out. Only a faint cool blue moonlight from the window falls on the nearest things and the floor. The room is dark, soft slate blue and brown, but all shapes are still readable. Peaceful, not scary.", [f"{_n}_day"])
    JOBS[f"{_n}_lit"] = (HEAD + KEEP.replace(" The clock dial stays blank.", "") + "New light: a dark winter evening and every lamp, candle, lantern, range and stove that is in the picture burns. Deep warm amber light pools around each of them on the walls, beams and floor, with soft brown shadows in the corners.", [f"{_n}_day"])

JOBS["street_winter"] = (HEAD + f"""Image: a background of a quiet, cosy app: the little STREET outside a mouse family's house, at mouse height. The attached picture is the living room of this house: keep exactly the same drawing style, ink line, paper grain, muted palette and straight-on stage-like camera.
Portrait picture 2:3 filling the whole image edge to edge. Right third: the foot of an old human house wall of brick and flaking plaster with a small rounded green wooden mouse door, two doorsteps, a small lit-less lantern on a bracket beside the door, and one small round-topped window. Left of the door: a post with a letter box made of a plain matchbox. Middle distance: a low fence of pencil stubs and matches, a leaning bare lilac bush, behind it two more tiny mouse houses (an old teapot and a boot, each with a small door), then hazy garden trees. The upper 40% is quiet pale sky.
The lower 35% of the picture is an open wide path and yard, completely EMPTY and clear: characters will be added there later.
Season: winter, deep clean snow on everything. Daylight, soft. No falling snow, no sun disc. No mice, no people, no animals, no faces on any object, no text, no letters, no numbers.
{STYLE}""", ["room_day"])
for _s, _t in {"spring": "spring: thin fresh leaves, first small flowers, damp earth path, pale sky", "summer": "summer: full green leaves, lilac bush in leaf, grass and daisies along the path, light blue sky",
               "autumn": "autumn: ochre and rust leaves on the trees and on the ground, some puddles, soft grey sky"}.items():
    JOBS[f"street_{_s}"] = (HEAD + f"""Repaint the attached picture with ONLY the season changed. Keep EXACTLY the same framing, size, houses, door, lantern, letter box, fence, bush and trees at the same places with the same shapes; nothing else added or moved, the lower part stays empty. Same ink and gouache style, muted colours, daylight.
New season: {_t}. No snow, no animals, no text.""", ["street_winter"])

JOBS["wall"] = (HEAD + f"""Image: a dark, quiet background texture, square: the inside of an old house wall seen in cross-section, evenly filled edge to edge with old brown-red bricks, crumbling lime mortar and a few vertical wooden laths. Very EVEN, low contrast, dim, no focus, no holes, no light, tileable. No objects, no animals, no text.
{STYLE}""", [])


def pose2(text, refs=("elders",)):
    who = FAMILY + "\n" + ELDERS if len(refs) > 1 else (FAMILY if refs[0] == "family" else ELDERS)
    return (HEAD + f"""Image: a sprite sheet of 4 animation frames for a very calm, slow loop in a cosy app. The attached picture is the reference of the characters: keep exactly these characters, their fur and clothes.
{who}
{STYLE}
{CUT}
{grid(2, 2, 82)}
All four cells show the SAME drawing at the same size, same position, same camera: straight-on eye level view. Only the small things named below change from cell to cell; everything else is identical. Draw only the characters named in the scene.
{text}""", list(refs))


JOBS["grandma_spin"] = pose2("""GRANDMA sits on a low button-topped stool, turned three-quarters to the right, at a small wooden spinning wheel, a tuft of cream wool in her paws. Grandma with the wheel is one figure in each cell.
Frame 1: draws the thread towards her. Frame 2: paws further apart, the wheel's spokes turned a little. Frame 3: leans to look at the thread, spokes turned a little more. Frame 4: she dozes, chin on her chest, paws on her lap.""")
JOBS["grandma_peas"] = pose2("""GRANDMA sits behind a low table made of a cotton reel with a walnut-shell bowl on it, facing us, shelling one big pea pod (the pod is as long as her arm).
Frame 1: opens the pod. Frame 2: a pea drops into the bowl. Frame 3: holds up a pea and looks at it, pleased. Frame 4: rests, paws folded on the table, eyes closed.""")
JOBS["grandpa_jars"] = pose2("""GRANDPA stands facing left in profile, holding a big glass jam jar with a cloth lid in both paws.
Frame 1: looks at the jar. Frame 2: holds it higher to the light. Frame 3: wipes it with his sleeve. Frame 4: sniffs at the lid, eyes closed.""")
JOBS["grandpa_sweep"] = pose2("""GRANDPA, with a brick-red scarf round his neck, stands facing left in profile, sweeping the ground with a broom made of twigs, both paws on the broom handle.
Frame 1: broom forward. Frame 2: broom drawn back to his feet. Frame 3: broom in the middle, he looks down. Frame 4: he leans on the upright broom and looks up at the sky.""")
JOBS["grandpa_chess"] = pose2("""GRANDPA and PAPA sit on two low corks on either side of a small round table with a draughts board and plain round pieces (tiny buttons), side view, Papa on the left facing right, Grandpa on the right facing left. The group with the table is one figure in each cell.
Frame 1: both look at the board. Frame 2: Papa moves a piece. Frame 3: Grandpa strokes his chin with one paw. Frame 4: Grandpa smiles and moves a piece, Papa scratches his ear.""", ("family", "elders"))
JOBS["elders_bed"] = pose2("""GRANDMA and GRANDPA asleep side by side in a wide low bed made of an old wooden domino box without any dots, under a thick cream-and-plum knitted blanket, seen from its long side, one long pillow; only heads and paws show, no cap on Grandpa, Grandma in her white cap. This bed is one figure in each cell.
Frame 1: both asleep, blanket low. Frame 2: the blanket slightly raised by a breath. Frame 3: Grandpa has turned to his side. Frame 4: the bed is EMPTY and neatly made, no mice.""")
JOBS["parents_bed"] = pose2("""MAMA and PAPA asleep side by side in a bed made of half a wooden cigar box without any writing, under a blue-and-oatmeal patchwork quilt, seen from its long side, one long pillow; only heads and paws show, no glasses. This bed is one figure in each cell.
Frame 1: both asleep, quilt low. Frame 2: the quilt slightly raised by a breath. Frame 3: Papa has turned to his side. Frame 4: the bed is EMPTY and neatly made, no mice.""", ("family",))
JOBS["mama_wash"] = pose2("""MAMA stands facing left in profile and hangs small washing on a line: a line of thread between two short wooden clothes-pegs stuck upright as posts, with a tiny striped jumper and two socks on it. Mama with the whole line is one figure in each cell.
Frame 1: pins up a sock with both paws. Frame 2: smooths the jumper. Frame 3: bends to a walnut-shell basket at her feet. Frame 4: stands with paws folded and looks up.""", ("family",))
JOBS["kids_blocks"] = pose2("""DAUGHTER and SON sit on the floor facing each other and build a tower of plain wooden blocks and buttons between them (no letters on the blocks). The pair with the tower is one figure in each cell.
Frame 1: the son puts a block on top. Frame 2: the daughter holds the tower. Frame 3: both lean back and look at it, paws on knees. Frame 4: the daughter adds a button, the son claps.""", ("family",))
JOBS["kids_snow"] = pose2("""DAUGHTER and SON in little scarves and mittens build a snow mouse (a small snowman with round snow ears and twig whiskers, no eyes) that stands between them. The group is one figure in each cell; the snow has a clear grey-blue ink outline.
Frame 1: the son pats the snow. Frame 2: the daughter puts on a twig whisker. Frame 3: both step back and look at it. Frame 4: the son blows on his mittens, the daughter pats the snow.""", ("family",))
JOBS["kids_boat"] = pose2("""DAUGHTER and SON squat on both sides of a small puddle with a folded white paper boat on it. The group with the puddle is one figure in each cell; the puddle has a clear ink outline and is grey-blue.
Frame 1: the son pushes the boat with a straw. Frame 2: the boat is a little to the right, both look at it. Frame 3: the daughter blows at the boat. Frame 4: they look at each other and laugh.""", ("family",))
JOBS["post_mail"] = pose2("""POSTMAN stands facing right in profile with his bag, sorting letters.
Frame 1: takes a letter out of the bag. Frame 2: holds it near his eyes to read the address. Frame 3: stretches it forward as if putting it into a letter box (the box is NOT drawn). Frame 4: paws in pockets, rests and looks up.""")
JOBS["cricket_violin"] = pose2("""CRICKET sits on an upturned brass thimble, turned three-quarters to the left, playing the violin. Exactly two arms hold the violin and the bow, two legs hang down.
Frame 1: bow in the middle. Frame 2: bow drawn out to the side. Frame 3: bow pushed in, eyes closed. Frame 4: bow lowered, violin on the knee, he listens.""")


JOBS["cauldron"] = (HEAD + f"""Image: ONE object, alone: a cooking pot of a mouse family, a big worn steel sewing thimble used as a cauldron with thick pea soup in it, standing on a low black iron trivet with three short legs over a few small glowing embers on a flat stone. Straight-on view, eye level a little above the rim, centred, about 75% of the image. No spoon, no steam, no smoke, no mice, no faces on anything.
{STYLE}
{CUT}
Background: ONE flat, solid, perfectly uniform pure magenta (#FF00FF). No text.""", [])


JOBS["icon"] = (HEAD + "A square 1024x1024 picture for an app icon, full-bleed, no rounded corners, no border, no text. "
    "Night. A round window in a dark mossy tree-bark wall, glowing with warm candle light; inside, seen from the chest up, the DAUGHTER of the attached family "
    "(light fawn fur, ochre dress, a tiny blue ribbon on one ear) looks out quietly, both paws resting on the window sill. "
    "The round window is centred and takes about 58 percent of the width; everything important is inside it, the wall around is plain and dark. "
    "Simple, readable when very small: one mouse, one window, one light. Exactly two arms, two ears.\n" + STYLE, ["family"])


JOBS["house_winter"] = (HEAD + f"""Image: a very tall picture, aspect ratio exactly 1:2 (width : height), the same as the FIRST attached picture.
The FIRST attached picture is a flat colour PLAN: keep every edge of it exactly where it is. The SECOND attached picture shows the drawing style, the street and the house wall: same ink line, paper grain, muted palette, same season.
Paint the plan as the tall narrow house of a mouse family seen straight from the front, cut open like a doll's house, standing in an old garden in winter, soft daylight:
- the MAGENTA shape is the opened inside of the house. Leave it one flat pure magenta #ff00ff, untouched, with straight clean edges. Nothing overlaps it.
- the brown-red bands along its top are the gable ROOF in cross-section, small worn clay tiles with snow lying on them and a few small icicles at the eaves, overhanging on both sides; the brick CHIMNEY stands on the right slope with a thin thread of smoke.
- a narrow outer wall of old brick with ivy runs down along both sides of the magenta shape.
- the blue-grey area is a pale winter SKY, plain and airy, with bare branches of one old tree reaching in from the right side; on the right of the house a fence, dry stalks and a tall dry sunflower under snow.
- the pale area on the left is the snowy YARD: low, empty and quiet, far hedge on the horizon, no door, no other house.
- the brown area below is EARTH in cross-section around the cellar, dark at the bottom: thin roots, pebbles, a few sleeping bulbs, a worm's tunnel; a layer of snow and grass on top.
No animals, no people, no text, no frame. {STYLE}""", ["house_plan", "street_winter"])
for _s, _t in {
    "spring": "early spring, fresh small leaves, crocuses and snowdrops at the fence, no snow",
    "summer": "summer, full green leaves, ivy in leaf, a blooming sunflower and grasses, no snow",
    "autumn": "autumn, ochre and rust leaves, some fallen on the roof and the grass, no snow",
}.items():
    JOBS[f"house_{_s}"] = (HEAD + f"""Repaint the FIRST attached picture with ONLY the season changed. Keep EXACTLY the same framing, aspect ratio 1:2, size, house, roof, chimney, tree and fence, every edge in the same place, and keep the flat pure magenta #ff00ff shape untouched.
New season: {_t}. The SECOND attached picture shows the colours of this season in the same garden. No animals, no text. {STYLE}""", ["house_winter", f"street_{_s}"])


NEW = " Every figure in every frame has exactly two arms, two legs, two ears, one tail; both arms are visible unless something in front plainly hides them. No background, no floor."
JOBS["mama_dough"] = pose("""MAMA stands behind a low rough table (a wooden domino on two thread spools), turned three-quarters to the right, kneading a ball of dough with both paws; a small acorn cup of flour on the table.
Frame 1: both paws pressed into the dough. Frame 2: the dough stretched a little, elbows lifted. Frame 3: she turns the ball. Frame 4: she wipes her brow with the back of one paw, smiling, the other paw rests on the dough.""" + NEW)
JOBS["mama_water"] = pose("""MAMA stands facing right in profile, watering a geranium in a big steel sewing thimble that stands on an upturned cork; the watering can is a tiny copper one.
Frame 1: the can tilted, a thin thread of water. Frame 2: tilted a little more. Frame 3: she holds the can low and touches a leaf with the other paw. Frame 4: she leans to smell the flower, eyes closed.""" + NEW)
JOBS["mama_berries"] = pose("""MAMA stands facing left in profile beside a small bramble twig growing from the ground with a few dark berries, picking them into a little basket on her arm.
Frame 1: one paw reaches for a berry. Frame 2: she holds the berry, the twig springs back. Frame 3: she puts the berry in the basket. Frame 4: she tastes a berry, eyes closed.""" + NEW)
JOBS["papa_fire"] = pose("""PAPA squats facing left in profile, tending a fire that is NOT drawn (no fire, no stove, no logs on the ground), with a long poker made of a hairpin; one short match log under his other arm.
Frame 1: the poker stretched forward to the left. Frame 2: the poker lower and closer. Frame 3: he offers the match log forward. Frame 4: he warms one open paw toward the left, the poker resting on his knee, content.""" + NEW)
JOBS["papa_accordion"] = pose("""PAPA sits on a cork stool turned three-quarters to the left, playing a tiny old button accordion.
Frame 1: the bellows closed. Frame 2: the bellows half open. Frame 3: the bellows wide open, head tilted. Frame 4: bellows half open, eyes closed, smiling, one foot lifted.""" + NEW)
JOBS["papa_shovel"] = pose("""PAPA, in a grey scarf and mittens, stands facing right in profile, shovelling snow with a wooden ice-cream-stick shovel; one low heap of snow at his feet on the right.
Frame 1: the shovel in the heap. Frame 2: the shovel lifted with snow. Frame 3: the snow thrown, a few flakes in the air close to the shovel. Frame 4: he leans on the shovel and rests, a small breath of steam.""" + NEW)
JOBS["kids_dance"] = pose("""DAUGHTER and SON dance holding both paws.
Frame 1: facing each other, arms low. Frame 2: arms swung to the left, one foot each lifted. Frame 3: arms swung to the right, the other foot lifted. Frame 4: they have stopped, bow to each other and laugh.""" + NEW)
JOBS["kids_ride"] = pose("""DAUGHTER pulls a little wagon (a matchbox tray on four buttons, on a string) to the right; SON sits in it holding the sides.
Frame 1: she pulls, leaning forward. Frame 2: next step, the wagon tilted a little. Frame 3: SON raises both arms in joy. Frame 4: she has stopped and looks back at him.""" + NEW)
JOBS["kids_paint"] = pose("""DAUGHTER and SON lie and sit on the floor over ONE big sheet of paper, drawing with two coloured pencils nearly as long as they are.
Frame 1: both draw. Frame 2: SON's pencil at the other end of the sheet. Frame 3: DAUGHTER holds her pencil upright and thinks. Frame 4: both sit up and look at the drawing (a simple yellow sun).""" + NEW)
JOBS["grandma_tale"] = pose2("""GRANDMA sits on a low stool turned three-quarters to the right with an open old book, telling a tale; DAUGHTER and SON sit close together on the floor at her knees, looking up at her.
Frame 1: she reads. Frame 2: she lifts one paw, telling. Frame 3: the children lean closer to each other, wide-eyed. Frame 4: SON has fallen asleep on DAUGHTER's shoulder, GRANDMA puts a finger to her lips.""" + NEW, ("elders", "family"))
JOBS["guest_tea"] = pose2("""GRANDMA and a guest, a small elderly HEDGEHOG lady (natural small hedgehog, soft brown spines, a dark green waistcoat), sit on two corks on either side of a small round table (a button on a spool) with a teapot and two acorn cups.
Frame 1: both hold their cups. Frame 2: GRANDMA pours tea. Frame 3: the HEDGEHOG talks, one paw raised. Frame 4: both laugh quietly, eyes closed.""" + NEW)
JOBS["grandpa_nap"] = pose2("""GRANDPA is asleep in a low wicker armchair (half a walnut basket) turned three-quarters to the left, a newspaper without any letters lying over his belly, slippers on.
Frame 1: head back, mouth closed. Frame 2: mouth a little open. Frame 3: the newspaper lifted by his breath, one ear moved. Frame 4: one eye open for a moment.""" + NEW)
JOBS["grandpa_bird"] = pose2("""GRANDPA, with a brick-red scarf, sits on a cork facing left in profile and feeds a plump SPARROW, nearly as tall as he is sitting, that stands in front of him on the ground on the left.
Frame 1: he holds out a crumb on the open paw. Frame 2: the SPARROW bends and takes it. Frame 3: the SPARROW looks at him, head tilted. Frame 4: he strokes the SPARROW's breast.""" + NEW)
JOBS["family_dinner"] = pose2("""PAPA, MAMA, DAUGHTER, SON and GRANDMA have supper behind ONE long low table covered with a plain linen tablecloth with a thin brick-red stripe; the cloth hangs down to the ground in front and at both ends, so nothing at all is seen under or behind it, all five seated in a row on its far side facing us, seen above the table from the chest up; steaming acorn bowls, one big pea pie in the middle, a candle stub.
Frame 1: all eat. Frame 2: PAPA says something, one paw raised, the others look at him. Frame 3: MAMA serves a slice of pie. Frame 4: everyone laughs.""" + NEW, ("family", "elders"))
JOBS["critters"] = (HEAD + f"""Image: a sheet of small visitors of a mouse house, natural little animals, not cartoon mascots. No clothes, no human things.
{STYLE}
{CUT}
{grid(4, 4, 70)}
Row 1, the same plump SPARROW facing right: standing; bending to peck; beak open, singing; wings spread, taking off. Row 2, the same soft grey-brown MOTH seen from above-side: wings up; wings half; wings flat; sitting with closed wings. Row 3, the same small SNAIL with a striped shell facing right: stretched; body gathered; horns pulled in; hidden in the shell. Row 4, the same red LADYBIRD beetle facing right: walking; next step; wings opening; flying.""", ["street_summer"])
JOBS["traces"] = (HEAD + f"""Image: a sheet of separate things that appear in the rooms of a mouse family's house. Objects only: no animals, no faces on things, no letters.
{STYLE}
{CUT}
{grid(4, 4, 74)}
All seen straight from the front at eye level. Row 1: a round pea pie on a button plate with one slice cut out; a sealed envelope with a plain red wax seal leaning on nothing; a wicker basket of three red rowan berries; a small thimble vase with snowdrops. Row 2: a thimble vase with meadow daisies; a thimble vase with autumn leaves; a thimble vase with a bare twig with red berries; a pair of tiny wet red boots. Row 3: a stack of three old books; a half-knitted long moss-green scarf folded in a heap with two pins; a small paper boat; a wooden bucket with a brush. Row 4: a small pile of five wooden blocks fallen down; a child's paper drawing of a yellow sun and a house, with one pin at the top; a loaf of bread wrapped in a checked cloth; a snow mouse (small snowman with round snow ears and a twig tail).""", ["things"])
JOBS["holiday"] = (HEAD + f"""Image: a sheet of four separate festive things for a mouse family's living room. Objects only: no animals, no faces on things except the carved pumpkin, no letters.
{STYLE}
{CUT}
{grid(2, 2, 84)}
1: a little winter FIR TREE (a real fir twig) standing in half a walnut shell, hung with red berries, dried orange rings, small brass bells, a straw star on top and five tiny candle stubs. 2: a heap of four small presents wrapped in plain brown and moss paper with string. 3: a carved PUMPKIN lantern, simple gentle face, glowing inside. 4: a shallow bowl with five painted spring eggs and a willow twig.""", ["things"])


def image_of(output):
    m = re.search(r"session id:\s*([0-9a-f-]+)", output)
    if not m:
        return None
    pngs = sorted((GEN / m.group(1)).glob("*.png"), key=lambda p: p.stat().st_mtime)
    return pngs[-1] if pngs else None


def run(name):
    dst = OUT / f"{name}.png"
    if dst.exists():
        print("skip", name, flush=True)
        return
    prompt, refs = JOBS[name]
    cmd = [shutil.which("codex.cmd") or shutil.which("codex") or "codex", "exec", "--skip-git-repo-check", "--sandbox", "read-only"]
    for ref in refs:
        cmd += ["-i", str(OUT / f"{ref}.png")]
    cmd.append("-")
    r = None
    for _ in range(2):
        r = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", errors="replace", capture_output=True, cwd=str(ROOT))
        p = image_of((r.stdout or "") + (r.stderr or ""))
        if p is not None:
            shutil.copy(p, dst)
            print("ok", name, flush=True)
            return
    print("FAIL", name, (r.stdout or "")[-300:], (r.stderr or "")[-300:], flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    want = sys.argv[1:]
    names = [k for k in JOBS if not want or k in want]
    # a sheet waits for the sheets it looks at
    while names:
        wave = [n for n in names if not any(r in names for r in JOBS[n][1])]
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(run, wave))
        names = [n for n in names if n not in wave]


# the garden to the left and right of the house, for a phone on its side
for _s in ("winter", "spring", "summer", "autumn"):
    JOBS[f"wide_{_s}"] = (HEAD + f"""Extend the attached picture sideways. It is a wide panorama, aspect ratio about 2.17:1 (keep the same framing). The tall strip in the middle is finished: keep it exactly where it is, same size, same place, unchanged. Replace ALL flat magenta #ff00ff on the left and on the right with a continuation of the same painted garden in {_s}: the same sky, the same far line of trees and hedge at the same height, the same meadow, the same edge of the ground at exactly the same height, and below it the same dark earth in section with thin roots, a few bulbs, small stones and an old burrow.
Every horizontal line (hedge, meadow, ground edge) continues straight across with no step. The light, colours and paper texture match with no visible seam. The tree at the upper right of the house becomes one whole old tree with a trunk standing in the meadow; far away a low wooden fence, one small pond or a haystack. Calm, sparse, wide open.
There is only ONE house, the middle one. No other buildings, no animals, no people, no text, no frame, no magenta left. {STYLE}""", [f"wideplan_{_s}"])

# corrections: the earlier sheet is attached and only the named thing changes
EARS = "A mouse has EXACTLY TWO ears. The grey-blue bow sits on the OUTER side at the base of the ear that is nearer to us, small, clearly made of ribbon; behind it and between the ears there is only smooth brown fur of the head, no third round shape."
JOBS["kids_boat"] = (HEAD + f"""Repaint the attached sheet with ONE correction and keep everything else the same: same 2 x 2 grid, same figures, poses, sizes and places, same puddle and boat, same flat pure magenta #ff00ff background.
Correction: the girl mouse (mustard pinafore dress, bow) has a wrong extra THIRD ear behind her bow in all four pictures. Remove it. {EARS} Count the ears of both children in every picture: two each. {STYLE}""", ["../old/kids_boat_three_ears"])
JOBS["kids_ride"] = (HEAD + f"""Repaint the attached sheet with ONE correction and keep everything else the same: same 2 x 2 grid, same figures, poses, sizes and places, same wagon, same flat pure magenta #ff00ff background.
Correction: in the LAST picture (bottom right) the girl's bow stands between her ears and looks like a third ear. Move it, as in the other three pictures. {EARS} {STYLE}""", ["../old/kids_ride_bow_like_ear"])
JOBS["works"] = (HEAD + f"""Repaint the attached sheet with ONE correction and keep everything else the same: same grid of 4 rows and 4 columns, same objects, sizes and places, same flat pure magenta #ff00ff background.
Correction: row 2, second picture. Now it is a stool standing on only two legs, which cannot stand. Paint instead the same unfinished stool lying UPSIDE DOWN on the ground: the square seat board flat on the floor with its underside up, and two short legs already glued in, pointing straight UP at two of its corners; small empty round holes at the other two corners. Nothing else in this cell. {STYLE}""", ["../old/works_two_legs"])

# everybody on their feet: four steps and four ways to stand, for walking about the house
def walker(who, ref, extra=""):
    return (HEAD + f"""Image: a sprite sheet of ONE character of a very calm cosy app, 8 pictures of the same mouse. The attached picture is the reference: draw ONLY {who}, keep exactly this fur, clothes, proportions and head size. No other character.
{FAMILY if ref == "family" else ELDERS}
{STYLE}
{CUT}
{grid(4, 2, 84)}
In all 8 cells the mouse is the same size, seen at eye level, whole body with the tail, feet on one common line in each row, paws EMPTY (nothing carried).{extra}
Row 1, a calm WALK CYCLE to the RIGHT in clean side view, upright on the hind legs, head and body the same in all four, only legs, arms and tail change: 1) contact: the near leg forward with the heel down, the far leg stretched back; 2) passing: standing on the near leg, the far foot lifted beside it; 3) contact: the FAR leg forward, the near leg stretched back; 4) passing: standing on the far leg, the near foot lifted beside it. The arms swing a little against the legs.
Row 2, standing still: 1) three-quarter view to the right, paws folded, looking ahead kindly; 2) seen from BEHIND, looking up and away from us as if out of a window, both ears and the tail visible; 3) side view to the right, one arm stretched up and forward as if taking something from a shelf; 4) side view to the right, leaning a little forward, both paws held out as if warming them at a fire.
Every picture: exactly two ears, two arms, two legs, one tail.""", [ref])


JOBS["walk_mama"] = walker("MAMA", "family")
JOBS["walk_papa"] = walker("PAPA", "family")
JOBS["walk_girl"] = walker("the DAUGHTER", "family", " The small blue ribbon sits at the base of one ear and never looks like a third ear.")
JOBS["walk_boy"] = walker("the SON", "family")
JOBS["walk_grandma"] = walker("GRANDMA", "elders")
JOBS["walk_grandpa"] = walker("GRANDPA", "elders")

# what stays behind when the mouse gets up: tools/left_plan.py puts the poses on a sheet, the mice are taken away
for _k in (1, 2):
    JOBS[f"left_{_k}"] = (HEAD + f"""Edit the attached sheet (3 x 3 cells on flat magenta #ff00ff). REMOVE every mouse completely: no body, no clothes, no paws, no tail, no whiskers. KEEP every object that the mice were using exactly where it is, same size, same angle, same drawing, and complete the parts that the mice were hiding:
""" + {1: """row 1: spinning wheel with its stool; thread-spool table with the walnut bowl and the pea pod lying on it; the sheet of paper with the sun and the two pencils lying on it.
row 2: spool table with two papers and pencils and the two button stools; the big open picture book; the tower of blocks and button.
row 3: the bench on spools with dough and flour bowl; the clothes line with the washing and the basin; the geranium in the thimble on its cork, the little watering can standing on the ground beside it.""",
2: """row 1: the draughts board on its round table; the long dinner table with cloth, bowls, pie and candle; the snow mouse alone.
row 2: the puddle with the paper boat; the blackberry shoot, with the basket of berries standing beside it; the wagon with its string lying on the ground.
row 3: all three cells stay empty, only magenta."""}[_k] + f"""
Do not move or enlarge anything, do not add anything. No shadows. Background stays one flat uniform pure magenta (#FF00FF). {CUT} {STYLE}""", [f"leftplan_{_k}"])

# stories that last several days (design/story.js)
JOBS["story"] = (HEAD + f"""Image: a sheet of 16 small still-life things from the house of a mouse family, everything made of small lost human things. No mice in this picture.
{STYLE}
{CUT}
{grid(4, 4, 74)}
Within each row the same thing keeps the same size, angle and place from cell to cell and stands on one common line.
Row 1, a pea growing in a silver thimble full of soil: 1) only soil and a matchstick support; 2) a small pale green sprout with two leaves; 3) a leafy vine curling up the matchstick; 4) the vine with two white flowers and two green pods.
Row 2, a real small brown house sparrow in a low round basket lined with cloth: 1) lying asleep in the basket, one wing wrapped in a clean strip of white cloth; 2) awake, head raised, the wing still wrapped; 3) sitting on the rim of the basket, no bandage, feathers smooth; 4) the basket EMPTY with one small feather in it.
Row 3: 1) half a walnut shell with a matchstick and a folded scrap of cloth lying beside it; 2) the walnut shell with the matchstick mast standing in it; 3) the finished little walnut boat with a cream sail and a tiny brick-red pennant on a small wooden stand; 4) a glass jar of dark plum jam with a cloth lid, a ribbon and an oak leaf tied to it.
Row 4: 1) a ball of brick-red wool with two pin needles and the first few rows of knitting; 2) the ball smaller, half of a brick-red knitted scarf on the needles; 3) the finished brick-red scarf with fringe, neatly folded, needles laid aside; 4) a thick old closed family album in worn brown leather with a string and a dried daisy on its cover, no letters.""", [])
JOBS["kids_chair"] = pose("""SON proudly sits on a small new wooden chair (light oiled wood, a back with a cut-out heart, like the one in the second attached picture, bottom row 2), turned three-quarters to the left; DAUGHTER stands close beside the chair on the left and admires it. The pair with the chair is one figure in each cell; the chair, both bodies and the place stay the same.
Frame 1: he sits straight, paws on his knees. Frame 2: his feet swing forward a little. Frame 3: he strokes the seat of the chair with one paw, she bends closer to look. Frame 4: both laugh softly, eyes closed.""")
JOBS["kids_chair"][1].append("works")
JOBS["walk_scarf"] = (HEAD + f"""Repaint the attached sheet with ONE change and keep everything else the same: same 4 x 2 grid, same boy mouse, poses, sizes and places, same flat pure magenta #ff00ff background.
Change: in all 8 pictures he wears a warm brick-red knitted scarf with fringe, wound once around the neck over the jumper, one end hanging down (on the back view it hangs down the back). Two ears, two arms, two legs, one tail in every picture. {STYLE}""", ["walk_boy"])

# two of them meet: two pictures of each moment
JOBS["meet"] = (HEAD + f"""Image: a sprite sheet for a very calm cosy app, 4 tender small moments between two mice, 2 pictures of each. The attached pictures are the references: keep exactly these mice, their fur, clothes and relative sizes.
{FAMILY}
{ELDERS}
{STYLE}
{CUT}
{grid(4, 2, 84)}
All mice stand upright on the floor in side view, facing each other, whole bodies with tails, feet on one common line. Adults have the SAME height in all cells. Row 1 and row 2 show the same four pairs in the same place; only paws and eyes change.
Column 1: MAMA bends down a little to the SON and straightens the collar of his jumper with both paws; row 2: she strokes his head, his eyes closed.
Column 2: PAPA hands GRANDMA a steaming acorn cup of tea; row 2: grandma holds the cup in both paws and smiles, papa's paws folded.
Column 3: GRANDPA holds out an open palm with one shiny hazelnut to the DAUGHTER, she looks at it; row 2: she holds the nut to her chest, both smile.
Column 4: PAPA and MAMA hold each other's paws, looking at each other; row 2: they lean their foreheads together, eyes closed.
Every mouse: exactly two ears, two arms, two legs, one tail.""", ["family", "elders"])

# the way between the floors and the rooms
JOBS["stairs"] = (HEAD + f"""Image: four separate parts of a mouse house made of small lost human things, for a cut-away doll's house picture.
{STYLE}
{CUT}
Layout: 4 tall narrow columns of equal width x 1 row on ONE flat, solid, perfectly uniform pure magenta (#FF00FF) background, one thing in each column, centred, clear margins, nothing crosses into the next column. No mice, no text, no frames, no shadows.
Column 1: a very long straight LADDER seen exactly from the front, perfectly vertical, filling the whole height of its column from edge to edge: the two rails are two long old wooden pencils (faded brick red and faded mustard, worn paint), the rungs are thick matchsticks tied on with thread, about 15 evenly spaced rungs. The holes between the rungs show pure magenta.
Column 2: a square HATCH IN A WOODEN FLOOR seen from the front at a low angle, so that the opening is a flat wide trapezoid, dark brown inside, with a frame of thin planks; the ends of the two pencil rails and the topmost matchstick rung stick up out of the opening at its back edge.
Column 3: a square HATCH IN A CEILING seen from the front from slightly below: a flat wide trapezoid opening, dark warm brown inside, with a frame of thin wooden planks.
Column 4: an open DOORWAY in a side wall on the right, seen in very steep perspective from inside the room: a tall narrow shape, a wooden door frame made of matchsticks and ruler pieces with a rounded top, its far jamb shorter and its near jamb (right) taller, warm dark brown passage inside, a worn wooden threshold at the bottom.""", [])


def climber(who, refs):
    return (HEAD + f"""Image: a sprite sheet of mice climbing a ladder, seen from BEHIND. The attached pictures are the references: keep exactly these mice, their fur, clothes, proportions and sizes.
{STYLE}
{CUT}
{grid(len(who), 2, 86)}
No ladder in the picture, only the mice. One mouse per column, the same mouse in both rows, same size, same place: {"; ".join(f"column {i + 1}: {w}" for i, w in enumerate(who))}.
All are seen straight from behind (backs of the heads, both ears, tail hanging down), body vertical, arms reaching up in front to hold a rung above, elbows bent.
Row 1: the RIGHT paw high above the head and the LEFT paw at shoulder height, the LEFT leg raised with bent knee, the RIGHT leg stretched down. Row 2: the mirror of it: LEFT paw high, RIGHT paw at shoulder height, RIGHT leg raised, LEFT leg stretched down.
Every mouse: exactly two ears, two arms, two legs, one tail.""", refs)


JOBS["climb_a"] = climber(["MAMA (blue dress, apron strings, green shawl)", "PAPA (red waistcoat)", "DAUGHTER (mustard pinafore, blue bow at one ear)", "SON (striped jumper, brown trousers)"], ["walk_mama", "walk_papa", "walk_girl", "walk_boy"])
JOBS["climb_b"] = climber(["GRANDMA (cap, cream shawl, plum dress)", "GRANDPA (flat cap, green cardigan)", "the same small SON with a brick-red scarf"], ["walk_grandma", "walk_grandpa", "walk_scarf"])

JOBS["climb_scarf"] = (HEAD + f"""Repaint the attached picture (the same small boy mouse twice, seen from behind, climbing) with ONE addition and keep everything else the same: same two cells one above the other, same poses, sizes and places, same flat pure magenta #ff00ff background, same tall picture format.
Addition: a warm brick-red knitted scarf with fringe, wound once around his neck, one end hanging down his back. The head stays exactly as it is: two round ears only, smooth grey fur between them, nothing on top of the head. {STYLE}""", ["climbplan"])

JOBS["settings"] = (HEAD + f"""Image: six small single objects, used as little pictures beside lines of text in a mouse family's house. Each must read clearly at a very small size: simple shape, few details.
{STYLE}
{CUT}
{grid(3, 2, 74)}
No faces and no eyes on any object.
Row 1: 1) one brass cogwheel from an old pocket watch, seen straight from the front, eight clear teeth, round hole in the middle; 2) a small darned hole: a square cloth patch of dusty blue linen sewn on with big cream stitches, a needle with thread stuck in it; 3) a short lit candle stub standing in a thimble.
Row 2: 1) a closed cream envelope with a brick-red wax seal; 2) two small teacups side by side, one moss green and one cream; 3) one whole hazelnut in its leafy green husk.""", [])

if __name__ == "__main__":
    main()
