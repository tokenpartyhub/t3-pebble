**English** · [简体中文](README.md)

# T3 Pebble · First wired USB prototype P0

**Modeled and sliced locally. Printing, assembly and board tests are pending.** This iteration checks the fit of the display, board and original cables, then verifies display and touch in the stock system.

Download [Pebble-USB-P0.zip](https://github.com/tokenpartyhub/t3-pebble/raw/refs/heads/main/hardware/first-print/Pebble-USB-P0.zip) and extract it. Start with `USB-P0-fit.en.pdf` inside.

## 1. Check the paper template

Print A4 at **100% actual size** with scaling disabled. Check the 50 mm ruler. Disconnect power. Face the screen up, with the board horizontal below it and USB to the right. Leave both flex cables connected. Avoid disassembly, sharp bends or pulling. If the parts differ, record measurements and update the model first.

| Check | Model dimensions in mm | Measured |
| --- | --- | --- |
| Glass, W × H × D | 43.44 × 75.30 × 2.8 based on D310T9362V1. Verify the panel model. | ____ |
| Opening and lit corners | Opening 41.22 × 68.10, active area 40.32 × 67.20. Centered margin 0.45 per straight edge, about 0.22 at the closest rounded corner. | ____ |
| Display bottom to board top | 16 with 24P and 6P connected naturally. Sockets are on opposite faces. | ____ |
| Bare board | 52.426 × 23.190 × 1.2. Thickness is assumed. Also measure both component heights, headers and latches. | ____ |
| USB plug and strain relief | Board edge to exterior 20.9, cutout 17 × 10.5, modeled plug body 13 wide and 7.5 thick. Measure socket protrusion and center height. | ____ |

The plug housing must enter the right-hand cable channel. The 20.9 mm dimension measures that path. Check width, thickness and cable bend space. Stop if the strain relief hits the shell, a latch is loaded or the corners are obscured. Paper verifies planar alignment only.

## 2. Print two parts

Open `Pebble-A1-PETG.3mf` as a project and retain the layout. Confirm your printer, nozzle, build plate, material and conditions. The project contains no pre-sliced machine instructions. Slice again, inspect the first layer, curved supports, opening and four screw holes, and disable traditional time-lapse. See the template or `slice.json` for time and material estimates.

| Part | Qty | Orientation |
| --- | --- | --- |
| `STL/front-usb.stl` | 1 | Face down, cavity up. Window, USB notch and bosses visible. |
| `STL/rear-closed.stl` | 1 | Back down, cavity up. The left charging port is closed. Rear holes remain. |

Both parts are already in the project. With another slicer, import the two STLs in millimeters at 100% without mirroring. The USB notch is on the left looking into the front cavity and on the right from the user’s side. Assembled size is **78 × 140 × 27 mm**.

- Reference settings are A1, 0.4 mm nozzle, textured PEI, single-color Generic PETG, 0.20 mm layers, three walls and 15% infill. Use normal automatic supports from the plate only with a 35° threshold. Curves may show support marks.
- `STEP/assembled.step` contains the two assembled solids. Individual STEP files use print orientation. Use those for edits. Do not slice the assembly as a plate.
- Skip the stand and accent. Keep out the regular straight and shorter variants, clearance solids, adapter, battery and audio parts. The rear cover includes integral compartment walls and a ring. Leave them empty.
- `geometry.json` records nominal solid clearances. Checks behind the glass, around both flex cables and along the plug path cover geometry only. Actual bends, adhesive deformation, connectors and populated parts are unmodeled.

## 3. Fit without power, then test outside the enclosure

1. Remove supports and burrs. Close the empty shell first. Trial-fit the unpowered original board and screen. The four bosses join only the shell. M2.5 × 16 plastic-thread screws are candidates. Check pilot holes, head diameter and depth on an empty shell. Never use screws to force the case shut.
2. **Leave the loaded shell loose and unpowered.** Fit insulating supports and edge retention to the actual board. The enclosure must absorb USB insertion forces. Support the PCB so the flex cables carry no load. Stop if headers protrude or the lid presses on parts.
3. Remove the connected board and screen. On an insulated bench, test with the original USB cable and firmware. Verify boot, a stable complete image and all four corners. In the existing touch demo, tap each corner and the center. Check direction and accuracy. Record the visible interface if no interactive screen appears. Backlight alone does not verify display output.
4. In a confirmed Tina console for this board, run `cat /proc/bus/input/devices` or copy the included `probe.sh` to a temporary directory and run `sh /tmp/probe.sh`. This read-only probe leaves the display alone. If the stock firmware has `lv_g2d_test` and no demo is active, use it only on an idle display. Avoid opening an unidentified serial port. Retain stock firmware and power.

Record your results

- [ ] Paper aligned
- [ ] Empty shell closes
- [ ] USB moves freely
- [ ] Normal boot
- [ ] Complete image
- [ ] All five touch points accurate

See the [panel dimensions](https://www.vanxoak.com/display/d310t9362v1.html), [board outline](https://github.com/zltwork/Yuzukilizard/tree/master/Hardware/Gerber), [100ask startup guide](https://vision.100ask.net/docs/V851S/part1/01-1_-QuickStart/) and [stock display and touch test](https://vision.100ask.net/docs/V851S/part3/03-8_TinaSDK_SupportDisplayTouchScreen/).

## Rebuild locally

Run `python3 case/usb_p0.py` in the source repository with CadQuery 2.6.1 and trimesh 5.2.6 with networkx. This rebuilds the two STLs, three STEP files and geometry checks. For the complete kit, install ReportLab and Bambu Studio for macOS, set `PEBBLE_FONT` to the absolute path of a Chinese-capable TrueType font, then run `python3 case/usb_kit.py`. Slicing stays local and does not connect to a printer.
