#!/usr/bin/env python3
"""Cutting plan: lays all parts of 18 mm on two sheets. Writes a DXF per sheet for the router, and SVG drawings of sheets and parts.

Millimetres, origin at the front left corner of a sheet. Standard library only."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "base_plate"))

import base_plate as B

# sheets, their free edge for clamping, and the least space between parts: room for a cutter of up to 8 mm
SHEET, MARGIN, GAP, CUTTER = (750, 900), 20, 10, 8

# router: travel in x and y, and how much of it to leave unused
TRAVEL, RESERVE = (850, 1020), 100

# colour and name in the drawings
STYLE = {
    "base_plate": ("#f3dfbd", "Base plate, 21 mm"),
    "strip_left": ("#e3b878", "Left strip"),
    "strip_right": ("#e3b878", "Right strip"),
    "support_board_fixed": ("#9fd6c9", "Fixed support"),
    "support_board_jaw": ("#a9c9ea", "Jaw"),
    "support_foot_fixed": ("#9fd6c9", "Foot, fixed"),
    "support_foot_jaw": ("#a9c9ea", "Foot, jaw"),
    "upper_guide": ("#f2c6b4", "Upper guide"),
    "gusset_arm": ("#d5cbee", "Gusset, arm"),
    "gusset_middle": ("#d5cbee", "Gusset, middle"),
    "batten": ("#f2c6b4", "Batten"),
    "ledge": ("#9fd6c9", "Ledge"),
}


# place of the name on the sheet, as a fraction of the part's box
LABEL = {"strip_left": (0.5, 0.35), "strip_right": (0.5, 0.35), "support_foot_fixed": (0.4, 0.615), "support_foot_jaw": (0.5, 0.72),
         "support_board_fixed": (0.86, 0.5), "support_board_jaw": (0.11, 0.5), "upper_guide": (0.86, 0.5),
         "gusset_arm": (0.7, 0.68), "gusset_middle": (0.8, 0.57)}


def placed(name, x, y, turn=0):
    """Part turned by quarter turns to the left, with the lower left corner of its box at x, y."""
    def rotate(px, py):
        for _ in range(turn):
            px, py = -py, px
        return px, py

    corners, holes, slots, groove = (*B.PARTS[name], (), (), ())[:4]
    assert not (slots and turn), "slots are only drawn unturned"
    turned = [rotate(*c) for c in corners]
    dx, dy = x - min(c[0] for c in turned), y - min(c[1] for c in turned)

    def move(point):
        px, py = rotate(*point)
        return px + dx, py + dy

    return name, ([move(c) for c in corners], [(h[0], *move(h[1:])) for h in holes],
                  [(x0 + dx, x1 + dx, sy + dy, r) for x0, x1, sy, r in slots], [move(c) for c in groove])


def upright(parts, width):
    """Turn a group of lying parts (name, x, y, turn) by a quarter to the left, and move it to the sheet's margin."""
    out = []
    for name, x, y, turn in parts:
        x0, y0, x1, y1 = box(placed(name, x, y, turn)[1][0])
        out.append(placed(name, MARGIN + width - y1, MARGIN + x0, turn + 1))
    return out


def side_by_side(names, x):
    """Long parts next to each other, from x to the right."""
    out = []
    for name in names:
        x0, y0, x1, y1 = box(B.PARTS[name][0])
        out.append(placed(name, x, MARGIN, int(x1 - x0 > y1 - y0)))
        x += min(x1 - x0, y1 - y0) + GAP
    return out


