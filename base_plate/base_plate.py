#!/usr/bin/env python3
"""Base plate, rail strips and foam supports of the hot-wire cutter: writes the DXF files for the router and the SVG drawing.

Millimetres, origin at the front left corner, x across (along the wire), y to the back. Standard library only."""
import math
from pathlib import Path

HERE = Path(__file__).parent

# base plate, and the strip each rail is screwed to (width, length, its front edge on the plate)
W, D = 850, 890
SW, SD, SY = 100, 840, 25

# rail: two V-Slot 20x40 side by side, 790 long; centre of the left one and the centre distances on offer
RAIL, RAIL_LENGTH, RAIL_Y = 40, 790, 50
LEFT = 50
SPACING = (750, 450)

# hole rows along y, and the distance from the rail's centre to the strip's row of star knobs and dowels
M8_Y, PIN_Y, M4_Y = (80, 800), (150, 730), (130, 445, 760)
TO_ROW = 60

# diameter of the star knobs that hold strips and supports
KNOB_D = 38

# felt pads below the plate, which lies on a table: diameter, thickness, centres
PAD_D, PAD_H = 30, 5
PADS = [(x, y) for x in (40, 425, 810) for y in (40, 500, 850)]

GRID_X, GRID_Y = range(170, 671, 100), range(100, 801, 50)

# foam supports: two boards on edge along y, with an arm at each end just outside the reach of the wire. The left one is fixed
# by dowels and two knobs, this far from the board's outer face, and has a ledge inside; the right one is a jaw that slides on slots
SUPPORT_T, SUPPORT_H, SUPPORT_D, SUPPORT_Y = 18, 130, 775, 35
ARM_D, ARM_H = 40, 400
FIXED_X, FOOT_W, FOOT_ROW, FOOT_Y = 170, 67, 30, (150, 400, 750)
FIXED_SCREW, FIXED_SCREW_Y = 50, (275, 625)
LEDGE_W, LEDGE_Z = 18, 115

# groove in the inner face of the jaw: the ledge dips into it, so that the jaw also closes on boards thinner than the ledge
GROOVE_DEPTH, GROOVE = 6, [(ARM_D - 5, 95), (SUPPORT_D - ARM_D + 5, 95), (SUPPORT_D - ARM_D + 5, 117), (ARM_D - 5, 117)]
JAW_X, JAW_Y, JAW_W, SLOT = tuple(range(300, 651, 50)), (130, 440, 750), 77, (11, 66)

# gussets between foot and board, 18 mm thick like the supports: (middle along y, top). Those at the arms are outside the
# reach of the wire and go up to the legs of the upper guides, the others end below the lowest wire
GUSSET_W, GUSSET_TIP = 65, 18
GUSSETS = ((48, 280), (330, 125), (560, 125), (797, 280))

# upper guides: bolted to either side of the arms, their rail runs above the highest wire. A batten on the rail fills the
# space above the arms, so that the guide is flush with the board of the support, or with the ledge
GUIDE_Z, GUIDE_RAIL = (290, 505), 60
GUIDE_BOLTS = (310, 345)

# layer: colour in the drawing, hole diameter, legend. The knobs go into threaded inserts M8x20 with hexagon socket,
# flange 14 mm, 9.9 mm between the threads. The dowels are glued into strips and foot, and slide in the plate
INSERT, INSERT_D = 10.5, 14
KINDS = {
    "INSERT_STRIP": ("#d85a30", INSERT, "M8 knobs for the strips", "insert 10.5 mm, strip 9 mm"),
    "DOWEL": ("#185fa5", 6.1, "Dowel pins 6 x 30 mm", "plate 6.1 mm, strip and foot 6 mm"),
    "DOWEL_GLUED": ("#185fa5", 6, None, None),
    "M4_CLEARANCE": ("#534ab7", 5, "M4 into the rail", "5 mm, counterbore 10 x 4 below"),
    "STOP_GRID": ("#777", 6.1, "Grid for dowels 6 x 45 mm", "6.1 mm, 100 x 50 mm apart"),
    "INSERT_SUPPORT": ("#2b8a5f", INSERT, "M8 knobs for the supports", "insert 10.5 mm"),
    "M8_CLEARANCE": ("#d85a30", 9, None, None),
}

# holes as (layer, x, y); the strip has its own origin, drawn for the left side
rows = [LEFT + TO_ROW] + [LEFT + s - TO_ROW for s in SPACING]
plate = [("INSERT_STRIP", x, y) for x in rows for y in M8_Y] + [("DOWEL", x, y) for x in rows for y in PIN_Y]
plate += [("STOP_GRID", x, y) for x in GRID_X for y in GRID_Y]
left = [("M4_CLEARANCE", x, y - SY) for x in (RAIL / 2 - 10, RAIL / 2 + 10) for y in M4_Y]
left += [("M8_CLEARANCE", RAIL / 2 + TO_ROW, y - SY) for y in M8_Y] + [("DOWEL_GLUED", RAIL / 2 + TO_ROW, y - SY) for y in PIN_Y]
right = [(kind, SW - x, y) for kind, x, y in left]

