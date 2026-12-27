**English** · [简体中文](README.zh-CN.md)

<img src="docs/pebble.svg" width="48" alt="">

# T3 Pebble · Waiting for AI? It’s waiting for you.

You leave three AI agents running and go make coffee. The tests finish. The landing page gets an update. The sales report barely moves. Minutes ago, the agent asked a question only you could answer. Should refunds count against sales?

**T3 Pebble is an open-source touchscreen prototype for T3 Code.** It puts the question, the task it belongs to and the available answers in one place. The goal is to let you check a decision and send it straight back to the waiting session, with your phone still in your pocket.

**[Watch Coffee Break · 48 sec](https://tokenpartyhub.github.io/t3-pebble/en/#film)** · **[Try both answers →](https://tokenpartyhub.github.io/t3-pebble/en/#demo)** · [Try your own project on Mac](COMPANION.en.md) · [Get the first enclosure](hardware/first-print/README.en.md) · [Contribute](CONTRIBUTING.en.md)

[<img src="docs/images/oak-en.jpg" alt="T3 Pebble concept showing two tasks running and one waiting for a reply" width="760">](https://tokenpartyhub.github.io/t3-pebble/en/#demo)

*Concept render. The web demo uses sample data. Independent project, unaffiliated with T3 Code or the board manufacturer.*

## Why give agents a screen?

For developers running several agents at once, a quiet computer can mean work is progressing or someone needs to make a decision. A phone alert can disappear among dozens of others. Pebble keeps the unanswered question visible until you deal with it. Code review, permissions and anything that needs the full conversation stay on your computer.

## What works today

- **The Mac companion reads real projects.** It shows active sessions, individual questions, goals and the latest replies. It starts read-only and requires no changes to T3 Code. [Integration limits](COMPANION.en.md#integration-and-limits)
- **A real question triggered a hardware alert.** Pebble’s Mac companion sent a pending count to a separate [Toki 0.3 prototype](https://tokenpartyhub.github.io/toki-site/#progress). It showed one question. After a reply on the computer the count dropped to zero. This test covered alerts only.
- **The physical Pebble still needs validation.** The first USB enclosure has been sliced and awaits its first print. Display, touch and live replies on this board remain unverified. Replying and starting new sessions have passed [simulated tests](tests/test_companion.py).

Our next milestone is to answer one live question on Pebble and see that same session resume. Then we plan to have developers alternate between a phone and Pebble. We’ll measure time from question to resumed work, incorrect replies and voluntary use in week two. We also want to find out who would pay to keep one.

## Language

The [homepage](https://tokenpartyhub.github.io/t3-pebble/) follows the browser’s preferred language. Chinese locales get Simplified Chinese. Other locales get English. The header lets you switch and the footer restores automatic selection. Share [English](https://tokenpartyhub.github.io/t3-pebble/en/) or [简体中文](https://tokenpartyhub.github.io/t3-pebble/?lang=zh) to open a specific version.

The companion and alerts display accept `PEBBLE_LANG=en` or `PEBBLE_LANG=zh` at launch. Tap the language control on the companion home screen or in **Status** in alerts mode to switch for this session. Messages retain their original language.

## Open source

[MIT software](LICENSE) · [CERN-OHL-P-2.0 enclosure](case/LICENSE) · [Parametric CAD](case/pebble.py) · [Share a test result](https://github.com/tokenpartyhub/t3-pebble/issues/new)

Build, adapt and test the design. See the [hardware notice](case/NOTICE) for scope. Noto glyphs retain their [SIL OFL](system/OFL.txt). Third-party boards, slicer profiles, names and logos remain subject to their own terms. Concept renders illustrate this project.

## Choose a mode

| Goal | Where to start |
| --- | --- |
| See how a choice affects a result | [Web demo](https://tokenpartyhub.github.io/t3-pebble/en/#demo) with two answers, a report and a new task. Input stays in the page. |
| Follow work, reply or start tasks | [Companion](COMPANION.en.md), a standalone Python panel for one T3 project. Run it on a Mac or drive a display over SSH. Sending requires explicit opt-in and confirmation. |
| Hear a question and check the counts | [Alerts mode](#alerts-mode) in a Mac window or over one-way UDP on a trusted LAN. Only counts and temporary IDs are shown. Answer on the computer. |

## Try the companion

Use a Mac with the T3 CLI and Python 3.10+ with Tk. Replace the path on the last line with an existing T3 project.

```sh
git clone https://github.com/tokenpartyhub/t3-pebble.git
cd t3-pebble
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python bridge/panel.py --project "/path/to/project"
```

Append `--allow-send` to enable confirmed replies to single questions and new sessions. Add `--ssh pebble` for a configured board. Sessions inherit project permissions and can change files or incur charges. See the [setup, optional voice input and test coverage](COMPANION.en.md).

## Alerts mode

1. In the [demo](https://tokenpartyhub.github.io/t3-pebble/en/#demo), choose **Alerts**, then **Got it** to dismiss the question. No account or local T3 access is needed.
2. On the Mac running T3 Code, install Xcode Command Line Tools and Python 3. Run the commands below or double-click [T3 Pebble.command](T3%20Pebble.command). The first launch compiles the Mac window. Close it to stop.

```sh
git clone https://github.com/tokenpartyhub/t3-pebble.git
cd t3-pebble
python3 bridge/t3_pebble.py --once
./"T3 Pebble.command"
```

3. For audio only run `make output/bin/notify.wav && python3 bridge/t3_pebble.py --sound`. Stop with Ctrl+C. The Mac window does not collect system usage, so Status displays dashes.

## Hardware checklist

| Starting point | What you need | Check first |
| --- | --- | --- |
| Existing kit | Original board and touchscreen, USB-C cable, reliable 5 V supply and trusted LAN | Check display, touch and networking in stock firmware. A separate microSD card is optional if you can transfer files. |
| Starting from scratch | YuzukiHD-Lizard with Allwinner V851S and matching 480 × 800 capacitive screen | Read the [100ask board listing](https://vision.100ask.net/docs/V851S/Describe/) and ask [Taobao](https://item.taobao.com/item.htm?id=692970888824) or [AliExpress](https://www.aliexpress.com/item/1005005034517794.html) about availability, price and kit contents. These are board suppliers. The vendor notes listed the screen as unavailable separately. |
| First fit | [Full-scale USB template](hardware/first-print/README.en.md), then the two wired parts | Verify board revision, glass dimensions, both flex cables and connector locations. See the [assembly notes](HARDWARE.en.md). |
| Later options | Matched speaker, protected 1S pack, power-path management and 5 V boost | Start with Mac sound and USB power. Confirm the amplifier, load and cell ratings before buying parts. |

Ask the supplier to confirm the kit.

> Is this the YuzukiHD-Lizard V851S with a compatible 3.1-inch capacitive display and Tina firmware tested for display, touch and Wi-Fi? Please provide the display model, board revision and photos of both sides with the 24-pin display and 6-pin touch cables connected. Is the amplifier populated? Our reference is D310T9362V1.

## Downloads and integrity

- [First USB prototype](hardware/first-print/Pebble-USB-P0.zip) with two STLs, individual and assembled STEP files, an editable 3MF and full-scale templates. Sliced with an A1 profile. [Fit guide](hardware/first-print/README.en.md)
- [Three A4 templates](hardware/fit.en.pdf). Print at actual size and measure the 50 mm scale.
- [Three enclosures](hardware/downloads/t3-pebble-cases.zip) with STEP, STL, dimensions and templates. Start with `straight/wired-test`. The shorter adapter board is unfinished. Use the loop variant for an empty-shell grip test only.
- [Tina Linux overlay](hardware/downloads/t3-pebble-rootfs.tar.gz) with a static ARMv7 program, tone and optional service. Never flash it as a disk image.
- [SHA-256](hardware/SHA256SUMS). Run `(cd hardware && shasum -a 256 -c SHA256SUMS)` from the repository root.

## How alerts work

Local T3 state → [read-only Python monitor](bridge/t3_pebble.py) → Mac window or UDP display.

The monitor needs only the Python standard library. It leaves T3 code, settings, MCP and startup unchanged. No plugin, key, callback or chat access is needed. Every two seconds it reads the local projection in a single SQLite transaction with `mode=ro` and `query_only`. The default path is `~/.t3/userdata/statev2.sqlite`. Override it with `--db`. The schema was verified against local T3 v0.1.17. An incompatible schema stops transmission without attempting repairs. Keep both endpoints connected.

- **Working** counts distinct active local threads, including queued, starting, running and waiting threads. Archived and deleted threads are excluded. Child sessions may count.
- **Waiting** requires `kind=user_input`, `status=pending` and no resolution time. Multiple questions in one session count once and remove that session from Working. Approvals and ordinary completion are silent.
- New questions open Tasks and clear software dimming. Duplicate heartbeats stay silent. Sounds less than 2.5 seconds apart on the board merge. Existing questions can alert again after a monitor restart. Mute in Status. Hardware sleep is unsupported.
- The list shows four items per page, waiting first, up to 32 items. Each count caps at 255. IDs are temporary and may change on restart. The protocol carries no titles, real IDs, questions, choices or replies. Use `--once` for a snapshot, omit it to keep watching and add `--sound` for a Mac chime.
- The 42-byte packet contains ASCII `T3P1`, two single-byte counts, a four-byte big-endian alert sequence and 32 anonymous IDs from 1 to 99. The high bit marks waiting. Empty slots are zero. The screen goes offline after 8.5 seconds without a heartbeat. UDP filters only by source IP and lacks authentication. Use a trusted LAN and never expose the listener publicly. Leaving `PEBBLE_PC` unset disables it.

## Run on the board

Both modes share the ARM program. For the full companion, copy the files and follow [SSH setup](COMPANION.en.md#connect-a-board). The foreground commands and optional service below are for alerts.

The Tina Linux overlay provides fbdev rendering, evdev input, timers, device status, incoming alerts and sound. Keep the existing working kernel, touch drivers and Wi-Fi firmware. Start on USB power.

1. Use the [100ask screen test](https://vision.100ask.net/docs/V851S/part3/03-8_TinaSDK_SupportDisplayTouchScreen/) and [probe.sh](system/probe.sh) to check the screen, input, sound card and player. Required display is `/dev/fb0` at 480 × 800 in 16- or 32-bit true color with evdev touch. Stop any program using the display. Auto-rotation is unsupported.
2. Extract the overlay into an empty directory on your computer. Use an existing transfer method or microSD to copy `usr/bin/t3-pebble` and `usr/share/t3-pebble/notify.wav` to `/tmp` on the board. Local builds are in `output/bin/`. Replace the example addresses with the *other* device’s IP on the same LAN. Use Ctrl+C to stop. Choose one sound source to avoid double alerts.

On the board

```sh
chmod +x /tmp/t3-pebble
PEBBLE_LANG=en PEBBLE_PC=192.168.1.20 PEBBLE_TONE=/tmp/notify.wav PEBBLE_DEBUG=1 /tmp/t3-pebble
```

On the Mac

```sh
python3 bridge/t3_pebble.py --board 192.168.1.51 --demo
# Stop with Ctrl+C after testing a question and recovery. Then use live counts.
python3 bridge/t3_pebble.py --board 192.168.1.51
```

3. Touch discovery tries `/dev/input/touchscreen` and `event0…15`. Override with `PEBBLE_INPUT=/dev/input/event0`. Try `PEBBLE_SWAP=1` before `PEBBLE_FLIP_X=1` or `PEBBLE_FLIP_Y=1` as needed. See [driver differences](https://forums.100ask.net/t/topic/3028). `PEBBLE_DISK` overrides the default root filesystem for storage reporting. Set the board clock for local time. Timers use monotonic time.
4. Manually test `tinyplay /tmp/notify.wav` or `aplay /tmp/notify.wav` at low volume. Without a speaker, omit `PEBBLE_TONE` and use `--sound` on the Mac. Alerts use no microphone and assume no onboard buzzer.
5. After checking compatibility, unpack the overlay into a separate staging directory and set the Mac IP in the [configuration](system/t3-pebble.conf). Merge the files into your Tina SDK rootfs. On OpenWrt procd with `/etc/rc.common`, run `/etc/init.d/t3-pebble enable` then `/etc/init.d/t3-pebble start`. Stop with `stop` then `disable`. For other init systems run `/usr/bin/t3-pebble-run`. Never feed the overlay to a flashing tool.

## Everyday use

- Set the stand beside your monitor. On the same LAN you can carry the screen into another room. Return to the computer to answer in alerts mode.
- Tap the clock button to focus. The timer supports a 5-minute break and 25- or 45-minute sessions with pause, resume and reset. It keeps going across tabs. Counts reset each day or on restart.
- The clock, timer and status work offline. The moon dims the picture in software. There is no battery gauge or estimated charge.

## Build and verify

```sh
make all mac test                  # Zig 0.13.0, Python 3, Clang, Node.js
export PEBBLE_FONT=/path/to/NotoSansSC-SemiBold.ttf
python3 tools/make_font.py "$PEBBLE_FONT"   # Pillow, after changing UI text
make case                          # Python 3.12, cadquery 2.6.1, trimesh, networkx, reportlab
make pages                         # Refresh downloads and the simulator
```

The font subset is covered by [OFL](system/OFL.txt). Re-render the included visualizations after CAD changes. Local read-only counts, the Mac pipe, synthetic questions, UDP loopback, deduplication, mute, timer, reconnect and cross-compilation have been tested. Physical display, touch orientation, networking, audio, adapter fit, battery behavior and ergonomics still need bench tests.

GitHub Pages publishes `/docs` on `main`. The web companion runs a self-contained scenario. Alerts and the offline demo share the C display. Run `make demo` and open `output/demo.html` locally. The public site loads its own assets and processes the demo in your browser.
