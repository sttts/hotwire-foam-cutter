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
    "ground": (0.9, 0.9, 0.9),
}
MM = 0.001


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*COLOURS[name], 1)
    shader.inputs["Roughness"].default_value = 0.55
    shader.inputs["Metallic"].default_value = 0.6 if name in ("aluminium", "steel") else 0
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

    # strip with its clamping screws, rail of two profiles, end plates, screw and motor
    part(B.RAIL / 2, B.RAIL / 2 - B.SW, B.SY, B.SY + B.SD, 0, C.STRIP, "strip")
    for y in B.M8_Y:
        rod((X(-B.TO_ROW), y, C.STRIP), (X(-B.TO_ROW), y, C.STRIP + 2), 20, "steel")
        rod((X(-B.TO_ROW), y, C.STRIP + 2), (X(-B.TO_ROW), y, C.STRIP + 8), 13, "black")
    y0, y1, mid = B.RAIL_Y, B.RAIL_Y + B.RAIL_LENGTH, C.STRIP + 20
    for a in (-10, 10):
        prism(v_slot(20), y0, y1, lambda u, v, w: (rail_x + a + u, w, mid + v), "aluminium")
    part(-25, 20, y0 - 6, y0, C.STRIP, 101, "print")
    part(-20, 20, y1, y1 + 18, C.STRIP, 96, "print")
    part(-25, 17, y0 - 46, y0 - 6, 59, 101, "black")
    rod((X(-4), y0, 80), (X(-4), y1 + 10, 80), 8, "steel")
    rod((X(-4), y0, 80), (X(-4), y0 + 25, 80), 19, "aluminium")

    # horizontal carriage: plate, wheels, nut block, foot of the tower, motor below it
    part(34, -34, tower_y - 53, tower_y + 43, *C.CARRIAGE, "print")
    for a in (-26, 26):
        for y in (tower_y - 45, tower_y + 35):
            rod((X(a), y, 42), (X(a), y, 53), 24, "black")
            rod((X(a), y, 53), (X(a), y, C.CARRIAGE[0]), 10, "steel")
    part(9, -29, tower_y - 29, tower_y + 29, C.CARRIAGE[1], C.NUT_TOP, "nut")
    for side in (-1, 1):
        prism([(X(16), C.CARRIAGE[1]), (X(16), C.FOOT_TOP), (X(45), C.FOOT_TOP), (X(78), C.CARRIAGE[1])], tower_y + side * 20, tower_y + side * 26, lambda u, v, w: (u, w, v), "print")
    part(C.SCREW_X + 21, 34, tower_y - 26, tower_y + 26, *C.CARRIAGE, "print")
    part(C.SCREW_X + 21, C.SCREW_X - 21, tower_y - 21, tower_y + 21, C.CARRIAGE[0] - 40, C.CARRIAGE[0], "black")

    # tower, its screw and top mount
    prism(v_slot(20), *C.TOWER, lambda u, v, w: (X(26) + u, tower_y + v, w), "aluminium")
    rod((X(C.SCREW_X), tower_y, C.CARRIAGE[1]), (X(C.SCREW_X), tower_y, C.TOP_MOUNT + 8), 8, "steel")
    rod((X(C.SCREW_X), tower_y, C.CARRIAGE[1]), (X(C.SCREW_X), tower_y, C.CARRIAGE[1] + 28), 19, "aluminium")
    part(C.TOWER_X[0], C.SCREW_X + 14, tower_y - 20, tower_y + 20, C.TOWER[1], C.TOP_MOUNT, "print")

    # vertical carriage: plate, wheels at the narrow sides of the tower, nut, and the tip that guides the wire
    part(C.CARRIAGE_X - 3, C.CARRIAGE_X + 3, tower_y - 34, tower_y + 34, wire_z - 46, wire_z + 28, "print")
    for y in (-26, 26):
        for z in (-20, 20):
            rod((X(20.5), tower_y + y, wire_z + z), (X(31.5), tower_y + y, wire_z + z), 24, "black")
            rod((X(31.5), tower_y + y, wire_z + z), (X(43), tower_y + y, wire_z + z), 10, "steel")
    part(C.CARRIAGE_X + 3, C.SCREW_X + 14, tower_y - 18, tower_y + 18, wire_z - 30, wire_z - 6, "nut")
    tip = (X(C.CARRIAGE_X), tower_y - C.WIRE_OFFSET, wire_z)
    rod(tip, (X(C.CARRIAGE_X - 24), *tip[1:]), 6, "nut")
    rod((X(C.CARRIAGE_X + 8), *tip[1:]), (X(C.CARRIAGE_X + 8), tip[1], C.TOWER[1]), 1.6, "wire")
    return tip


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