# the supports, in the plate and in the foot of the fixed one
plate += [("INSERT_SUPPORT", x, y) for x in JAW_X for y in JAW_Y]
plate += [("INSERT_SUPPORT", FIXED_X + FOOT_ROW - FIXED_SCREW, y) for y in FIXED_SCREW_Y]
foot = [("DOWEL_GLUED", FOOT_ROW, y - SUPPORT_Y) for y in FOOT_Y] + [("M8_CLEARANCE", FIXED_SCREW, y - SUPPORT_Y) for y in FIXED_SCREW_Y]


def support_outline():
    """Board of a support with its arms: along y and up."""
    back = SUPPORT_D - ARM_D
    return [(0, 0), (SUPPORT_D, 0), (SUPPORT_D, ARM_H), (back, ARM_H), (back, SUPPORT_H), (ARM_D, SUPPORT_H), (ARM_D, ARM_H), (0, ARM_H)]


def gusset_outline(top):
    """Gusset: outwards from the board and up from the foot."""
    h = top - SUPPORT_T
    return [(0, 0), (GUSSET_W, 0), (GUSSET_W, GUSSET_TIP), (GUSSET_TIP, h), (0, h)]


def guide_outline():
    """Upper guide: a rail on two legs, along y and up."""
    (z0, z1), back = GUIDE_Z, SUPPORT_D - ARM_D
    rail = z1 - GUIDE_RAIL
    return [(0, z0), (ARM_D, z0), (ARM_D, rail), (back, rail), (back, z0), (SUPPORT_D, z0), (SUPPORT_D, z1), (0, z1)]


def radius(hole):
    return KINDS[hole[0]][1] / 2


def check(name, w, d, holes):
    """Wood left between any two holes and to the edge."""
    web = min(math.dist(a[1:], b[1:]) - radius(a) - radius(b) for i, a in enumerate(holes) for b in holes[:i])
    edge = min(min(h[1], w - h[1], h[2], d - h[2]) - radius(h) for h in holes)
    print(f"{name}: {len(holes)} holes, at least {web:.1f} mm between holes, {edge:.1f} mm to the edge")
    assert web >= 8 and edge >= 5


def rectangle(w, d):
    return [(0, 0), (w, 0), (w, d), (0, d)]


def entities(corners, holes=(), slots=(), groove=()):
    """Outline, holes, slots and groove of a part as DXF entities."""
    out = []
    for layer, points in (("OUTLINE", corners), (f"GROOVE_{GROOVE_DEPTH}MM_DEEP", groove)):
        for a, b in zip(points, points[1:] + points[:1]):
            out += [0, "LINE", 8, layer, 10, a[0], 20, a[1], 30, 0, 11, b[0], 21, b[1], 31, 0]
    for hole in holes:
        out += [0, "CIRCLE", 8, hole[0], 10, hole[1], 20, hole[2], 30, 0, 40, radius(hole)]
    for x0, x1, y, r in slots:
        for side in (-r, r):
            out += [0, "LINE", 8, "SLOT", 10, x0, 20, y + side, 30, 0, 11, x1, 21, y + side, 31, 0]
        for x, start in ((x0, 90), (x1, 270)):
            out += [0, "ARC", 8, "SLOT", 10, x, 20, y, 30, 0, 40, r, 50, start, 51, (start + 180) % 360]
    return out


def write_dxf(path, content):
    # header: millimetres
    head = [0, "SECTION", 2, "HEADER", 9, "$INSUNITS", 70, 4, 0, "ENDSEC", 0, "SECTION", 2, "ENTITIES"]
    path.write_text("\n".join(map(str, head + content + [0, "ENDSEC", 0, "EOF"])) + "\n")


# every wooden part: outline, holes, slots, groove
BOLTS = [("M8_CLEARANCE", y, z) for y in (ARM_D / 2, SUPPORT_D - ARM_D / 2) for z in GUIDE_BOLTS]
PARTS = {
    "base_plate": (rectangle(W, D), plate),
    "strip_left": (rectangle(SW, SD), left),
    "strip_right": (rectangle(SW, SD), right),
    "support_board_fixed": (support_outline(), BOLTS),
    "support_board_jaw": (support_outline(), BOLTS, (), GROOVE),
    "support_foot_fixed": (rectangle(FOOT_W, SUPPORT_D), foot),
    "support_foot_jaw": (rectangle(JAW_W, SUPPORT_D), (), [(*SLOT, y - SUPPORT_Y, 4.5) for y in JAW_Y]),
    "upper_guide": (guide_outline(), BOLTS),
    "gusset_arm": (gusset_outline(GUSSETS[0][1]),),
    "gusset_middle": (gusset_outline(GUSSETS[1][1]),),
    "batten": (rectangle(SUPPORT_D, GUIDE_RAIL),),
    "ledge": (rectangle(SUPPORT_D - 2 * ARM_D, LEDGE_W),),
}


