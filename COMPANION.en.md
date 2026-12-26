**English** · [简体中文](COMPANION.md)

# T3 Pebble companion

[Try the demo](https://tokenpartyhub.github.io/t3-pebble/en/#demo) · [Project and parts](README.md) · [Assembly notes](HARDWARE.en.md)

Set Pebble on your desk or hold it in your hand. T3 Code and the companion must keep running on the computer. Leaving the network disconnects the device.

| Situation | On Pebble |
| --- | --- |
| Check on work while cooking | Open a session to see its goal and latest reply. The panel indicates when there is no new text. |
| An agent needs a decision | A new single question chimes once. Tap the number on the right to cycle through choices. Tap an answer on the left to edit it or choose **Write a reply**. Review the question and scroll to the last page to send. |
| Check completed work | Compare the goal with the result and any unverified items the agent mentioned. The panel shows excerpts. You decide whether the result meets the goal. Completion is silent. |
| Start a task | Choose **New idea**. Use a shortcut, a keyboard or optional dictation. Review the directory and full text, then choose **Start task**. Follow progress from the home screen. |

## Try it on a Mac

Start T3 Code and pick an existing project. You need the T3 CLI, Pillow and Python 3.10+ with Tk. Run `python3 -m tkinter` to test Tk. From the repository root, replace the project path below.

```sh
t3 --version
t3 thread --help
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python bridge/panel.py --project "/path/to/project"
```

The independent window starts read-only. To enable sending, close it and append `--allow-send` to the final command. You can type with your Mac keyboard. The default font is Hiragino Sans GB. Set `PEBBLE_FONT` to a local TTF or TTC with Chinese coverage if needed.

The panel follows the Mac’s preferred language. Tap the language button on the home screen to switch for this session, or prefix the command with `PEBBLE_LANG=en` or `PEBBLE_LANG=zh`. Dictation follows the selected language. Task text, options and replies stay in their original language.

## Connect a board

1. Start with stock firmware and 5 V USB power. Check [display and touch](README.md#run-on-the-board). Stop other display programs and the alerts service. The board needs no browser or Python.
2. Configure SSH on the board. Replace `pebble` below with your SSH alias or verified `user@board-ip`. On a trusted LAN, check the host fingerprint through a separate channel such as the board console. Confirm key-based login and access to display, touch and audio devices. Never forward SSH or UDP to the public internet.
3. Extract the [overlay](hardware/downloads/t3-pebble-rootfs.tar.gz) into an empty folder on your computer. Copy `usr/bin/t3-pebble` and `usr/share/t3-pebble/notify.wav` to `/tmp/` on the board. Run `chmod +x /tmp/t3-pebble` there. Rebooting may clear this directory. Check touch first. If necessary set `PEBBLE_INPUT`, `PEBBLE_SWAP`, `PEBBLE_FLIP_X` and `PEBBLE_FLIP_Y` in the board’s launch environment.
4. From the repo on your Mac, start in read-only mode. Add `--allow-send` only when ready. Stop with Ctrl+C.

```sh
.venv/bin/python bridge/panel.py --project "/path/to/project" --ssh pebble
```

The host refreshes the list or open detail about every four seconds. Pillow renders a 480 × 800 RGB frame and sends it over compressed SSH. The board runs `--panel` and returns only frame IDs and touch coordinates. It opens no control port. Disconnecting clears the display. Missing heartbeats eventually end the process. Each frame accepts at most one tap and stale frames are discarded. Only use input devices you trust and control. Keep sensitive work off shared displays.

## Optional dictation

An onboard microphone has not been confirmed. For a compatible external microphone, Tina must recognize the device and default ALSA must capture mono audio at 16 kHz. Install [arecord](https://manpages.debian.org/bookworm/alsa-utils/arecord.1.en.html) on the board and [whisper-cli](https://github.com/ggml-org/whisper.cpp) with a local multilingual model on the Mac. Add `--voice-model "/path/to/ggml-base.bin"` to the SSH command to enable **Speak 8 sec**.

Recording starts on tap only. A second SSH connection transfers a WAV to a temporary folder on the Mac. The Mac transcribes locally and clears the temporary files. Edit and confirm before sending. There is no cloud transcription, wake word or continuous listening. The recording device, latency and recognition accuracy still need testing.

## Integration and limits

- The companion leaves T3 code, database, settings and startup untouched. It reads `t3 thread list --project` and `t3 thread show`. It searches up to 24 recent messages for the current run’s goal and latest assistant text. The limits are 240 and 720 characters respectively. A missing goal falls back to the title. Long text, links and code may be omitted. Verify the full result and tests on the computer.
- A read-only SQLite projection supplies pending questions and choices. It depends on the schema at `~/.t3/userdata/statev2.sqlite` or under `T3CODE_HOME`. Only a single valid `user_input` request with one question is eligible. Use the computer for approvals, multiple questions, ambiguous requests and incompatible schemas.
- Before sending, the companion rechecks the session, run, question ID, text and options. `t3 thread send` addresses the session, leaving a short race between verification and submission. A simultaneous reply elsewhere may turn your answer into a follow-up message. Reply in one place only. The panel reports resolution after the request state changes. Otherwise verify on the computer. A timeout never retries automatically.
- `t3 thread start` receives the new task via standard input. It inherits project model and permissions. It may change files, call tools and incur costs. Use a test project first. Never send passwords or authorize sensitive actions through a question. Keep the panel under your control.
- The public demo keeps tasks, questions and typing in page memory. It cannot access your local messages or issue commands to an agent. Keep sensitive data out of the example.
- Read access was verified with T3 CLI v0.1.18. Expired questions, read-only behavior, options, sending and session creation were tested using simulated data. These tests sent no real messages and started no real work. The ARM binary is cross-compiled. Physical SSH display, audio and battery tests remain open.
