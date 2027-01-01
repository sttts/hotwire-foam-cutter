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

The wire reaches about **680 mm front to back and 300 mm up**. It cannot go lower than about 134 mm above the plate, because the towers stand on rail, strip and carriage. So the foam has to stand high. The supports end just below the lowest wire, so that hardly any foam is lost.

Along the wire, foam may be up to about 760 mm wide in the long position and 460 mm in the short one.

These numbers are worked out from the original STL files and usual sizes of couplers and wheels. Trust them to about 5 mm, and measure the lowest wire on the finished machine **before** cutting the supports to height. [cutting_area.py](cutting_area/cutting_area.py) holds the numbers.

## Holding the foam

Two narrow plywood supports carry and clamp the foam, like a vise:

- **The left one is fixed.** Three dowel pins set its place, two M8 screws hold it down. It is the reference for every cut, and has a ledge inside.
- **The right one is a sliding jaw.** Its foot has slots. Push it against the foam and tighten three M8 star knobs. It opens from 0 to 107 mm in the short position, and up to 407 mm in the long one: move the knobs to the next row of holes when the slots end.

![Sliding jaw from behind](render/jaw.png)

**Gussets** brace both supports on the outside, four each. The two at the arms are 280 mm high and take the force of the upper guides, the two between them end below the lowest wire.

**Upper guides** hold the foam above the cut. They are bolted to the arms of both supports, and their rails run above the highest wire. The one on the right moves with the jaw, so closing it clamps the foam at the bottom and the top at once. Arms and guides stand just outside the reach of the wire.

Tighten the jaw by hand only, XPS dents easily.

### Blocks for wings

They lie across both supports, between the arms, without the upper guides. Double-sided tape keeps them in place. The first picture shows this.

### Slices

![Piece of a board clamped for cutting slices](render/slices.png)

Pieces of 600 x 400 mm stand on the ledge, between support and jaw. They are held along their whole length at the bottom and the top, and the wire can come in from the front. About 2 cm are lost at the bottom and 8 cm at the top.

Lower pieces do not reach the upper guides. Clamp them at the bottom, and only if they are thick enough to stand still.

Boards down to 20 mm are held the same way, without packing or other parts:

![Board of 20 mm](render/thin_board.png)

### Cutting a whole board into pieces

XPS boards come about 1250 x 600 mm. They fit in standing up, right down to the base plate, and the wire cuts off pieces of 600 x 400 mm:

![Whole board being cut into pieces](render/whole_board.png)

1. Bolt the left upper guide to the inside of the arms. It is then flush with the ledge.
2. Stand the board on the plate, beside the ledge, and close the jaw.
3. Cut at the height of the piece, 430 mm at most. The wire travels 679 mm, so it cuts right through a board 600 mm wide.
4. Hold the upper part before you open the jaw, take the piece out, lower the rest and cut again.

## Base plate

![Base plate](base_plate/base_plate.svg)

The short position keeps the wire short, and so more accurate, for fuselage slices. The long one is for wing panels up to about 60 cm, the usual width of an XPS board.

- **Rails on strips.** Each rail is screwed from below to its own 18 mm plywood strip. The strip is clamped to the plate from above with four M8 screws and located by two dowel pins. To change the distance, move the right strip; its rail stays straight.
- **Room for the tower motor.** The motor of the vertical axis hangs beside the rail. In the original CAD parts that leaves only 2 to 3 mm above a flat plate; the strip makes it about 20 mm.
- **Holes for the foam supports.** The fixed support sits on dowel pins in a grid of 8 mm holes, which also takes stops. The sliding jaw is screwed to tee nuts.
- **Stiffening.** Two 40x40 profiles (slot 10) run across below the plate.

| File | Content |
|---|---|
| [base_plate.dxf](base_plate/base_plate.dxf) | plate, 850 x 890 mm, 21 mm plywood |
| [strip_left.dxf](base_plate/strip_left.dxf), [strip_right.dxf](base_plate/strip_right.dxf) | rail strips, 100 x 840 mm, 18 mm plywood |
| [support_board.dxf](base_plate/support_board.dxf) | board of a foam support, 18 mm plywood, two |
| [support_foot_fixed.dxf](base_plate/support_foot_fixed.dxf), [support_foot_jaw.dxf](base_plate/support_foot_jaw.dxf) | feet of the fixed support and of the sliding jaw, 18 mm plywood |
| [gusset_arm.dxf](base_plate/gusset_arm.dxf), [gusset_middle.dxf](base_plate/gusset_middle.dxf) | gussets of the supports, 18 mm plywood, four of each |
| [upper_guide.dxf](base_plate/upper_guide.dxf) | upper guide, 18 mm plywood, two |
| [base_plate.py](base_plate/base_plate.py) | all dimensions; writes the DXF files and the drawing |

The DXF files are in millimetres, seen from above, with one layer per kind of hole. The counterbores of the M4 holes (10 mm wide, 4 mm deep) are on the **underside** of the strips. Drill a test hole for your tee nuts and dowels first.

After changing a dimension, run:

```bash
python3 base_plate/base_plate.py
python3 cutting_area/cutting_area.py
blender --background --factory-startup --python render/render.py
```

The first two need only Python's standard library. They stop if two holes come too close to each other or to an edge, or if a support gets in the way of the wire.

The feet are glued and screwed to the outside of the support boards. Glue the gussets into the corner and screw them from the inside of the board and from below the foot, with countersunk wood screws 4 x 50 mm in pilot holes. Their middles are 48, 330, 560 and 797 mm from the front edge of the base plate, clear of knobs and dowels. Two kinds of battens complete them, 18 mm thick like the boards:

- a ledge, 18 x 18 x 695 mm, on the inside of the fixed support, between the arms, with its top at 115 mm
- a batten 60 x 18 x 775 mm on the rail of each upper guide. It fills the space above the arms, so that the guide is flush with the support.

Keep all screws out of the reach of the wire.

### Hardware for the plate

| Part | Quantity |
|---|---|
| Tee nuts M8 | 26 |
| Screws M8x40 with washers | 10 |
| Star knobs M8x40 with washers, for the jaw | 3 |
| Bolts M8x50 with washers and wing nuts, for the upper guides | 8 |
| Countersunk wood screws 4x50, for feet and gussets | about 45 |
| Dowel pins 8 mm | 4 for the strips, 3 for the fixed support, plus some as stops |
| Cap screws M4x20 with washers, T-nuts M4 for slot 6 | 12 each |
| Countersunk screws M8 with T-nuts for slot 10 | 6 |
| Profile 40x40, slot 10, 850 mm | 2 |

## Changes to the original parts list

- **V-Slot 20x40 only.** Each rail is two of them side by side instead of one 40x40 (4x 790 mm). Each tower is a single one (2x 400 mm). An ordinary 40x40 profile does not work, because the wheels need V-shaped slots 20 mm apart. The original rails are about 700 mm long, judging by the position of the end plates. That gives only 590 mm of travel, not enough for a board 600 mm wide, so mine are 90 mm longer. The 400 mm of the towers are taken from the pictures, to about 1 cm.
- **Lead screws T8:** three of 800 mm. Two are used in full length for the rails, one is cut in half for the towers, which takes one extra nut.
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
