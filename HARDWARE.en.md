**English** · [简体中文](HARDWARE.md)

# T3 Pebble assembly notes

Start with the [A4 templates](https://github.com/tokenpartyhub/t3-pebble/raw/refs/heads/main/hardware/fit.en.pdf). Print at actual size and check the 50 mm ruler. All views look through the front, as if the cover were transparent. Keep a connected display intact.

## Pick an enclosure

[Download all three](https://github.com/tokenpartyhub/t3-pebble/raw/refs/heads/main/hardware/downloads/t3-pebble-cases.zip). The table uses archive paths. Local builds put `return` at the root of `output/`.

| Variant | Size in mm | Active area to bottom | Intended test |
| --- | --- | --- | --- |
| `return` | 78 × 116 × 27 | 35.6 mm | Preferred shape. Original cables stay flat. Requires a separate adapter PCB. |
| `loop` | 78 × 106 × 27 | 24.4 mm | Empty-shell grip test only. Touch flex routing remains unverified. |
| `straight` | 78 × 140 × 27 | 57.4 mm | First wired prototype for port alignment, electrical tests, heat and power measurements. |

All three [parametric designs](https://github.com/tokenpartyhub/t3-pebble/blob/main/case/pebble.py) share R18 corners, R7.5 front edges, R10 rear edges and a separate 15° desk stand. The screen and board sit in parallel planes. Neither cover depends on a flex cable for attachment. Rear holes recess the screws. The orange front insert is decorative. Try matte cream PETG and a dark green stand, smoothing the seam after printing. The stand has no charging contacts.

Each `pebble.step` contains four parts. `clearances.step` represents glass, bare PCB, battery and module envelopes. Exclude these from slicing. Solid intersections and STL watertightness have been checked. Solder joints, latches, mounted components, wiring, adhesive tolerances and cell swelling remain unmodeled. These are prototype files.

**Start with the wired straight shell.** Use the USB front and closed rear in `straight/wired-test/`. Optional stand and accent files are under `straight/print/`. Keep covers matched to the variant. Start in millimeters with 0.2 mm layers and three walls. Inspect curved overhangs and add supports as needed. Deburr openings and the battery compartment. Test pilot holes and head clearance before using the four proposed M2.5 × 16 plastic self-tapping screws.

1. With power disconnected check the glass and opening against the template. Allow 0.35 mm at the side guides. Apply thin display adhesive only to the black border, keeping the cable exit clear. Avoid pressure on the active and touch layers. Check all four corners for clipping.
2. Position the PCB where the cables naturally reach. Use removable insulated supports and retainers at unpopulated board edges. Keep loads off parts and flex cables. There is no universal mounting pattern. Measure boards with headers separately. Verify support thickness, clips and connector clearance on your actual board. The shell must take USB insertion forces.
3. Test on external 5 V power first. Try the speaker and an insulated battery dummy of matching dimensions before fitting a cell. Check for pressure or sharp edges. Route speaker and power wiring away from touch and MIPI cables.

## Can the flex cables turn behind the screen?

The [board overview](https://dongshanpi.com/YuzukiHD-Lizard/01-BoardIntroduction/) specifies two-lane MIPI and a 480 × 800 capacitive screen. The [device tree](https://github.com/zltwork/Yuzukilizard/blob/master/Software/BSP/device/config/chips/v851s/configs/lizard/board.dts) references d310t9362v1. The [panel listing](https://www.vanxoak.com/display/d310t9362v1.html) and [datasheet, page 5](https://18821080.s21i.faiusr.com/61/ABUIABA9GAAgj_qV0AYo7O7h-Qc.pdf) inform this model. Verify the actual panel revision separately.

- Glass measures 43.44 × 75.30 × 2.8 mm. The active area is 40.32 × 67.20 mm starting 2.05 mm below the top. The 41.22 × 68.10 mm opening is shifted up 2.00 mm.
- In the [2022 board project](https://github.com/zltwork/Yuzukilizard/tree/master/Hardware/Project) the connector footprint origins are 1193 and 464 mil. The 18.5166 mm pitch differs from the screen drawing’s 18.58 mm by about 0.063 mm. The [Gerber outline](https://github.com/zltwork/Yuzukilizard/tree/master/Hardware/Gerber) gives a 52.426 × 23.190 mm bare board. USB faces right and the board center sits 8.116 mm left. Socket mouths face up in the straight layout and down behind the screen. The 24P and 6P sockets occupy opposite faces. Pitch alone cannot verify contact direction, bend radius or insertion depth.
- The straight layout reserves a 16 mm gap. Check length, contact face and latches before securing parts. Never compensate by tugging or sharply bending a cable.
- For the 106 mm layout, model one 180° turn with paper. Given tail length L, radius R and inserted tip distance d below the glass, the straight lead is a = (L − πR + d) / 2. The bend spans a to a + πR. With assumed R = 2.5 and d = 1.1 mm, the 24P bend spans 6.46–14.32 mm. Only about 0.36 mm remains before the 5 mm stiffener, with backlight solder joints to avoid. The 6P bend spans 7.71–15.57 mm and overlaps the estimated component area. **The supplier has not approved a 2.5 mm radius. Never bend the real cables to this example.** Check both exit heights, thicknesses, layer stacks, stiffeners, joints and permitted flex zones separately. See the [Minco guide](https://www.minco.com/wp-content/uploads/Minco-Flex-Circuits-Design-Guide-2019.pdf).
- The 116 mm layout places the board behind the screen. A proposed double-sided adapter turns the signals back through two short jumpers. The 37 × 9 × 9.3 mm volume is a space allowance only. Connectors and routing remain unselected. No adapter PCB is ready for fabrication. Verify both contact faces, pin mapping, conductor order, latch access, MIPI differential routing and signal integrity. Matching pin count alone is insufficient. Resize the shell if needed.

## Power and the 803440 cell

The nominal voltage is 3.7 V. [Cell listings](https://koosay.com/pages/lipo-battery-models-57) support a provisional 8 × 34 × 40 mm envelope. The same size code can have different voltages and capacities. It cannot establish charge current, discharge capability or protection. The rear tray is 38 × 47 × 11.5 mm with lead and removal openings. Measure the pack including protection board, shrink wrap, seams and leads. Use insulating padding and a removable strap. Avoid compression, punctures and soldering to the pouch. Stop using damaged or swollen cells.

Proposed power path

```text
USB-C 5 V input → single-cell charger with power path → SYS → regulated 5 V boost → board USB-C
                                    ↕ BAT
                1S pack with overcharge, overdischarge, overcurrent and short protection
```

1. The [schematic, pages 2–3](https://github.com/zltwork/Yuzukilizard/blob/master/Hardware/Schematic/SCH_Schematic1_2022-11-23.pdf) shows USB VBUS as a supply and no confirmed battery charger. Never wire a cell directly to 3V3, VBUS or GPIO. Charge through the power manager. Use one controlled 5 V path. Never feed external USB and internal boost into VBUS together. Disconnect internal power before debugging.
2. Verify rechargeable single-cell chemistry, full-charge voltage, maximum charge current, continuous and pulse discharge ratings, protection, connector polarity and temperature limits. Consider a 4.20 V constant-current/constant-voltage charger only for a cell explicitly rated for that endpoint. Both charging management and [cell protection](https://learn.adafruit.com/li-ion-and-lipoly-batteries/protection-circuitry) are required.
3. [BQ24074](https://www.ti.com/product/BQ24074) illustrates load sharing and temperature management. [TPS61023](https://www.ti.com/product/TPS61023) illustrates boost conversion. These are reference components. Prefer a documented module with suitable charge current, undervoltage cutoff, reverse-current protection and stable low-load operation. The compact case reserves 35 × 21 × 8 mm, a 13 × 7 mm left opening and 14 × 13 × 7.2 mm for a USB elbow. Fit cutouts, retention, strain relief and enable controls to actual parts. There is no fuel gauge. Check heat and uninterrupted operation through plug changes before simultaneous charging and use.
4. Measure startup, peak brightness, Wi-Fi and alert loads with a USB meter, then average power. Approximate pack current is 5 × output current ÷ (cell voltage × efficiency). At a hypothetical 0.6 A peak, 3.3 V and 85% efficiency, the pack and protection would need about 1.07 A plus margin. This example establishes neither actual peak nor cutoff voltage.
5. Estimate hours as 3.7 × capacity in Ah × efficiency ÷ average watts. An illustrative 1200 mAh, 85% efficiency and 2 W load give about 1.9 hours. Temperature, cutoff and aging affect the result. Test outside the case first. Verify protection, polarity, load and cooling before installation.

## Speaker and microphone

The [annotated board](https://dongshanpi.com/YuzukiHD-Lizard/images/YuzukiHD-Lizard-sketch_map_v851s.png) identifies an amplifier and SP+/SP−. The [schematic, page 3](https://github.com/zltwork/Yuzukilizard/blob/master/Hardware/Schematic/SCH_Schematic1_2022-11-23.pdf) shows AW8010AFCR and H2 pins 4 and 5 as SPK+ and SPK−. MICIN1P/N are marked unconnected. The [Allwinner overview](https://www.aw-ol.com/boards/17) mentions external amplification. Inspect the silkscreen and populated components on your revision.

- The rear cover reserves a 20 mm diameter, 5 mm thick speaker space. Verify the amplifier and supported load before connecting a matched passive speaker across SPK+ and SPK−. Never ground the negative output. Impedance and power ratings still need confirmation.
- Question alerts only need playback. An onboard microphone has not been confirmed. For voice, start with explicitly authorized input. A separate digital microphone needs pin and driver checks. The optional companion can request a short recording on a configured device. Alerts mode never records.
