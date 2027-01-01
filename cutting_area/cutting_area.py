#!/usr/bin/env python3
"""Where the wire can go, and how the supports and the foam sit in that space: writes cutting_area.svg.

Same axes as the base plate, z up from its top. The heights and travels are worked out from Michael Rechtin's STL files
plus usual sizes for couplers and wheels: trust them to about 5 mm until the machine is built."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "base_plate"))
from base_plate import (ARM_D, ARM_H, D, FIXED_SCREW_Y, FIXED_X, FOOT_ROW, FOOT_W, FOOT_Y, GROOVE, GROOVE_DEPTH, GUIDE_RAIL,
                        GUIDE_Z, GUSSETS, GUSSET_W, JAW_W, JAW_X, JAW_Y, KNOB_D, LEDGE_W, LEDGE_Z, LEFT, RAIL, RAIL_LENGTH,
                        RAIL_Y, SD, SLOT, SPACING, SUPPORT_D, SUPPORT_H, SUPPORT_T, SUPPORT_Y, SW, SY, TO_ROW, W, gusset_outline)

# heights: strip, rail, plate of the horizontal carriage, tower (one V-Slot 20x40), its top mount
STRIP = 18
RAIL_TOP = STRIP + RAIL
CARRIAGE = (RAIL_TOP + 2.5, RAIL_TOP + 8.8)
TOWER = (CARRIAGE[1], CARRIAGE[1] + 400)
TOP_MOUNT = TOWER[1] + 13

# across, outwards from the rail's centre: tower, tower screw and motor; and the height of the nut block
TOWER_X, SCREW_X, CARRIAGE_X, NUT_TOP = (16, 36), 59, 46, 105
WHEELS_IN = 38

# limits of the wire: lower wheels above the tower's foot, upper wheels below the top mount, carriage between the rail's ends
WIRE_TO_WHEEL = 32
FOOT_TOP = CARRIAGE[1] + 35
WIRE_Z = (round(FOOT_TOP + WIRE_TO_WHEEL), round(TOWER[1] - WIRE_TO_WHEEL))
TOWER_Y = (RAIL_Y + 58, RAIL_Y + RAIL_LENGTH - 53)
WIRE_OFFSET = 26
WIRE_Y = tuple(y - WIRE_OFFSET for y in TOWER_Y)

# inner face of the fixed support, and the gaps to the jaw: for slices from a 50 mm piece, for a block, and for a whole
# board, which stands beside the ledge
FIXED = FIXED_X + FOOT_ROW + SUPPORT_T
BOARD_T = 50
STANDING, LYING, DEEP = BOARD_T, 320, LEDGE_W + BOARD_T
PIECE = (600, 400)

# thinnest board, as a board sold as 20 mm may turn out, and the height of a bolt head with its washer inside the arms
THINNEST, BOLT_HEAD = 18, 7
FOAM = "#a9cdea"


def jaw_hole(gap):
    """Column of tee nuts that the slots of the jaw reach at this gap."""
    return next(x for x in JAW_X if SLOT[0] <= x - (FIXED + gap + SUPPORT_T) <= SLOT[1])


def check():
    travel = WIRE_Y[1] - WIRE_Y[0]
    print(f"wire: {travel} mm front to back (y {WIRE_Y[0]} to {WIRE_Y[1]}), {WIRE_Z[1] - WIRE_Z[0]} mm high (z {WIRE_Z[0]} to {WIRE_Z[1]})")
    assert travel > PIECE[0] + 20 and SUPPORT_H < WIRE_Z[0] and GUIDE_Z[1] - GUIDE_RAIL > WIRE_Z[1]
    assert SUPPORT_Y + ARM_D < WIRE_Y[0] and SUPPORT_Y + SUPPORT_D - ARM_D > WIRE_Y[1]

    # thinnest board: the jaw stops at the ledge in its groove, or where the bolt heads of both arms meet; 2 mm to spare for a
    # firm grip. The ledge has to fit into the groove
    closed = max(LEDGE_W - GROOVE_DEPTH, 2 * BOLT_HEAD)
    (_, low), (_, high) = GROOVE[0], GROOVE[2]
    assert closed + 2 <= THINNEST and low < LEDGE_Z - 18 and LEDGE_Z < high < SUPPORT_H - 10
    print(f"jaw closes to {closed} mm, for boards from {THINNEST} mm")

    # knobs of the strips: beside the wheels of the carriage, which reach this far inwards from the rail's centre
    assert TO_ROW - KNOB_D / 2 >= WHEELS_IN + 2

    # gussets: on the feet, clear of the wire, the guides, and the hands at the knobs and screws
    assert GUSSET_W <= min(FOOT_W, JAW_W)
    knobs, dowels = JAW_Y + FIXED_SCREW_Y, FOOT_Y
    for y, top in GUSSETS:
        ends = y - SUPPORT_T / 2, y + SUPPORT_T / 2
        assert top < WIRE_Z[0] or top < GUIDE_Z[0] and (ends[1] < WIRE_Y[0] or ends[0] > WIRE_Y[1])
        assert min(abs(y - k) for k in knobs) - SUPPORT_T / 2 >= KNOB_D / 2 + 15
        assert min(abs(y - k) for k in dowels) - SUPPORT_T / 2 >= 15
    for spacing in SPACING:
        # feet between the strips, foam between the towers; the jaw's slots must reach a tee nut at every gap of a board
        strips = LEFT - RAIL / 2 + SW, LEFT + spacing + RAIL / 2 - SW
        widest = min(strips[1] - JAW_W, JAW_X[-1] - SLOT[0]) - SUPPORT_T - FIXED
        assert FIXED - SUPPORT_T - FOOT_W >= strips[0]
        for gap in range(int(widest) + 1):
            jaw_hole(gap)
        print(f"rails {spacing} apart: foam up to {spacing + 10} mm along the wire, jaw opens to {widest:g} mm")


def draw():
    s = []

    def rect(ox, x, z, w, h, fill, extra=""):
        s.append(f'<rect x="{ox + x:g}" y="{640 - z - h:g}" width="{w:g}" height="{h:g}" fill="{fill}" stroke="#333" stroke-width="1.2" {extra}/>')

    def text(x, z, t, anchor="middle", size=16, weight="normal", colour="#222"):
        s.append(f'<text x="{x:g}" y="{640 - z:g}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{colour}">{t}</text>')

    def line(x0, z0, x1, z1, colour="#d85a30", width=2.5, dash=""):
        s.append(f'<path d="M{x0:g} {640 - z0:g}L{x1:g} {640 - z1:g}" stroke="{colour}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def dim_z(x, z0, z1, label):
        line(x, z0, x, z1, "#222", 1.5)
        for z in (z0, z1):
            line(x - 7, z, x + 7, z, "#222", 1.5)
        text(x + 10, (z0 + z1) / 2 - 5, label, "start")

    def draw_supports(ox, gap, deep=False):
        jaw = FIXED + gap
        for x, foot, w in ((FIXED - SUPPORT_T, FIXED - SUPPORT_T - FOOT_W, FOOT_W), (jaw, jaw + SUPPORT_T, JAW_W)):
            rect(ox, x, 0, SUPPORT_T, SUPPORT_H, "#f0cf98")
            rect(ox, x, SUPPORT_H, SUPPORT_T, ARM_H - SUPPORT_H, "#f0cf98", 'fill-opacity="0.35"')
            rect(ox, x, GUIDE_Z[1] - GUIDE_RAIL, SUPPORT_T, GUIDE_RAIL, "#e3b878")
            rect(ox, foot, 0, w, 18, "#e3b878")

            # gussets at the arms and, in front of them, in the middle
            edge, out = (x, -1) if x < FIXED else (x + SUPPORT_T, 1)
            for _, top in GUSSETS[:2]:
                corners = " ".join(f"{ox + edge + out * u:g},{640 - SUPPORT_T - v:g}" for u, v in gusset_outline(top))
                s.append(f'<polygon points="{corners}" fill="#e3b878" fill-opacity="0.5" stroke="#333" stroke-width="1.2"/>')
        for x in (FIXED if deep else FIXED - 2 * SUPPORT_T, jaw + SUPPORT_T):
            rect(ox, x, GUIDE_Z[0], SUPPORT_T, GUIDE_Z[1] - GUIDE_Z[0], "#e3b878", 'fill-opacity="0.6"')
        rect(ox, FIXED, LEDGE_Z - 18, LEDGE_W, 18, "#e3b878")

    # from the side: everything the wire reaches, a standing board on the table
    rect(0, 0, -21, D, 21, "#f3dfbd")
    rect(0, SY, 0, SD, STRIP, "#e3b878")
    rect(0, RAIL_Y, STRIP, RAIL_LENGTH, RAIL, "#9fd6c9")
    rect(0, WIRE_Y[0] + 30, LEDGE_Z, *PIECE, FOAM)
    rect(0, SUPPORT_Y, 0, SUPPORT_D, SUPPORT_H, "#f0cf98", 'fill-opacity="0.85"')
    for y in (SUPPORT_Y, SUPPORT_Y + SUPPORT_D - ARM_D):
        rect(0, y, SUPPORT_H, ARM_D, ARM_H - SUPPORT_H, "#f0cf98", 'fill-opacity="0.85"')
    rect(0, SUPPORT_Y, GUIDE_Z[1] - GUIDE_RAIL, SUPPORT_D, GUIDE_RAIL, "#e3b878", 'fill-opacity="0.6"')
    rect(0, WIRE_Y[0], WIRE_Z[0], WIRE_Y[1] - WIRE_Y[0], WIRE_Z[1] - WIRE_Z[0], "#d85a30", 'fill-opacity="0.13"')
    for y, dash in zip(TOWER_Y, ("", "8 5")):
        look = f'fill-opacity="{0.55 if not dash else 0}" stroke-dasharray="{dash}"'
        rect(0, y - 48, CARRIAGE[0], 96, 6.3, "#7fa9cc", look)
        rect(0, y - 20, TOWER[0], 40, 400, "#b9a9dc", look)
        rect(0, y - 20, TOWER[1], 40, 13, "#7fa9cc", look)
    text(D / 2, 620, "From the side", size=21, weight="bold")
    text(390, 300, f"wire reaches {WIRE_Y[1] - WIRE_Y[0]} x {WIRE_Z[1] - WIRE_Z[0]} mm", size=20, weight="bold", colour="#993c1d")
    text(390, 276, f"orange: cutting area, blue: piece {PIECE[0]} x {PIECE[1]}", colour="#444")
    text(390, 50, f"support {SUPPORT_H} mm", colour="#444")
    dim_z(D - 10, WIRE_Z[0], WIRE_Z[1], WIRE_Z[1] - WIRE_Z[0])
    dim_z(D - 10, 0, WIRE_Z[0], WIRE_Z[0])
    text(-4, -44, "front", "start")
    text(D, -44, "back", "end")

    def front(ox, spacing, gap, foam, deep=False):
        right = LEFT + spacing
        rect(ox, 0, -21, W if spacing == SPACING[0] else 620, 21, "#f3dfbd")
        rect(ox, *foam, FOAM)
        draw_supports(ox, gap, deep)
        for centre, out in ((LEFT, -1), (right, 1)):
            def part(a, b, z, h, fill):
                rect(ox, min(centre + out * a, centre + out * b), z, abs(a - b), h, fill)
            part(RAIL / 2, RAIL / 2 - SW, 0, STRIP, "#e3b878")
            part(RAIL / 2, -RAIL / 2, STRIP, RAIL, "#9fd6c9")
            part(34, -34, CARRIAGE[0], 6.3, "#7fa9cc")
            part(9, -29, CARRIAGE[1], NUT_TOP - CARRIAGE[1], "#e8c65a")
            part(SCREW_X + 21, SCREW_X - 21, CARRIAGE[0] - 40, 40, "#aaa69a")
            part(SCREW_X + 4, SCREW_X - 4, CARRIAGE[1], 400, "#5b7fc7")
            part(*TOWER_X, TOWER[0], 400, "#b9a9dc")
            part(TOWER_X[0], SCREW_X + 12, TOWER[1], 13, "#7fa9cc")
            part(CARRIAGE_X + 3, CARRIAGE_X - 3, 222, 76, "#3fa08c")
        for z, dash in ((WIRE_Z[0], "9 6"), (250, ""), (WIRE_Z[1], "9 6")):
            line(ox + LEFT - CARRIAGE_X, z, ox + right + CARRIAGE_X, z, dash=dash)
        text(ox + (LEFT + right) / 2, -44, f"foam up to {spacing + 10} mm along the wire")
        return ox + (LEFT + right) / 2

    # block for a wing, slices from a piece, whole board
    middle = front(1030, SPACING[0], LYING, (125, SUPPORT_H, 600, 200))
    text(middle, 620, "Wing block", size=21, weight="bold")
    text(middle, WIRE_Z[1] - 24, "highest wire", colour="#993c1d")
    text(middle, WIRE_Z[0] + 9, "lowest wire", colour="#993c1d")
    text(front(2000, SPACING[1], STANDING, (FIXED, LEDGE_Z, BOARD_T, PIECE[1])), 620, "Slices", size=21, weight="bold")
    text(front(2670, SPACING[1], DEEP, (FIXED + LEDGE_W, 0, BOARD_T, 590), deep=True), 620, "Whole board", size=21, weight="bold")
    (HERE / "cutting_area.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-30 0 3620 710" width="3620" height="710" font-family="Helvetica,Arial,sans-serif">'
        f'<rect x="-30" y="0" width="3620" height="710" fill="#fff"/>{"".join(s)}</svg>\n')


if __name__ == "__main__":
    check()
    draw()