def draw():
    """SVG with the plate, both positions of the right strip, and the left strip on its own."""
    s = []
    up = lambda y: 1000 - y

    def rect(x, y, w, h, fill="none", dash=""):
        s.append(f'<rect x="{x}" y="{up(y + h)}" width="{w}" height="{h}" fill="{fill}" stroke="#333" stroke-width="1.5" stroke-dasharray="{dash}"/>')

    def text(x, y, t, size=17, anchor="middle", weight="normal"):
        s.append(f'<text x="{x}" y="{up(y)}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="#222">{t}</text>')

    def circle(x, y, r, colour, width=2.5):
        s.append(f'<circle cx="{x}" cy="{up(y)}" r="{r}" fill="#fff" stroke="{colour}" stroke-width="{width}"/>')

    def width(x0, x1, y, label):
        s.append(f'<path d="M{x0} {up(y)}H{x1}M{x0} {up(y) - 7}v14M{x1} {up(y) - 7}v14" stroke="#222" stroke-width="1.5"/>')
        text((x0 + x1) / 2, y + 7, label)

    def depth(x, y0, y1, label, side):
        s.append(f'<path d="M{x} {up(y0)}V{up(y1)}M{x - 7} {up(y0)}h14M{x - 7} {up(y1)}h14" stroke="#222" stroke-width="1.5"/>')
        text(x + 8 * side, (y0 + y1) / 2, label, anchor="start" if side > 0 else "end")

    def strip_and_rail(x, centre, dash=""):
        rect(x, SY, SW, SD, "none" if dash else "#e3b878", dash)
        rect(centre - RAIL / 2, RAIL_Y, RAIL, RAIL_LENGTH, "none" if dash else "#9fd6c9", dash)

    # plate with the pads below it, then the strips with their rails: left, right, right in the short position
    rect(0, 0, W, D, "#f3dfbd")
    for x, y in PADS:
        s.append(f'<circle cx="{x}" cy="{up(y)}" r="{PAD_D / 2:g}" fill="none" stroke="#333" stroke-width="1.5" stroke-dasharray="6 4"/>')
    strip_and_rail(LEFT - RAIL / 2, LEFT)
    for spacing, dash in zip(SPACING, ("", "12 7")):
        strip_and_rail(LEFT + spacing + RAIL / 2 - SW, LEFT + spacing, dash)
    for hole in plate:
        circle(*hole[1:], radius(hole), KINDS[hole[0]][0])
    width(LEFT, LEFT + SPACING[1], D + 12, f"{SPACING[1]} (short)")
    width(LEFT, LEFT + SPACING[0], D + 45, f"{SPACING[0]} (long), rail centre to rail centre")
    width(0, W, -28, W)
    depth(-20, 0, D, D, -1)
    text(W / 2, D + 80, "Base plate 21 mm, from above", 22, weight="bold")
    text(W / 2, -58, "front (motor end)")

    # left strip on its own
    ox = 960
    rect(ox, SY, SW, SD, "#e3b878")
    rect(ox, RAIL_Y, RAIL, RAIL_LENGTH, dash="6 5")
    for hole in left:
        circle(ox + hole[1], SY + hole[2], radius(hole), KINDS[hole[0]][0])
    width(ox, ox + SW, -5, SW)
    depth(ox + 120, SY, SY + SD, SD, 1)
    text(ox + 50, D + 80, "Left strip 18 mm", 22, weight="bold")
    text(ox + 50, D + 53, "right strip mirrored", 16)

    # legend
    for i, (colour, _, title, note) in enumerate(k for k in KINDS.values() if k[2]):
        circle(1180, 700 - i * 75, 8, colour, 4)
        text(1200, 696 - i * 75, title, 18, "start", "bold")
        text(1200, 674 - i * 75, note, 16, "start")
    text(1168, 220, "dashed: short position", 16, "start")
    text(1168, 196, "and felt pads below the plate", 16, "start")

    (HERE / "base_plate.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-80 5 1540 1065" width="1540" height="1065" font-family="Helvetica,Arial,sans-serif">'
        f'<rect x="-80" y="5" width="1540" height="1065" fill="#fff"/>{"".join(s)}</svg>\n')


if __name__ == "__main__":
    # pads clear of the inserts and the dowels
    assert min(math.dist(p, h[1:]) for p in PADS for h in plate) >= PAD_D / 2 + INSERT_D / 2

    for name in ("base_plate", "strip_left", "strip_right", "support_foot_fixed"):
        corners, holes = PARTS[name]
        check(name, *corners[2], holes)
    for name, part in PARTS.items():
        write_dxf(HERE / f"{name}.dxf", entities(*part))
    draw()