def layout():
    """Two sheets. Boards and guides lie in pairs, one turned into the other, and the gussets inside the boards."""
    nest = B.ARM_D + GAP
    inner = B.SUPPORT_H + GAP
    boards = [("support_board_fixed", 0, 0, 0), ("support_board_jaw", nest, inner, 2)]

    # gussets lying in the space between the two boards
    for name, count, rows in (("gusset_arm", 2, (0, 1)), ("gusset_middle", 4, (2,))):
        length = max(c[1] for c in B.PARTS[name][0]) + GAP
        boards += [(name, 2 * nest + i * length, inner + row * (B.GUSSET_W + GAP), 1) for row in rows for i in range(count)]

    guides = [("upper_guide", 0, 0, 2), ("upper_guide", nest, B.GUIDE_RAIL + GAP, 0)]
    boards_w, guides_w = inner + B.ARM_H, B.GUIDE_RAIL + GAP + B.GUIDE_Z[1] - B.GUIDE_Z[0]
    return [upright(boards, boards_w) + side_by_side(("support_foot_fixed", "support_foot_jaw"), MARGIN + boards_w + GAP),
            upright(guides, guides_w) + side_by_side(("strip_left", "strip_right", "batten", "batten", "ledge"), MARGIN + guides_w + GAP)]


def edges(polygon):
    return list(zip(polygon, polygon[1:] + polygon[:1]))


def distance(point, edge):
    (px, py), ((ax, ay), (bx, by)) = point, edge
    t = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / math.dist(*edge) ** 2
    t = max(0, min(1, t))
    return math.dist(point, (ax + t * (bx - ax), ay + t * (by - ay)))


def inside(point, polygon):
    px, py = point
    return sum((a[1] > py) != (b[1] > py) and px < a[0] + (py - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in edges(polygon)) % 2 == 1


def crossing(e, f):
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return side(*e, f[0]) * side(*e, f[1]) < 0 and side(*f, e[0]) * side(*f, e[1]) < 0


def space(a, b):
    """Least distance of two outlines, 0 if they overlap."""
    if inside(a[0], b) or inside(b[0], a) or any(crossing(e, f) for e in edges(a) for f in edges(b)):
        return 0
    return min(distance(p, e) for p, q in ((a, b), (b, a)) for p in p for e in edges(q))


def check(number, parts):
    outlines = [part[0] for _, part in parts]
    least = min(space(a, b) for i, a in enumerate(outlines) for b in outlines[:i])
    x0, y0, x1, y1 = box([c for o in outlines for c in o])
    travel = (x1 - x0 + CUTTER, y1 - y0 + CUTTER)
    print(f"sheet {number}: {len(parts)} parts, at least {least:.1f} mm apart, the cutter travels {travel[0]:g} x {travel[1]:g} mm")
    assert least >= GAP - 1e-6
    assert min(x0, y0) >= MARGIN and x1 <= SHEET[0] - MARGIN and y1 <= SHEET[1] - MARGIN
    assert all(t <= limit - RESERVE for t, limit in zip(travel, TRAVEL))


def box(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


class Drawing:
    """SVG with y to the top."""

    def __init__(self, x0, y0, w, h):
        self.top = y0 + h
        self.out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} 0 {w} {h}" width="{w}" height="{h}" '
                    f'font-family="Helvetica,Arial,sans-serif"><rect x="{x0}" y="0" width="{w}" height="{h}" fill="#fff"/>']

    def polygon(self, points, fill, dash=""):
        path = " ".join(f"{x:g},{self.top - y:g}" for x, y in points)
        self.out.append(f'<polygon points="{path}" fill="{fill}" stroke="#333" stroke-width="1.5" stroke-dasharray="{dash}"/>')

    def text(self, x, y, t, size=17, turn=0, anchor="middle", weight="normal"):
        y = self.top - y
        self.out.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="#222" '
                        f'dominant-baseline="central" transform="rotate({turn} {x:g} {y:g})">{t}</text>')

    def part(self, name, part):
        corners, holes, slots, groove = part
        self.polygon(corners, STYLE[name][0])
        if groove:
            self.polygon(groove, "#7fa9d4", "5 4")
        for hole in holes:
            self.out.append(f'<circle cx="{hole[1]:g}" cy="{self.top - hole[2]:g}" r="{B.radius(hole):g}" fill="#fff" stroke="#333"/>')
        for x0, x1, y, r in slots:
            self.out.append(f'<path d="M{x0} {self.top - y}H{x1}" stroke="#333" stroke-width="{2 * r + 2}" stroke-linecap="round"/>'
                            f'<path d="M{x0} {self.top - y}H{x1}" stroke="#fff" stroke-width="{2 * r}" stroke-linecap="round"/>')

    def sizes(self, x0, y0, x1, y1):
        """Width below and height at the left of a box."""
        y, x = self.top - y0 + 14, x0 - 14
        self.out.append(f'<path d="M{x0} {y}H{x1}M{x0} {y - 6}v12M{x1} {y - 6}v12M{x} {self.top - y0}V{self.top - y1}'
                        f'M{x - 6} {self.top - y0}h12M{x - 6} {self.top - y1}h12" stroke="#222" stroke-width="1.5"/>')
        self.text((x0 + x1) / 2, y0 - 28, f"{x1 - x0:g}")
        self.text(x0 - 28, (y0 + y1) / 2, f"{y1 - y0:g}", turn=-90)

    def save(self, name):
        (HERE / name).write_text("".join(self.out) + "</svg>\n")


