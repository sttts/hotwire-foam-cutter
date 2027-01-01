# Construction notes

Handoff for whoever continues this design, human or coding agent. It holds the dimensions, the reasons behind them, what is verified and what is not. For an overview with pictures read [README.md](README.md) first.

**State:** design only. Parts are ordered, nothing is cut, printed or assembled. Every clearance is calculated, none is measured.

- [1. Goal and requirements](#1-goal-and-requirements)
- [2. Rules for working on this repository](#2-rules-for-working-on-this-repository)
- [3. Files and how they depend on each other](#3-files-and-how-they-depend-on-each-other)
- [4. Coordinate system](#4-coordinate-system)
- [5. Machine](#5-machine)
- [6. Reach of the wire](#6-reach-of-the-wire)
- [7. Base plate and rail strips](#7-base-plate-and-rail-strips)
- [8. Supports, jaw, gussets, upper guides](#8-supports-jaw-gussets-upper-guides)
- [9. Setups](#9-setups)
- [10. Parts](#10-parts)
- [11. Order of assembly](#11-order-of-assembly)
- [12. What is checked, what is assumed](#12-what-is-checked-what-is-assumed)
- [13. Decisions and rejected ideas](#13-decisions-and-rejected-ideas)
- [14. Open points](#14-open-points)
- [15. Recipes for common changes](#15-recipes-for-common-changes)

## 1. Goal and requirements

A 4-axis hot-wire cutter for XPS, after [Michael Rechtin's machine](https://github.com/MichaelRechtin/CNC-Hotwire-Foam-Cutter). It cuts wing cores (taper, washout) and fuselage slices for RC models.

Requirements, in the builder's order of insistence:

1. Cut right through a board **600 mm wide**. A strip left standing is not acceptable.
2. As much cutting area as possible relative to the mechanics, and little waste at the bottom. Clamping 10 cm of foam below the cut was rejected.
3. Hold boards **on edge**, from 20 mm thickness up. Boards are not exact, so the jaw has to grip down to **18 mm**.
4. Take a **whole board** (about 1250 x 600 mm) on edge, standing right down on the base plate, to cut it into pieces of about 600 x 400 mm.
5. One support fixed by dowels, the other one adjustable without steps.
6. Light supports instead of solid boxes, but stiff: the boards need gussets.
7. The distance between the towers can be changed: short for slices, long for wings.
8. It comes apart without tools, to be stored: bare plate, both sides of the machine, wooden parts, each on its own.
9. Materials: plywood cut on a CNC router, 3D-printed parts, V-Slot that is available in Germany.

Wing panels to be cut have straight pieces up to about 440 mm between changes of the airfoil, so 750 mm between the rails is enough. There is no need for a wider position.

## 2. Rules for working on this repository

- **Never copy Michael Rechtin's files** (STL, DXF, pictures) into it. His repository has no license. Link to it. The 3D model here is drawn from scratch.
- Keep the credits in the README. License of this repository: CC BY-NC 4.0.
- Everything in the repository is in English.
- Do not edit `*.dxf`, `*.svg` or `render/*.png` by hand. They are generated.
- One source for each dimension. A number that two scripts need is imported, not repeated.
- When a dimension changes, update the numbers in this file and in the README too: they are written by hand.

## 3. Files and how they depend on each other

```
base_plate/base_plate.py      all dimensions of wooden parts   -> base_plate/*.dxf, base_plate.svg
        |                                                         |
        |                                                         +-> cutting_plan/cutting_plan.py -> sheet_*.dxf, two .svg
        v
cutting_area/cutting_area.py  heights of the machine, travels,  -> cutting_area.svg
        |                     checks between machine and wood
        v
render/render.py              3D model, imports both            -> render/*.png
```

```bash
python3 base_plate/base_plate.py
python3 cutting_area/cutting_area.py
python3 cutting_plan/cutting_plan.py
blender --background --factory-startup --python-exit-code 1 --python render/render.py                 # all pictures
blender --background --factory-startup --python-exit-code 1 --python render/render.py -- jaw slices   # some of them
```

- The first three need only Python's standard library. They fail with an assertion if a check is broken (section 12).
- On macOS, Blender is at `/Applications/Blender.app/Contents/MacOS/Blender`.
- A picture takes 5 to 15 s. Several Blender processes can run side by side, one per group of pictures.
- Rendering again gives files that differ in their bytes even if the picture is the same. Do not commit those.
- Pictures are defined in `SCENES` in `render.py`: a function that builds the scene, camera target, camera position. `assembled()` takes the rail distance, the position of the two towers, the height of the two wire ends, `(gap, upper guides on, left guide inside)`, and the foam.
- DXF: millimetres, one layer per kind of hole, outline included. Slots are lines and arcs on the layer `SLOT`.

## 4. Coordinate system

Millimetres. Origin at the front left corner of the base plate, on its **top** face.

- **x** across, along the wire, to the right
- **y** from front (motor end of the rails) to back
- **z** up. The plate is z = -21 to 0, the felt pads below it -26 to -21

Strips and feet have their own origin at their front left corner in the DXF files. Support board and upper guide are drawn with y to the right and z up, the gussets with the distance from the board to the right and up from the foot.

## 5. Machine

Each side has two axes, all four motors are NEMA 17 with T8x8 lead screws.

| Item | Value | Source |
|---|---|---|
| Rail | 2x V-Slot 20x40, **790 mm**, side by side, 40 x 40 in total | own choice, original about 700 |
| Rail position | y 50 to 840, centre of the left one at x = 50 | own |
| Strip under the rail | 18 mm | own |
| Top of the rail | z 58 | strip + 40 |
| Plate of the horizontal carriage | z 60.5 to 66.8 | original STL |
| Carriage along y, relative to the tower's centre | -53 to +43 | original STL |
| Tower | **single** V-Slot 20x40, 400 mm, z 66.8 to 466.8, long side along y | holes in the original motor mount; length from pictures, about 10 mm uncertain |
| Top mount | up to z 479.8 | original STL |
| Tower across, outwards from the rail's centre | 16 to 36 | original STL |
| Lead screw and motor of the tower | 59 outwards from the rail's centre | original STL |
| Motor of the tower | hangs beside the rail, z 20.5 to 60.5 | NEMA 17, 40 mm long |
| Tower foot | up to z 101.8 | original STL |
| Wire | 26 in front of the tower's centre | original STL |

Lead screws: the two for the rails are used at their full **800 mm**. They run from the coupler at the front end of the rail to the 608 bearing 10 mm behind its back end, which is why the rail is 790 and not 800. A third one of 800 mm is cut in half for the towers.

V-Slot matters: the wheels need V-shaped slots 20 mm apart. Ordinary 40x40 profiles with slot 8 or 10 do not work.

Wire path: NiCr 0.4 mm, through a MIG tip (M6, for 0.6 mm wire), round a V-groove bearing V624ZZ (4 x 13 x 6), up to a spring reel (key reel with steel cable) on the top mount. A plain tension spring does not do: the distance between the wire ends changes by up to 30 cm.

Planned electronics, not designed or tested here: Arduino Mega with RAMPS 1.4 and four TMC2209 at 24 V, firmware [GRBL Hotwire Mega 5X](https://rckeith.co.uk/grbl-hotwire-mega-5x-for-cnc-foam-cutters/), the wire on its own adjustable regulator, a 24 V 5 A power supply. With 24 V on a RAMPS, check its diode D1 first: it feeds the input voltage to the Mega, which has to be powered over USB instead.

## 6. Reach of the wire

| | Calculation | Result |
|---|---|---|
| Front | rail start 50 + 58 (carriage, coupler) - 26 (wire in front of the tower) | y 82 |
| Back | rail end 840 - 53 - 26 | y 761 |
| Travel front to back | | **679 mm** |
| Lowest | tower foot 101.8 + 32 (wire to edge of the lower wheels) | z 134 |
| Highest | end of the tower 466.8 - 32 | z 435 |
| Travel up | | **301 mm** |
| Foam along the wire | rail distance + 10 | 760 / 460 mm |

Trust these to about 5 mm. Rail length minus travel is always 111 mm.

## 7. Base plate and rail strips

Plywood 21 mm, 850 x 890. Rail centres are 750 (long) or 450 mm (short) apart. Only the right strip moves.

| Holes in the plate | x | y | Diameter |
|---|---|---|---|
| M8 inserts for the strips | 110, 440, 740 | 80, 800 | 10.5 |
| Dowels for the strips | 110, 440, 740 | 150, 730 | 6.1 |
| Inserts for the jaw | 300 to 650 in steps of 50 | 130, 440, 750 | 10.5 |
| Inserts for the fixed support | 150 | 275, 625 | 10.5 |
| Dowel grid | 170 to 670 in steps of 100 | 100 to 800 in steps of 50 | 6.1 |

The knobs go into threaded inserts for wood, M8x20 with hexagon socket and a flange of 14 mm. They are turned in **from below**, so that the knob pulls the flange against the plate; countersink the hole until the flange is flush. The hole of 10.5 mm is **provisional**: it comes from one sample with 9.9 mm between the threads. Measure the inserts you get and try the hole in a scrap of the same plywood before routing the plate. Too small, and the plywood bulges. Similar inserts of other makes need other holes: change `INSERT` in `base_plate.py`.

Each strip is located by two dowels and held by two star knobs M8x40. Dowels alone do not do: wire and upper guides pull sideways high above the plate, by a rough estimate with 2 to 4 Nm, about as much as the own weight of a module holds against it.

Dowels are steel pins 6 x 30 mm, glued into strips and foot with epoxy (hole 6 mm, layer `DOWEL_GLUED`). Flush on top they stick out 12 mm below and slide into the plate (6.1 mm, layer `DOWEL`). The bare plate is flat on top. Pins 6 x 45 mm fit the grid as stops for blocks of foam and stand 24 mm high.

In the short position the strip covers the jaw's columns x 450 and 500.

Strips: plywood 18 mm, 100 x 840, from y 25. Left strip x 30 to 130, its rail x 30 to 70. The rail is flush with the outer edge, so that the tower's motor can hang beside the strip. Each rail is held from below by six M4x20 with washers into T-nuts, three per profile, in counterbores 10 x 4 on the **underside**. The two profiles of a rail have no other joint to each other than strip and end plates.

Why strips: the tower's motor leaves only 2 to 3 mm above a plate if the rail lies on it directly; the strip makes that about 20 mm. And the rail stays straight on its strip when the distance is changed.

The plate lies on a table, on nine felt pads, 30 mm wide and 5 thick: x 40, 425, 810 and y 40, 500, 850. They are glued on. They protect the table; nothing sticks out below. Any thickness will do. The knobs, 40 mm long, end inside the plate: strip or foot, washer and plate are 41 mm thick. There are no stiffening profiles: the table carries the plate. If the plate rocks or is warped, put shims under single pads until both rails are level and parallel.

## 8. Supports, jaw, gussets, upper guides

All of plywood 18 mm.

**Support board** (two, alike but for a groove in the jaw): 775 long, y 35 to 810, 130 high. At both ends an arm 40 wide goes up to z 400. The arms are y 35 to 75 and 770 to 810, so 7 mm in front of and 9 mm behind the reach of the wire. Two holes of 9 mm per arm at z 310 and 345 take the upper guides.

The height of 130 is the lowest wire minus 4 mm.

**Fixed support**, left: board x 200 to 218, foot x 133 to 200. Its inner face, **x = 218, is the reference for the foam.** Dowels at x 170, y 150, 400, 750. Star knobs at x 150, y 275, 625: dowels alone would let it tip. Ledge 18 x 18 x 695 inside, between the arms, top at z 115.

**Jaw**, right: inner face at x = 218 + gap. Its foot is 77 wide with three slots 9 mm wide, slot centres from 11 to 66 mm from the board, at y 130, 440, 750. Each slot covers 55 mm, the inserts are 50 mm apart, so every gap up to 403 mm can be set (107 in the short position, where the strip is in the way). To find the column: x of the insert minus (236 + gap) must lie between 11 and 66. There is no ledge on the jaw.

The jaw closes to **14 mm**, where the bolt heads of the arms meet, so boards from 18 mm are gripped with 4 mm to spare. For that its inner face has a groove, 6 mm deep, z 95 to 117, into which the ledge of the fixed support dips. Without it the jaw would stop at the 18 mm of the ledge. The groove is on the layer `GROOVE_6MM_DEEP`; the board is symmetrical, so it can be milled from either side, but it has to face the foam.

The jaw has no guide that keeps it parallel. Set it against the foam, or measure at both ends.

**Gussets**, four per support, outside, standing on the foot, 65 wide at the bottom and 18 at the top:

| Middle at y | Top at z | |
|---|---|---|
| 48, 797 | 280 | in line with the arms, outside the reach of the wire, end 10 mm below the legs of the upper guides |
| 330, 560 | 125 | below the lowest wire |

They keep at least 15 mm from dowels and from the edge of the star knobs (38 mm).

**Upper guides** (two alike): a rail of 60 mm, z 445 to 505, over the whole length, on two legs down to z 290. Each leg has two M8 bolts through the arm. The rail starts 10 mm above the highest wire. A batten 60 x 18 x 775 on the rail fills the space above the arms.

- Guide **outside** the arms: the batten is flush with the board of the support. This is the normal position, always used on the jaw.
- Guide **inside** the arms (fixed support only, for whole boards): the guide itself sticks out 18 mm and is flush with the ledge.

Put the heads of the bolts inside and the wing nuts outside. Two heads of about 7 mm face each other when the jaw is closed, which is fine down to a board of 18 mm. Countersunk heads would allow 12 mm.

## 9. Setups

| Setup | Rails | Gap of the jaw | Upper guides | Foam |
|---|---|---|---|---|
| Wing block | long | 320 in the pictures, any | off | lies on both supports, z 130 up, at most 695 front to back; double-sided tape |
| Slices | short | thickness of the board, 18 to 107 | outside | piece 600 x 400 on the ledge, z 115 to 515 |
| Whole board | short | 18 + thickness, so boards of 18 to 89 | left inside, right outside | stands on the plate beside the ledge, x 236 on |

Waste in the slices setup: 19 mm at the bottom (ledge to lowest wire), 80 mm at the top (highest wire to 515).

In the slices setup the foam touches the supports only from z 115 to 130, and the upper guides from 445 to 505. In between it is free. A piece lower than about 360 mm does not reach the guides properly.

In the whole board setup the upper part is held only by the guides once the cut is through. Hold it by hand before opening the jaw. The pieces can be 430 mm high at most.

## 10. Parts

Wood, all measures in mm:

| Part | File | Size | Quantity |
|---|---|---|---|
| Base plate | `base_plate.dxf` | 850 x 890 x 21 | 1 |
| Rail strips | `strip_left.dxf`, `strip_right.dxf` | 100 x 840 x 18 | 1 each |
| Support boards | `support_board_fixed.dxf`, `support_board_jaw.dxf` | 775 x 400 x 18 | 1 each |
| Foot of the fixed support | `support_foot_fixed.dxf` | 67 x 775 x 18 | 1 |
| Foot of the jaw | `support_foot_jaw.dxf` | 77 x 775 x 18 | 1 |
| Gusset at the arms | `gusset_arm.dxf` | 65 x 262 x 18 | 4 |
| Gusset in the middle | `gusset_middle.dxf` | 65 x 107 x 18 | 4 |
| Upper guide | `upper_guide.dxf` | 775 x 215 x 18 | 2 |
| Ledge | `ledge.dxf` | 695 x 18 x 18 | 1 |
| Batten of the upper guide | `batten.dxf` | 775 x 60 x 18 | 2 |

All parts of 18 mm fit on **two sheets of 750 x 900**: see [cutting_plan.svg](cutting_plan/cutting_plan.svg), and `sheet_1_18mm.dxf` and `sheet_2_18mm.dxf` with everything in place. The plan is made for a router with a travel of 850 x 1020 mm and workpieces up to 880 x 1000 x 70, and leaves at least 100 mm of the travel unused. 20 mm of edge stay free for clamping, and the parts are at least 10 mm apart, so a cutter of up to 8 mm fits. The script checks all of this. Leave tabs at the long strips and the small gussets.

The **base plate** is to be bought cut to 850 x 890. Routing its outline would take more than the 850 mm of travel. Only its holes are routed, which lie within 630 x 720 mm. Put the 890 along the y axis of the router, and do all holes in one clamping: their positions to each other matter, the edge does not.

The strips are drawn from above. Their counterbores are on the underside: mill the strips with the underside up and take each drawing for the other strip, since they are mirror images. The groove of the jaw is on the upper side as it lies.

Profiles, screws and the like:

| Part | Quantity | For |
|---|---|---|
| V-Slot 20x40, 790 mm | 4 | rails |
| V-Slot 20x40, 400 mm | 2 | towers |
| Felt pad, 30 wide, 5 thick | 9 | base plate |
| Lead screw T8x8, 800 mm | 3 | two in full length, one halved |
| Nut T8x8 | 4 | |
| Bearing 608 | 4 | free ends of the lead screws |
| Bearing V624ZZ | 2 | wire |
| MIG tip M6, 0.6 mm | 2 | wire |
| Spring reel with steel cable | 2 | wire |
| Threaded insert M8x20, hexagon socket, flange 14 | 32 | 6 strips, 24 jaw, 2 fixed support |
| Star knob M8x40 with washer, 38 mm wide at most | 9 | 4 strips, 2 fixed support, 3 jaw |
| Bolt M8x50, two washers, wing nut | 8 | upper guides |
| Dowel pin, steel, 6 x 30 mm | 7 | 4 strips, 3 fixed support |
| Dowel pin, steel, 6 x 45 mm | 4 | stops in the grid, as needed |
| Cap screw M4x20, washer, T-nut for slot 6 | 12 | rails |
| Countersunk wood screw 4x50 | about 45 | feet, gussets |

For printed parts, wheels, couplers and motors see the original repository. Inserts of the jaw are only needed in the columns that are used: 3 per column.

## 11. Order of assembly

1. Drill test holes for inserts and dowels in a scrap. Measure the real thickness of the plywood (section 14).
2. Cut plate and strips. Counterbore the strips on the underside.
3. Turn the inserts into the plate from below, and glue on the felt pads.
4. Screw each rail to its strip, the two profiles pressed together and flush at both ends. Mount the strips.
5. Build carriages and towers after Michael Rechtin's video.
6. **Measure the reach of the wire:** lowest and highest point, front and back end. Put the numbers into `cutting_area.py`, run both scripts.
7. Only then cut supports, gussets and guides.
8. Glue and screw foot and board of each support, then the gussets, with the board square to the foot. Screws from the inside of the board and from below the foot, in pilot holes, countersunk. Keep them away from slots and dowel holes.
9. Screw the ledge to the fixed support and the battens to the guides.
10. Mount the fixed support and check that its inner face is parallel to the rails. Everything else refers to it.

### Taking it apart

1. Switch off, unplug the cables, unhook the wire and let the reels wind up slowly.
2. Loosen the knobs of the jaw and lift it off, then the fixed support.
3. Loosen two knobs per strip and lift each side off with rail and tower. Hold it at the rail, not at the tower.
4. The upper guides come off with four wing nuts each, if the supports are to be stored flatter.

What is left is the plate, 26 mm thick with its pads. The dowels set everything back to the same place.

## 12. What is checked, what is assumed

Checked by assertions, on every run:

- at least 8 mm of wood between holes, and 5 mm between holes and edges
- travel at least 20 mm longer than a piece of 600 mm
- supports below the lowest wire, upper guides above the highest, arms outside its reach
- feet clear of the strips in both positions of the rails
- parts on the cutting plan at least 10 mm apart, and the router with travel to spare
- an insert within reach of the slots for every gap of the jaw, in steps of 1 mm
- the jaw closes far enough for a board of 18 mm
- felt pads clear of inserts and dowels
- knobs of the strips clear of the wheels of the carriage
- gussets clear of wire, guides, knobs and dowels

Assumed, from pictures or usual sizes:

- length of the towers, 400 mm to about 10 mm
- sizes of couplers and wheels, which set the ends of the travel
- position of spring reels, limit switches, electronics and cables in the 3D model

Not checked at all: stiffness, clamping force, the DXF files in CAM software, the fit of the printed end plates on two separate 20x40, anything on a real machine.

## 13. Decisions and rejected ideas

| Decision | Instead of | Why |
|---|---|---|
| Rails 790 mm | 700 as in the original | 589 mm of travel left 14 mm of a 600 mm board uncut |
| Felt pads on a table | two 40x40 profiles below the plate | simpler, the table is stiff enough |
| Two 20x40 per rail | one V-Slot 40x40 | hard to get in Germany |
| Tower a single 20x40 | two of them | the original motor mount has holes for one |
| Base plate with two rail positions | fixed distance | a short wire is more accurate for slices |
| No third position at 900 mm | | no straight wing piece is longer than about 440 mm |
| Jaw with slots and knobs | wedges, packing and screw clamps | fewer loose parts, no steps |
| Jaw and guide in one piece | separate clamps at the top | closing the jaw clamps bottom and top together |
| Narrow supports | solid boxes | weight, and any width can be set |
| Arms at both ends | one at the back | both guides need two legs |
| Threaded inserts | tee nuts | nothing sticks out below |
| Dowels and star knobs | dowels alone, or screws | dowels alone would tip, screws need a tool |
| Gussets of plywood | steel angles | cut with the rest; nothing of metal near the wire |
| Gussets outside | inside | the inside is the face that holds the foam |

## 14. Open points

- **Real thickness of the plywood.** 18 mm is often 17.5 or less. It shifts the reference face, the flush faces of ledge and guide, and the gusset height. Change `SUPPORT_T` if it is off by more than about 0.3 mm. `STRIP` in `cutting_area.py` and the 18 mm of ledge and guide are to be looked at then, too.
- **End plates of the rail.** Check the printed ones against two 20x40 side by side before drilling.
- **Cables.** With the control case at the left, those of the right side run round the back of the plate. 1.5 m is probably too short.
- **Thin boards** are free between z 130 and 445. Whether 18 to 20 mm stay still while they are cut has to be tried. Cutting slowly, or several boards taped together, would help.
- **Jaw parallel to the support:** a printed gauge or a scale on the plate would be an easy addition.
- **Plugs for the cables.** To take the sides off, motors, limit switches and wire need plugs at the control case, for instance four-pole ones per motor. The wire needs a loop at each end to hook into the reels. Never pull a motor plug while the drivers are powered.
- **Firmware, limit switches and heating** are not covered here yet.

## 15. Recipes for common changes

- **Longer or shorter travel:** `RAIL_LENGTH`, then `D`, `SD`, the rows `M8_Y`, `PIN_Y`, `M4_Y`, `GRID_Y`, `JAW_Y`, `FOOT_Y`, `SUPPORT_D` and `GUSSETS`. The lead screw has to be 10 mm longer than the rail.
- **Measured reach of the wire:** replace `WIRE_Y` and `WIRE_Z` in `cutting_area.py` with the numbers. If the lowest wire moves, set `SUPPORT_H` 4 mm below it, and `LEDGE_Z` 15 mm below that.
- **Another rail distance:** add it to `SPACING`. The drawings expect the first to be the longest and the second the shortest.
- **Taller pieces in the slices setup:** nothing to change, the guides are open at the top.
- **New picture:** an entry in `SCENES`, and a link in the README.

After each change: run both scripts, render, look at every picture, update the numbers in the two Markdown files.
