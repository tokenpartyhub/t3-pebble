#!/bin/sh
# Read only. Does not set mixer controls, scan buses or flash the board.
uname -a
for f in /proc/fb /sys/class/graphics/fb0/virtual_size /sys/class/graphics/fb0/bits_per_pixel /proc/asound/cards /proc/asound/pcm; do
    if [ -r "$f" ]; then echo "== $f"; cat "$f"; fi
done
if [ -r /proc/bus/input/devices ]; then grep -E '^(N:|H:)' /proc/bus/input/devices; fi
for f in /proc/device-tree/*/lcd_driver_name /proc/device-tree/*/*/lcd_driver_name; do
    if [ -r "$f" ]; then echo "== $f"; tr -d '\000' < "$f"; echo; fi
done
for name in tinyplay aplay tinymix amixer procd; do command -v "$name" || echo "$name missing"; done
exit 0