def draw_sheets(sheets):
    step = SHEET[0] + 110
    d = Drawing(-70, -60, step * len(sheets), SHEET[1] + 130)
    for i, parts in enumerate(sheets):
        ox = i * step
        d.polygon([(ox + x, y) for x, y in B.rectangle(*SHEET)], "#faf5ea")
        d.out.append(f'<g transform="translate({ox})">')
        for name, part in parts:
            d.part(name, part)

            # name on solid wood, clear of holes
            x0, y0, x1, y1 = box(part[0])
            fx, fy = LABEL.get(name, (0.5, 0.5))
            at = lambda fx: (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))
            size = 13 if min(x1 - x0, y1 - y0) < 66 and name != "batten" else 20
            d.text(*at(fx if inside(at(fx), part[0]) else 1 - fx), STYLE[name][1], size, -90)
        d.out.append("</g>")
        d.sizes(ox, 0, ox + SHEET[0], SHEET[1])
        d.text(ox + SHEET[0] / 2, SHEET[1] + 40, f"Sheet {i + 1}, 18 mm", 26, weight="bold")
    d.save("cutting_plan.svg")


def draw_parts(parts):
    """Every kind of part once, with its size and number."""
    count = {"base_plate": 1}
    for name, _ in parts:
        count[name] = count.get(name, 0) + 1

    # lower left corner of each part, and turns
    places = {"base_plate": (60, 720, 0), "strip_left": (1010, 770, 0), "strip_right": (1210, 770, 0),
              "support_foot_fixed": (1410, 835, 0), "support_foot_jaw": (1590, 835, 0),
              "support_board_fixed": (60, 190, 0), "support_board_jaw": (935, 190, 0),
              "upper_guide": (1810, 1395, 0), "batten": (1810, 1210, 0), "ledge": (1810, 1070, 0),
              "gusset_arm": (1830, 660, 0), "gusset_middle": (2020, 660, 0)}
    d = Drawing(0, 100, 2640, 1610)
    for name, place in places.items():
        _, part = placed(name, *place)
        d.part(name, part)
        x0, y0, x1, y1 = box(part[0])
        d.sizes(x0, y0, x1, y1)
        d.text((x0 + x1) / 2, y1 + 40, STYLE[name][1], 20, weight="bold")
        d.text((x0 + x1) / 2, y1 + 17, f"{count[name]} x", 18)
    d.save("parts.svg")


if __name__ == "__main__":
    sheets = layout()
    for number, parts in enumerate(sheets, 1):
        check(number, parts)
        B.write_dxf(HERE / f"sheet_{number}_18mm.dxf", [e for _, part in parts for e in B.entities(*part)])
    draw_sheets(sheets)
    draw_parts([part for parts in sheets for part in parts])
