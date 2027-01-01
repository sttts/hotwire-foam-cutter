# Hot-wire foam cutter

A 4-axis CNC hot-wire cutter for XPS foam: wing cores with taper and washout, and fuselage slices for RC models.

The machine is **[Michael Rechtin's design](https://github.com/MichaelRechtin/CNC-Hotwire-Foam-Cutter)**. This repository only holds what I change or add: a router-drilled base plate on which the distance between the two towers can be changed, supports that hold the foam, and a parts list that works where V-Slot 40x40 is hard to get.

> **Status:** parts are ordered, nothing is built yet. The drawings are a draft. Hole distances are checked by the script, not on a real machine.

![Wing block in the long position](render/wing_block.png)

The pictures show a model of my own, not the original CAD. Shapes of the printed parts are simplified. Where the spring reels, limit switches, electronics and cables sit is my assumption.

## How it works

![Tower with its drives](render/tower.png)

Each side has two axes, so both ends of the wire move independently. That is what makes tapered and twisted parts possible.

- **Front to back:** a stepper motor turns the long lead screw beside the rail. Its nut pulls the carriage, which runs on four V wheels in the slots of the rail and carries the tower. Two of the wheels sit on eccentric nuts, to take out the play.
- **Up and down:** the motor below the tower turns the second lead screw through a coupler. It moves the small carriage, again on four V wheels.
- **Wire:** it leaves the carriage through a welding tip, which wears well and guides it closely. Behind the tip a grooved pulley turns it upwards, to a spring reel on top of the tower. The reels keep the wire tight while the distance between its ends changes.
- **Free ends of the lead screws** run in 608 bearings.

![Wire guide on the vertical carriage](render/wire_guide.png)

## Cutting area

![Cutting area](cutting_area/cutting_area.svg)

The wire reaches about **590 mm front to back and 300 mm up**. It cannot go lower than about 134 mm above the plate, because the towers stand on rail, strip and carriage. So the foam has to stand high. The supports end just below the lowest wire, so that hardly any foam is lost.

Along the wire, foam may be up to about 760 mm wide in the long position and 460 mm in the short one.

These numbers are worked out from the original STL files and usual sizes of couplers and wheels. Trust them to about 5 mm, and measure the lowest wire on the finished machine **before** cutting the supports to height. [cutting_area.py](cutting_area/cutting_area.py) holds the numbers.

## Holding the foam

Two narrow plywood supports carry the foam. Each has a foot that dowel pins hold in the grid of the base plate, so they can be set to any width and work in both positions of the rails.

**Blocks for wings** lie across both supports, between the arms. Double-sided tape keeps them in place.

**Standing boards** for fuselage slices go between the supports:

![Clamping a standing board](render/clamping.png)

1. Set the supports to a gap a little wider than the board. With the feet two grid holes (200 mm) apart, the two rows of holes give gaps of 54, 79 and 104 mm.
2. Stand the board on the ledges, against one support.
3. At the bottom, three pairs of wedges press a wooden bar against the board over its whole length. All of it ends at 130 mm, below the lowest wire.
4. At the back, put a piece of packing beside the board and a screw clamp over both arms. That keeps the board upright. The arms stand just outside the reach of the wire (7 mm in front, 9 mm behind), so the metal clamp is out of its way.

About 2 cm are lost at the bottom and 4 cm at the back. Cut the front slice first, so that the rest stays clamped.

![Standing board in the short position](render/standing_board.png)

**Thin boards, down to 20 mm,** would flutter with one free end. They are cut 685 mm long and clamped at the front arms too:

![Thin board clamped at both ends](render/thin_board.png)

The wire then comes in from above, over the top edge, because the front edge is closed. Several thin boards can also be taped together and cut as one stack.

| Board | Gap (rows of holes used) | Bar |
|---|---|---|
| 20 mm | 54 mm (outer, outer) | 18 mm |
| 30 mm | 54 mm (outer, outer) | 8 mm |
| 50 mm | 79 mm (one of each) | 12 mm |
| 60 mm | 79 mm (one of each) | none |
| 80 mm | 104 mm (inner, inner) | 8 mm |

The pairs of wedges fill the last 16 to 19 mm. "Inner" is the row next to the board of the support.

### Cutting a whole board into pieces

XPS boards come about 1250 x 600 mm. They fit in standing up, right down to the base plate, and the wire cuts off pieces of 600 x 400 mm:

![Whole board being cut into pieces](render/whole_board.png)

1. Set both supports to the inner row of holes, 200 mm apart (gap 104 mm). Boards up to 50 mm then pass between the ledges and stand on the plate itself.
2. Bolt an upper guide to the inside of the arms of each support, with two M8 bolts per arm. Its rail runs above the highest wire, so the upper part of the board stays held while the wire passes below it.
3. Put the front edge at 85 mm, just behind the front end of the wire's travel. Fill the play at the ledges with packing, and drive wedges in from above between guide and board.
4. Cut at the height of the piece, 430 mm at most. Lower the rest of the board and cut again.

The wire travels 589 mm, so about 14 mm of a 600 mm wide board stay uncut at the back. Cut them with a knife. Until then they keep the two parts together.

For thicker boards set the supports 300 mm apart, with the rails in the long position.

The pieces then fit the same setup for cutting slices: stood on the ledges, a piece 400 mm high reaches up to 515 mm and into the upper guides. Held at the bottom and the top it needs no screw clamps, even if it is thin, and the wire can come in from the front. Use the 79 mm gap for this, which leaves 43 mm between the guides, and fill the rest with packing and wedges. Boards of 50 mm need the 104 mm gap.

## Base plate

![Base plate](base_plate/base_plate.svg)

The short position keeps the wire short, and so more accurate, for fuselage slices. The long one is for wing panels up to about 60 cm, the usual width of an XPS board.

- **Rails on strips.** Each rail is screwed from below to its own 18 mm plywood strip. The strip is clamped to the plate from above with four M8 screws and located by two dowel pins. To change the distance, move the right strip; its rail stays straight.
- **Room for the tower motor.** The motor of the vertical axis hangs beside the rail. In the original CAD parts that leaves only 2 to 3 mm above a flat plate; the strip makes it about 20 mm.
- **Stops for the foam.** A grid of 8 mm holes takes dowel pins. They also hold the foam supports.
- **Stiffening.** Two 40x40 profiles (slot 10) run across below the plate.

| File | Content |
|---|---|
| [base_plate.dxf](base_plate/base_plate.dxf) | plate, 850 x 800 mm, 21 mm plywood |
| [strip_left.dxf](base_plate/strip_left.dxf), [strip_right.dxf](base_plate/strip_right.dxf) | rail strips, 100 x 750 mm, 18 mm plywood |
| [support_board.dxf](base_plate/support_board.dxf), [support_foot.dxf](base_plate/support_foot.dxf) | foam support, 18 mm plywood, two of each |
| [upper_guide.dxf](base_plate/upper_guide.dxf) | upper guide for whole boards, 18 mm plywood, two |
| [base_plate.py](base_plate/base_plate.py) | all dimensions; writes the DXF files and the drawing |

The DXF files are in millimetres, seen from above, with one layer per kind of hole. The counterbores of the M4 holes (10 mm wide, 4 mm deep) are on the **underside** of the strips. Drill a test hole for your tee nuts and dowels first.

After changing a dimension, run:

```bash
python3 base_plate/base_plate.py
python3 cutting_area/cutting_area.py
blender --background --factory-startup --python render/render.py
```

The first two need only Python's standard library. They stop if two holes come too close to each other or to an edge, or if a support gets in the way of the wire.

Each support also needs a ledge, a batten 25 x 18 x 605 mm (between the arms), screwed to the inside of the board with its top at 115 mm. The foot is screwed to the outside. Keep screws below the lowest wire.

### Hardware for the plate

| Part | Quantity |
|---|---|
| Tee nuts M8 | 12 |
| Screws M8x40 with washers | 8 |
| Bolts M8x50 with washers and wing nuts, for the upper guides | 8 |
| Dowel pins 8 mm | 4 for the strips, 6 for the supports, plus some as stops |
| Screw clamp, opening 150 mm or more | 2 |
| Cap screws M4x20 with washers, T-nuts M4 for slot 6 | 12 each |
| Countersunk screws M8 with T-nuts for slot 10 | 6 |
| Profile 40x40, slot 10, 850 mm | 2 |

## Changes to the original parts list

- **V-Slot 20x40 only.** Each rail is two of them side by side instead of one 40x40 (4x 700 mm). Each tower is a single one (2x 400 mm). An ordinary 40x40 profile does not work, because the wheels need V-shaped slots 20 mm apart. The lengths are derived from the original STL files and pictures: 700 mm from the position of the end plates, 400 mm to about 1 cm.
- **Lead screws T8:** three of 800 mm. Two are shortened for the rails, one is cut in half for the towers, which takes one extra nut.
- **Four 608 bearings** (8x22x7 mm) for the free ends of the lead screws. The printed parts have seats for them, the original list does not mention them.
- **Wire guide:** V-groove bearings V624ZZ (4x13x6 mm) and MIG tips M6 for 0.6 mm wire.
- **Wire:** NiCr, 0.4 mm.

For printed parts, STL files and the rest of the parts list, see the original repository.

## Safety

The wire is hot and the fumes of melting XPS are harmful: cut by an open window or with extraction, and stay with the machine. Keep metal out of the path of the wire.

## Credits

This project stands on the work of others. Thank you!

- **[Michael Rechtin](https://www.youtube.com/@MichaelRechtin)** designed the machine: the frame, the motion, the printed parts and the choice of electronics are his. See his [build video](https://www.youtube.com/watch?v=SrRP0vkJ5LM), his [repository with STL and DXF files](https://github.com/MichaelRechtin/CNC-Hotwire-Foam-Cutter), and his [Patreon](https://www.patreon.com/MichaelRechtin), where he offers the full parametric CAD. None of his files are copied here; please get them from him and support his work.
- **[rckeith](https://rckeith.co.uk/)** documents CNC hot-wire cutting in depth and publishes the firmware for it: [build guide](https://rckeith.co.uk/how-to-build-a-usb-cnc-hot-wire-foam-cutter/), [GRBL Hotwire Mega 5X](https://rckeith.co.uk/grbl-hotwire-mega-5x-for-cnc-foam-cutters/), [YouTube channel](https://www.youtube.com/@rckeith).
- **[diyrcwings.com](https://www.diyrcwings.com/app/)** offers the free G-code generator for wings that Michael Rechtin recommends.
- **The [Fouga Magister build thread](https://www.rc-network.de/threads/fouga-magister-2m-schaumwaffel-f%C3%BCr-90er.11828456/) on rc-network.de** (German) shows a whole jet made of hot-wire-cut foam, and gave the push to build a cutter.

The movable base plate and its drawings were made with the help of [Claude](https://claude.com/claude-code).

## License

Text, drawings, DXF files and the script in this repository are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): use, change and share them for non-commercial purposes, and name the source, "Stefan Schimanski, https://github.com/sttts/hotwire-foam-cutter". Selling them is not allowed.

The license covers only the files in this repository, not Michael Rechtin's design or any other linked work.
