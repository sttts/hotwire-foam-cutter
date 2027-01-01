#!/usr/bin/env python3
"""Cutting plan: lays all parts of 18 mm on one sheet. Writes one DXF for the router, and SVG drawings of the sheet and of the parts.

Millimetres, origin at the front left corner of the sheet. Standard library only."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "base_plate"))

import base_plate as B

# sheet, its free edge for clamping, and the least space between parts: room for a cutter of up to 8 mm
SHEET, MARGIN, GAP = (1250, 1250), 20, 10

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
         "support_board_fixed": (0.5, 0.14), "support_board_jaw": (0.5, 0.11), "upper_guide": (0.5, 0.14),
         "gusset_arm": (0.68, 0.3), "gusset_middle": (0.57, 0.2)}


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


def layout():
    """Boards and guides in pairs, one turned into the other; gussets inside the boards; long strips at the right."""
    x, y = MARGIN, MARGIN
    nest = B.ARM_D + GAP
    parts = [placed("support_board_fixed", x, y), placed("support_board_jaw", x + nest, y + B.SUPPORT_H + GAP, 2)]

    # gussets lying in the space between the two boards
    gx, gy, row = x + 2 * nest, y + B.SUPPORT_H + GAP, B.GUSSET_W + GAP
    for name, count, rows in (("gusset_arm", 2, (0, 1)), ("gusset_middle", 4, (2,))):
        length = max(c[1] for c in B.PARTS[name][0]) + GAP
        parts += [placed(name, gx + i * length, gy + r * row, 1) for r in rows for i in range(count)]

    # guides, battens and ledge behind the boards
    y += B.SUPPORT_H + B.ARM_H + 2 * GAP
    parts += [placed("upper_guide", x, y, 2), placed("upper_guide", x + nest, y + B.GUIDE_RAIL + GAP)]
    y += B.GUIDE_RAIL + B.GUIDE_Z[1] - B.GUIDE_Z[0] + 2 * GAP
    for name in ("batten", "batten", "ledge"):
        parts.append(placed(name, x, y))
        y += B.GUIDE_RAIL + GAP

    # strips and feet side by side
    x += nest + B.SUPPORT_D + GAP
    for name in ("strip_left", "strip_right", "support_foot_fixed", "support_foot_jaw"):
        parts.append(placed(name, x, MARGIN))
        x += B.PARTS[name][0][2][0] + GAP
    return parts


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


def check(parts):
    outlines = [part[0] for _, part in parts]
    least = min(space(a, b) for i, a in enumerate(outlines) for b in outlines[:i])
    xs, ys = zip(*(c for o in outlines for c in o))
    print(f"{len(parts)} parts of 18 mm on {max(xs) + MARGIN:g} x {max(ys) + MARGIN:g} mm, at least {least:.1f} mm apart")
    assert least >= GAP - 1e-6
    assert min(xs + ys) >= MARGIN and max(xs) <= SHEET[0] - MARGIN and max(ys) <= SHEET[1] - MARGIN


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


def draw_sheet(parts):
    d = Drawing(-70, -60, SHEET[0] + 100, SHEET[1] + 130)
    d.polygon(B.rectangle(*SHEET), "#faf5ea")
    for name, part in parts:
        d.part(name, part)

        # name on solid wood, clear of holes
        x0, y0, x1, y1 = box(part[0])
        fx, fy = LABEL.get(name, (0.5, 0.5))
        at = lambda fy: (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))
        turn = -90 if y1 - y0 > x1 - x0 else 0
        d.text(*at(fy if inside(at(fy), part[0]) else 1 - fy), STYLE[name][1], 13 if min(x1 - x0, y1 - y0) < 66 and name != "batten" else 20, turn)
    d.sizes(0, 0, *SHEET)
    d.text(SHEET[0] / 2, SHEET[1] + 40, "All parts of 18 mm on one sheet", 26, weight="bold")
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
    parts = layout()
    check(parts)
    B.write_dxf(HERE / "cutting_plan_18mm.dxf", [e for _, part in parts for e in B.entities(*part)])
    draw_sheet(parts)
    draw_parts(parts)