def foam_support(hole, row, out):
    """Board with its arm, foot outside, ledge inside, dowels."""
    inner, outer, end = C.support(hole, row, out)
    y0, y1 = B.SUPPORT_Y, B.SUPPORT_Y + B.SUPPORT_D
    back = y1 - B.ARM_D
    prism([(y0, 0), (y1, 0), (y1, B.ARM_H), (back, B.ARM_H), (back, B.SUPPORT_H), (y0, B.SUPPORT_H)], inner, outer, lambda u, v, w: (w, u, v), "plywood")
    box(*sorted((outer, end)), y0, y1, 0, 18, "strip")
    box(*sorted((inner, inner - out * B.LEDGE_W)), y0, back, B.LEDGE_Z - 18, B.LEDGE_Z, "strip")
    for _, x, y in B.foot:
        rod((outer + out * x, y0 + y, 18), (outer + out * x, y0 + y, 25 if x == B.FOOT_ROWS[row] else 18.4), 8, "steel" if x == B.FOOT_ROWS[row] else "black")


def scene(name, spacing, towers, wire_z, supports, foam, target, eye):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    box(0, B.W, 0, B.D, -21, 0, "plywood")
    for kind, x, y in B.plate:
        if kind == "STOP_GRID":
            rod((x, y, 0), (x, y, 0.4), 8, "black")
    for y in B.BEAM_Y:
        box(0, B.W, y - 20, y + 20, -61, -21, "aluminium")
    for place in supports:
        foam_support(*place)
    foam()
    if towers:
        rod(machine(B.LEFT, -1, towers[0], wire_z[0]), machine(B.LEFT + spacing, 1, towers[1], wire_z[1]), 1.8, "wire")

    # light, camera, white ground
    s = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.061))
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
    """Block lying on both supports against their arms; a tapered wing panel is marked on its ends."""
    top = B.SUPPORT_H
    box(125, 725, 270, 680, top, top + 100, "foam")
    outline(airfoil(), 124.5, 725.5, lambda u, v, end: (310 + 60 * end + u * (330 - 90 * end), top + 45 + v * (330 - 90 * end)))


def standing_board():
    """Board between the supports: wedges press a bar against its foot, a clamp over the arms holds its top."""
    left, right = (C.support(*place)[0] for place in C.STANDING)
    x1, bar = left + C.BOARD_T, left + C.BOARD_T + C.BAR_T
    y0, arm = B.SUPPORT_Y, B.SUPPORT_Y + B.SUPPORT_D - B.ARM_D
    box(left, x1, y0, arm + B.ARM_D, B.LEDGE_Z, B.LEDGE_Z + 300, "foam")
    box(x1, bar, y0, arm, B.LEDGE_Z, B.SUPPORT_H, "strip")

    # pairs of wedges between bar and support: one stays, the other is driven in along it
    for y in (130, 340, 550):
        for colour, shape in (("nut", [(bar, y), (bar + 5, y), (right - 5, y + 80), (bar, y + 80)]), ("print", [(right, y - 15), (right, y + 65), (right - 5, y + 65), (bar + 5, y - 15)])):
            prism(shape, B.LEDGE_Z, B.SUPPORT_H, lambda u, v, w: (u, v, w), colour)

    # packing and screw clamp at the arms
    box(x1, right, arm, arm + B.ARM_D, B.ARM_H - 60, B.ARM_H, "strip")
    y, z, outer = arm + B.ARM_D / 2, B.ARM_H - 30, (left - B.SUPPORT_T, right + B.SUPPORT_T)
    box(outer[0] - 30, outer[1] + 45, y - 5, y + 5, z + 65, z + 85, "steel")
    box(outer[0] - 30, outer[0] - 8, y - 6, y + 6, z - 10, z + 65, "black")
    box(outer[1] + 20, outer[1] + 36, y - 6, y + 6, z - 12, z + 90, "black")
    rod((outer[0] - 8, y, z), (outer[0], y, z), 20, "black")
    rod((outer[1], y, z), (outer[1] + 6, y, z), 20, "black")
    rod((outer[1] + 6, y, z), (outer[1] + 70, y, z), 9, "steel")
    rod((outer[1] + 70, y, z), (outer[1] + 150, y, z), 26, "nut")

    for centre in (220, 500):
        shape = [(math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), math.copysign(abs(math.sin(t)) ** 0.8, math.sin(t))) for t in (i * math.pi / 40 for i in range(80))]
        outline(shape, left - 0.5, x1 + 0.5, lambda u, v, end: (centre + u * (125 - 8 * end), 275 + v * (120 - 8 * end)))


SCENES = {
    "wing_block": (B.SPACING[0], (470, 485), (205, 190), C.LYING, wing_block, (425, 400, 150), (1330, -1380, 1060)),
    "standing_board": (B.SPACING[1], (190, 190), (300, 300), C.STANDING, standing_board, (330, 390, 190), (1330, -1130, 950)),
    "clamping": (None, None, None, C.STANDING, standing_board, (345, 420, 235), (1220, -400, 980)),
}

# all pictures, or those named after "--"
for name in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else SCENES:
    scene(name, *SCENES[name])
