# Hot-wire foam cutter

A 4-axis CNC hot-wire cutter for XPS foam: wing cores with taper and washout, and fuselage slices for RC models.

The machine is **[Michael Rechtin's design](https://github.com/MichaelRechtin/CNC-Hotwire-Foam-Cutter)**. This repository only holds what I change or add: a router-drilled base plate on which the distance between the two towers can be changed, and a parts list that works where V-Slot 40x40 is hard to get.

> **Status:** parts are ordered, nothing is built yet. The drawings are a draft. Hole distances are checked by the script, not on a real machine.

![Base plate](base_plate/base_plate.svg)

## Base plate

The short position keeps the wire short, and so more accurate, for fuselage slices. The long one is for wing panels up to about 60 cm, the usual width of an XPS board.

- **Rails on strips.** Each rail is screwed from below to its own 18 mm plywood strip. The strip is clamped to the plate from above with four M8 screws and located by two dowel pins. To change the distance, move the right strip; its rail stays straight.
- **Room for the tower motor.** The motor of the vertical axis hangs beside the rail. In the original CAD parts that leaves only 2 to 3 mm above a flat plate; the strip makes it about 20 mm.
- **Stops for the foam.** A grid of 8 mm holes takes dowel pins. The foam lies on a sacrificial XPS sheet.
- **Stiffening.** Two 40x40 profiles (slot 10) run across below the plate.

| File | Content |
|---|---|
| [base_plate.dxf](base_plate/base_plate.dxf) | plate, 850 x 800 mm, 21 mm plywood |
| [strip_left.dxf](base_plate/strip_left.dxf), [strip_right.dxf](base_plate/strip_right.dxf) | rail strips, 100 x 750 mm, 18 mm plywood |
| [base_plate.py](base_plate/base_plate.py) | all dimensions; writes the DXF files and the drawing |

The DXF files are in millimetres, seen from above, with one layer per kind of hole. The counterbores of the M4 holes (10 mm wide, 4 mm deep) are on the **underside** of the strips. Drill a test hole for your tee nuts and dowels first.

After changing a dimension, run:

```bash
python3 base_plate/base_plate.py
```

It needs only Python's standard library and stops if two holes come too close to each other or to an edge.

### Hardware for the plate

| Part | Quantity |
|---|---|
| Tee nuts M8 | 12 |
| Screws M8x40 with washers | 8 |
| Dowel pins 8 mm | 4, plus some as stops |
| Cap screws M4x20 with washers, T-nuts M4 for slot 6 | 12 each |
| Countersunk screws M8 with T-nuts for slot 10 | 6 |
| Profile 40x40, slot 10, 850 mm | 2 |

## Changes to the original parts list

- **V-Slot 20x40, two side by side**, instead of 40x40: 4x 700 mm and 4x 400 mm. An ordinary 40x40 profile does not work, because the wheels need V-shaped slots 20 mm apart. The lengths are derived from the original STL files and pictures: 700 mm from the position of the end plates, 400 mm to about 1 cm.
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
