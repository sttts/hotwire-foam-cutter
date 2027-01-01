#!/usr/bin/env python3
"""Where the wire can go, and how the supports and the foam sit in that space: writes cutting_area.svg.

Same axes as the base plate, z up from its top. The heights and travels are worked out from Michael Rechtin's STL files
plus usual sizes for couplers and wheels: trust them to about 5 mm until the machine is built."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "base_plate"))
from base_plate import (ARM_D, ARM_H, D, FOOT_ROWS, FOOT_W, GUIDE_RAIL, GUIDE_Z, LEDGE_W, LEDGE_Z, LEFT, RAIL, RAIL_LENGTH, RAIL_Y, SD, SPACING, SUPPORT_D,
                        SUPPORT_H, SUPPORT_T, SUPPORT_Y, SW, SY, W)

# heights: strip, rail, plate of the horizontal carriage, tower (one V-Slot 20x40), its top mount
STRIP = 18
RAIL_TOP = STRIP + RAIL
CARRIAGE = (RAIL_TOP + 2.5, RAIL_TOP + 8.8)
TOWER = (CARRIAGE[1], CARRIAGE[1] + 400)
TOP_MOUNT = TOWER[1] + 13

# across, outwards from the rail's centre: tower, tower screw and motor; and the height of the nut block
TOWER_X, SCREW_X, CARRIAGE_X, NUT_TOP = (16, 36), 59, 46, 105

# limits of the wire: lower wheels above the tower's foot, upper wheels below the top mount, carriage between the rail's ends
WIRE_TO_WHEEL = 32
FOOT_TOP = CARRIAGE[1] + 35
WIRE_Z = (round(FOOT_TOP + WIRE_TO_WHEEL), round(TOWER[1] - WIRE_TO_WHEEL))
TOWER_Y = (RAIL_Y + 58, RAIL_Y + RAIL_LENGTH - 53)
WIRE_OFFSET = 26
WIRE_Y = tuple(y - WIRE_OFFSET for y in TOWER_Y)

# supports as (x of the grid hole, row of the foot, direction of the foot): for a standing board, and for a block
STANDING = ((170, 0, -1), (370, 1, 1))
THIN = ((170, 1, -1), (370, 1, 1))
DEEP = ((170, 0, -1), (370, 0, 1))
LYING = ((270, 0, -1), (570, 0, 1))

# standing board: thickness, and the bar that the wedges press against it
BOARD_T, BAR_T = 50, 12
FOAM = "#a9cdea"


def support(hole, row, out):
    """Inner and outer face of the board and the end of the foot, across."""
    outer = hole - out * FOOT_ROWS[row]
    return outer - out * SUPPORT_T, outer, outer + out * FOOT_W


def check():
    print(f"wire: {WIRE_Y[1] - WIRE_Y[0]} mm front to back (y {WIRE_Y[0]} to {WIRE_Y[1]}), {WIRE_Z[1] - WIRE_Z[0]} mm high (z {WIRE_Z[0]} to {WIRE_Z[1]})")
    assert SUPPORT_H < WIRE_Z[0]
    assert SUPPORT_Y + ARM_D < WIRE_Y[0] and SUPPORT_Y + SUPPORT_D - ARM_D > WIRE_Y[1]
    for spacing, supports in zip(SPACING, (LYING, STANDING)):
        # feet between the strips, foam between the towers
        assert support(*supports[0])[2] >= LEFT - RAIL / 2 + SW and support(*supports[1])[2] <= LEFT + spacing + RAIL / 2 - SW
        print(f"rails {spacing} apart: foam up to {spacing + 2 * 9 - 8} mm along the wire")
    left, right = (support(*place)[0] for place in DEEP)
    assert GUIDE_Z[1] - GUIDE_RAIL > WIRE_Z[1]
    print(f"whole boards: up to {right - left - 2 * LEDGE_W} mm thick between the ledges, {right - left - 2 * SUPPORT_T} mm between the guides, pieces up to {WIRE_Z[1]} mm")
    gaps = sorted({support(370, b, 1)[0] - support(170, a, -1)[0] for a in (0, 1) for b in (0, 1)})
    print("supports 200 apart hold boards in gaps of", gaps, "mm")


def draw():
    s = []

    def rect(ox, x, z, w, h, fill, extra=""):
        s.append(f'<rect x="{ox + x:g}" y="{520 - z - h:g}" width="{w:g}" height="{h:g}" fill="{fill}" stroke="#333" stroke-width="1.2" {extra}/>')

    def text(x, z, t, anchor="middle", size=16, weight="normal", colour="#222"):
        s.append(f'<text x="{x:g}" y="{520 - z:g}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{colour}">{t}</text>')

    def line(x0, z0, x1, z1, colour="#d85a30", width=2.5, dash=""):
        s.append(f'<path d="M{x0:g} {520 - z0:g}L{x1:g} {520 - z1:g}" stroke="{colour}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def dim_z(x, z0, z1, label):
        line(x, z0, x, z1, "#222", 1.5)
        for z in (z0, z1):
            line(x - 7, z, x + 7, z, "#222", 1.5)
        text(x + 10, (z0 + z1) / 2 - 5, label, "start")

    def draw_support(ox, place):
        inner, outer, end = support(*place)
        out = place[2]
        rect(ox, min(inner, outer), 0, SUPPORT_T, SUPPORT_H, "#f0cf98")
        rect(ox, min(inner, outer), SUPPORT_H, SUPPORT_T, ARM_H - SUPPORT_H, "#f0cf98", 'fill-opacity="0.35"')
        rect(ox, min(outer, end), 0, FOOT_W, 18, "#e3b878")
        rect(ox, min(inner, inner - out * LEDGE_W), LEDGE_Z - 18, LEDGE_W, 18, "#e3b878")

    # from the side: everything the wire reaches, a standing board on the table
    rect(0, 0, -21, D, 21, "#f3dfbd")
    rect(0, SY, 0, SD, STRIP, "#e3b878")
    rect(0, RAIL_Y, STRIP, RAIL_LENGTH, RAIL, "#9fd6c9")
    rect(0, SUPPORT_Y + ARM_D, LEDGE_Z, SUPPORT_D - ARM_D, 300, FOAM)
    rect(0, SUPPORT_Y, 0, SUPPORT_D, SUPPORT_H, "#f0cf98", 'fill-opacity="0.85"')
    for y in (SUPPORT_Y, SUPPORT_Y + SUPPORT_D - ARM_D):
        rect(0, y, SUPPORT_H, ARM_D, ARM_H - SUPPORT_H, "#f0cf98", 'fill-opacity="0.85"')
    rect(0, WIRE_Y[0], WIRE_Z[0], WIRE_Y[1] - WIRE_Y[0], WIRE_Z[1] - WIRE_Z[0], "#d85a30", 'fill-opacity="0.13"')
    for y, dash in zip(TOWER_Y, ("", "8 5")):
        look = f'fill-opacity="{0.55 if not dash else 0}" stroke-dasharray="{dash}"'
        rect(0, y - 48, CARRIAGE[0], 96, 6.3, "#7fa9cc", look)
        rect(0, y - 20, TOWER[0], 40, 400, "#b9a9dc", look)
        rect(0, y - 20, TOWER[1], 40, 13, "#7fa9cc", look)
    text(D / 2, 530 - 30, "From the side", size=21, weight="bold")
    text(390, 300, f"wire reaches {WIRE_Y[1] - WIRE_Y[0]} x {WIRE_Z[1] - WIRE_Z[0]} mm", size=20, weight="bold", colour="#993c1d")
    text(390, 276, "orange: cutting area, blue: foam board 300 high", colour="#444")
    text(390, 50, f"support {SUPPORT_H} mm", colour="#444")
    dim_z(790, WIRE_Z[0], WIRE_Z[1], WIRE_Z[1] - WIRE_Z[0])
    dim_z(790, 0, WIRE_Z[0], WIRE_Z[0])
    text(-4, -44, "front", "start")
    text(D, -44, "back", "end")

    def front(ox, spacing, supports, foam):
        right = LEFT + spacing
        rect(ox, 0, -21, W, 21, "#f3dfbd")
        rect(ox, *foam, FOAM)
        for place in supports:
            draw_support(ox, place)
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
        text(ox + W / 2, -44, f"foam up to {spacing + 10} mm along the wire")
        return ox + (LEFT + right) / 2

    middle = front(930, SPACING[0], LYING, (125, SUPPORT_H, 600, 200))
    text(middle, 500, "From the front, wing block", size=21, weight="bold")
    text(middle, WIRE_Z[1] - 24, "highest wire", colour="#993c1d")
    text(middle, WIRE_Z[0] + 9, "lowest wire", colour="#993c1d")
    text(middle, 50, "two supports", colour="#444")
    left, right = (support(*place)[0] for place in STANDING)
    for x, w, colour in ((left + BOARD_T, BAR_T, "#8a5a24"), (left + BOARD_T + BAR_T, right - left - BOARD_T - BAR_T, "#3b9a6d")):
        rect(1900, x, LEDGE_Z, w, SUPPORT_H - LEDGE_Z, colour)
    text(front(1900, SPACING[1], STANDING, (left, LEDGE_Z, BOARD_T, 300)), 500, "Standing board", size=21, weight="bold")
    (HERE / "cutting_area.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-30 -10 2830 590" width="2830" height="590" font-family="Helvetica,Arial,sans-serif">'
        f'<rect x="-30" y="-10" width="2830" height="590" fill="#fff"/>{"".join(s)}</svg>\n')


if __name__ == "__main__":
    check()
    draw()
