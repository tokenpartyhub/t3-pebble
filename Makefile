ZIG ?= zig
PYTHON ?= python3
APP = system/ui.c system/linux.c
HDR = system/glyphs.inc system/ui.h
WASM_API = language draw press metrics pixels frame receive expire muted alerting
WARN = -Wall -Wextra -Werror -std=c11
.PHONY: all board demo test case
all: overlay demo
board: output/bin/t3-pebble output/bin/notify.wav
output/bin/t3-pebble: $(APP) $(HDR)
	mkdir -p output/bin
	$(ZIG) cc -target arm-linux-musleabihf -mcpu=cortex_a7 -static -Os -s $(WARN) $(APP) -o $@
output/bin/notify.wav: tools/tone.py
	$(PYTHON) tools/tone.py
build/ui.wasm: system/ui.c $(HDR)
	mkdir -p build
	$(ZIG) cc -target wasm32-freestanding -Oz -nostdlib -fno-builtin $(WARN) -Wl,--no-entry -Wl,--export-memory -Wl,--strip-all $(foreach fn,$(WASM_API),-Wl,--export=$(fn)) system/ui.c -o $@
demo: build/ui.wasm output/bin/notify.wav
	$(PYTHON) tools/preview.py
test: build/ui.wasm output/bin/notify.wav
	$(CC) $(WARN) -O2 -Isystem system/ui.c tests/ui.c -o build/test
	./build/test
	$(PYTHON) -m unittest discover -s tests
	node tests/wire.js
case:
	$(PYTHON) case/pebble.py straight
	$(PYTHON) case/pebble.py loop
	$(PYTHON) case/pebble.py
	$(PYTHON) case/template.py
.PHONY: mac
mac: output/bin/t3-pebble-mac output/bin/notify.wav
output/bin/t3-pebble-mac: bridge/mac.m system/ui.c $(HDR)
	mkdir -p output/bin
	clang -fobjc-arc -O2 -Wall -Wextra -Isystem bridge/mac.m system/ui.c -framework Cocoa -o $@
.PHONY: overlay
overlay: board
	$(PYTHON) tools/package.py overlay
.PHONY: pages
pages: overlay demo
	$(PYTHON) tools/package.py pages
