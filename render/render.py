"""Pictures of the machine for the README: a simplified model built from the dimensions in the other scripts.

Run with: blender --background --factory-startup --python render/render.py"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "base_plate"), str(HERE.parent / "cutting_area")]
import base_plate as B
import cutting_area as C

COLOURS = {
    "plywood": (0.72, 0.50, 0.27), "strip": (0.55, 0.33, 0.14), "aluminium": (0.62, 0.66, 0.68), "print": (0.10, 0.30, 0.52), "nut": (0.80, 0.52, 0.10),
    "black": (0.03, 0.03, 0.03), "steel": (0.45, 0.46, 0.48), "foam": (0.30, 0.58, 0.80), "wire": (1.0, 0.12, 0.02),
    "brass": (0.75, 0.55, 0.20), "ground": (0.9, 0.9, 0.9),
}
MM = 0.001

# top of the table
FLOOR = -21 - B.FOOT_H


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*COLOURS[name], 1)
    shader.inputs["Roughness"].default_value = 0.55
    shader.inputs["Metallic"].default_value = 0.6 if name in ("aluminium", "steel", "brass") else 0
    if name == "wire":
        shader.inputs["Emission Color"].default_value = (*COLOURS[name], 1)
        shader.inputs["Emission Strength"].default_value = 0.6
    return m


def solid(verts, faces, colour):
    mesh = bpy.data.meshes.new(colour)
    mesh.from_pydata([[c * MM for c in v] for v in verts], [], faces)
    mesh.materials.append(material(colour))
    bpy.context.collection.objects.link(bpy.data.objects.new(colour, mesh))


def prism(points, a, b, place, colour):
    """Outline (u, v) extruded from a to b; place(u, v, w) gives x, y, z."""
    n = len(points)
    solid([place(u, v, w) for w in (a, b) for u, v in points],
          [tuple(range(n)), tuple(range(n, 2 * n)), *((i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n))], colour)


def box(x0, x1, y0, y1, z0, z1, colour):
    prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, lambda u, v, w: (u, v, w), colour)


def rod(p, q, d, colour):
    p, q = Vector(p), Vector(q)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=d / 2 * MM, depth=(q - p).length * MM, location=(p + q) / 2 * MM)
    o = bpy.context.object
    o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(material(colour))


def cable(points, d=5, colour="black"):
    """Smooth cable or wire through the points."""
    curve = bpy.data.curves.new("cable", "CURVE")
    curve.dimensions, curve.bevel_depth = "3D", d / 2 * MM
    line = curve.splines.new("NURBS")
    line.points.add(len(points) - 1)
    for p, q in zip(line.points, points):
        p.co = (*(c * MM for c in q), 1)
    line.use_endpoint_u, line.order_u = True, 3
    curve.materials.append(material(colour))
    bpy.context.collection.objects.link(bpy.data.objects.new("cable", curve))


def motor(x0, x1, y0, y1, z0, z1, axis):
    """NEMA 17: dark stack between two aluminium caps along axis 1 (y) or 2 (z)."""
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    for a, b, colour in ((0, 9, "aluminium"), (9, 31, "black"), (31, 40, "aluminium")):
        p, q = list(lo), list(hi)
        p[axis], q[axis] = lo[axis] + a, lo[axis] + b
        box(p[0], q[0], p[1], q[1], p[2], q[2], colour)


def v_slot(half_long):
    """Half outline of a V-Slot 20 mm wide, slots every 20 mm along its long side; u across, v along."""
    notch = lambda c: [(10, c - 4.6), (8.2, c - 2.9), (4, c - 2.9), (4, c + 2.9), (8.2, c + 2.9), (10, c + 4.6)]
    side = [(10, -half_long)] + [p for c in range(-half_long + 10, half_long, 20) for p in notch(c)] + [(10, half_long)]
    end = [(-v, half_long - 10 + u) for u, v in reversed(notch(0))]
    return side + [(-u, v) for u, v in reversed(end)] + [(-u, -v) for u, v in side] + [(u, -v) for u, v in reversed(end)]


def machine(rail_x, out, tower_y, wire_z):
    """One side: out is the direction away from the foam. Returns where the wire leaves it."""
    X = lambda a: rail_x + out * a
    def part(a, b, *rest):
        box(*sorted((X(a), X(b))), *rest)

    # strip with its knobs, rail of two profiles, end plates, screw and motor
    part(B.RAIL / 2, B.RAIL / 2 - B.SW, B.SY, B.SY + B.SD, 0, C.STRIP, "strip")
    for y in B.M8_Y:
        knob(X(-B.TO_ROW), y, C.STRIP)
    y0, y1, mid = B.RAIL_Y, B.RAIL_Y + B.RAIL_LENGTH, C.STRIP + 20
    for a in (-10, 10):
        prism(v_slot(20), y0, y1, lambda u, v, w: (rail_x + a + u, w, mid + v), "aluminium")
    part(-25, 20, y0 - 6, y0, C.STRIP, 101, "print")
    part(-20, 20, y1, y1 + 18, C.STRIP, 96, "print")
    motor(*sorted((X(-25), X(17))), y0 - 46, y0 - 6, 59, 101, 1)
    for a in (-10, 10):
        for z in (28, 48):
            rod((X(a), y0 - 10, z), (X(a), y0 - 6, z), 9, "steel")
            rod((X(a), y1 + 18, z), (X(a), y1 + 22, z), 9, "steel")
    rod((X(-4), y1 + 10, 80), (X(-4), y1 + 18.5, 80), 22, "steel")
    part(-8, 12, y0 + 2, y0 + 8, C.RAIL_TOP, C.RAIL_TOP + 10, "black")
    rod((X(-4), y0, 80), (X(-4), y1 + 10, 80), 8, "steel")
    rod((X(-4), y0, 80), (X(-4), y0 + 25, 80), 19, "aluminium")

    # horizontal carriage: plate, wheels, nut block, foot of the tower, motor below it
    part(34, -34, tower_y - 53, tower_y + 43, *C.CARRIAGE, "print")
    for a in (-26, 26):
        for y in (tower_y - 45, tower_y + 35):
            rod((X(a), y, 42), (X(a), y, 53), 24, "black")
            rod((X(a), y, 53), (X(a), y, C.CARRIAGE[0]), 10, "steel")
    part(9, -29, tower_y - 29, tower_y + 29, C.CARRIAGE[1], C.NUT_TOP, "nut")
    rod((X(-4), tower_y - 33, 80), (X(-4), tower_y - 29, 80), 22, "brass")
    for a in (-1, -19):
        for y in (-20, 20):
            rod((X(a), tower_y + y, C.NUT_TOP), (X(a), tower_y + y, C.NUT_TOP + 3), 8, "steel")
    for side in (-1, 1):
        for z in (C.CARRIAGE[1] + 8, C.CARRIAGE[1] + 27):
            rod((X(26), tower_y + side * 26, z), (X(26), tower_y + side * 29, z), 9, "steel")
        prism([(X(16), C.CARRIAGE[1]), (X(16), C.FOOT_TOP), (X(45), C.FOOT_TOP), (X(78), C.CARRIAGE[1])], tower_y + side * 20, tower_y + side * 26, lambda u, v, w: (u, w, v), "print")
    part(C.SCREW_X + 21, 34, tower_y - 26, tower_y + 26, *C.CARRIAGE, "print")
    motor(*sorted((X(C.SCREW_X + 21), X(C.SCREW_X - 21))), tower_y - 21, tower_y + 21, C.CARRIAGE[0] - 40, C.CARRIAGE[0], 2)
    part(40, 46, tower_y + 8, tower_y + 20, C.CARRIAGE[1], C.CARRIAGE[1] + 20, "black")

    # tower, its screw and top mount
    prism(v_slot(20), *C.TOWER, lambda u, v, w: (X(26) + u, tower_y + v, w), "aluminium")
    rod((X(C.SCREW_X), tower_y, C.CARRIAGE[1]), (X(C.SCREW_X), tower_y, C.TOP_MOUNT + 8), 8, "steel")
    rod((X(C.SCREW_X), tower_y, C.CARRIAGE[1]), (X(C.SCREW_X), tower_y, C.CARRIAGE[1] + 28), 19, "aluminium")
    part(C.TOWER_X[0], C.SCREW_X + 14, tower_y - 20, tower_y + 20, C.TOWER[1], C.TOP_MOUNT, "print")
    rod((X(C.SCREW_X), tower_y, C.TOP_MOUNT - 7), (X(C.SCREW_X), tower_y, C.TOP_MOUNT + 0.5), 22, "steel")
    for y in (-10, 10):
        rod((X(26), tower_y + y, C.TOP_MOUNT), (X(26), tower_y + y, C.TOP_MOUNT + 4), 9, "steel")

    # vertical carriage: plate, wheels at the narrow sides of the tower, nut, and the tip that guides the wire
    part(C.CARRIAGE_X - 3, C.CARRIAGE_X + 3, tower_y - 34, tower_y + 34, wire_z - 46, wire_z + 28, "print")
    for y in (-26, 26):
        for z in (-20, 20):
            rod((X(20.5), tower_y + y, wire_z + z), (X(31.5), tower_y + y, wire_z + z), 24, "black")
            rod((X(31.5), tower_y + y, wire_z + z), (X(43), tower_y + y, wire_z + z), 10, "steel")
    part(C.CARRIAGE_X + 3, C.SCREW_X + 14, tower_y - 18, tower_y + 18, wire_z - 30, wire_z - 6, "nut")
    rod((X(C.SCREW_X), tower_y, wire_z - 6), (X(C.SCREW_X), tower_y, wire_z - 2), 22, "brass")
    for y in (-26, 26):
        for z in (-20, 20):
            rod((X(C.CARRIAGE_X + 3), tower_y + y, wire_z + z), (X(C.CARRIAGE_X + 7), tower_y + y, wire_z + z), 9, "steel")

    # wire: through the tip, round the grooved pulley in its bracket, up to the spring reel on the top mount
    tip = (X(C.CARRIAGE_X), tower_y - C.WIRE_OFFSET, wire_z)
    pulley, y = C.CARRIAGE_X + 15, tip[1]
    rod((X(C.CARRIAGE_X + 5), y, wire_z), (X(C.CARRIAGE_X - 20), y, wire_z), 6, "brass")
    part(C.CARRIAGE_X + 3, pulley + 5, y - 9, y - 5, wire_z - 6, wire_z + 14, "print")
    for a, b, d in ((-3, -0.8, 13), (-0.8, 0.8, 10), (0.8, 3, 13)):
        rod((X(pulley), y + a, wire_z + 5), (X(pulley), y + b, wire_z + 5), d, "aluminium")
    rod((X(pulley), y - 12, wire_z + 5), (X(pulley), y + 6, wire_z + 5), 4, "steel")
    up, hook = pulley + 5, C.TOWER[1] - 10
    cable([(X(C.CARRIAGE_X), y, wire_z), (X(pulley), y, wire_z), (X(up), y, wire_z), (X(up), y, wire_z + 5), (X(up), y, wire_z + 12)], 1.8, "wire")
    rod((X(up), y, wire_z + 12), (X(up), y, hook), 1.8, "wire")
    rod((X(up), y, hook), (X(up), y, C.TOP_MOUNT + 18), 2, "steel")
    part(pulley - 8, pulley + 8, y - 8, tower_y - 20, C.TOWER[1], C.TOP_MOUNT, "print")
    rod((X(up - 15), y - 8, C.TOP_MOUNT + 18), (X(up - 15), y + 8, C.TOP_MOUNT + 18), 36, "black")
    rod((X(up - 15), y - 9, C.TOP_MOUNT + 18), (X(up - 15), y + 9, C.TOP_MOUNT + 18), 14, "steel")
    return tip, (X(-4), y0 - 40, 70), (X(C.SCREW_X + 21), tower_y, 30)


def control(ends):
    """Case with the electronics and the power supply beside the plate, cables to the four motors and to the wire."""
    floor, x1, y0 = FLOOR, -110, 250
    box(x1 - 130, x1, y0, y0 + 210, floor, floor + 75, "print")
    rod((x1 - 65, y0 + 60, floor + 75), (x1 - 65, y0 + 60, floor + 76), 50, "black")
    rod((x1 - 65, y0 + 60, floor + 76), (x1 - 65, y0 + 60, floor + 77), 18, "steel")
    box(x1 - 105, x1 - 25, y0 + 110, y0 + 190, floor + 75, floor + 77, "black")
    box(x1 - 130, x1 - 60, y0 + 300, y0 + 465, floor, floor + 36, "black")
    cable([(x1 - 95, y0 + 300, floor + 15), (x1 - 95, y0 + 250, floor + 4), (x1 - 65, y0 + 210, floor + 20)], 6)
    for i, (x, y, z) in enumerate(ends):
        # cables of the right side run behind the plate
        start = (x1, y0 + 30 + 35 * i, floor + 30)
        near = (x1 + 40, start[1], floor + 4)
        if x < B.LEFT + 100:
            cable([start, near, (x - 50, y - 20, floor + 10), (x - 30, y, z - 20), (x, y, z)])
        else:
            back = B.D + 40 + 12 * i
            cable([start, near, (-50 - 10 * i, back - 60, floor + 4), (0, back, floor + 4), (B.W - 60, back, floor + 4), (B.W + 90, back, floor + 4),
                   (B.W + 90, y + 120, floor + 4), (B.W + 50, y + 60, 15), (B.W, y + 50, 4), (max(x + 45, B.W - 100), y + 30, 4), (x + 45, y, 5), (x, y, z)])


def outline(points, a, b, at):
    """Coloured outline of a cut on both faces of the foam, x = a and x = b; at(u, v, end) gives y, z."""
    for end, x in enumerate((a, b)):
        curve = bpy.data.curves.new("cut", "CURVE")
        curve.dimensions, curve.bevel_depth = "3D", 1.6 * MM
        line = curve.splines.new("POLY")
        line.points.add(len(points) - 1)
        for p, (u, v) in zip(line.points, points):
            p.co = (x * MM, *(c * MM for c in at(u, v, end)), 1)
        line.use_cyclic_u = True
        curve.materials.append(material("wire"))
        bpy.context.collection.objects.link(bpy.data.objects.new("cut", curve))


def airfoil():
    half = lambda x: 0.6 * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    camber = lambda x: 0.03 * (1 - ((x - 0.4) / (0.4 if x < 0.4 else 0.6)) ** 2)
    xs = [(i / 30) ** 2 for i in range(31)]
    return [(x, camber(x) + half(x)) for x in reversed(xs)] + [(x, camber(x) - half(x)) for x in xs[1:]]


def knob(x, y, z):
    """Star knob with its washer."""
    rod((x, y, z), (x, y, z + 2), 20, "steel")
    rod((x, y, z + 2), (x, y, z + 14), 16, "black")
    rod((x, y, z + 14), (x, y, z + 26), B.KNOB_D, "black")


def plate_with_slots(x0, x1, y0, y1, slots, y_half):
    """Foot of the jaw: strips between and beside slots along x."""
    edges = [y0, *(y + s * y_half for y in slots for s in (-1, 1)), y1]
    for a, b in zip(edges[::2], edges[1::2]):
        box(x0, x1, a, b, 0, 18, "strip")
    for y in slots:
        box(x0, x0 + B.SLOT[0], y - y_half, y + y_half, 0, 18, "strip")
        box(x0 + B.SLOT[1], x1, y - y_half, y + y_half, 0, 18, "strip")


def supports(gap, guides, deep):
    """Fixed support on the left and sliding jaw on the right; guides: with the upper guides on; deep: the fixed one inside."""
    y0, y1, t, jaw = B.SUPPORT_Y, B.SUPPORT_Y + B.SUPPORT_D, B.SUPPORT_T, C.FIXED + gap
    for x in (C.FIXED - t, jaw):
        prism(B.support_outline(), x, x + t, lambda u, v, w: (w, y0 + u, v), "plywood")

    # gussets outside on both feet
    for x, out in ((C.FIXED - t, -1), (jaw + t, 1)):
        for y, top in B.GUSSETS:
            prism(B.gusset_outline(top), y - t / 2, y + t / 2, lambda u, v, w: (x + out * u, w, t + v), "plywood")

    # fixed: foot with dowels and knobs, ledge
    outer = C.FIXED - t
    box(outer - B.FOOT_W, outer, y0, y1, 0, 18, "strip")
    box(C.FIXED, C.FIXED + B.LEDGE_W, y0 + B.ARM_D, y1 - B.ARM_D, B.LEDGE_Z - 18, B.LEDGE_Z, "strip")
    for y in B.FOOT_Y:
        rod((outer - B.FOOT_ROW, y, 18), (outer - B.FOOT_ROW, y, 25), 8, "steel")
    for y in B.FIXED_SCREW_Y:
        knob(outer - B.FIXED_SCREW, y, 18)

    # jaw: slotted foot held by knobs
    plate_with_slots(jaw + t, jaw + t + B.JAW_W, y0, y1, B.JAW_Y, 4.5)
    for y in B.JAW_Y:
        knob(C.jaw_hole(gap), y, 18)
    if not guides:
        return

    # upper guides with their battens, bolted through the arms
    for arm, x, batten in ((C.FIXED - t, C.FIXED if deep else C.FIXED - 2 * t, C.FIXED - t), (jaw, jaw + t, jaw)):
        prism(B.guide_outline(), x, x + t, lambda u, v, w: (w, y0 + u, v), "strip")
        box(batten, batten + t, y0, y1, B.GUIDE_Z[1] - B.GUIDE_RAIL, B.GUIDE_Z[1], "plywood")
        for y in (y0 + B.ARM_D / 2, y1 - B.ARM_D / 2):
            for z in B.GUIDE_BOLTS:
                rod((min(arm, x) - 7, y, z), (max(arm, x) + t + 7, y, z), 13, "steel")


def base():
    """Base plate with its holes, on rubber feet."""
    box(0, B.W, 0, B.D, -21, 0, "plywood")
    for kind, x, y in B.plate:
        rod((x, y, 0), (x, y, 0.4), 2 * B.radius((kind, x, y)), "black")
    for x, y in B.FEET:
        rod((x, y, FLOOR), (x, y, -21), B.FOOT_D, "black")


def assembled(spacing, towers, wire_z, clamping, foam):
    base()
    supports(*clamping)
    foam()
    left, right = machine(B.LEFT, -1, towers[0], wire_z[0]), machine(B.LEFT + spacing, 1, towers[1], wire_z[1])
    rod(left[0], right[0], 1.8, "wire")
    control([*left[1:], *right[1:]])


def moved(build, dx, dy, dz):
    """Build something and shift all its objects."""
    before = set(bpy.data.objects)
    build()
    for o in set(bpy.data.objects) - before:
        o.location += Vector((dx, dy, dz)) * MM


def taken_apart():
    """The modules side by side: both sides of the machine, both supports with their guides, and the plate."""
    base()
    moved(lambda: machine(B.LEFT, -1, 430, 300), -330, 0, FLOOR)
    moved(lambda: machine(B.LEFT + B.SPACING[0], 1, 430, 300), 330, 0, FLOOR)
    moved(lambda: supports(340, True, False), 20, -1000, FLOOR)


def scene(name, build, target, eye):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()

    # light, camera, white ground
    s = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, FLOOR * MM))
    bpy.context.object.data.materials.append(material("ground"))
    s.world = bpy.data.worlds.new("world")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 1.6, 0.15, (0.7, 0.25, 0.5)
    s.collection.objects.link(sun)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.lens = 50
    camera.location = Vector(eye) * MM
    camera.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(camera)
    s.camera = camera
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 32
    s.render.resolution_x, s.render.resolution_y = 1500, 1000
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = str(HERE / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def wing_block():
    """Block lying on both supports; a tapered wing panel is marked on its ends."""
    top = B.SUPPORT_H
    box(125, 725, 270, 680, top, top + 100, "foam")
    outline(airfoil(), 124.5, 725.5, lambda u, v, end: (310 + 60 * end + u * (330 - 90 * end), top + 45 + v * (330 - 90 * end)))


def piece(thick):
    """Piece of a board on the ledge, clamped between support and jaw; two fuselage slices are marked."""
    x0, x1, y0 = C.FIXED, C.FIXED + thick, C.WIRE_Y[0] + 30
    box(x0, x1, y0, y0 + C.PIECE[0], B.LEDGE_Z, B.LEDGE_Z + C.PIECE[1], "foam")
    for centre in (y0 + 155, y0 + 445):
        shape = [(math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), math.copysign(abs(math.sin(t)) ** 0.8, math.sin(t))) for t in (i * math.pi / 40 for i in range(80))]
        outline(shape, x0 - 0.5, x1 + 0.5, lambda u, v, end: (centre + u * (125 - 8 * end), 285 + v * (120 - 8 * end)))


def whole_board():
    """Full XPS board standing on the plate beside the ledge; a piece is being cut off across its whole width."""
    x0, y0 = C.FIXED + B.LEDGE_W, C.WIRE_Y[0] + 30
    box(x0, x0 + C.BOARD_T, y0, y0 + C.PIECE[0], 0, 1250, "foam")
    outline([(y0, C.PIECE[1]), (y0 + C.PIECE[0], C.PIECE[1])], x0 - 0.5, x0 + C.BOARD_T + 0.5, lambda u, v, end: (u, v))


def long():
    assembled(B.SPACING[0], (470, 485), (205, 190), (C.LYING, False, False), wing_block)


def short(thick=C.BOARD_T):
    assembled(B.SPACING[1], (237, 237), (300, 300), (thick, True, False), lambda: piece(thick))


def deep():
    assembled(B.SPACING[1], (430, 430), (400, 400), (C.DEEP, True, True), whole_board)


# picture: what to build, target and position of the camera
SCENES = {
    "wing_block": (long, (370, 430, 150), (1300, -1640, 1240)),
    "slices": (short, (290, 430, 210), (1330, -1500, 1180)),
    "jaw": (short, (330, 420, 245), (1480, 1670, 1110)),
    "thin_board": (lambda: short(20), (330, 420, 245), (1480, 1670, 1110)),
    "whole_board": (deep, (330, 430, 560), (2250, -2350, 1750)),
    "tower": (short, (500, 300, 270), (1420, -690, 830)),
    "wire_guide": (short, (548, 212, 303), (745, -38, 405)),
    "taken_apart": (taken_apart, (425, -80, 120), (1700, -2650, 2150)),
}

# all pictures, or those named after "--"
for name in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else SCENES:
    scene(name, *SCENES[name])
