# Hot-wire foam cutter

A 4-axis CNC hot-wire cutter for XPS foam: wing cores with taper and washout, and fuselage slices for RC models.

![Wing block in the cutter](render/wing_block.png)

The machine is **[Michael Rechtin's design](https://github.com/MichaelRechtin/CNC-Hotwire-Foam-Cutter)**. This repository adds what I change: a base plate on which the distance between the towers can be changed, a vise that holds foam boards on edge, and rails long enough for boards 600 mm wide.

| | |
|---|---|
| Cutting area | 680 mm front to back, 300 mm up |
| Foam along the wire | up to 760 mm, or 460 mm in the short position |
| Boards on edge | 18 to 107 mm thick, or up to 403 mm in the long position |
| Largest board | 600 mm wide, as long as your ceiling allows |
| Footprint | 850 x 890 mm, plus motors and electronics |

> **Status:** parts are ordered, nothing is built yet. All dimensions are calculated, not tried. The pictures show a simplified model of my own, not the original CAD.

## What it can do

### Wings

The block lies on both supports, held by double-sided tape. Each end of the wire moves on its own, so the two ends of a panel can differ in chord, airfoil and angle. The picture above shows this setup.

### Fuselage slices

![Foam clamped on edge for slices](render/slices.png)

The foam stands on edge in the vise, held along its whole length at the bottom and the top. The towers move closer together for this: a shorter wire is more accurate.

Thin boards work the same way, here one of 20 mm:

![Board of 20 mm](render/thin_board.png)

### Whole boards

![Whole board being cut into pieces](render/whole_board.png)

A complete XPS board, about 1250 x 600 mm, stands right down on the base plate. The wire cuts it into pieces of 600 x 400 mm, which then fit the vise.

## How it works

![Tower with its drives](render/tower.png)

- **Front to back:** a motor turns the long lead screw beside the rail and pulls the carriage with the tower along.
- **Up and down:** the motor below the tower turns a second lead screw, which moves the small carriage with the wire.
- **Both sides are independent**, which makes four axes.

![Wire guide](render/wire_guide.png)

The wire leaves the carriage through a brass welding tip. Behind it a small pulley turns it upwards to a spring reel on top of the tower. The reels keep the wire tight while the distance between its ends changes.

## The vise

![Vise from behind](render/jaw.png)

- **The left support is fixed** by dowel pins and two star knobs. All cuts refer to it.
- **The right one is a sliding jaw.** Push it against the foam and tighten three star knobs.
- **The upper guides** are the two frames on top. The right one moves with the jaw, so the foam is clamped at the bottom and the top at once.
- **Gussets** keep the boards square.

Everything stands outside the reach of the wire.

**Clamping a piece for slices**

1. Stand it on the ledge, against the fixed support.
2. Push the jaw against it, by hand only: XPS dents easily.
3. Tighten the three knobs.

**Cutting up a whole board**

1. Bolt the left upper guide to the inside of the arms.
2. Stand the board on the base plate, beside the ledge, and close the jaw.
3. Cut at 400 mm.
4. Hold the upper part, open the jaw, take the piece out, lower the rest, and cut again.

## Taking it apart

![The modules side by side](render/taken_apart.png)

Everything comes off the plate without tools: loosen the star knobs and lift off both sides of the machine and both supports. What is left is a flat board that can stand behind a cupboard. Dowel pins bring every part back to the same place.

## Cutting area

![Cutting area](cutting_area/cutting_area.svg)

The wire cannot go lower than about 134 mm above the plate, so the supports lift the foam up to it. In the vise about 2 cm are lost at the bottom and 8 cm at the top.

## Building it

![Base plate](base_plate/base_plate.svg)

1. Get the printed parts, electronics and the rest of the parts list from the [original repository](https://github.com/MichaelRechtin/CNC-Hotwire-Foam-Cutter).
2. Cut the wooden parts from the [DXF files](base_plate/): the base plate from 21 mm plywood, everything else from two sheets of 18 mm, 750 x 900 mm each.
3. Turn the threaded inserts for the star knobs into the plate from below, and glue felt pads under it.
4. Build the machine on the plate and **measure the lowest point of the wire before you cut the supports**.

**All wooden parts**

![Wooden parts with sizes](cutting_plan/parts.svg)

**How they lie on the sheets of 18 mm** (DXF: [sheet 1](cutting_plan/sheet_1_18mm.dxf), [sheet 2](cutting_plan/sheet_2_18mm.dxf))

![Cutting plan](cutting_plan/cutting_plan.svg)

**What differs from the original parts list**

- Rails: 4x V-Slot 20x40, 790 mm. Two side by side replace one 40x40, which is hard to get here.
- Towers: 2x V-Slot 20x40, 400 mm.
- Lead screws T8: three of 800 mm, two in full length, one cut in half for the towers.
- Four 608 bearings for the free ends of the lead screws.

**[CONSTRUCTION.md](CONSTRUCTION.md)** has all the details: every dimension and its reason, the complete list of parts and screws, the order of assembly, what is checked, and what is still open. Read it before changing or building anything.

## Safety

The wire is hot and the fumes of melting XPS are harmful: cut by an open window or with extraction, and stay with the machine. Keep metal out of the path of the wire.

## Credits

This project stands on the work of others. Thank you!

- **[Michael Rechtin](https://www.youtube.com/@MichaelRechtin)** designed the machine: the frame, the motion, the printed parts and the choice of electronics are his. See his [build video](https://www.youtube.com/watch?v=SrRP0vkJ5LM), his [repository with STL and DXF files](https://github.com/MichaelRechtin/CNC-Hotwire-Foam-Cutter), and his [Patreon](https://www.patreon.com/MichaelRechtin), where he offers the full parametric CAD. None of his files are copied here; please get them from him and support his work.
- **[rckeith](https://rckeith.co.uk/)** documents CNC hot-wire cutting in depth and publishes the firmware for it: [build guide](https://rckeith.co.uk/how-to-build-a-usb-cnc-hot-wire-foam-cutter/), [GRBL Hotwire Mega 5X](https://rckeith.co.uk/grbl-hotwire-mega-5x-for-cnc-foam-cutters/), [YouTube channel](https://www.youtube.com/@rckeith).
- **[diyrcwings.com](https://www.diyrcwings.com/app/)** offers the free G-code generator for wings that Michael Rechtin recommends.
- **The [Fouga Magister build thread](https://www.rc-network.de/threads/fouga-magister-2m-schaumwaffel-f%C3%BCr-90er.11828456/) on rc-network.de** (German) shows a whole jet made of hot-wire-cut foam, and gave the push to build a cutter.

The base plate, the vise and their drawings were made with the help of [Claude](https://claude.com/claude-code).

## License

Text, drawings, DXF files, pictures and scripts in this repository are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): use, change and share them for non-commercial purposes, and name the source, "Stefan Schimanski, https://github.com/sttts/hotwire-foam-cutter". Selling them is not allowed.

The license covers only the files in this repository, not Michael Rechtin's design or any other linked work.
